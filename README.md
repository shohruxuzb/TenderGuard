# TenderGuard

[![CI](https://github.com/shohruxuzb/TenderGuard/actions/workflows/ci.yml/badge.svg)](https://github.com/shohruxuzb/TenderGuard/actions/workflows/ci.yml)

**AI screening of Uzbekistan's public procurement for signs of bid-rigging (cartels).**
Competition & Consumer Protection AI Challenge 2026 · Track 1 "AI for Competition" · Challenge AI-10.

Cartels in public procurement are found today mostly after a complaint. TenderGuard reads every completed
deal on etender.uzex.uz, scores every customer–supplier relationship for cartel patterns, explains each score
in plain Uzbek, Russian or English, and gives inspectors a ranked list of cases to check, refreshed every day.

## What an inspector gets

- **Risky pairs**: every buyer–supplier relationship scored 0–100, with reasons in plain words, the model's top
  factors (SHAP), a case note, the provisions of the Law "On Competition" worth checking, a timeline and a
  network of who else the firm wins with.
- **Rotation groups**: buyers whose tenders 2–4 firms win in turn.
- **Firms and buyers**: firms flagged with several buyers; buyers whose spending goes mostly to risky pairs.
- **Regions**: risky pairs by the buyer's region (from lot details).
- **Decisions**: mark a case "taken for inspection", "under review" or "unfounded"; the real precision shows on
  the Model tab and every decision is kept as an audit trail.
- **Case card**: one A4 page per case to print or save as PDF for the file.
- **Reports**: CSV for Excel in three languages; demo mode hides names for public showings.

> Scores are **screening signals, not proof of a violation**. Final conclusions belong to Committee inspectors.

## Results on real data (165,103 deals, May 2021 – Nov 2026, 84.5 trillion so'm)

| | |
|---|---|
| Customer–supplier pairs scored | 12,729 |
| High-risk pairs (hybrid score ≥ 50) | 118, covering 1,224 deals worth 147.9 bn so'm |
| Possible overpayment in those deals vs. normal discounts | ≈ 3.3 bn so'm (rough estimate) |
| Rotation groups (2–4 firms taking turns) | 106 customers |
| Tenders with exactly 2 bidders | 56% of all deals |
| Deals closed < 1% below start price | 34% of all deals |

Benchmark on 350 synthetic cartels planted into the real data (unseen by the model): `docs/benchmark.md`.
Hybrid score ROC-AUC 0.977 ± 0.006 over three independent plantings. Honest tests (stability, cartel types the
model never saw, how the weights were chosen): `docs/evaluation.md`, or `python tenderguard.py evaluate`.

## Run it

One command line does every job: `python tenderguard.py update | score | serve | status`.

| Job | Windows: double-click | Any system |
|---|---|---|
| First download of the whole history + scoring (~15 min) | `run_collect.bat` | `python tenderguard.py update --full` |
| Dashboard on http://localhost:8000, updating itself every day at 06:00 | `run_dashboard.bat` | `python tenderguard.py serve --daily 06:00` |
| Fetch new deals and re-score now (~1 min) | `run_update.bat` | `python tenderguard.py update` |
| Re-score without downloading | `run_engine.bat` | `python tenderguard.py score` |
| Daily update even with the dashboard closed | `schedule_daily.bat` (once) | cron / systemd |
| Server | — | `docker compose up -d` |

The update fetches only deals that are new since the last run, keeps the last good results if anything
fails, and the dashboard shows when the data was refreshed. Details: `docs/deployment.md`.

Setup once: `pip install -r requirements.txt`.

Settings live in `engine/config.py`; each can be changed with an environment variable:

| Variable | What it does | Default |
|---|---|---|
| `TG_DATA_DIR` | where raw and processed data live | `./data` |
| `TG_DOCS_DIR`, `TG_LOG_DIR` | generated reports; logs and audit trail | `./docs`, `./logs` |
| `TG_API_TOKEN` | require an access key for every API call | off (local laptop) |
| `TG_DEMO` | `1` hides buyer and supplier names (public demos) | off |
| `TG_PLANT_N` | planted cartels per pattern in the benchmark | 60 |
| `TG_LOG_LEVEL` | `DEBUG`, `INFO`, `WARNING` | `INFO` |
| `ANTHROPIC_API_KEY` | case notes rewritten by an LLM; without it a built-in template is used (offline) | off |

## Development

```
pip install -r requirements.txt -r requirements-dev.txt
ruff check .        # lint
pytest              # 24 offline tests: collector, daily update, lot details, rules, ML, evaluation, every API endpoint
```

GitHub Actions runs both on every push. Logs go to `logs/tenderguard.log`; every API call is recorded in `logs/audit.log`.

## How it works

```
etender.uzex.uz ─► collector ─► deals.parquet ─► red flags (rules) ─┐
                                               ├► Isolation Forest ─┼─► hybrid score + reasons ─► FastAPI ─► dashboard
                                               └► XGBoost + SHAP ───┘                                    └► CSV report
```

1. **Rules (red flags)** – one supplier dominates a customer; 2–4 firms take turns; price drops < 1%;
   only 2 bidders; smaller discount than comparable deals; supplier depends on one customer.
2. **Isolation Forest** – unusual relationships, no labels needed.
3. **XGBoost** – trained on cartels planted into the real data (positive-unlabelled learning:
   only low-risk real pairs are used as negatives), tested on a different planting.
4. **SHAP** – top factors behind each ML score.
5. **Hybrid score** = 0.4 × rules + 0.5 × XGBoost + 0.1 × Isolation Forest, chosen on held-out plantings and
   judged on both known and never-seen cartel types; rules keep ≥ 40% so every flag stays explainable.
6. **Case note** – plain-language summary per case, incl. detection of possible contract splitting and the
   provisions of the Law "On Competition" (ZRU-850, Art. 19 and 29) the signals point to.

## How honest are the numbers?

- Planted-cartel benchmark (`docs/benchmark.md`) and honest tests (`docs/evaluation.md`): stability over three
  plantings, cartel types the model never saw (XGBoost alone falls from 91% to 18% on unseen turn-taking;
  the hybrid keeps 65%), and how the weights were chosen.
- Real cases (`docs/real_cases.md`): none of the 17 buyers the Committee publicly named (procedural breaches
  in single tenders) is flagged. TenderGuard looks for repeated behaviour, a different and complementary
  signal; a fair test needs labelled coordination cases from a pilot.

Details: `docs/technical.md`. Deployment: `docs/deployment.md`. Security & privacy: `docs/security_privacy.md`.

## Project structure

```
tenderguard.py  one command line: update, score, serve, details, evaluate, status
collector/   deals (polite, resumable, incremental) and lot details from etender.uzex.uz
engine/      config, profile_data, red_flags, ml_layer, evaluate, legal, summary, casecard
api/         FastAPI backend: scores, firms/buyers, feedback, case card, CSV (+ audit log, optional token)
web/         dashboard (plain HTML/JS, no internet needed), UZ / RU / EN
validation/  check against cases the Committee published
docs/        technical, deployment, security & privacy, benchmark, evaluation, real cases, EDA, top risks
tests/       offline tests (pytest), synthetic market in conftest.py
```

## License

MIT
