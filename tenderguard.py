"""
TenderGuard - one command for every job.

    python tenderguard.py update             new deals since the last run + re-score everything (daily job)
    python tenderguard.py update --full      download the whole history again, then score
    python tenderguard.py score              re-score the data we have (rules + ML), no download
    python tenderguard.py serve              dashboard on http://localhost:8000
    python tenderguard.py serve --daily 06:00
                                             dashboard + automatic update every day at 06:00
    python tenderguard.py status             when the data was last updated
    python tenderguard.py details --max 600  lot details (region, procedure, product) for risky deals
                                             (--customers also fetches one deal per buyer: every region)
    python tenderguard.py evaluate           honest model tests (~1 min): stability, unseen cartel types,
                                             choice of hybrid weights -> docs/evaluation.md

Every update writes data/processed/status.json; the dashboard shows it and reloads new results by itself.
If an update fails, the last good results stay in place and the error is recorded.
"""
import argparse
import json
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from engine.config import PLANT_PER_PATTERN, PROC, get_logger  # noqa: E402

log = get_logger("cli")
STATUS = PROC / "status.json"
SCHEDULE = PROC / "schedule.json"


def write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


def score(n_each: int = PLANT_PER_PATTERN) -> dict:
    from engine import ml_layer, profile_data, red_flags
    profile_data.main()
    red_flags.main()
    _, out = ml_layer.main(n_each=n_each)
    return {"high_pairs": int((out["hybrid_score"] >= 50).sum()), "scored_pairs": len(out)}


def details(max_n: int, customers: bool = False) -> int | None:
    """Lot details never block the daily update: if the site refuses, the scores are still fresh."""
    from collector import lot_details
    try:
        return lot_details.update(max_n=max_n, customers=customers)
    except Exception:
        log.warning("lot details skipped", exc_info=True)
        return None


def update(full: bool = False, pause: float = 1.0, details_max: int = 300) -> dict:
    """Download (new) deals, rebuild the table, re-score. Records the outcome in status.json."""
    import pandas as pd

    from collector import collect_deals as cd

    t0 = time.perf_counter()
    started = datetime.now().isoformat(timespec="seconds")
    try:
        if full:
            cd.collect(None, pause)
            new = None
        else:
            new = cd.update(pause)
        df = cd.merge()
        result = score()
        result["lot_details_new"] = details(details_max) if details_max else None
        status = {"ok": True, "started": started, "finished": datetime.now().isoformat(timespec="seconds"),
                  "mode": "full" if full else "incremental", "new_deals": new, "deals": len(df),
                  "latest_deal": pd.to_datetime(df["deal_date"]).max().strftime("%Y-%m-%d %H:%M"),
                  "seconds": round(time.perf_counter() - t0, 1), **result}
        log.info("update finished: %s", status)
    except Exception as e:  # keep the last good results, record what went wrong
        log.exception("update failed")
        old = json.loads(STATUS.read_text(encoding="utf-8")) if STATUS.exists() else {}
        status = {**old, "ok": False, "failed_at": datetime.now().isoformat(timespec="seconds"),
                  "error": f"{type(e).__name__}: {e}"[:300]}
    write_json(STATUS, status)
    return status


def next_run(at: str, now: datetime | None = None) -> datetime:
    now = now or datetime.now()
    hh, mm = (int(x) for x in at.split(":"))
    run = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    return run if run > now else run + timedelta(days=1)


def daily_loop(at: str) -> None:
    """Runs `update` once a day in a separate process, so the dashboard keeps serving meanwhile."""
    while True:
        nxt = next_run(at)
        write_json(SCHEDULE, {"daily_at": at, "next_run": nxt.isoformat(timespec="minutes")})
        log.info("next automatic update at %s", nxt)
        time.sleep(max(1.0, (nxt - datetime.now()).total_seconds()))
        write_json(SCHEDULE, {"daily_at": at, "next_run": nxt.isoformat(timespec="minutes"), "running": True})
        subprocess.run([sys.executable, str(ROOT / "tenderguard.py"), "update"], cwd=ROOT)


def serve(host: str, port: int, daily: str | None) -> None:
    import uvicorn
    if daily:
        next_run(daily)  # validates HH:MM before anything starts
        threading.Thread(target=daily_loop, args=(daily,), daemon=True).start()
    elif SCHEDULE.exists():
        SCHEDULE.unlink()
    log.info("dashboard on http://%s:%d", "localhost" if host in ("127.0.0.1", "0.0.0.0") else host, port)
    uvicorn.run("api.main:app", host=host, port=port)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="tenderguard", description="TenderGuard command line")
    sub = ap.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("update", help="new deals + re-score")
    u.add_argument("--full", action="store_true", help="download the whole history again")
    u.add_argument("--pause", type=float, default=1.0, help="seconds between API requests")
    u.add_argument("--details", type=int, default=300, help="lot details to fetch for risky deals (0 = none)")
    dt = sub.add_parser("details", help="lot details for risky deals")
    dt.add_argument("--max", type=int, default=600)
    dt.add_argument("--customers", action="store_true", help="also one deal per buyer (regions for all)")
    s = sub.add_parser("score", help="re-score existing data")
    s.add_argument("--plant", type=int, default=PLANT_PER_PATTERN, help="planted cartels per pattern")
    v = sub.add_parser("serve", help="run the dashboard")
    v.add_argument("--host", default="127.0.0.1")
    v.add_argument("--port", type=int, default=8000)
    v.add_argument("--daily", metavar="HH:MM", help="also update automatically every day at this time")
    sub.add_parser("status", help="show when data was last updated")
    sub.add_parser("evaluate", help="honest model tests -> docs/evaluation.md")
    a = ap.parse_args(argv)

    if a.cmd == "update":
        st = update(a.full, a.pause, a.details)
        sys.exit(0 if st.get("ok") else 1)
    elif a.cmd == "score":
        print(score(a.plant))
    elif a.cmd == "serve":
        serve(a.host, a.port, a.daily)
    elif a.cmd == "details":
        print(details(a.max, a.customers), "new trades")
    elif a.cmd == "evaluate":
        from engine import evaluate
        evaluate.run()
        print(evaluate.DOCS / "evaluation.md")
    elif a.cmd == "status":
        print(STATUS.read_text(encoding="utf-8") if STATUS.exists() else "no update has run yet")


if __name__ == "__main__":
    main()
