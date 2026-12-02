# TenderGuard — deployment and daily updates

TenderGuard is one Python program with one command line, `tenderguard.py`. It runs on a laptop, on a
Windows PC that stays on, or on a Linux server in Docker. In every case the data refreshes itself once a
day and the dashboard picks up the new results without a restart.

## What the daily update does

`python tenderguard.py update` runs these steps:

1. **New deals only.** The collector asks etender.uzex.uz for the newest deals, page by page, and stops at
   the first page with nothing new. A normal day is one or two requests. New rows are saved as
   `data/raw/deals/inc_<date>_<time>.json`, next to the full history.
2. **Rebuild the table.** All raw files are merged into `data/processed/deals.parquet`. If a deal appears
   twice, the newest copy wins (its contract status may have changed).
3. **Re-score everything.** Data profile, rules, Isolation Forest, XGBoost with a fresh benchmark, SHAP.
   About one minute on a laptop.
4. **Lot details** for risky deals (up to 300 a day, highest scores first): procedure, product code and
   the buyer's region, from the public trade page. Contact names and phones are not stored. If the site
   refuses, the update still succeeds. `run_details.bat` (or `tenderguard.py details --customers`) fetches
   one deal per buyer once, so every buyer gets a region (about two hours, resumable).
5. **Record the outcome** in `data/processed/status.json`: time, number of new deals, latest deal, how
   long it took.

If any step fails (the site is down, the network drops), the previous results stay in place, the error
is written to `status.json` and `logs/tenderguard.log`, and the dashboard shows a red line saying the last
update failed. The next scheduled run tries again.

The dashboard checks `/api/status` every five minutes. When new results land, it offers a reload.

## Option 1 — a laptop or a single Windows PC

| Job | Double-click | Same thing from a terminal |
|---|---|---|
| First download of the whole history (~15 min) | `run_collect.bat` | `python tenderguard.py update --full` |
| Dashboard, plus an automatic update every day at 06:00 while it is open | `run_dashboard.bat` | `python tenderguard.py serve --daily 06:00` |
| Update now | `run_update.bat` | `python tenderguard.py update` |
| Update every day at 06:00 even when the dashboard is closed | `schedule_daily.bat` (once) | Windows Task Scheduler |

`schedule_daily.bat` registers a Windows scheduled task called `TenderGuardDailyUpdate`. Remove it with
`schtasks /Delete /TN TenderGuardDailyUpdate /F`.

## Option 2 — a server with Docker

```
git clone https://github.com/shohruxuzb/TenderGuard.git
cd TenderGuard
echo TG_API_TOKEN=choose-a-long-random-key > .env
docker compose up -d
```

- The first start with an empty `data/` folder downloads the full history, then opens the dashboard on
  `http://localhost:8000`. Later starts open it straight away.
- Data, scores and logs live in `./data` on the host, so they survive restarts and upgrades.
- The update runs every day at `TG_DAILY_AT` (default 06:00, Tashkent time).
- The container runs as an unprivileged user and has a health check on `/api/health`.
- Upgrade: `git pull && docker compose up -d --build`.

The port is bound to `127.0.0.1` only. To open it to the Committee's network, put a reverse proxy with
HTTPS (nginx, Caddy or IIS) in front of it and keep `TG_API_TOKEN` set.

## Option 3 — a Linux server without Docker

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python tenderguard.py update --full
```

A systemd service keeps it running and updating:

```
[Unit]
Description=TenderGuard
After=network-online.target

[Service]
User=tenderguard
WorkingDirectory=/opt/tenderguard
Environment=TG_API_TOKEN=choose-a-long-random-key
ExecStart=/opt/tenderguard/.venv/bin/python tenderguard.py serve --host 127.0.0.1 --daily 06:00
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

## Requirements

| Resource | Minimum | Measured |
|---|---|---|
| CPU | 2 cores | full re-score of 165,103 deals: about 50 s on 2 cores |
| RAM | 4 GB | peak 3.0 GB during the benchmark |
| Disk | 1 GB | 260 MB raw data + 27 MB results in December 2026 |
| Network | outbound HTTPS to `apietender.uzex.uz` only | — |

No GPU, no database server and no internet access for the dashboard itself. The optional LLM case notes
are off unless `ANTHROPIC_API_KEY` is set.

## Settings

All settings are environment variables, read in `engine/config.py`:

| Variable | Meaning | Default |
|---|---|---|
| `TG_DATA_DIR` | data folder | `./data` (`/data` in Docker) |
| `TG_LOG_DIR` | logs and audit trail | `./logs` |
| `TG_API_TOKEN` | access key required for every API call | off |
| `TG_DEMO` | `1` hides buyer and supplier names | off |
| `TG_DAILY_AT` | Docker only: daily update time | `06:00` |
| `TG_PLANT_N` | planted cartels per pattern in the benchmark | 60 |

## Monitoring and backup

- `GET /api/health` returns `{"ok": true}` when results are present.
- `GET /api/status` returns the last update, the next scheduled run and the latest deal date.
  `python tenderguard.py status` prints the same from the command line.
- `logs/tenderguard.log` keeps the application log (rotated at 2 MB); `logs/audit.log` records every API call.
- Back up the `data/` folder. Everything else can be rebuilt from the repository.
