"""
TenderGuard - Step 4: machine-learning layer + benchmark.

1. Pair features       -> numeric profile of every customer-supplier relationship
2. Isolation Forest    -> "unusual" relationships the hand-written rules may miss (unsupervised)
3. Planted cartels     -> we insert synthetic cartels with known patterns into the REAL data
4. XGBoost             -> trained on planted cartels (seed A), tested on different ones (seed B)
5. Benchmark           -> how many planted cartels each method catches -> docs/benchmark.md
6. SHAP                -> top reasons behind each ML score
7. Final hybrid score  -> data/processed/pair_risk_ml.parquet

    python engine/ml_layer.py
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import shap
from sklearn.ensemble import IsolationForest
from sklearn.metrics import average_precision_score, roc_auc_score
from xgboost import XGBClassifier

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine import red_flags as rf  # noqa: E402
from engine.config import DOCS, PLANT_PER_PATTERN, PROC, get_logger  # noqa: E402

log = get_logger("ml")

FEATURES = {
    "share_cust": "Supplier's share of the customer's tenders",
    "share_sup": "Share of supplier's wins from this customer",
    "low_comp_rate": "Share of deals <1% below start price",
    "two_bid_rate": "Share of deals with exactly 2 bidders",
    "median_disc": "Median discount, %",
    "median_gap": "Discount shortfall vs comparable deals, pp",
    "disc_std": "Spread of discounts (low = scripted prices)",
    "mean_bidders": "Average number of bidders",
    "log_deals": "Number of deals (log)",
    "log_cust_deals": "Customer's total deals (log)",
    "log_sup_deals": "Supplier's total deals (log)",
    "cust_suppliers": "How many different suppliers the customer uses",
    "deals_per_month": "Deals per active month",
    "rotation_score": "Turn-taking score of the customer's top suppliers",
    "is_corporate": "Corporate (not budget) customer",
}
# Chosen with engine/evaluate.py on held-out plantings, judged on known AND unseen cartel patterns;
# rules keep >= 40% so every flag stays explainable (see docs/evaluation.md).
HYBRID_W = {"rules": 0.4, "xgb": 0.5, "iforest": 0.1}
# XGBoost only sees behaviour features (scale-free), not counts that depend on how we planted data
XGB_FEATURES = ["share_cust", "share_sup", "low_comp_rate", "two_bid_rate", "median_disc",
                "median_gap", "disc_std", "mean_bidders", "rotation_score"]
RELIABLE_NEGATIVE_MAX = 45   # real pairs with rules score below this are used as "clean" examples


# ---------------------------------------------------------------- scoring core
def score_all(df: pd.DataFrame):
    d = rf.prepare(df)
    rot = rf.rotation_groups(d)
    pairs = rf.score_pairs(d, rot)
    extra = (d.groupby(["customer_inn", "provider_inn"])
               .agg(disc_std=("disc", "std"), mean_bidders=("participants", "mean"),
                    months=("year_month", "nunique")).reset_index())
    pairs = pairs.merge(extra, on=["customer_inn", "provider_inn"], how="left")
    cs = d.groupby("customer_inn")["provider_inn"].nunique().rename("cust_suppliers")
    pairs = pairs.join(cs, on="customer_inn")
    pairs = pairs[pairs["risk_score"].notna()].copy()       # eligible pairs only
    pairs["log_deals"] = np.log1p(pairs["n_deals"])
    pairs["log_cust_deals"] = np.log1p(pairs["cust_deals"])
    pairs["log_sup_deals"] = np.log1p(pairs["sup_deals"])
    pairs["deals_per_month"] = pairs["n_deals"] / pairs["months"].clip(lower=1)
    pairs["is_corporate"] = (pairs["customer_type"] == "Korporativ buyurtmachi").astype(int)
    pairs["disc_std"] = pairs["disc_std"].fillna(0)
    pairs[list(FEATURES)] = pairs[list(FEATURES)].astype(float).fillna(0)
    return pairs.reset_index(drop=True)


def iforest_scores(train: pd.DataFrame, apply: pd.DataFrame, seed=0) -> np.ndarray:
    """0-100, higher = more unusual in the 'suspicious' direction."""
    cols = ["share_cust", "share_sup", "low_comp_rate", "two_bid_rate", "median_gap",
            "disc_std", "log_deals", "rotation_score"]
    m = IsolationForest(n_estimators=300, contamination="auto", random_state=seed).fit(train[cols])
    raw = -m.score_samples(apply[cols])
    ref = -m.score_samples(train[cols])
    pct = np.searchsorted(np.sort(ref), raw) / len(ref)        # percentile vs real market
    # only "suspicious" anomalies count: low competition or concentration
    direction = np.clip(0.5 * apply["low_comp_rate"] + 0.5 * np.maximum(
        apply["share_cust"], apply["rotation_score"] / 0.6), 0, 1)
    return np.round(100 * pct * direction, 1)


# ---------------------------------------------------------------- planted cartels
def plant(df: pd.DataFrame, seed: int, n_each: int = PLANT_PER_PATTERN):
    """Insert synthetic cartels into real customers. Returns (augmented df, set of planted pairs)."""
    rng = np.random.default_rng(seed)
    cust = df.groupby("customer_inn").agg(name=("customer_name", "first"),
                                          ctype=("customer_type_name", "first"), n=("deal_id", "size"))
    cust = cust[cust["n"] >= 5]
    rows, planted, kinds = [], set(), {}
    start = df["deal_date"].max() - pd.Timedelta(days=700)
    did = int(df["deal_id"].max()) + 1

    def new(c, sup, disc, bid, day, cost):
        nonlocal did
        did += 1
        r = cust.loc[c]
        return {"deal_id": did, "trade_id": did, "deal_date": start + pd.Timedelta(days=int(day)),
                "start_cost": cost, "deal_cost": cost * (1 - disc / 100), "discount_pct": disc,
                "currency_name": "Сум", "participants_count": bid, "customer_inn": c, "customer_name": r["name"],
                "customer_type_name": r["ctype"], "provider_inn": sup, "provider_name": sup,
                "year_month": (start + pd.Timedelta(days=int(day))).strftime("%Y-%m")}

    # Realism: half of planted firms are REAL suppliers that also work elsewhere, and discounts
    # are drawn from the real distribution - so the model cannot learn "new firm = cartel".
    sup_n = df.groupby("provider_inn").size()
    real_sups = sup_n[sup_n >= 5].index.to_numpy()
    disc = df["discount_pct"].where(df["discount_pct"].between(0, 100)).dropna()
    low_pool = disc[disc < 1.5].to_numpy()
    mid_pool = disc[(disc >= 0.8) & (disc <= 3.5)].to_numpy()
    existing = set(zip(df["customer_inn"], df["provider_inn"], strict=True))

    def firm(c, tag):
        if rng.random() < 0.5:
            for _ in range(20):
                s = str(rng.choice(real_sups))
                if (c, s) not in existing:
                    return s
        return f"PLANT-{seed}-{tag}"

    def bidders(p2):
        return 2 if rng.random() < p2 else int(rng.integers(3, 6))

    picks = rng.choice(cust.index, size=4 * n_each, replace=False)
    for i, c in enumerate(picks):
        kind = ["dominance", "rotation", "cover_bid", "subtle"][i // n_each]
        base = cust.loc[c, "n"]
        cost = float(rng.lognormal(18, 1))
        if kind == "dominance":          # one firm takes most tenders, little discount
            sup = firm(c, i)
            k = int(max(5, base * rng.uniform(1.0, 3)))
            rows += [new(c, sup, rng.choice(low_pool), bidders(.75), rng.integers(0, 700), cost) for _ in range(k)]
            planted.add((c, sup)); kinds[(c, sup)] = kind
        elif kind == "rotation":         # 2-4 firms take turns
            g = [firm(c, f"{i}-{j}") for j in range(rng.integers(2, 5))]
            k = int(max(8, base * rng.uniform(1.5, 4)))
            days = np.sort(rng.integers(0, 700, k))
            rows += [new(c, g[t % len(g)], rng.choice(low_pool), bidders(.8), days[t], cost) for t in range(k)]
            for s in g:
                planted.add((c, s)); kinds[(c, s)] = kind
        elif kind == "cover_bid":        # always 2 bidders, near-identical small discounts
            sup = firm(c, i)
            k = int(max(4, base * rng.uniform(0.6, 1.2)))
            d0 = rng.choice(low_pool)
            rows += [new(c, sup, max(0, d0 + rng.normal(0, 0.05)), 2, rng.integers(0, 700), cost) for _ in range(k)]
            planted.add((c, sup)); kinds[(c, sup)] = kind
        else:                            # subtle: ~40% share, discounts below market but not zero
            sup = firm(c, i)
            k = int(max(4, base * rng.uniform(0.5, 0.9)))
            rows += [new(c, sup, rng.choice(mid_pool), bidders(.6), rng.integers(0, 700), cost) for _ in range(k)]
            planted.add((c, sup)); kinds[(c, sup)] = kind
    aug = pd.concat([df, pd.DataFrame(rows)], ignore_index=True)
    return aug, planted, kinds


def label(pairs, planted, kinds):
    key = list(zip(pairs["customer_inn"], pairs["provider_inn"], strict=True))
    pairs["planted"] = [k in planted for k in key]
    pairs["kind"] = [kinds.get(k, "real") for k in key]
    return pairs


# ---------------------------------------------------------------- benchmark
def benchmark(df: pd.DataFrame, real_pairs: pd.DataFrame, n_each: int = PLANT_PER_PATTERN):
    # Train set: planted with seed 1. Test set: completely different planting, seed 2.
    tr_df, tr_p, tr_k = plant(df, seed=1, n_each=n_each)
    te_df, te_p, te_k = plant(df, seed=2, n_each=n_each)
    tr = label(score_all(tr_df), tr_p, tr_k)
    te = label(score_all(te_df), te_p, te_k)

    xgb = XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8,
                        colsample_bytree=0.8, eval_metric="logloss", random_state=0)
    # Positive-unlabelled learning: real pairs are not proven clean, so only real pairs that the rules
    # already consider low-risk are used as negatives. Suspicious real pairs are left out of training.
    train = tr[tr["planted"] | (tr["risk_score"] < RELIABLE_NEGATIVE_MAX)]
    xgb.fit(train[XGB_FEATURES], train["planted"].astype(int))

    te["rules"] = te["risk_score"]
    te["iforest"] = iforest_scores(real_pairs, te)
    te["xgb"] = np.round(100 * xgb.predict_proba(te[XGB_FEATURES])[:, 1].astype(float), 1)
    te["hybrid"] = sum(te[k] * w for k, w in HYBRID_W.items())

    y = te["planted"].astype(int)
    n_pos = int(y.sum())
    res = []
    for m in ["rules", "iforest", "xgb", "hybrid"]:
        order = te.sort_values(m, ascending=False)
        top = order.head(n_pos)
        row = {"method": m, "ROC-AUC": roc_auc_score(y, te[m]), "PR-AUC": average_precision_score(y, te[m]),
               f"caught in top {n_pos}": top["planted"].mean(),
               "caught in top 2%": order.head(int(len(te) * 0.02))["planted"].sum() / n_pos}
        for k in ["dominance", "rotation", "cover_bid", "subtle"]:
            sub = te[te["kind"] == k]
            row[f"recall {k}"] = (sub[m] >= np.percentile(te.loc[~te["planted"], m], 98)).mean()
        res.append(row)
    return pd.DataFrame(res), xgb, te


def write_benchmark(res: pd.DataFrame, te: pd.DataFrame) -> str:
    n_pos = int(te["planted"].sum())
    L = ["# TenderGuard - benchmark on planted cartels", "",
         f"We inserted **{n_pos}** synthetic cartel relationships (4 patterns: dominance, rotation, "
         f"cover bidding, subtle) into the **real** procurement data, mixed in with "
         f"**{(~te['planted']).sum():,}** real customer-supplier pairs. The XGBoost model was trained on a "
         f"*different* random planting, so these are unseen cases.", "",
         "Recall columns = share of each pattern scored above the 98th percentile of real pairs "
         "(i.e., in the top 2% an inspector would review).", "",
         "| method | ROC-AUC | PR-AUC | precision in top N | caught in top 2% "
         "| dominance | rotation | cover bid | subtle |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in res.itertuples(index=False):
        v = list(r)
        L.append(f"| **{v[0]}** | {v[1]:.3f} | {v[2]:.3f} | {v[3]:.0%} | {v[4]:.0%} | "
                 f"{v[5]:.0%} | {v[6]:.0%} | {v[7]:.0%} | {v[8]:.0%} |")
    L += ["", f"Hybrid = {HYBRID_W['rules']} × rules + {HYBRID_W['xgb']} × XGBoost + "
              f"{HYBRID_W['iforest']} × Isolation Forest.", "",
          "**Caveat:** real pairs are 'unlabelled', not proven clean, so some real pairs above the threshold "
          "may be genuine cartels. That makes these numbers a conservative estimate."]
    text = "\n".join(L)
    DOCS.mkdir(exist_ok=True)
    (DOCS / "benchmark.md").write_text(text, encoding="utf-8")
    return text


# ---------------------------------------------------------------- final scoring + SHAP
def final_scores(real: pd.DataFrame, xgb) -> pd.DataFrame:
    real = real.copy()
    real["rules"] = real["risk_score"]
    real["iforest"] = iforest_scores(real, real)
    real["xgb"] = np.round(100 * xgb.predict_proba(real[XGB_FEATURES])[:, 1].astype(float), 1)
    real["hybrid_score"] = np.round(sum(real[k] * w for k, w in HYBRID_W.items()), 1)
    real["hybrid_level"] = pd.cut(real["hybrid_score"], [-1, 35, 50, 65, 101],
                                  labels=["past", "o‘rta", "yuqori", "juda yuqori"])

    sv = shap.TreeExplainer(xgb).shap_values(real[XGB_FEATURES])
    names = np.array(XGB_FEATURES)
    top_idx = np.argsort(-sv, axis=1)[:, :3]
    real["shap_top"] = [[{"feature": names[j], "label": FEATURES[names[j]],
                          "value": round(float(real.iloc[i][names[j]]), 3),
                          "impact": round(float(sv[i, j]), 3)} for j in row if sv[i, j] > 0]
                        for i, row in enumerate(top_idx)]
    return real.sort_values("hybrid_score", ascending=False)


def main(n_each: int = PLANT_PER_PATTERN):
    t0 = time.perf_counter()
    df = pd.read_parquet(PROC / "deals.parquet")
    real = score_all(df)
    log.info("real eligible pairs: %s; running benchmark (2 plantings x %d per pattern)", f"{len(real):,}", n_each)
    res, xgb, te = benchmark(df, real, n_each)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(write_benchmark(res, te))

    out = final_scores(real, xgb)
    out.to_parquet(PROC / "pair_risk_ml.parquet", index=False)
    xgb.save_model(str(PROC / "xgb_model.json"))
    (PROC / "model_info.json").write_text(json.dumps({
        "hybrid_w": HYBRID_W, "xgb_features": XGB_FEATURES, "planted_per_pattern": n_each,
        "trained_at": pd.Timestamp.now().isoformat(timespec="seconds")}, indent=1), encoding="utf-8")
    imp = pd.Series(xgb.feature_importances_, index=XGB_FEATURES).sort_values(ascending=False)
    print("\nFeature importance:\n" + imp.round(3).to_string())
    print("\nTop 10 by hybrid score:")
    print(out[["customer_name", "supplier_name", "n_deals", "rules", "xgb", "iforest", "hybrid_score"]]
          .head(10).to_string(index=False))
    print("\nPairs the ML layer raises most above the rules (possible misses of the rules):")
    lift = out.assign(lift=out["xgb"] - out["rules"]).sort_values("lift", ascending=False)
    cols = ["customer_name", "supplier_name", "n_deals", "rules", "xgb", "hybrid_score"]
    print(lift[cols].head(8).to_string(index=False))
    log.info("ML layer done in %.1fs: %d pairs with hybrid score >= 50", time.perf_counter() - t0,
             int((out["hybrid_score"] >= 50).sum()))
    return res, out


if __name__ == "__main__":
    main()
