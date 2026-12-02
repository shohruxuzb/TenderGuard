"""Lot details: region names in any spelling, personal data dropped, regions reach the dashboard."""
import json
import shutil

import pandas as pd

from collector import lot_details as ld

# Shape of a real GetTrade response (trade 526796, captured 2 Dec 2026), shortened
SAMPLE = {"id": 9001, "display_no": "26120012526796", "start_date": "2026-11-20T22:00:10",
          "end_date": "2026-11-27T22:00:10", "start_cost": 200640000.0, "type_name": "Eng yaxshi takliflarni tanlash",
          "valuation_name": "Eng past narx usuli", "consider_procedure": "Elektron ko'rinishda",
          "status_name": "Bayonnoma shakllantirilgan", "customer_tin": "cX", "customer_region_name": "Toshkent shahri",
          "customer_district_name": "Toshkent shahri", "delivering_region_name": "Андижанская область",
          "delivering_district_name": "Андижан", "delivering_phone": "948848849",
          "contacts": "[{\"Job_title\":\"Mutaxassis\",\"Fullname\":\"Sodikov S.B.\"}]",
          "budget_products": "[{\"Product_Code\":\"66.19.32.000-00002\",\"Product_Name\":\"Сақлаш бўйича хизмат\","
                             "\"Quantity\":52800,\"Price\":1900}]", "is_local_manufacturs": True, "authorized_count": 6}


def test_region_names_in_any_spelling():
    cases = {"Андижанская область": "andijon", "Farg'ona viloyati": "fargona", "Қорақалпоғистон Республикаси":
             "qoraqalpogiston", "Toshkent shahri": "toshkent_sh", "Ташкентская область": "toshkent_v",
             "город Ташкент": "toshkent_sh", "Тошкент вилояти": "toshkent_v", "Сурхондарё вилояти": "surxondaryo",
             "Navoiy viloyati": "navoiy", "": None, None: None}
    for text, key in cases.items():
        assert ld.region_key(text) == key, text


def test_trim_drops_personal_data():
    t = ld.trim(SAMPLE)
    assert "contacts" not in t and "delivering_phone" not in t
    assert t["products"][0]["code"] == "66.19.32.000-00002"


def test_regions_reach_the_api(pipeline_dir, tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from api import main as api

    proc = tmp_path / "processed"
    shutil.copytree(pipeline_dir[0], proc)
    raw = tmp_path / "trades"
    raw.mkdir()
    deals = pd.read_parquet(proc / "deals.parquet")
    for tid in deals.loc[deals["customer_inn"] == "cX", "trade_id"]:
        (raw / f"{tid}.json").write_text(json.dumps(ld.trim({**SAMPLE, "id": int(tid),
                                         "customer_region_name": "Farg'ona viloyati"})), encoding="utf-8")
    for k, v in {"RAW": raw, "PROC": proc, "OUT": proc / "lots.parquet",
                 "REGIONS_OUT": proc / "customer_regions.parquet"}.items():
        monkeypatch.setattr(ld, k, v)
    todo = ld.select(min_score=50)
    cx = set(deals.loc[deals["customer_inn"] == "cX", "trade_id"].astype(int))
    assert todo and not cx & set(todo), "trades already saved are not fetched again"
    cr = set(deals.loc[deals["customer_inn"] == "cR", "trade_id"].astype(int))
    assert cr <= set(todo), "the other risky pairs are queued"
    lots = ld.build()
    assert len(lots) == 25 and set(lots["region"]) == {"fargona"}

    monkeypatch.setattr(api, "PROC", proc)
    monkeypatch.setattr(api, "DOCS", pipeline_dir[1])
    monkeypatch.setattr(api, "AUDIT", tmp_path / "audit.log")
    monkeypatch.setattr(api, "API_TOKEN", None)
    api.data.cache_clear()
    c = TestClient(api.app)
    reg = c.get("/api/summary").json()["regions"]
    assert reg["items"][0]["region"] == "fargona" and reg["items"][0]["pairs"] >= 1
    d = c.get("/api/pair/cX/sX").json()
    assert d["region"] == "fargona" and d["deals"][0]["product_code"] == "66.19.32.000-00002"
    assert c.get("/api/pair/cX/sX", headers={"x-tg-demo": "1"}).json()["district"] is None
    api.data.cache_clear()
