"""Offline test: fake API pages in the real response shape -> merge -> profile."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from collector import collect_deals as cd  # noqa: E402
from engine import profile_data as pdm  # noqa: E402

# Real record shape captured from the API on 2026-11-29
SAMPLE = {"deal_date": "2026-11-28T21:41:37", "deal_id": 178974, "trade_id": 526796,
          "display_no": "26120012526796", "start_cost": 200640000.0, "deal_cost": 199879680.0,
          "currency_name": "Сум", "participants_count": 1, "customer_name": "TURON PRODUCTION MCHJ",
          "customer_type_name": "Korporativ buyurtmachi", "customer_inn": "313293436",
          "branch_customer_name": None, "provider_name": "«MAX OIL GROUP» МЧЖ", "provider_inn": "304418851",
          "branch_provider_name": None, "deal_status_name": "Баённома шакллантирилган",
          "proposal_status_name": "Протокол сформирован", "deal_contract_date": None,
          "deal_contract_status_name": "Бириктирилмаган", "deal_contract_kazna_status_name": "Юборилмади",
          "deal_contract_kazna_status_id": 0, "category_name": "Xom neft saqlash", "is_local_manufacturs": False,
          "beneficiary": None, "founder": None, "can_comment": 0, "rn": 1, "total_count": 30}


def test_merge_and_profile(tmp_path, monkeypatch):
    raw = tmp_path / "raw"; raw.mkdir()
    rows = []
    for i in range(30):
        r = dict(SAMPLE, deal_id=1000 + i, trade_id=5000 + i,
                 customer_inn=str(100 + i % 3), provider_inn=str(200 + (i % 2)),
                 participants_count=1 + i % 4, deal_cost=SAMPLE["start_cost"] * (0.9 + 0.003 * i))
        rows.append(r)
    (raw / "deals_0000001_0000030.json").write_text(json.dumps(rows + rows[:5]), encoding="utf-8")  # with dupes
    monkeypatch.setattr(cd, "RAW", raw)
    monkeypatch.setattr(cd, "OUT", tmp_path / "deals.parquet")
    df = cd.merge()
    assert len(df) == 30 and df["discount_pct"].between(0, 11).all()
    monkeypatch.setattr(pdm, "REPORT", tmp_path / "eda.md")
    text = pdm.main(tmp_path / "deals.parquet")
    assert "Deals: **30**" in text


def test_red_flags_finds_planted_patterns(tmp_path, monkeypatch):
    import numpy as np
    import pandas as pd

    from engine import red_flags as rf

    rng = np.random.default_rng(0)
    rows, i = [], 0
    def deal(cust, sup, disc, n_bid, day):
        nonlocal i
        i += 1
        return {"deal_id": i, "deal_date": pd.Timestamp("2026-01-01") + pd.Timedelta(days=day),
                "start_cost": 1e8, "deal_cost": 1e8 * (1 - disc / 100), "discount_pct": disc,
                "currency_name": "Сум", "participants_count": n_bid,
                "customer_inn": cust, "customer_name": f"C{cust}", "customer_type_name": "Budget buyurtmachi",
                "provider_inn": sup, "provider_name": f"S{sup}"}
    # normal market: 30 customers, many suppliers, real discounts
    for c in range(30):
        for k in range(12):
            rows.append(deal(f"c{c}", f"s{rng.integers(0, 200)}", rng.uniform(3, 15), rng.integers(2, 6), k))
    # planted 1: one supplier wins everything, ~0 discount, 2 bidders
    rows += [deal("cX", "sX", 0.3, 2, k) for k in range(20)]
    # planted 2: three firms rotate
    rows += [deal("cR", ["r1", "r2", "r3"][k % 3], 0.5, 2, k) for k in range(18)]
    p = tmp_path / "deals.parquet"
    pd.DataFrame(rows).to_parquet(p)
    monkeypatch.setattr(rf, "PROC", tmp_path)
    monkeypatch.setattr(rf, "DOCS", tmp_path)
    out = rf.main(p)
    top = out["pairs"].dropna(subset=["risk_score"]).head(4)
    assert top.iloc[0]["provider_inn"] == "sX"
    assert {"r1", "r2", "r3"} <= set(top["provider_inn"])
    assert "cR" in set(out["rotation"]["customer_inn"])


def test_summary_template_and_splitting():
    from engine import summary as sm
    det = {"customer_name": "C", "customer_inn": "1", "supplier_name": "S", "provider_inn": "2",
           "first_deal": "2024-09-23", "last_deal": "2024-10-08", "n_deals": 5, "cust_deals": 5,
           "share_cust": 1.0, "share_sup": 1.0, "low_comp_rate": 1.0, "two_bid_rate": 0.8, "median_disc": 0.08,
           "value_uzs": 1e8, "possible_overpay_uzs": 2e6, "hybrid_score": 90, "rules": 85, "xgb": 93,
           "rotation_group": [],
           "deals": [{"deal_date": f"2024-09-{20 + i}", "start_cost": 2e7} for i in range(5)]}
    out = sm.summarize(det, "uz")
    assert out["source"] in ("template", "llm")
    assert out["facts"]["possible_splitting"]["lots"] == 5
    assert "bo‘lib yuborish" in sm.template(out["facts"], "uz")


def test_honest_evaluation_runs(pipeline_dir, monkeypatch):
    from engine import evaluate as ev

    proc, docs = pipeline_dir
    monkeypatch.setattr(ev, "PROC", proc)
    monkeypatch.setattr(ev, "DOCS", docs)
    out = ev.run(n_each=8)
    assert set(out["lopo"]) == {"dominance", "rotation", "cover_bid", "subtle"}
    assert {"previous", "chosen", "best_robust"} <= set(out["weights"])
    assert 0.5 < out["stability"]["hybrid"]["roc_auc"]["mean"] <= 1
    assert (docs / "evaluation.md").exists() and (proc / "evaluation.json").exists()
