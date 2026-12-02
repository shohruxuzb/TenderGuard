"""
TenderGuard - Step 3: red-flag engine.

Turns data/processed/deals.parquet into risk scores with plain-language reasons:
  data/processed/deal_risk.parquet      one row per deal
  data/processed/pair_risk.parquet      one row per customer-supplier pair
  data/processed/rotation_groups.parquet customers where a small group of suppliers take turns
  docs/top_risks.md                     human-readable summary for the team / pitch

    python engine/red_flags.py

The score is a SCREENING signal for inspectors, not proof of a violation.
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.config import DOCS, PROC, get_logger  # noqa: E402

log = get_logger("rules")

# --- thresholds (tune here) -------------------------------------------------
LOW_DISCOUNT = 1.0          # % below start price that counts as "almost no competition"
MIN_PAIR_DEALS = 3          # a pair needs this many deals to be scored
MIN_CUSTOMER_DEALS = 5      # a customer needs this many deals for shares to mean anything
ROTATION_MIN_DEALS = 10
WEIGHTS = {                 # must sum to 1
    "pattern": 0.35,        # dominance OR rotation
    "low_comp": 0.20,       # share of deals closed <1% below start price
    "price_gap": 0.15,      # discount much smaller than comparable deals
    "min_bid": 0.10,        # share of deals with exactly 2 bidders (cover-bid setting)
    "exclusive": 0.10,      # supplier depends on this one customer
    "volume": 0.10,         # how many times it repeated
}

REASONS_UZ = {
    "dominance": "Bitta yetkazib beruvchi buyurtmachining {share:.0%} savdosini yutgan ({n} ta)",
    "rotation": "Buyurtmachi savdolarini {k} ta firma navbatma-navbat yutmoqda (guruh ulushi {gshare:.0%})",
    "low_comp": "Savdolarning {rate:.0%} qismi boshlang‘ich narxdan 1% dan kam pasaygan",
    "price_gap": "Chegirma o‘xshash savdolardagidan {gap:.1f} foiz punkt kam",
    "min_bid": "Savdolarning {rate:.0%} qismida faqat 2 ishtirokchi (soxta raqib ehtimoli)",
    "exclusive": "Yetkazib beruvchi yutuqlarining {rate:.0%} qismi aynan shu buyurtmachidan",
}
REASONS_EN = {
    "dominance": "One supplier won {share:.0%} of this customer's tenders ({n} deals)",
    "rotation": "{k} firms take turns winning this customer's tenders (group share {gshare:.0%})",
    "low_comp": "{rate:.0%} of deals closed less than 1% below the start price",
    "price_gap": "Discount {gap:.1f} percentage points smaller than comparable deals",
    "min_bid": "{rate:.0%} of deals had exactly 2 bidders (possible cover bidding)",
    "exclusive": "{rate:.0%} of the supplier's wins come from this one customer",
}
REASONS_RU = {
    "dominance": "Один поставщик выиграл {share:.0%} торгов заказчика ({n} сделок)",
    "rotation": "{k} фирмы поочерёдно выигрывают торги заказчика (доля группы {gshare:.0%})",
    "low_comp": "{rate:.0%} сделок завершились снижением менее 1% от стартовой цены",
    "price_gap": "Скидка на {gap:.1f} п.п. меньше, чем в сопоставимых сделках",
    "min_bid": "В {rate:.0%} сделок ровно 2 участника (возможна «фиктивная» заявка)",
    "exclusive": "{rate:.0%} побед поставщика приходятся на этого одного заказчика",
}


def clip01(x):
    return np.clip(x, 0.0, 1.0)


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    d["disc"] = d["discount_pct"].where(d["discount_pct"].between(0, 100))
    d["participants"] = d["participants_count"].astype("float")
    d["f_low_discount"] = d["disc"] < LOW_DISCOUNT
    d["f_two_bidders"] = d["participants"] == 2
    d["value_uzs"] = d["deal_cost"].where(d["currency_name"] == "Сум")
    # Expected discount for a comparable deal: same customer type, same number of bidders, same year
    d["year"] = d["deal_date"].dt.year
    d["n_bid_bucket"] = d["participants"].clip(upper=6)
    peer = d.groupby(["customer_type_name", "n_bid_bucket", "year"])["disc"].transform("median")
    d["peer_disc"] = peer
    d["disc_gap"] = (d["peer_disc"] - d["disc"]).clip(lower=0)   # how much LESS discount than peers
    return d


def rotation_groups(d: pd.DataFrame) -> pd.DataFrame:
    """Customers where 2-4 suppliers win most tenders and the winner keeps changing between them."""
    rows = []
    for cust, g in d.sort_values("deal_date").groupby("customer_inn"):
        if len(g) < ROTATION_MIN_DEALS:
            continue
        wins = g["provider_inn"].value_counts()
        share = wins / len(g)
        group = share[(share >= 0.15) & (wins >= 2)]
        if not 2 <= len(group) <= 4:
            continue
        gshare = group.sum()
        if gshare < 0.7:
            continue
        seq = g.loc[g["provider_inn"].isin(group.index), "provider_inn"].to_numpy()
        alternation = (seq[1:] != seq[:-1]).mean() if len(seq) > 1 else 0.0
        # Even split between members is a classic sign of market sharing
        evenness = 1 - (group.max() - group.min()) / group.sum()
        score = gshare * alternation * (0.5 + 0.5 * evenness)
        if alternation < 0.4:
            continue
        rows.append({
            "customer_inn": cust, "customer_name": g["customer_name"].iloc[0],
            "deals": len(g), "group_size": len(group), "group_share": gshare,
            "alternation": alternation, "evenness": evenness, "rotation_score": score,
            "members": list(group.index),
            "member_names": [g.loc[g["provider_inn"] == m, "provider_name"].iloc[0] for m in group.index],
        })
    return pd.DataFrame(rows).sort_values("rotation_score", ascending=False) if rows else pd.DataFrame(
        columns=["customer_inn", "rotation_score", "members", "group_size", "group_share"])


def score_pairs(d: pd.DataFrame, rot: pd.DataFrame) -> pd.DataFrame:
    cust_n = d.groupby("customer_inn").size().rename("cust_deals")
    sup_n = d.groupby("provider_inn").size().rename("sup_deals")
    p = (d.groupby(["customer_inn", "provider_inn"])
           .agg(customer_name=("customer_name", "first"), supplier_name=("provider_name", "first"),
                customer_type=("customer_type_name", "first"),
                n_deals=("deal_id", "size"), value_uzs=("value_uzs", "sum"),
                first_deal=("deal_date", "min"), last_deal=("deal_date", "max"),
                low_comp_rate=("f_low_discount", "mean"), two_bid_rate=("f_two_bidders", "mean"),
                median_disc=("disc", "median"), median_gap=("disc_gap", "median"))
           .reset_index()
           .join(cust_n, on="customer_inn").join(sup_n, on="provider_inn"))
    p["share_cust"] = p["n_deals"] / p["cust_deals"]
    p["share_sup"] = p["n_deals"] / p["sup_deals"]

    # rotation membership
    rot_map = {}
    for r in rot.itertuples():
        for m in r.members:
            rot_map[(r.customer_inn, m)] = (r.rotation_score, r.group_size, r.group_share)
    rinfo = [rot_map.get((c, s), (0.0, 0, 0.0)) for c, s in zip(p["customer_inn"], p["provider_inn"], strict=True)]
    p["rotation_score"] = [x[0] for x in rinfo]
    p["rotation_k"] = [x[1] for x in rinfo]
    p["rotation_gshare"] = [x[2] for x in rinfo]

    eligible = (p["n_deals"] >= MIN_PAIR_DEALS) & (p["cust_deals"] >= MIN_CUSTOMER_DEALS)
    comp = pd.DataFrame(index=p.index)
    comp["dominance"] = clip01((p["share_cust"] - 0.3) / 0.7)
    comp["rotation"] = clip01(p["rotation_score"] / 0.6)
    comp["pattern"] = comp[["dominance", "rotation"]].max(axis=1)
    comp["low_comp"] = p["low_comp_rate"].fillna(0)
    comp["price_gap"] = clip01(p["median_gap"].fillna(0) / 5.0)
    comp["min_bid"] = p["two_bid_rate"].fillna(0)
    comp["exclusive"] = clip01((p["share_sup"] - 0.2) / 0.8)
    comp["volume"] = clip01(np.log(p["n_deals"]) / np.log(50))

    p["risk_score"] = (sum(comp[k] * w for k, w in WEIGHTS.items()) * 100).round(1)
    p.loc[~eligible, "risk_score"] = np.nan
    for k in ["dominance", "rotation", "low_comp", "price_gap", "min_bid", "exclusive"]:
        p[f"c_{k}"] = comp[k].round(3)

    p["reasons_uz"], p["reasons_en"] = zip(*[explain(r) for r in p.itertuples()], strict=True)
    p["risk_level"] = pd.cut(p["risk_score"], [-1, 40, 60, 75, 101],
                             labels=["past", "o‘rta", "yuqori", "juda yuqori"])
    return p.sort_values("risk_score", ascending=False)


def reason_keys(r):
    """Which red flags crossed their threshold, with the numbers for the sentence."""
    out = []
    if r.c_dominance >= 0.5:
        out.append(("dominance", {"share": r.share_cust, "n": r.n_deals}))
    if r.c_rotation >= 0.5:
        out.append(("rotation", {"k": r.rotation_k, "gshare": r.rotation_gshare}))
    if r.low_comp_rate >= 0.5:
        out.append(("low_comp", {"rate": r.low_comp_rate}))
    if r.median_gap >= 2:
        out.append(("price_gap", {"gap": r.median_gap}))
    if r.two_bid_rate >= 0.7:
        out.append(("min_bid", {"rate": r.two_bid_rate}))
    if r.share_sup >= 0.6:
        out.append(("exclusive", {"rate": r.share_sup}))
    return out


def reasons(r, lang: str = "uz") -> list[str]:
    tpl = {"uz": REASONS_UZ, "en": REASONS_EN, "ru": REASONS_RU}.get(lang, REASONS_UZ)
    return [tpl[k].format(**kw) for k, kw in reason_keys(r)]


def explain(r):
    return reasons(r, "uz"), reasons(r, "en")


def score_deals(d: pd.DataFrame, pairs: pd.DataFrame) -> pd.DataFrame:
    cols = ["customer_inn", "provider_inn", "risk_score", "risk_level", "reasons_uz", "reasons_en"]
    out = d.merge(pairs[cols].rename(columns={"risk_score": "pair_risk"}),
                  on=["customer_inn", "provider_inn"], how="left")
    own = (0.5 * out["f_low_discount"] + 0.3 * out["f_two_bidders"]
           + 0.2 * clip01(out["disc_gap"].fillna(0) / 5.0))
    out["deal_risk"] = (0.7 * out["pair_risk"].fillna(0) + 30 * own).round(1)
    # Rough "possible overpayment": the money a normal (peer) discount would have saved
    out["possible_overpay_uzs"] = (out["disc_gap"].fillna(0) / 100 * out["start_cost"]).where(
        out["currency_name"] == "Сум")
    return out.sort_values("deal_risk", ascending=False)


def write_report(d, pairs, rot, deals) -> str:
    sc = pairs.dropna(subset=["risk_score"])
    high = sc[sc["risk_score"] >= 60]
    high_deals = deals[deals["pair_risk"] >= 60]
    L = ["# TenderGuard - top risk signals", "",
         "_Screening signals for inspection, not proof of a violation._", "",
         f"- Deals analysed: **{len(d):,}**; scored customer-supplier pairs: **{len(sc):,}**",
         f"- High-risk pairs (score ≥ 60): **{len(high):,}**, covering **{len(high_deals):,}** deals "
         f"worth **{high_deals['value_uzs'].sum() / 1e9:,.1f} bn so'm**",
         f"- Possible overpayment in those deals vs. normal discounts: "
         f"**{high_deals['possible_overpay_uzs'].sum() / 1e9:,.1f} bn so'm** (rough estimate)",
         f"- Rotation groups found (2-4 firms taking turns): **{len(rot):,}** customers", "",
         "## Score distribution", "| level | pairs |", "|---|---|"]
    L += [f"| {k} | {v:,} |" for k, v in sc["risk_level"].value_counts().sort_index().items()]
    L += ["", "## Top 25 customer-supplier pairs", "",
          "| # | score | customer | supplier | deals | value, mln so'm | why |", "|---|---|---|---|---|---|---|"]
    for i, r in enumerate(sc.head(25).itertuples(), 1):
        L.append(f"| {i} | {r.risk_score:.0f} | {r.customer_name[:45]} | {r.supplier_name[:35]} | "
                 f"{r.n_deals} | {r.value_uzs / 1e6:,.0f} | {'; '.join(r.reasons_en)} |")
    L += ["", "## Top 15 rotation groups", "",
          "| customer | deals | firms | group share | alternation | members |", "|---|---|---|---|---|---|"]
    for r in rot.head(15).itertuples():
        L.append(f"| {r.customer_name[:45]} | {r.deals} | {r.group_size} | {r.group_share:.0%} | "
                 f"{r.alternation:.0%} | {', '.join(n[:25] for n in r.member_names)} |")
    text = "\n".join(L)
    DOCS.mkdir(exist_ok=True)
    (DOCS / "top_risks.md").write_text(text, encoding="utf-8")
    return text


def main(path: Path | None = None) -> dict:
    t0 = time.perf_counter()
    df = pd.read_parquet(path or PROC / "deals.parquet")
    d = prepare(df)
    rot = rotation_groups(d)
    pairs = score_pairs(d, rot)
    deals = score_deals(d, pairs)

    PROC.mkdir(parents=True, exist_ok=True)
    pairs.to_parquet(PROC / "pair_risk.parquet", index=False)
    deals.drop(columns=["reasons_uz", "reasons_en"]).to_parquet(PROC / "deal_risk.parquet", index=False)
    rot.to_parquet(PROC / "rotation_groups.parquet", index=False)
    pairs.head(500).drop(columns=["reasons_uz"]).assign(
        reasons_en=lambda x: x["reasons_en"].str.join("; ")).to_csv(
        PROC / "top_pairs.csv", index=False, encoding="utf-8-sig")
    text = write_report(d, pairs, rot, deals)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(text)
    log.info("rules engine: %s deals, %s pairs scored, %s rotation groups in %.1fs", f"{len(d):,}",
             f"{pairs['risk_score'].notna().sum():,}", len(rot), time.perf_counter() - t0)
    return {"pairs": pairs, "deals": deals, "rotation": rot}


if __name__ == "__main__":
    main()
