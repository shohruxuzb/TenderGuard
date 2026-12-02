# TenderGuard – technical documentation

## 1. Data

**Source:** etender.uzex.uz (state e-procurement platform of the Uzbek Republican Commodity Exchange).
**Endpoint:** `POST https://apietender.uzex.uz/api/common/DealsList`, body `{"From":1,"To":1001,"currencyId":null,"System_Id":0}`.
The range end is exclusive; the collector asks for one extra row per page and removes duplicates.

| Field | Use |
|---|---|
| deal_id, trade_id, display_no, deal_date | identity, time, link to lot page |
| start_cost, deal_cost, currency_name | discount = 1 − deal/start |
| participants_count | number of bidders |
| customer_name, customer_inn, customer_type_name | buyer (budget / corporate) |
| provider_name, provider_inn | winning supplier |
| category_name | noisy (often lot title) – not used for scoring |

**Not available openly:** losing bidders and their prices (only in protocol PDFs protected by the site's
encryption – we do not bypass it), founder/beneficiary fields (always empty).
**Collection rules:** public data only, one request at a time, ~1 s pause, resumable.

## 2. Red-flag engine (`engine/red_flags.py`)

Per deal: `disc` (0–100%), `f_low_discount` (disc < 1%), `f_two_bidders`, `peer_disc` = median discount of deals
with the same customer type, number of bidders (capped at 6) and year; `disc_gap` = peer_disc − disc (≥ 0).

Per customer–supplier pair (scored if ≥ 3 deals and customer has ≥ 5 deals):

| Component | Definition | Weight |
|---|---|---|
| pattern | max(dominance, rotation); dominance = (share of customer's deals − 0.3) / 0.7 | 0.35 |
| low_comp | share of deals with discount < 1% | 0.20 |
| price_gap | median disc_gap / 5 pp | 0.15 |
| min_bid | share of deals with exactly 2 bidders | 0.10 |
| exclusive | (share of supplier's wins from this customer − 0.2) / 0.8 | 0.10 |
| volume | log(deals) / log(50) | 0.10 |

**Rotation groups:** customers with ≥ 10 deals where 2–4 suppliers (each ≥ 15% share and ≥ 2 wins) take ≥ 70%
of deals and the winner changes in ≥ 40% of consecutive deals. Score = group share × alternation × (0.5 + 0.5 × evenness).

Every pair gets reasons in Uzbek and English for each component above its threshold.

## 3. ML layer (`engine/ml_layer.py`)

- **Isolation Forest** (300 trees) on 8 behaviour features, fitted on real pairs; the anomaly percentile is
  multiplied by a "suspicious direction" term so unusual-but-competitive pairs are not flagged.
- **Planted cartels:** 4 patterns × 60 customers inserted into the real data – dominance, rotation,
  cover bidding, subtle (~40% share, 1–3% discounts). Half of planted firms are real suppliers that also work
  elsewhere; discounts are drawn from the real distribution. Different random seeds for train and test.
- **XGBoost** (300 trees, depth 4) on 9 scale-free behaviour features. Positive-unlabelled learning: negatives are
  only real pairs with rules score < 45, so real suspicious pairs are not taught as "clean".
- **SHAP** (TreeExplainer): top 3 positive contributions per pair.
- **Hybrid** = 0.4 rules + 0.5 XGBoost + 0.1 Isolation Forest (chosen with `engine/evaluate.py`, see
  `docs/evaluation.md`); levels: ≥ 65 very high, ≥ 50 high, ≥ 35 medium.

**Lessons:** a first XGBoost version reached 1.00 on planted cartels but scored ~0 on real suspicious pairs – it had
learned planting artefacts (new firms, synthetic discounts) and treated real cartels as negatives. The fixes above
removed this; XGBoost now agrees with the rules on real cases and finds additional ones.

## 4. Case notes (`engine/summary.py`)

Facts are computed from the data (share, discounts, bidders, value, overpayment, rotation group, possible contract
splitting = ≥ 3 lots with start price within 1% inside 30 days). If `ANTHROPIC_API_KEY` is set, an LLM rewrites only
these facts into a short note; otherwise a template is used. The LLM never sees anything but the facts JSON.

## 5. API (`api/main.py`)

| Endpoint | Returns |
|---|---|
| GET /api/summary | KPIs, level distribution, monthly series, benchmark |
| GET /api/pairs?q=&level=&ctype=&limit=&offset= | ranked pairs |
| GET /api/pair/{customer}/{supplier} | full case: scores, reasons, SHAP, deals, winners, timeline |
| GET /api/pair/{customer}/{supplier}/summary?lang=uz\|en | case note |
| GET /api/network/{customer} | customer – suppliers – other customers graph |
| GET /api/rotation | rotation groups |
| GET /api/report.csv?min_score=50 | monthly list for inspectors |

## 6. Honest evaluation (`engine/evaluate.py`, `validation/`)
- Stability over three independent plantings; leave-one-pattern-out (XGBoost retrained without one cartel type,
  tested on it); weight search on a validation planting, judged on test plantings for known and unseen types.
  Results: `docs/evaluation.md`. Hybrid weights 0.4 / 0.5 / 0.1 come from this search (rules keep ≥ 40%).
- Real cases: buyers named in the Committee's 2025-2026 press reports matched to our data
  (`validation/check_named.py` -> `docs/real_cases.md`).

## 7. Inspector tools
- `engine/legal.py`: red flags -> provisions of the Law "On Competition" (ZRU-850, Art. 19(2)(3) and 29), shown
  as "provisions to check", never as a legal conclusion.
- Firms and buyers (`/api/entities/...`): firm score = its riskiest pair; buyer exposure = share of value in risky
  pairs.
- Decisions (`/api/feedback`): append-only log; real precision = taken for inspection / all decided.
- Case card (`/case/{buyer}/{supplier}`, `engine/casecard.py`): A4 HTML for print or PDF.
- Lot details (`collector/lot_details.py`): procedure, product code, buyer and delivery region from the public
  trade page, for risky deals first; regions are normalised from any spelling to 14 regions.
- Daily update (`tenderguard.py update`): incremental download, re-score, lot details, `status.json`; the API
  reloads results by itself. Deployment: `docs/deployment.md`.

## 8. Limitations and next steps

- Winner-level data only: cover bidding is inferred, not observed. Next: with Committee access, read losing bids
  from protocols → price-screen statistics (coefficient of variation, relative distance, bid rotation by bidder).
- Company links (founders, addresses, phones) from the state registry would turn "possible" into "linked" firms.
- Lot details now cover risky deals and, after one full pass, every buyer's region; next: market-level screens
  per product code (price levels and bidder counts by product and region).
- Graph neural network on the customer–supplier graph once labelled cases exist.
- Inspector decisions are already recorded; once there are enough, retrain XGBoost on real labels instead of
  planted cartels and report real precision per score band.
- Real-case validation needs the Committee's coordination cases (bid rigging between suppliers), which are not
  published; the public cases are procedural (`docs/real_cases.md`).
- Integration with the participant reliability rating in public procurement (from 1 Sep 2026).
