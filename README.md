# TenderGuard

[![CI](https://github.com/shohruxuzb/TenderGuard/actions/workflows/ci.yml/badge.svg)](https://github.com/shohruxuzb/TenderGuard/actions/workflows/ci.yml)

**AI screening of Uzbekistan's public procurement for signs of bid-rigging (cartels).**
Competition & Consumer Protection AI Challenge 2026 · Track 1 "AI for Competition" · Challenge AI-10.

Cartels in public procurement are found today mostly after a complaint. TenderGuard reads every completed
deal on etender.uzex.uz, scores every customer–supplier relationship for cartel patterns, explains each score
in plain Uzbek, and gives inspectors a ranked monthly list of cases to check.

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
pytest              # 17 offline tests: collector, daily update, rules, ML layer, evaluation, every API endpoint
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
6. **Case note** – plain-language summary per case, incl. detection of possible contract splitting.

Details: `docs/technical.md`. Deployment: `docs/deployment.md`. Security & privacy: `docs/security_privacy.md`.

## Project structure

```
tenderguard.py  one command line: update, score, serve, status
collector/   data collection from etender.uzex.uz (public API, polite, resumable, incremental)
engine/      config.py, profile_data.py, red_flags.py, ml_layer.py, summary.py
api/         FastAPI backend (+ audit log, optional token)
web/         dashboard (plain HTML/JS, no internet needed)
docs/        eda_report.md, top_risks.md, benchmark.md, technical.md, security_privacy.md
tests/       offline tests (pytest), synthetic market in conftest.py
```

## License

MIT
