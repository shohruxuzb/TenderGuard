"""
TenderGuard API + dashboard server.

    python -m uvicorn api.main:app --port 8000      (from the project folder)
    then open http://localhost:8000
"""
import contextvars
import hashlib
import io
import json
import re
import sys
from datetime import datetime
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine import casecard, legal  # noqa: E402
from engine import red_flags as rf  # noqa: E402
from engine import summary as sm  # noqa: E402
from engine.config import API_TOKEN, DATA, DEMO, DOCS, LOGS, PROC, get_logger  # noqa: E402

WEB = ROOT / "web"
log = get_logger("api")

app = FastAPI(title="TenderGuard API", version="0.1",
              description="Screening signals for bid-rigging in Uzbekistan public procurement")

# --- security: optional access token (TG_API_TOKEN) + audit log ---------------------------
AUDIT = LOGS / "audit.log"
# Demo mode hides buyer and supplier names and tax IDs: always on with TG_DEMO=1, or per request
# with ?demo=1 / header x-tg-demo: 1 (the dashboard's "Hide names" switch).
_demo = contextvars.ContextVar("demo", default=False)


def demo_on() -> bool:
    return DEMO or _demo.get()


@app.middleware("http")
async def guard(request: Request, call_next):
    path = request.url.path
    if path.startswith(("/api/", "/case/")):
        if API_TOKEN and request.headers.get("x-api-key") != API_TOKEN and request.query_params.get("key") != API_TOKEN:
            return JSONResponse({"detail": "unauthorized"}, status_code=401)
        AUDIT.parent.mkdir(exist_ok=True)
        with AUDIT.open("a", encoding="utf-8") as f:   # who looked at what, and when
            f.write(f"{datetime.now().isoformat(timespec='seconds')}\t{request.client.host if request.client else '-'}"
                    f"\t{path}\t{request.url.query}\n")
    _demo.set(request.query_params.get("demo") == "1" or request.headers.get("x-tg-demo") == "1")
    response = await call_next(request)
    if path == "/" or path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-store"
    return response


def clean(v):
    """Make numpy/pandas values JSON-safe."""
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating, float)):
        return None if np.isnan(v) else round(float(v), 4)
    if isinstance(v, (pd.Timestamp,)):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, np.ndarray):
        return [clean(x) for x in v]
    if isinstance(v, (list, tuple)):
        return [clean(x) for x in v]
    if isinstance(v, dict):
        return {k: clean(x) for k, x in v.items()}
    if v is pd.NA or v is pd.NaT:
        return None
    return v


def records(df: pd.DataFrame):
    return [{k: clean(v) for k, v in r.items()} for r in df.to_dict("records")]


DATA_FILES = ("deals.parquet", "pair_risk_ml.parquet", "rotation_groups.parquet")
LOT_COLS = ["trade_id", "type_name", "valuation_name", "product_code", "product_name", "days_open", "delivery_region"]
_last_good = None


def _stamp() -> tuple:
    """Changes whenever a daily update rewrites the results, so the API reloads them by itself."""
    files = DATA_FILES + ("lots.parquet", "customer_regions.parquet")
    return tuple((PROC / f).stat().st_mtime_ns if (PROC / f).exists() else 0 for f in files)


def data():
    """Current results. While an update is writing new files, keep serving the last good copy."""
    global _last_good
    try:
        _last_good = _load(str(PROC), _stamp())
    except Exception:
        if _last_good is None:
            raise
        log.warning("results are being rewritten; serving the previous copy", exc_info=True)
    return _masked(_last_good) if demo_on() else _last_good


def code(inn, prefix: str) -> str:
    """Stable pseudonym for a tax ID: the same firm always gets the same code."""
    return f"{prefix}-{hashlib.sha1(str(inn).encode()).hexdigest()[:5].upper()}"


def _generic(text) -> str:
    """Lot titles often start with a district or mahalla name; keep only the generic tail."""
    words = str(text or "").split()
    return ("… " + " ".join(words[-4:])) if len(words) > 4 else " ".join(words)


_mask_cache: dict = {}


def _masked(frames):
    key = (id(frames), _stamp())
    if key not in _mask_cache:
        deals, pairs, rot, bench = frames
        deals = deals.assign(customer_name=deals["customer_inn"].map(lambda x: code(x, "B")),
                             provider_name=deals["provider_inn"].map(lambda x: code(x, "F")))
        for c in ("branch_customer_name", "branch_provider_name"):
            if c in deals:
                deals[c] = None
        if "category_name" in deals:
            deals["category_name"] = deals["category_name"].map(_generic)
        pairs = pairs.assign(customer_name=pairs["customer_inn"].map(lambda x: code(x, "B")),
                             supplier_name=pairs["provider_inn"].map(lambda x: code(x, "F")))
        if "district" in pairs:
            pairs["district"] = None
        rot = rot.assign(customer_name=rot["customer_inn"].map(lambda x: code(x, "B")),
                         member_names=rot["members"].map(lambda ms: [code(m, "F") for m in ms]))
        _mask_cache.clear()
        _mask_cache[key] = (deals, pairs, rot, bench)
    return _mask_cache[key]


@lru_cache(maxsize=1)
def _load(proc: str, stamp: tuple):
    deals = rf.prepare(pd.read_parquet(PROC / "deals.parquet"))
    pairs = pd.read_parquet(PROC / "pair_risk_ml.parquet")
    pairs["hybrid_level"] = pairs["hybrid_level"].astype(str)
    rot = pd.read_parquet(PROC / "rotation_groups.parquet")
    span = deals.groupby("customer_inn").agg(first_deal=("deal_date", "min"), last_deal=("deal_date", "max"),
                                             customer_type=("customer_type_name", "first"))
    rot = rot.join(span, on="customer_inn")
    deals["possible_overpay_uzs"] = (deals["disc_gap"].fillna(0) / 100 * deals["start_cost"]).where(
        deals["currency_name"] == "Сум")
    key = pairs.set_index(["customer_inn", "provider_inn"])["hybrid_score"]
    deals = deals.join(key, on=["customer_inn", "provider_inn"])
    # optional lot details (collector/lot_details.py): procedure, product, region
    if (PROC / "lots.parquet").exists():
        lots = pd.read_parquet(PROC / "lots.parquet", columns=LOT_COLS)
        deals = deals.merge(lots.drop_duplicates("trade_id"), on="trade_id", how="left")
    if (PROC / "customer_regions.parquet").exists():
        reg = pd.read_parquet(PROC / "customer_regions.parquet").set_index("customer_inn")
        pairs = pairs.join(reg, on="customer_inn")
        rot = rot.join(reg["region"], on="customer_inn")
    bench_file = DOCS / "benchmark.md"
    bench = bench_file.read_text(encoding="utf-8") if bench_file.exists() else ""
    log.info("data loaded: %s deals, %s pairs, %s rotation groups", f"{len(deals):,}", f"{len(pairs):,}", len(rot))
    return deals, pairs, rot, bench


def _clear():
    global _last_good
    _last_good = None
    _load.cache_clear()
    _mask_cache.clear()
    _ent_cache.clear()


data.cache_clear = _clear   # tests and the CLI can force a reload


# Search works in both scripts: names are stored in Latin and Cyrillic, so everything is compared in Latin.
_CYR = {"а": "a", "б": "b", "в": "v", "г": "g", "ғ": "g'", "д": "d", "е": "e", "ё": "yo", "ж": "j", "з": "z",
        "и": "i", "й": "y", "к": "k", "қ": "q", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
        "с": "s", "т": "t", "у": "u", "ў": "o'", "ф": "f", "х": "x", "ҳ": "h", "ц": "ts", "ч": "ch", "ш": "sh",
        "щ": "sh", "ъ": "", "ы": "i", "ь": "", "э": "e", "ю": "yu", "я": "ya"}
_APOS = str.maketrans({"ʻ": "'", "ʼ": "'", "‘": "'", "’": "'", "`": "'"})


def latin(text) -> str:
    t = str(text or "").lower().translate(_APOS)
    return "".join(_CYR.get(ch, ch) for ch in t)


def loose(text) -> str:
    """Latin, and forgiving of common spelling variants: x/h (Махалла = Mahalla) and apostrophes."""
    return latin(text).replace("x", "h").replace("'", "")


def matches(series: pd.Series, q: str) -> pd.Series:
    return series.map(loose).str.contains(loose(q).strip(), regex=False, na=False)


PAIR_COLS = ["customer_inn", "provider_inn", "customer_name", "supplier_name", "customer_type", "n_deals",
             "value_uzs", "share_cust", "share_sup", "low_comp_rate", "two_bid_rate", "median_disc",
             "rules", "xgb", "iforest", "hybrid_score", "hybrid_level", "first_deal", "last_deal"]


def parse_benchmark(md: str) -> dict:
    """Numbers from docs/benchmark.md, so the dashboard can show them in Uzbek or English."""
    if not md:
        return {}
    def num(pat):
        m = re.search(pat, md)
        return int(m.group(1).replace(",", "")) if m else None
    rows = []
    for line in md.splitlines():
        cells = [c.strip().strip("*") for c in line.strip().strip("|").split("|")]
        if len(cells) == 9 and cells[0] in ("rules", "iforest", "xgb", "hybrid"):
            rows.append({"method": cells[0], "roc_auc": cells[1], "pr_auc": cells[2], "prec_top_n": cells[3],
                         "top2": cells[4], "dominance": cells[5], "rotation": cells[6], "cover_bid": cells[7],
                         "subtle": cells[8]})
    return {"planted": num(r"\*\*([\d,]+)\*\* synthetic"), "real": num(r"\*\*([\d,]+)\*\* real"), "rows": rows}


def read_json(name: str) -> dict:
    f = PROC / name
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


@app.get("/api/health")
def health():
    return {"ok": all((PROC / f).exists() for f in DATA_FILES)}


@app.get("/api/status")
def status():
    """When the data was last refreshed and when the next automatic update runs."""
    deals, _, _, _ = data()
    st = read_json("status.json")
    return clean({"last_update": st, "schedule": read_json("schedule.json"), "demo_forced": DEMO,
                  "latest_deal": deals["deal_date"].max().strftime("%Y-%m-%d"),
                  "results_time": datetime.fromtimestamp(max(_stamp()) / 1e9).isoformat(timespec="minutes")})


def region_summary(pairs: pd.DataFrame) -> dict:
    """Risky pairs by the buyer's region (only buyers whose region is known from lot details)."""
    if "region" not in pairs:
        return {}
    hi = pairs[pairs["hybrid_score"] >= HIGH]
    known = hi["region"].notna()
    by = (hi[known].groupby("region").agg(pairs=("hybrid_score", "size"), value=("value_uzs", "sum"),
                                           max_score=("hybrid_score", "max"))
          .sort_values("pairs", ascending=False).reset_index())
    return {"coverage": float(known.mean()) if len(hi) else 0.0, "items": records(by)}


@app.get("/api/summary")
def summary():
    deals, pairs, rot, bench = data()
    high = pairs[pairs["hybrid_score"] >= 50]
    hd = deals[deals["hybrid_score"] >= 50]
    monthly = (deals.assign(m=deals["deal_date"].dt.to_period("M").astype(str))
               .groupby("m").agg(deals=("deal_id", "size"),
                                 low=("f_low_discount", "mean"),
                                 flagged=("hybrid_score", lambda s: int((s >= 50).sum())))
               .reset_index().tail(36))
    return clean({
        "deals": len(deals), "customers": deals["customer_inn"].nunique(),
        "suppliers": deals["provider_inn"].nunique(),
        "period": [deals["deal_date"].min(), deals["deal_date"].max()],
        "total_value_uzs": deals["value_uzs"].sum(),
        "scored_pairs": len(pairs), "high_pairs": len(high),
        "high_deals": len(hd), "high_value_uzs": hd["value_uzs"].sum(),
        "possible_overpay_uzs": hd["possible_overpay_uzs"].sum(),
        "rotation_groups": len(rot),
        "two_bidder_share": deals["f_two_bidders"].mean(),
        "low_discount_share": deals["f_low_discount"].mean(),
        "levels": pairs["hybrid_level"].value_counts().to_dict(),
        "monthly": records(monthly),
        "benchmark": parse_benchmark(bench),
        "regions": region_summary(pairs),
        "model": read_json("model_info.json"),
        "evaluation": read_json("evaluation.json"),
    })


def in_period(df: pd.DataFrame, date_from: str, date_to: str) -> pd.Series:
    """Active in the period = its first..last deal overlaps [date_from, date_to]."""
    keep = pd.Series(True, index=df.index)
    if date_from:
        keep &= df["last_deal"] >= pd.Timestamp(date_from)
    if date_to:
        keep &= df["first_deal"] <= pd.Timestamp(date_to) + pd.Timedelta(days=1)
    return keep


@app.get("/api/pairs")
def list_pairs(q: str = "", level: str = "", ctype: str = "", min_score: float = 0,
               date_from: str = "", date_to: str = "",
               limit: int = Query(50, le=500), offset: int = 0):
    _, pairs, _, _ = data()
    p = pairs[pairs["hybrid_score"] >= min_score]
    p = p[in_period(p, date_from, date_to)]
    if level:
        p = p[p["hybrid_level"] == level]
    if ctype:
        p = p[p["customer_type"] == ctype]
    if q:
        p = p[matches(p["customer_name"], q) | matches(p["supplier_name"], q)
              | p["customer_inn"].str.contains(q, regex=False, na=False)
              | p["provider_inn"].str.contains(q, regex=False, na=False)]
    items = records(p[PAIR_COLS].iloc[offset:offset + limit])
    fb = feedback_latest()
    for it in items:
        it["verdict"] = (fb.get((it["customer_inn"], it["provider_inn"])) or {}).get("verdict")
    return {"total": len(p), "items": items}


@app.get("/api/pair/{customer_inn}/{provider_inn}")
def pair_detail(customer_inn: str, provider_inn: str):
    deals, pairs, rot, _ = data()
    m = pairs[(pairs["customer_inn"] == customer_inn) & (pairs["provider_inn"] == provider_inn)]
    if m.empty:
        raise HTTPException(404, "pair not found")
    r = m.iloc[0]
    cd = deals[deals["customer_inn"] == customer_inn].sort_values("deal_date")
    pd_ = cd[cd["provider_inn"] == provider_inn]
    winners = (cd.groupby(["provider_inn", "provider_name"]).agg(wins=("deal_id", "size"))
               .reset_index().sort_values("wins", ascending=False).head(10))
    rg = rot[rot["customer_inn"] == customer_inn]
    out = {k: clean(r[k]) for k in PAIR_COLS + ["c_dominance", "c_rotation", "c_low_comp", "c_price_gap",
                                                  "c_min_bid", "c_exclusive", "median_gap", "cust_deals",
                                                  "sup_deals", "rotation_score"]}
    out["reasons_uz"] = clean(list(r["reasons_uz"]))
    out["reasons_en"] = clean(list(r["reasons_en"]))
    out["reasons_ru"] = rf.reasons(r, "ru")
    out["shap_top"] = clean(list(r["shap_top"]))
    flags = [k for k, _ in rf.reason_keys(r)]
    out["legal_keys"] = legal.keys_for(flags)
    out["legal"] = {lg: legal.provisions(flags, lg) for lg in ("uz", "ru", "en")}
    out["legal_note"] = legal.DISCLAIMER
    out["law_url"] = legal.LAW_URL
    out["feedback"] = feedback_latest().get((customer_inn, provider_inn))
    out["possible_overpay_uzs"] = clean(pd_["possible_overpay_uzs"].sum())
    lot_cols = [c for c in ("type_name", "product_code", "product_name", "days_open") if c in pd_]
    out["region"] = clean(r["region"]) if "region" in r else None
    out["district"] = clean(r["district"]) if "district" in r else None
    out["deals"] = records(pd_[["deal_id", "trade_id", "display_no", "deal_date", "start_cost", "deal_cost",
                                "disc", "participants", "currency_name", "category_name"] + lot_cols]
                           .sort_values("deal_date", ascending=False).head(200))
    out["customer_winners"] = records(winners)
    out["customer_timeline"] = records(cd[["deal_date", "provider_inn", "disc", "participants"]].tail(150))
    out["rotation_group"] = records(rg[["group_size", "group_share", "alternation", "member_names"]]) if len(rg) else []
    return out


@app.get("/api/pair/{customer_inn}/{provider_inn}/summary")
def pair_summary(customer_inn: str, provider_inn: str, lang: str = "uz"):
    """Plain-language case note (LLM if ANTHROPIC_API_KEY is set, otherwise template)."""
    det = pair_detail(customer_inn, provider_inn)
    if demo_on():
        det["customer_inn"], det["provider_inn"] = code(customer_inn, "B"), code(provider_inn, "F")
    return sm.summarize(det, lang if lang in ("uz", "ru", "en") else "uz")


@app.get("/api/network/{customer_inn}")
def network(customer_inn: str, max_suppliers: int = 12, max_other: int = 4):
    """Customer at the centre, its winning suppliers, and where else those suppliers win."""
    deals, pairs, _, _ = data()
    cd = deals[deals["customer_inn"] == customer_inn]
    if cd.empty:
        raise HTTPException(404, "customer not found")
    score = pairs.set_index(["customer_inn", "provider_inn"])["hybrid_score"]
    sups = cd.groupby(["provider_inn", "provider_name"]).size().rename("w").reset_index() \
             .sort_values("w", ascending=False).head(max_suppliers)
    nodes = [{"id": "c:" + customer_inn, "label": cd["customer_name"].iloc[0], "type": "customer",
              "size": len(cd), "center": True}]
    edges = []
    for s in sups.itertuples():
        sc = score.get((customer_inn, s.provider_inn), np.nan)
        nodes.append({"id": "s:" + s.provider_inn, "label": s.provider_name, "type": "supplier",
                      "size": int(s.w), "risk": clean(sc)})
        edges.append({"source": "c:" + customer_inn, "target": "s:" + s.provider_inn,
                      "weight": int(s.w), "risk": clean(sc)})
        other = deals[(deals["provider_inn"] == s.provider_inn) & (deals["customer_inn"] != customer_inn)]
        oc = other.groupby(["customer_inn", "customer_name"]).size().rename("w").reset_index() \
                  .sort_values("w", ascending=False).head(max_other)
        for o in oc.itertuples():
            nid = "c:" + o.customer_inn
            if not any(n["id"] == nid for n in nodes):
                nodes.append({"id": nid, "label": o.customer_name, "type": "customer", "size": int(o.w)})
            edges.append({"source": "s:" + s.provider_inn, "target": nid, "weight": int(o.w),
                          "risk": clean(score.get((o.customer_inn, s.provider_inn), np.nan))})
    return {"nodes": nodes, "edges": edges}


@app.get("/api/rotation")
def rotation(q: str = "", size: int = 0, ctype: str = "", min_deals: int = 0, min_share: float = 0,
             date_from: str = "", date_to: str = "", sort: str = "rotation_score",
             limit: int = Query(60, le=500), offset: int = 0):
    _, _, rot, _ = data()
    r = rot[in_period(rot, date_from, date_to) & (rot["deals"] >= min_deals) & (rot["group_share"] >= min_share)]
    if size:
        r = r[r["group_size"] == size]
    if ctype:
        r = r[r["customer_type"] == ctype]
    if q:
        r = r[matches(r["customer_name"], q) | matches(r["member_names"].apply(" ".join), q)
              | r["customer_inn"].str.contains(q, regex=False, na=False)
              | r["members"].apply(lambda m: any(q in x for x in m))]
    if sort not in ("rotation_score", "deals", "group_share", "alternation", "last_deal"):
        sort = "rotation_score"
    r = r.sort_values(sort, ascending=False)
    cols = ["customer_inn", "customer_name", "customer_type", "deals", "group_size", "group_share", "alternation",
            "evenness", "rotation_score", "member_names", "first_deal", "last_deal"]
    return {"total": len(r), "items": records(r[cols].iloc[offset:offset + limit])}


# ---------------------------------------------------------------- firms and buyers
HIGH = 50          # a pair at or above this hybrid score counts as risky
_ent_cache: dict = {}


def entities():
    """Firm (supplier) and buyer (customer) tables built from the pair scores, cached per data version.
    Firm score = its highest pair score; how many different buyers flag it is shown next to it.
    Buyer exposure = share of its procurement value that goes to risky pairs."""
    frames = data()
    key = (id(frames), _stamp(), demo_on())
    if key in _ent_cache:
        return _ent_cache[key]
    deals, pairs, rot, _ = frames
    hi = pairs["hybrid_score"] >= HIGH
    p = pairs.assign(risky=hi, risky_value=pairs["value_uzs"].where(hi, 0.0), risky_deals=pairs["n_deals"].where(hi, 0))
    agg = {"max_score": ("hybrid_score", "max"), "risky_pairs": ("risky", "sum"), "scored_pairs": ("risky", "size"),
           "risky_value": ("risky_value", "sum"), "risky_deals": ("risky_deals", "sum")}
    firms = p.groupby("provider_inn").agg(name=("supplier_name", "first"), **agg)
    fd = deals.groupby("provider_inn").agg(deals=("deal_id", "size"), value=("value_uzs", "sum"),
                                           buyers=("customer_inn", "nunique"), low=("f_low_discount", "mean"),
                                           two=("f_two_bidders", "mean"), first_deal=("deal_date", "min"),
                                           last_deal=("deal_date", "max"))
    rings = rot.explode("members").groupby("members").size()
    firms = firms.join(fd)
    firms["rings"] = rings.reindex(firms.index).fillna(0).astype(int)
    buyers = p.groupby("customer_inn").agg(name=("customer_name", "first"), **agg)
    bd = deals.groupby("customer_inn").agg(deals=("deal_id", "size"), value=("value_uzs", "sum"),
                                           suppliers=("provider_inn", "nunique"), low=("f_low_discount", "mean"),
                                           two=("f_two_bidders", "mean"), ctype=("customer_type_name", "first"),
                                           first_deal=("deal_date", "min"), last_deal=("deal_date", "max"))
    buyers = buyers.join(bd)
    buyers["risky_share"] = (buyers["risky_value"] / buyers["value"]).fillna(0).clip(0, 1)
    buyers["ring"] = buyers.index.isin(rot["customer_inn"])
    _ent_cache.clear()
    _ent_cache[key] = (firms.reset_index().rename(columns={"provider_inn": "inn"}),
                       buyers.reset_index().rename(columns={"customer_inn": "inn"}))
    return _ent_cache[key]


ENT_SORT = {"firms": {"risky": ["risky_pairs", "max_score"], "max": ["max_score", "risky_pairs"],
                      "value": ["risky_value", "max_score"]},
            "buyers": {"risky": ["risky_pairs", "max_score"], "max": ["max_score", "risky_value"],
                       "value": ["risky_value", "max_score"], "share": ["risky_share", "risky_value"]}}


@app.get("/api/entities/{kind}")
def entity_list(kind: str, q: str = "", sort: str = "risky", only_risky: bool = True,
                limit: int = Query(30, le=200), offset: int = 0):
    """Firms or buyers ranked by risk."""
    if kind not in ENT_SORT:
        raise HTTPException(404, "kind must be firms or buyers")
    firms, buyers = entities()
    e = firms if kind == "firms" else buyers
    if only_risky:
        e = e[e["risky_pairs"] > 0]
    if q:
        e = e[matches(e["name"], q) | e["inn"].str.contains(q, regex=False, na=False)]
    e = e.sort_values(ENT_SORT[kind].get(sort, ENT_SORT[kind]["risky"]), ascending=False)
    return {"total": len(e), "items": records(e.iloc[offset:offset + limit])}


@app.get("/api/entity/{kind}/{inn}")
def entity_detail(kind: str, inn: str):
    """One firm or buyer: its numbers, every scored pair it is part of, and rotation groups."""
    if kind not in ENT_SORT:
        raise HTTPException(404, "kind must be firms or buyers")
    firms, buyers = entities()
    e = (firms if kind == "firms" else buyers)
    row = e[e["inn"] == inn]
    if row.empty:
        raise HTTPException(404, "not found")
    _, pairs, rot, _ = data()
    col = "provider_inn" if kind == "firms" else "customer_inn"
    ps = pairs[pairs[col] == inn].sort_values("hybrid_score", ascending=False)
    if kind == "firms":
        rg = rot[rot["members"].apply(lambda ms: inn in ms)]
    else:
        rg = rot[rot["customer_inn"] == inn]
    return {**records(row)[0], "pairs": records(ps[PAIR_COLS]),
            "rotation_groups": records(rg[["customer_inn", "customer_name", "group_size", "group_share",
                                           "alternation", "member_names"]])}


# ---------------------------------------------------------------- inspector feedback
# Every decision is appended to data/feedback.jsonl (never rewritten), so the history is an audit trail
# and, over time, a set of real labels for measuring precision and retraining the model.
FEEDBACK = DATA / "feedback.jsonl"
VERDICTS = ("confirmed", "dismissed", "in_review")
_fb_cache: dict = {}


class Feedback(BaseModel):
    customer_inn: str = Field(max_length=20)
    provider_inn: str = Field(max_length=20)
    verdict: str = Field(pattern="^(confirmed|dismissed|in_review)$")
    note: str = Field("", max_length=500)


def feedback_all() -> list[dict]:
    if not FEEDBACK.exists():
        return []
    stamp = FEEDBACK.stat().st_mtime_ns
    if _fb_cache.get("stamp") != stamp:
        rows = []
        for line in FEEDBACK.read_text(encoding="utf-8").splitlines():
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue
        _fb_cache.update(stamp=stamp, rows=rows)
    return _fb_cache["rows"]


def feedback_latest() -> dict:
    out = {}
    for r in feedback_all():
        out[(r["customer_inn"], r["provider_inn"])] = r
    return out


@app.post("/api/feedback")
def save_feedback(fb: Feedback, request: Request):
    _, pairs, _, _ = data()
    if not ((pairs["customer_inn"] == fb.customer_inn) & (pairs["provider_inn"] == fb.provider_inn)).any():
        raise HTTPException(404, "pair not found")
    row = {**fb.model_dump(), "at": datetime.now().isoformat(timespec="seconds"),
           "by": request.client.host if request.client else "-"}
    FEEDBACK.parent.mkdir(parents=True, exist_ok=True)
    with FEEDBACK.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    log.info("feedback %s for %s/%s", fb.verdict, fb.customer_inn, fb.provider_inn)
    return row


@app.get("/api/feedback/stats")
def feedback_stats():
    """Decisions so far and the precision they imply (taken for inspection / all decided)."""
    latest = feedback_latest()
    counts = {v: sum(r["verdict"] == v for r in latest.values()) for v in VERDICTS}
    decided = counts["confirmed"] + counts["dismissed"]
    _, pairs, _, _ = data()
    score = pairs.set_index(["customer_inn", "provider_inn"])["hybrid_score"]
    scores = [score.get(k) for k, r in latest.items() if r["verdict"] in ("confirmed", "dismissed")]
    return clean({"reviewed": len(latest), **counts,
                  "precision": counts["confirmed"] / decided if decided else None,
                  "mean_score_reviewed": float(np.nanmean(scores)) if scores else None,
                  "history": len(feedback_all())})


REPORT_COLS = {  # column: (Uzbek, English, Russian header)
    "hybrid_score": ("Xavf bali", "Risk score", "Балл риска"),
    "hybrid_level": ("Xavf darajasi", "Risk level", "Уровень риска"),
    "customer_name": ("Buyurtmachi", "Customer", "Заказчик"),
    "customer_inn": ("Buyurtmachi STIR", "Customer tax ID", "ИНН заказчика"),
    "supplier_name": ("Yetkazib beruvchi", "Supplier", "Поставщик"),
    "provider_inn": ("Yetkazib beruvchi STIR", "Supplier tax ID", "ИНН поставщика"),
    "n_deals": ("Bitimlar soni", "Deals", "Число сделок"),
    "value_uzs": ("Qiymat, so‘m", "Value, UZS", "Стоимость, сум"),
    "share_cust": ("Buyurtmachidagi ulushi", "Share of customer", "Доля у заказчика"),
    "low_comp_rate": ("<1% chegirmali bitimlar ulushi", "Share of deals <1% discount", "Доля сделок со скидкой <1%"),
    "two_bid_rate": ("2 ishtirokchili bitimlar ulushi", "Share of 2-bidder deals", "Доля сделок с 2 участниками"),
    "first_deal": ("Birinchi bitim", "First deal", "Первая сделка"),
    "last_deal": ("Oxirgi bitim", "Last deal", "Последняя сделка"),
    "reasons": ("Sabablar", "Reasons", "Причины"),
    "legal": ("Tekshiriladigan normalar", "Provisions to check", "Нормы для проверки"),
    "verdict": ("Inspektor qarori", "Inspector's decision", "Решение инспектора"),
}
VERDICT_TEXT = {"confirmed": ("Tekshiruvga olindi", "Taken for inspection", "Взято в проверку"),
                "dismissed": ("Asossiz", "Unfounded", "Необоснованно"),
                "in_review": ("Ko‘rib chiqilmoqda", "Under review", "На рассмотрении")}
LEVELS = {"en": {"juda yuqori": "very high", "yuqori": "high", "o‘rta": "medium", "past": "low"},
          "ru": {"juda yuqori": "очень высокий", "yuqori": "высокий", "o‘rta": "средний", "past": "низкий"}}


@app.get("/api/report.csv")
def report(min_score: float = 50, lang: str = "uz", date_from: str = "", date_to: str = ""):
    """List of signals for inspectors, in Uzbek or English."""
    _, pairs, _, _ = data()
    p = pairs[(pairs["hybrid_score"] >= min_score) & in_period(pairs, date_from, date_to)].copy()
    lang = lang if lang in ("uz", "en", "ru") else "uz"
    col = {"uz": 0, "en": 1, "ru": 2}[lang]
    if lang == "ru":
        p["reasons"] = [ "; ".join(rf.reasons(r, "ru")) for r in p.itertuples()]
    else:
        p["reasons"] = p[f"reasons_{lang}"].apply(lambda x: "; ".join(x))
    p["legal"] = [legal.short([k for k, _ in rf.reason_keys(r)], lang) for r in p.itertuples()]
    fb = feedback_latest()
    p["verdict"] = [VERDICT_TEXT[fb[k]["verdict"]][col] if k in fb else ""
                    for k in zip(p["customer_inn"], p["provider_inn"], strict=True)]
    if lang in LEVELS:
        p["hybrid_level"] = p["hybrid_level"].map(LEVELS[lang]).fillna(p["hybrid_level"])
    if demo_on():
        p["customer_inn"] = p["customer_inn"].map(lambda x: code(x, "B"))
        p["provider_inn"] = p["provider_inn"].map(lambda x: code(x, "F"))
    out = p[list(REPORT_COLS)].rename(columns={k: v[col] for k, v in REPORT_COLS.items()})
    buf = io.StringIO()
    out.to_csv(buf, index=False)
    name = {"uz": "tenderguard_signallar.csv", "en": "tenderguard_signals.csv", "ru": "tenderguard_signaly.csv"}[lang]
    return StreamingResponse(io.BytesIO(buf.getvalue().encode("utf-8-sig")), media_type="text/csv",
                             headers={"Content-Disposition": f"attachment; filename={name}"})


@app.get("/case/{customer_inn}/{provider_inn}", response_class=HTMLResponse)
def case_card(customer_inn: str, provider_inn: str, lang: str = "uz"):
    """Printable case card for the inspector's file (browser Print -> Save as PDF)."""
    lang = lang if lang in ("uz", "ru", "en") else "uz"
    det = pair_detail(customer_inn, provider_inn)
    note = pair_summary(customer_inn, provider_inn, lang)["text"]
    return HTMLResponse(casecard.render(det, note, lang, demo_on()))


@app.get("/")
def index():
    return FileResponse(WEB / "index.html")


app.mount("/static", StaticFiles(directory=WEB), name="static")
