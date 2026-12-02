"""Shared test data: a small synthetic market with two planted cartels, run through the real pipeline."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def synthetic_deals(seed: int = 0) -> pd.DataFrame:
    """60 normal buyers with competitive tenders, plus one dominance cartel and one rotation ring."""
    rng = np.random.default_rng(seed)
    rows = []

    def deal(cust, sup, disc, n_bid, day, ctype="Budget buyurtmachi"):
        date = pd.Timestamp("2025-01-01") + pd.Timedelta(days=int(day))
        cost = 1e8
        rows.append({"deal_id": len(rows) + 1, "trade_id": len(rows) + 1, "display_no": str(9000 + len(rows)),
                     "deal_date": date,
                     "start_cost": cost, "deal_cost": cost * (1 - disc / 100), "discount_pct": disc,
                     "currency_name": "Сум", "participants_count": n_bid,
                     "customer_inn": cust, "customer_name": f"Buyer {cust}", "customer_type_name": ctype,
                     "provider_inn": sup, "provider_name": f"Firm {sup}", "category_name": "test lot",
                     "year_month": date.strftime("%Y-%m")})

    for c in range(60):                                   # each buyer works with 5 of 150 firms
        ctype = "Korporativ buyurtmachi" if c % 4 == 0 else "Budget buyurtmachi"
        firms = rng.choice(150, size=5, replace=False)
        for _ in range(20):
            deal(f"c{c}", f"s{rng.choice(firms)}", rng.uniform(2, 15), int(rng.integers(2, 6)),
                 rng.integers(0, 600), ctype)
    for k in range(25):                                   # one firm wins everything at ~0% discount
        deal("cX", "sX", 0.08, 2, k * 7)
    for k in range(24):                                   # three firms take turns
        deal("cR", ["r1", "r2", "r3"][k % 3], 0.4, 2, k * 9)
    return pd.DataFrame(rows)


@pytest.fixture(scope="session")
def pipeline_dir(tmp_path_factory):
    """Runs collector merge -> rules -> ML layer on the synthetic market; returns the processed folder."""
    from engine import ml_layer as ml
    from engine import red_flags as rf

    proc = tmp_path_factory.mktemp("processed")
    docs = tmp_path_factory.mktemp("docs")
    deals = synthetic_deals()
    deals.to_parquet(proc / "deals.parquet", index=False)

    mp = pytest.MonkeyPatch()
    for mod in (rf, ml):
        mp.setattr(mod, "PROC", proc)
        mp.setattr(mod, "DOCS", docs)
    rf.main(proc / "deals.parquet")
    ml.main(n_each=8)
    mp.undo()
    return proc, docs


@pytest.fixture()
def client(pipeline_dir, monkeypatch):
    from fastapi.testclient import TestClient

    from api import main as api

    proc, docs = pipeline_dir
    monkeypatch.setattr(api, "PROC", proc)
    monkeypatch.setattr(api, "DOCS", docs)
    monkeypatch.setattr(api, "AUDIT", proc / "audit.log")
    monkeypatch.setattr(api, "FEEDBACK", proc / "feedback_test.jsonl")
    (proc / "feedback_test.jsonl").unlink(missing_ok=True)
    monkeypatch.setattr(api, "API_TOKEN", None)
    api.data.cache_clear()
    yield TestClient(api.app)
    api.data.cache_clear()
