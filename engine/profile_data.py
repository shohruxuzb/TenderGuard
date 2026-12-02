"""
TenderGuard - Step 2: first look at the data (EDA). Prints the facts we need for the pitch
and for choosing red flags.

    python engine/profile_data.py
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.config import DOCS, PROC  # noqa: E402

DEALS = PROC / "deals.parquet"
REPORT = DOCS / "eda_report.md"


def main(path: Path | None = None) -> str:
    df = pd.read_parquet(path or DEALS)
    uzs = df[df["currency_name"] == "Сум"]
    lines = ["# TenderGuard - data profile", ""]
    add = lines.append

    add(f"- Deals: **{len(df):,}** ({df['deal_date'].min():%Y-%m-%d} → {df['deal_date'].max():%Y-%m-%d})")
    add(f"- Customers: **{df['customer_inn'].nunique():,}**, suppliers: **{df['provider_inn'].nunique():,}**")
    add(f"- Total value (UZS deals): **{uzs['deal_cost'].sum() / 1e9:,.1f} bn so'm**")
    add(f"- Single-bidder deals: **{df['single_bidder'].mean():.1%}**")
    add(f"- Median discount from start price: **{df['discount_pct'].median():.2f}%**")
    add(f"- Deals with discount < 1% (almost no competition): **{(df['discount_pct'] < 1).mean():.1%}**")
    add("")

    add("## Participants per deal")
    pc = df["participants_count"].value_counts().sort_index().head(12)
    add("| participants | deals |\n|---|---|")
    lines += [f"| {k} | {v:,} |" for k, v in pc.items()]
    add("")

    add("## Customer type")
    add("| type | deals | single-bidder | median discount % |\n|---|---|---|---|")
    for t, g in df.groupby("customer_type_name"):
        add(f"| {t} | {len(g):,} | {g['single_bidder'].mean():.1%} | {g['discount_pct'].median():.2f} |")
    add("")

    # Early cartel-flavoured signal: customer-supplier pairs that repeat a lot
    pairs = (df.groupby(["customer_inn", "provider_inn"])
               .agg(deals=("deal_id", "size"), value=("deal_cost", "sum"),
                    customer=("customer_name", "first"), supplier=("provider_name", "first"))
               .reset_index())
    cust_tot = df.groupby("customer_inn")["deal_id"].size().rename("cust_deals")
    pairs = pairs.join(cust_tot, on="customer_inn")
    pairs["share_of_customer"] = pairs["deals"] / pairs["cust_deals"]
    top = pairs[pairs["cust_deals"] >= 10].sort_values(["share_of_customer", "deals"], ascending=False).head(15)
    add("## Customers where one supplier wins most deals (customers with 10+ deals)")
    add("| customer | supplier | wins | customer's deals | share |\n|---|---|---|---|---|")
    lines += [f"| {r.customer} | {r.supplier} | {r.deals} | {r.cust_deals} | {r.share_of_customer:.0%} |"
              for r in top.itertuples()]
    add("")

    add("## Top categories by number of deals")
    add("| category | deals | single-bidder |\n|---|---|---|")
    for c, g in sorted(df.groupby("category_name"), key=lambda x: -len(x[1]))[:15]:
        add(f"| {str(c)[:70]} | {len(g):,} | {g['single_bidder'].mean():.0%} |")

    text = "\n".join(lines)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(text, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(text)
    return text


if __name__ == "__main__":
    main()
