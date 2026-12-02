"""
TenderGuard settings in one place.

Every value has a sensible default and can be changed with an environment variable,
so the same code runs on a laptop, in Docker or on a Committee server without edits.

    TG_DATA_DIR    where raw and processed data live          (default: ./data)
    TG_DOCS_DIR    where generated reports are written        (default: ./docs)
    TG_LOG_DIR     where logs and the audit trail go          (default: ./logs)
    TG_API_TOKEN   if set, every /api call needs this key     (default: open, for a local laptop)
    TG_DEMO        1 = hide buyer and supplier names in the dashboard (for public demos)
    TG_PLANT_N     planted cartels per pattern in the benchmark (default: 60)
    TG_LOG_LEVEL   DEBUG / INFO / WARNING                     (default: INFO)
"""
import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DATA = Path(os.getenv("TG_DATA_DIR", ROOT / "data"))
RAW = DATA / "raw" / "deals"
PROC = DATA / "processed"
DOCS = Path(os.getenv("TG_DOCS_DIR", ROOT / "docs"))
LOGS = Path(os.getenv("TG_LOG_DIR", ROOT / "logs"))

API_TOKEN = os.getenv("TG_API_TOKEN") or None
DEMO = os.getenv("TG_DEMO", "0").strip().lower() in {"1", "true", "yes", "on"}
PLANT_PER_PATTERN = int(os.getenv("TG_PLANT_N", "60"))
LOG_LEVEL = os.getenv("TG_LOG_LEVEL", "INFO").upper()

_configured = False


def get_logger(name: str) -> logging.Logger:
    """Logger that writes to the console and to logs/tenderguard.log (rotated at 2 MB)."""
    global _configured
    if not _configured:
        LOGS.mkdir(parents=True, exist_ok=True)
        fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s", "%Y-%m-%d %H:%M:%S")
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        console = logging.StreamHandler()
        console.setFormatter(fmt)
        file = RotatingFileHandler(LOGS / "tenderguard.log", maxBytes=2_000_000, backupCount=3, encoding="utf-8")
        file.setFormatter(fmt)
        root = logging.getLogger("tenderguard")
        root.setLevel(LOG_LEVEL)
        root.addHandler(console)
        root.addHandler(file)
        root.propagate = False
        _configured = True
    return logging.getLogger(f"tenderguard.{name}")
