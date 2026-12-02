"""
Real-case check: how does TenderGuard score the buyers the Competition Committee publicly named?

    python validation/check_named.py      -> docs/real_cases.md
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "validation"))
from named_buyers import CASES, PICK  # noqa: E402

from api.main import loose  # noqa: E402
from engine.config import DOCS, PROC  # noqa: E402


def match(cust: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for label, src, groups in CASES:
        m = cust
        for g in groups:
            pats = [loose(x).replace("'", "") for x in g]
            m = m[m["l"].apply(lambda s, pats=pats: any(q in s for q in pats))]
        if label in PICK:
            v = PICK[label]
            if v is None:
                m = m.iloc[0:0]
            elif v.startswith("startswith:"):
                m = m[m["name"].str.startswith(v[len("startswith:"):])]
            else:
                m = m[m["name"].str.strip() == v.strip()]
        r = m.iloc[0] if len(m) == 1 else None
        rows.append({"label": label, "source": src, "inn": r["customer_inn"] if r is not None else None,
                     "name_in_data": r["name"] if r is not None else None, "deals": r["n"] if r is not None else 0})
    return pd.DataFrame(rows)


def main() -> str:
    d = pd.read_parquet(PROC / "deals.parquet")
    p = pd.read_parquet(PROC / "pair_risk_ml.parquet")
    cust = d.groupby("customer_inn").agg(name=("customer_name", "first"), n=("deal_id", "size")).reset_index()
    cust["l"] = cust["name"].map(loose).str.replace("'", "")
    best = p.groupby("customer_inn")["hybrid_score"].max().rename("max_score")
    named = match(cust).join(best, on="inn")
    elig = cust.join(best, on="customer_inn").dropna(subset=["max_score"])
    scored = named.dropna(subset=["max_score"])
    pct = scored["max_score"].apply(lambda s: (elig["max_score"] < s).mean())
    L = ["# TenderGuard - check against publicly named cases", "",
         f"The Competition Committee named {len(named)} buyers in 2025-2026 press reports on violations in public "
         f"procurement, almost all under Article 29 of the Law \"On Competition\". {named['inn'].notna().sum()} of "
         f"them were matched to a buyer in our data; {len(scored)} have at least one scored buyer-supplier pair "
         "(3+ deals with one supplier).", "",
         "| result | named buyers | all buyers with scored pairs |", "|---|---|---|"]
    for thr in (35, 50):
        L.append(f"| highest pair score ≥ {thr} | {(scored['max_score'] >= thr).sum()} of {len(scored)} | "
                 f"{(elig['max_score'] >= thr).mean():.1%} |")
    L += [f"| median rank of their highest score | {pct.median() * 100:.0f}th percentile | 50th percentile |", "",
          "**TenderGuard does not flag these buyers.** Their scores sit around the market median.", "",
          "## Why, and what it means", "",
          "- The published cases are mostly *procedural* breaches inside one tender: wrong evaluation of offers, "
          "requirements that shut out bidders, unjustified disqualification, preferential conditions written into "
          "the documents. They are visible in tender documents and protocols, not in who won over many tenders.",
          "- TenderGuard looks for *behaviour over time*: the same firm winning again and again, firms taking turns, "
          "prices that do not move. In the Committee's own 2025 figures that is the smaller and harder part: 1,145 "
          "cases of coordinated bidding against 16,017 procedural breaches and 8,647 preferential conditions.",
          "- So the two are complementary: the Committee's current checks find procedural breaches; TenderGuard "
          "points to patterns those checks do not see. The bidder firms named in reports (e.g. affiliated bidders "
          "in one tender) have only 1-3 deals in the data, too few for any pattern.",
          "- A fair test of TenderGuard needs coordination cases (bid rigging between suppliers) with names. Those "
          "are not published. This is why we ask for a pilot with the Committee's labelled cases.", "",
          "## Matches", "", "| named buyer | source | name in our data | deals | highest pair score |",
          "|---|---|---|---|---|"]
    for r in named.itertuples():
        name = "— (no reliable match)" if pd.isna(r.name_in_data) else r.name_in_data
        score = "" if pd.isna(r.max_score) else round(r.max_score, 1)
        L.append(f"| {r.label} | {r.source} | {name} | {r.deals} | {score} |")
    text = "\n".join(L) + "\n"
    (DOCS / "real_cases.md").write_text(text, encoding="utf-8")
    return text


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(main())
