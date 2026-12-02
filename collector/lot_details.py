"""
TenderGuard - lot details for the deals that matter.

The deals list has no region, procedure or product code. The public trade page has them:
    GET https://apietender.uzex.uz/api/common/GetTrade/{trade_id}/0

We fetch it only where it adds value, politely and resumably:
  1. deals of risky buyer-supplier pairs (highest scores first), and
  2. optionally one recent deal per buyer, to know every buyer's region (--customers).

Kept per trade: procedure, evaluation method, dates, regions/districts, product codes and names.
Dropped: contact persons, phones and addresses.

    python collector/lot_details.py --max 600              risky deals first
    python collector/lot_details.py --customers --max 8000  plus one deal per buyer (about 2 hours)
"""
import argparse
import json
import random
import sys
import time
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from collector.collect_deals import HEADERS  # noqa: E402
from engine.config import DATA, PROC, get_logger  # noqa: E402

API = "https://apietender.uzex.uz/api/common/GetTrade/{}/0"
RAW = DATA / "raw" / "trades"
OUT = PROC / "lots.parquet"
REGIONS_OUT = PROC / "customer_regions.parquet"
log = get_logger("lots")

KEEP = ["id", "display_no", "start_date", "end_date", "start_cost", "type_name", "valuation_name",
        "consider_procedure", "status_name", "customer_tin", "customer_region_name", "customer_district_name",
        "delivering_region_name", "delivering_district_name", "is_local_manufacturs", "financing_source",
        "authorized_count"]

# 14 regions: key -> (Uzbek, Russian, English)
REGIONS = {
    "qoraqalpogiston": ("Qoraqalpog‘iston", "Каракалпакстан", "Karakalpakstan"),
    "andijon": ("Andijon", "Андижан", "Andijan"),
    "buxoro": ("Buxoro", "Бухара", "Bukhara"),
    "fargona": ("Farg‘ona", "Фергана", "Fergana"),
    "jizzax": ("Jizzax", "Джизак", "Jizzakh"),
    "xorazm": ("Xorazm", "Хорезм", "Khorezm"),
    "namangan": ("Namangan", "Наманган", "Namangan"),
    "navoiy": ("Navoiy", "Навои", "Navoi"),
    "qashqadaryo": ("Qashqadaryo", "Кашкадарья", "Kashkadarya"),
    "samarqand": ("Samarqand", "Самарканд", "Samarkand"),
    "sirdaryo": ("Sirdaryo", "Сырдарья", "Syrdarya"),
    "surxondaryo": ("Surxondaryo", "Сурхандарья", "Surkhandarya"),
    "toshkent_v": ("Toshkent viloyati", "Ташкентская обл.", "Tashkent region"),
    "toshkent_sh": ("Toshkent shahri", "г. Ташкент", "Tashkent city"),
}
_TOKENS = [("qoraqalpog", "qoraqalpoq", "karakalpak", "каракалпак", "қорақалпоғ", "коракалпок"), ("andij", "андиж"),
           ("buxor", "bukhar", "buhar", "бухар"), ("farg", "fergan", "ферган", "фарғон", "фаргон"),
           ("jizza", "jizak", "джизак", "жиззах"), ("xorazm", "horazm", "khorezm", "хорезм", "хоразм"),
           ("namangan", "наманган"), ("navoi", "навои", "навоий"), ("qashqa", "kashka", "кашкадар", "қашқадар"),
           ("samarq", "samark", "самарк", "самарқ"), ("sirdar", "syrdar", "сырдар", "сирдар"),
           ("surxon", "surhon", "surkhan", "сурхан", "сурхон")]


def region_key(text) -> str | None:
    """Canonical region from any spelling the platform uses (Latin or Cyrillic, Uzbek or Russian)."""
    s = str(text or "").lower()
    if not s.strip():
        return None
    for key, toks in zip(list(REGIONS)[:12], _TOKENS, strict=True):
        if any(t in s for t in toks):
            return key
    if any(t in s for t in ("toshkent", "tashkent", "ташкент", "тошкент")):
        city = any(t in s for t in ("shahri", "shahar", "город", "г.", "city", "шаҳри", "шахри", "sh."))
        return "toshkent_sh" if city else "toshkent_v"
    return None


def trim(raw: dict) -> dict:
    """Keep the useful fields; turn the products JSON string into a short list; drop personal data."""
    out = {k: raw.get(k) for k in KEEP}
    prods = raw.get("budget_products") or raw.get("products") or "[]"
    try:
        items = json.loads(prods) if isinstance(prods, str) else (prods or [])
    except ValueError:
        items = []
    out["products"] = [{"code": p.get("Product_Code"), "name": p.get("Product_Name"),
                        "qty": p.get("Quantity"), "price": p.get("Price")} for p in items[:20]]
    return out


def fetch_one(session: requests.Session, trade_id: int, tries: int = 4) -> dict | None:
    for attempt in range(tries):
        try:
            r = session.get(API.format(trade_id), timeout=40)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return trim(r.json())
        except Exception as e:  # network errors, 5xx, bad JSON
            wait = 2 ** attempt + random.random()
            log.warning("trade %s failed (%s); retry in %.1fs", trade_id, e, wait)
            time.sleep(wait)
    return None


def select(min_score: float = 35, customers: bool = False) -> list[int]:
    """Trade ids worth fetching, most important first, skipping those we already have."""
    deals = pd.read_parquet(PROC / "deals.parquet", columns=["trade_id", "deal_date", "customer_inn", "provider_inn"])
    pairs = pd.read_parquet(PROC / "pair_risk_ml.parquet", columns=["customer_inn", "provider_inn", "hybrid_score"])
    d = deals.merge(pairs, on=["customer_inn", "provider_inn"], how="left")
    risky = d[d["hybrid_score"] >= min_score].sort_values(["hybrid_score", "deal_date"], ascending=False)
    ids = list(dict.fromkeys(risky["trade_id"].astype(int)))
    if customers:
        latest = d.sort_values("deal_date").groupby("customer_inn").tail(1)
        ids += [i for i in latest["trade_id"].astype(int) if i not in set(ids)]
    have = {int(f.stem) for f in RAW.glob("*.json")} if RAW.exists() else set()
    return [i for i in ids if i not in have]


def fetch(ids: list[int], pause: float = 0.7, max_n: int = 600) -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers.update(HEADERS)
    n = 0
    for tid in ids[:max_n]:
        rec = fetch_one(s, tid)
        if rec is not None:
            (RAW / f"{tid}.json").write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
            n += 1
        if n and n % 50 == 0:
            log.info("lot details: %d fetched", n)
        time.sleep(pause + random.random() * 0.3)
    log.info("lot details: %d new trades saved (%d were queued)", n, len(ids))
    return n


def build() -> pd.DataFrame | None:
    """data/raw/trades/*.json -> lots.parquet (one row per trade) + customer_regions.parquet."""
    files = sorted(RAW.glob("*.json")) if RAW.exists() else []
    if not files:
        return None
    rows = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    lots = pd.DataFrame(rows).rename(columns={"id": "trade_id", "customer_tin": "customer_inn"})
    for c in ("start_date", "end_date"):
        lots[c] = pd.to_datetime(lots[c], errors="coerce")
    lots["days_open"] = (lots["end_date"] - lots["start_date"]).dt.total_seconds() / 86400
    lots["region"] = lots["customer_region_name"].map(region_key)
    lots["delivery_region"] = lots["delivering_region_name"].map(region_key)
    lots["product_code"] = lots["products"].map(lambda ps: ps[0]["code"] if len(ps) else None)
    lots["product_name"] = lots["products"].map(lambda ps: ps[0]["name"] if len(ps) else None)
    lots["customer_inn"] = lots["customer_inn"].astype("string")
    lots.drop(columns=["products"]).to_parquet(OUT, index=False)
    reg = (lots.dropna(subset=["region"]).groupby("customer_inn")
           .agg(region=("region", lambda s: s.mode().iloc[0]),
                district=("customer_district_name", lambda s: s.mode().iloc[0] if s.notna().any() else None)))
    reg.reset_index().to_parquet(REGIONS_OUT, index=False)
    log.info("lot details: %d trades, %d buyers with a known region", len(lots), len(reg))
    return lots


def update(max_n: int = 300, min_score: float = 35, customers: bool = False, pause: float = 0.7) -> int:
    n = fetch(select(min_score, customers), pause, max_n)
    build()
    return n


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=600, help="at most this many requests")
    ap.add_argument("--min-score", type=float, default=35)
    ap.add_argument("--customers", action="store_true", help="also one deal per buyer, for every buyer's region")
    ap.add_argument("--pause", type=float, default=0.7)
    ap.add_argument("--build-only", action="store_true")
    a = ap.parse_args()
    if a.build_only:
        build()
    else:
        update(a.max, a.min_score, a.customers, a.pause)
