# TenderGuard: dashboard + daily automatic update in one container.
#   docker compose up -d            -> http://localhost:8000
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TG_DATA_DIR=/data \
    TG_LOG_DIR=/data/logs \
    TZ=Asia/Tashkent

# libgomp: OpenMP runtime needed by XGBoost; tzdata: daily update runs on Tashkent time
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 tzdata \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY tenderguard.py .
COPY collector ./collector
COPY engine ./engine
COPY api ./api
COPY web ./web
COPY docs ./docs

# Run as an unprivileged user; data and logs live on a mounted volume
RUN useradd --create-home --uid 10001 tg && mkdir -p /data && chown -R tg /data /app/docs
USER tg
VOLUME ["/data"]
EXPOSE 8000

HEALTHCHECK --interval=60s --timeout=10s --start-period=120s \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/api/health').status == 200 else 1)"

# First start with an empty volume downloads the full history (~15 min), then serves.
CMD ["sh", "-c", "[ -f /data/processed/pair_risk_ml.parquet ] || python tenderguard.py update; exec python tenderguard.py serve --host 0.0.0.0 --daily ${TG_DAILY_AT:-06:00}"]
