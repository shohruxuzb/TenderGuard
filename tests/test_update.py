"""Daily update: only new deals are fetched, the newest copy of a deal wins, failures keep old results."""
import json
from datetime import datetime

import pytest

from collector import collect_deals as cd


def fake_api(rows_newest_first):
    """Imitates the DealsList endpoint: newest first, 'To' exclusive."""
    def fetch_page(_session, start, end, tries=5):
        return rows_newest_first[start - 1:end - 1]
    return fetch_page


def row(i, status="old"):
    return {"deal_id": i, "trade_id": i, "display_no": str(i), "deal_date": f"2026-11-{1 + i % 28:02d}T10:00:00",
            "start_cost": 1e7, "deal_cost": 9.9e6, "currency_name": "Сум", "participants_count": 2,
            "customer_name": "B", "customer_inn": "1", "customer_type_name": "Budget buyurtmachi",
            "provider_name": "F", "provider_inn": "2", "deal_contract_date": None,
            "deal_contract_status_name": status}


@pytest.fixture()
def folders(tmp_path, monkeypatch):
    raw = tmp_path / "raw"
    raw.mkdir()
    monkeypatch.setattr(cd, "RAW", raw)
    monkeypatch.setattr(cd, "OUT", tmp_path / "deals.parquet")
    monkeypatch.setattr(cd.time, "sleep", lambda s: None)
    monkeypatch.setattr(cd, "PAGE", 10)
    return raw


def test_update_fetches_only_new_deals(folders, monkeypatch):
    old = [row(i) for i in range(100, 0, -1)]                       # we already have deals 1..100
    (folders / "deals_0000001_0000100.json").write_text(json.dumps(old), encoding="utf-8")
    cd.merge()
    new = [row(i, "signed") for i in range(125, 100, -1)]           # 25 new deals appeared on top
    calls = []
    api = fake_api(new + [row(100, "signed")] + old[1:])          # deal 100 also changed status

    def counting(*a, **k):
        calls.append(a[1])
        return api(*a, **k)
    monkeypatch.setattr(cd, "fetch_page", counting)

    assert cd.update(pause=0) == 25
    assert len(calls) <= 4, "should stop soon after reaching known deals"
    df = cd.merge()
    assert len(df) == 125 and df["deal_id"].is_unique
    assert cd.update(pause=0) == 0                                   # nothing new the second time


def test_newest_copy_of_a_deal_wins(folders):
    (folders / "deals_0000001_0000001.json").write_text(json.dumps([row(7, "old")]), encoding="utf-8")
    (folders / "inc_20261202_060000.json").write_text(json.dumps([row(7, "signed")]), encoding="utf-8")
    df = cd.merge()
    assert df.loc[df["deal_id"] == 7, "deal_contract_status_name"].item() == "signed"


def test_cli_update_records_status_and_survives_failure(tmp_path, monkeypatch):
    import pandas as pd

    import tenderguard as tg

    monkeypatch.setattr(tg, "STATUS", tmp_path / "status.json")
    monkeypatch.setattr(cd, "update", lambda pause: 3)
    monkeypatch.setattr(cd, "merge", lambda: pd.DataFrame({"deal_date": ["2026-11-28 10:00"]}))
    monkeypatch.setattr(tg, "score", lambda: {"high_pairs": 1, "scored_pairs": 9})
    monkeypatch.setattr(tg, "details", lambda max_n, customers=False: 0)
    st = tg.update()
    assert st["ok"] and st["new_deals"] == 3 and st["latest_deal"].startswith("2026-11-28")

    def boom(pause):
        raise ConnectionError("etender is down")
    monkeypatch.setattr(cd, "update", boom)
    st = tg.update()
    saved = json.loads((tmp_path / "status.json").read_text(encoding="utf-8"))
    assert not st["ok"] and "etender is down" in saved["error"]
    assert saved["new_deals"] == 3, "the last good run stays on record"


def test_next_run():
    import tenderguard as tg

    assert tg.next_run("06:00", datetime(2026, 12, 2, 5, 0)) == datetime(2026, 12, 2, 6, 0)
    assert tg.next_run("06:00", datetime(2026, 12, 2, 7, 0)) == datetime(2026, 12, 3, 6, 0)


def test_status_endpoints(client):
    assert client.get("/api/health").json() == {"ok": True}
    s = client.get("/api/status").json()
    assert s["latest_deal"] and s["results_time"]
