"""
TenderGuard - honest evaluation of the models (slower than the daily run, about 2 minutes).

Three questions a sceptical jury or inspector would ask:

1. Stability   - do the results hold on other random plantings, or was one lucky draw?
                 Train on planting 1, test on plantings 2, 3 and 4 -> mean and spread.
2. Unseen kind - can the model find a type of cartel it never saw in training?
                 Leave-one-pattern-out: train XGBoost without one pattern, test on that pattern only.
3. Weights     - which mix of rules / XGBoost / Isolation Forest is best? All mixes are searched on a separate
                 validation planting (5) and judged on the test plantings (2-4), which the search never saw.
                 "Robust" mixes are scored half on known cartel patterns and half on patterns left out of
                 XGBoost's training, because real cartels will not always look like the ones we planted.

Writes docs/evaluation.md and data/processed/evaluation.json (shown on the dashboard's Model tab).

    python tenderguard.py evaluate
"""
import json
import sys
import time
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from xgboost import XGBClassifier

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine import ml_layer as ml  # noqa: E402
from engine.config import DOCS, PLANT_PER_PATTERN, PROC, get_logger  # noqa: E402

log = get_logger("evaluate")
KINDS = ["dominance", "rotation", "cover_bid", "subtle"]
METHODS = ["rules", "iforest", "xgb", "hybrid"]
TRAIN_SEED, TEST_SEEDS, VAL_SEED = 1, [2, 3, 4], 5
# Inspectors must be able to defend a flag with reasons they can check, so the explainable rules keep at
# least this share of the final score. The search below shows what that costs.
MIN_RULES_WEIGHT = 0.4
PREVIOUS_W = {"rules": 0.5, "xgb": 0.3, "iforest": 0.2}   # the expert mix used before this evaluation


def train_xgb(tr: pd.DataFrame, exclude: str | None = None) -> XGBClassifier:
    """Same model and positive-unlabelled training as ml_layer, optionally without one cartel pattern."""
    train = tr[tr["planted"] | (tr["risk_score"] < ml.RELIABLE_NEGATIVE_MAX)]
    if exclude:
        train = train[train["kind"] != exclude]
    model = XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8,
                          colsample_bytree=0.8, eval_metric="logloss", random_state=0)
    model.fit(train[ml.XGB_FEATURES], train["planted"].astype(int))
    return model


def planted_set(df: pd.DataFrame, real: pd.DataFrame, seed: int, n_each: int) -> pd.DataFrame:
    aug, planted, kinds = ml.plant(df, seed=seed, n_each=n_each)
    s = ml.label(ml.score_all(aug), planted, kinds)
    s["rules"] = s["risk_score"]
    s["iforest"] = ml.iforest_scores(real, s)
    return s


def with_model(s: pd.DataFrame, model, weights=None) -> pd.DataFrame:
    s = s.copy()
    s["xgb"] = np.round(100 * model.predict_proba(s[ml.XGB_FEATURES])[:, 1].astype(float), 1)
    w = weights or ml.HYBRID_W
    s["hybrid"] = sum(s[k] * v for k, v in w.items())
    return s


def recall_top2(s: pd.DataFrame, col: str, kind: str | None = None) -> float:
    """Share of planted cartels scored above the 98th percentile of real pairs (the inspector's top 2%)."""
    thr = np.percentile(s.loc[~s["planted"], col], 98)
    sub = s[s["planted"]] if kind is None else s[s["kind"] == kind]
    return float((sub[col] >= thr).mean())


def balanced_recall(s: pd.DataFrame, col: str) -> float:
    return float(np.mean([recall_top2(s, col, k) for k in KINDS]))


def run(n_each: int = PLANT_PER_PATTERN) -> dict:
    t0 = time.perf_counter()
    df = pd.read_parquet(PROC / "deals.parquet")
    real = ml.score_all(df)
    log.info("evaluation: %s real pairs; plantings %s (train), %s (test), %s (validation)",
             f"{len(real):,}", TRAIN_SEED, TEST_SEEDS, VAL_SEED)
    aug, planted, kinds = ml.plant(df, TRAIN_SEED, n_each)
    tr = ml.label(ml.score_all(aug), planted, kinds)
    full = train_xgb(tr)
    tests = {seed: planted_set(df, real, seed, n_each) for seed in TEST_SEEDS}
    val = planted_set(df, real, VAL_SEED, n_each)

    # 1. stability across plantings
    stab = {m: {"roc_auc": [], "top2": [], **{k: [] for k in KINDS}} for m in METHODS}
    for s in tests.values():
        s = with_model(s, full)
        y = s["planted"].astype(int)
        for m in METHODS:
            stab[m]["roc_auc"].append(roc_auc_score(y, s[m]))
            stab[m]["top2"].append(recall_top2(s, m))
            for k in KINDS:
                stab[m][k].append(recall_top2(s, m, k))
    stability = {m: {key: {"mean": float(np.mean(v)), "sd": float(np.std(v))} for key, v in d.items()}
                 for m, d in stab.items()}

    # 2. leave one pattern out
    lopo, without = {}, {}
    for k in KINDS:
        model = without[k] = train_xgb(tr, exclude=k)
        r = {"xgb_without": [], "hybrid_without": [], "xgb_with": [], "rules": [], "iforest": []}
        for s in tests.values():
            a, b = with_model(s, model), with_model(s, full)
            r["xgb_without"].append(recall_top2(a, "xgb", k))
            r["hybrid_without"].append(recall_top2(a, "hybrid", k))
            r["xgb_with"].append(recall_top2(b, "xgb", k))
            r["rules"].append(recall_top2(a, "rules", k))
            r["iforest"].append(recall_top2(a, "iforest", k))
        lopo[k] = {key: float(np.mean(v)) for key, v in r.items()}

    # 3. hybrid weights: search on validation, judge on test
    grid = [dict(zip(["rules", "xgb", "iforest"], w, strict=True))
            for w in product(np.round(np.arange(0, 1.01, 0.1), 1), repeat=3) if abs(sum(w) - 1) < 1e-9]

    def scenarios(s):
        """(known patterns: full model, unseen patterns: one model per left-out pattern)"""
        return with_model(s, full), {k: with_model(s, without[k]) for k in KINDS}

    def mix(frame, w):
        return frame.assign(hybrid=sum(frame[c] * x for c, x in w.items()))

    def known(sc, w):
        return balanced_recall(mix(sc[0], w), "hybrid")

    def unseen(sc, w):
        return float(np.mean([recall_top2(mix(sc[1][k], w), "hybrid", k) for k in KINDS]))

    def robust(sc, w):
        return 0.5 * known(sc, w) + 0.5 * unseen(sc, w)

    v_sc = scenarios(val)
    t_sc = [scenarios(s) for s in tests.values()]
    picks = {"previous": PREVIOUS_W, "chosen": ml.HYBRID_W,
             "best_known": max(grid, key=lambda w: known(v_sc, w)),
             "best_robust": max(grid, key=lambda w: robust(v_sc, w)),
             "best_robust_rules": max([w for w in grid if w["rules"] >= MIN_RULES_WEIGHT],
                                      key=lambda w: robust(v_sc, w))}
    weights = {}
    for name, w in picks.items():
        row = {"w": {k: float(x) for k, x in w.items()}}
        for crit, f in (("known", known), ("unseen", unseen), ("robust", robust)):
            vals = [f(sc, w) for sc in t_sc]
            row[crit] = {"val": f(v_sc, w), "test": float(np.mean(vals)), "sd": float(np.std(vals))}
        weights[name] = row

    out = {"n_planted_per_pattern": n_each, "n_planted": int(next(iter(tests.values()))["planted"].sum()),
           "test_seeds": TEST_SEEDS, "real_pairs": len(real),
           "stability": stability, "lopo": lopo, "weights": weights,
           "seconds": round(time.perf_counter() - t0, 1)}
    PROC.mkdir(parents=True, exist_ok=True)
    (PROC / "evaluation.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    write_md(out)
    log.info("evaluation finished in %.0fs", out["seconds"])
    return out


def pct(x):
    return f"{x:.0%}"


def write_md(e: dict) -> str:
    st, lo, w = e["stability"], e["lopo"], e["weights"]
    names = {"rules": "Rules", "iforest": "Isolation Forest", "xgb": "XGBoost", "hybrid": "Hybrid"}
    L = ["# TenderGuard - honest evaluation", "",
         f"Each test planting hides about {e['n_planted']} synthetic cartel relationships "
         f"({e['n_planted_per_pattern']} buyers per pattern) among {e['real_pairs']:,} real customer-supplier "
         "pairs. \"Caught\" means scored above the top-2% line: the 98th percentile of real pairs, where an "
         "inspector's top-2% list starts. Real pairs are unlabelled, so these are conservative estimates.", "",
         f"## 1. Stability over {len(e['test_seeds'])} independent plantings (mean ± spread)", "",
         "| method | ROC-AUC | above the top-2% line | dominance | rotation | cover bid | subtle |",
         "|---|---|---|---|---|---|---|"]
    for m in METHODS:
        s = st[m]
        L.append(f"| {names[m]} | {s['roc_auc']['mean']:.3f} ± {s['roc_auc']['sd']:.3f} | "
                 f"{pct(s['top2']['mean'])} ± {s['top2']['sd'] * 100:.0f} | "
                 + " | ".join(pct(s[k]["mean"]) for k in KINDS) + " |")
    L += ["", "## 2. A cartel pattern the model never saw (leave one pattern out)", "",
          "XGBoost is retrained without one pattern, then tested on that pattern only.", "",
          "| pattern left out | XGBoost trained with it | XGBoost without it | Hybrid without it | Rules | "
          "Isolation Forest |", "|---|---|---|---|---|---|"]
    for k in KINDS:
        r = lo[k]
        L.append(f"| {k.replace('_', ' ')} | {pct(r['xgb_with'])} | {pct(r['xgb_without'])} | "
                 f"{pct(r['hybrid_without'])} | {pct(r['rules'])} | {pct(r['iforest'])} |")
    L += ["", "## 3. Hybrid weights", "",
          "Weights were searched in steps of 0.1 on a separate validation planting and judged on the test "
          "plantings, which the search never saw. Scores are the average share caught over the four patterns: "
          "*known* = XGBoost trained on all patterns; *unseen* = each pattern tested with an XGBoost that never "
          "saw it; *robust* = the average of the two.", "",
          "| mix | rules | XGBoost | Isolation Forest | known (test) | unseen (test) | robust (test) |",
          "|---|---|---|---|---|---|---|"]
    label = {"previous": "previous expert mix", "chosen": "**chosen mix (in use)**",
             "best_known": "best on known patterns only", "best_robust": "best robust mix",
             "best_robust_rules": "best robust mix, rules ≥ 0.4"}
    for key in ["previous", "best_known", "best_robust", "best_robust_rules", "chosen"]:
        x = w[key]
        L.append(f"| {label[key]} | {x['w']['rules']:.1f} | {x['w']['xgb']:.1f} | {x['w']['iforest']:.1f} | "
                 f"{pct(x['known']['test'])} | {pct(x['unseen']['test'])} | {pct(x['robust']['test'])} |")
    L += ["", "How we chose: a model trained only on our planted examples looks best on known patterns but loses "
          "most of a pattern it never saw (section 2), so we judge mixes on both. The rules keep at least 40% "
          "because an inspector must be able to defend a flag with reasons they can check. Within that, the "
          "search's best mix gives Isolation Forest no weight; we keep 10% for it on purpose, because it is the "
          "only detector that learns nothing from our planted examples and so is the one this test cannot "
          "fully measure. That costs about one point here."]
    text = "\n".join(L) + "\n"
    DOCS.mkdir(exist_ok=True)
    (DOCS / "evaluation.md").write_text(text, encoding="utf-8")
    return text


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    run()
    print((DOCS / "evaluation.md").read_text(encoding="utf-8"))
