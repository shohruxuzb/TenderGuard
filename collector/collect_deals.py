"""
TenderGuard - Step 1: collect completed public procurement deals from etender.uzex.uz

Uses the same public JSON endpoint the website's "Amalga oshgan bitimlar" page uses.
- Polite: one request at a time, pause between requests, retries with backoff.
- Resumable: every page is saved as its own file; re-running skips pages already saved.

Usage (run on your own laptop):
    pip install requests pandas pyarrow
    python collector/collect_deals.py                 # everything (~166k deals, ~10-15 min)
    python collector/collect_deals.py --max 20000     # only the newest 20,000 deals
    python collector/collect_deals.py --merge-only    # just rebuild data/processed/deals.parquet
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
from engine.config import PROC, RAW, get_logger  # noqa: E402

API = "https://apietender.uzex.uz/api/common/DealsList"
PAGE = 1000
OUT = PROC / "deals.parquet"
log = get_logger("collector")

HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "Origin": "https://etender.uzex.uz",
    "Referer": "https://etender.uzex.uz/deals-list",
    "User-Agent": "TenderGuard-research/0.1 (hackathon project; Competition & Consumer Protection AI Challenge 2026)",
}

# Columns we keep (file paths and UI-only fields dropped)
KEEP = [
    "deal_id", "trade_id", "display_no", "deal_date",
    "start_cost", "deal_cost", "currency_name", "participants_count",
    "customer_name", "customer_inn", "customer_type_name", "branch_customer_name",
    "provider_name", "provider_inn", "branch_provider_name",
    "category_name", "is_local_manufacturs",
    "deal_status_name", "proposal_status_name",
    "deal_contract_date", "deal_contract_status_name", "deal_contract_kazna_status_name",
]


def fetch_page(session: requests.Session, start: int, end: int, tries: int = 5) -> list:
    body = {"From": start, "To": end, "currencyId": None, "System_Id": 0}
    for attempt in range(tries):
        try:
            r = session.post(API, json=body, timeout=60)
            r.raise_for_status()
            return r.json()
        except Exception as e:  # network errors, 5xx, bad JSON
            wait = 2 ** attempt + random.random()
            log.warning("page %s-%s failed (%s); retry in %.1fs", start, end, e, wait)
            time.sleep(wait)
    raise RuntimeError(f"Giving up on page {start}-{end}")


def collect(max_rows: int | None, pause: float) -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers.update(HEADERS)

    # Note: the API's "To" is exclusive (From=1,To=2 returns 1 row), so we ask for
    # one extra row per page; duplicates are removed in merge().
    first = fetch_page(s, 1, 10)
    if not first:
        raise SystemExit("API returned no rows - check your internet or open "
                         "https://etender.uzex.uz/deals-list in a browser")
    total = first[0]["total_count"]
    target = min(total, max_rows) if max_rows else total
    log.info("Server reports %s completed deals; collecting %s", f"{total:,}", f"{target:,}")

    for start in range(1, target + 1, PAGE):
        end = min(start + PAGE - 1, target)
        f = RAW / f"deals_{start:07d}_{end:07d}.json"
        if f.exists() and f.stat().st_size > 2:
            continue
        rows = fetch_page(s, start, end + 1)
        if not rows:
            log.warning("page %s-%s came back empty - skipping", start, end)
            continue
        f.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        log.info("saved %s-%s (%d rows)", f"{start:,}", f"{end:,}", len(rows))
        time.sleep(pause + random.random() * 0.5)


def merge() -> pd.DataFrame:
    """Merge all raw pages into one clean table: data/processed/deals.parquet"""
    files = sorted(RAW.glob("deals_*.json"))
    if not files:
        raise SystemExit("No raw files yet - run the collector first.")
    rows = [r for f in files for r in json.loads(f.read_text(encoding="utf-8"))]
    df = pd.DataFrame(rows)
    df = df[[c for c in KEEP if c in df.columns]]
    # Pages shift while new deals are added during collection -> drop duplicates
    df = df.drop_duplicates("deal_id")

    df["deal_date"] = pd.to_datetime(df["deal_date"], errors="coerce")
    df["deal_contract_date"] = pd.to_datetime(df["deal_contract_date"], errors="coerce", dayfirst=True)
    for c in ["start_cost", "deal_cost"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["participants_count"] = pd.to_numeric(df["participants_count"], errors="coerce").astype("Int64")
    for c in ["customer_inn", "provider_inn"]:
        df[c] = df[c].astype("string").str.strip()

    # Derived basics used by every later step
    df["discount_pct"] = (1 - df["deal_cost"] / df["start_cost"]) * 100
    df["single_bidder"] = df["participants_count"] <= 1
    df["year_month"] = df["deal_date"].dt.to_period("M").astype(str)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT, index=False)
    log.info("Merged %s unique deals -> %s", f"{len(df):,}", OUT)
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=None, help="collect only the newest N deals")
    ap.add_argument("--pause", type=float, default=1.0, help="seconds between requests")
    ap.add_argument("--merge-only", action="store_true")
    a = ap.parse_args()
    if not a.merge_only:
        collect(a.max, a.pause)
    merge()
