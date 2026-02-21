
# Python Automation Hub — Prefect 2 + Playwright + ETL (Postgres/MinIO)

A pragmatic automation hub featuring **Prefect 2** flows for **web scraping**, **ETL**, **file‑watch**, and optional **LLM summarization**. Infra is provided via **Docker Compose** (Postgres + MinIO). You can run flows locally (no Prefect server required) or register deployments if you want orchestration.

> This repo is designed to run on any dev machine. The Playwright flow uses Chromium; the Docker image installs the browser.

## Stack
- **Flows:** Prefect 2 (`@flow`, `@task`) with retries/backoff (tenacity)
- **Web:** Playwright (Chromium) for deterministic scraping
- **ETL:** Pandas → Postgres (SQLAlchemy)
- **Storage:** MinIO/S3 for raw/staged artifacts (via `boto3`)
- **Secrets:** `.env` (dotenv) for credentials
- **Optional LLM:** OpenAI summarization of newest items (if `OPENAI_API_KEY` set)

## Layout
```
Automation_Hub_Prefect/
  flows/
    web_scrape_flow.py        # Scrape → CSV → MinIO + Postgres
    etl_csv_to_db_flow.py     # Load CSVs from MinIO → Postgres
    file_watch_flow.py        # Poll local folder → load to Postgres
    summarize_flow.py         # Optional LLM summary (OpenAI)
  common/
    config.py                 # env+settings
    db.py                     # SQLAlchemy session + DDL
    storage.py                # MinIO S3 helpers
    notify.py                 # Slack/email stubs
  requirements.txt
  Dockerfile.worker
  docker-compose.yml          # Postgres + MinIO + (optional) bucket init
  .env.example
  sql/init.sql                # Table DDL for scraped_items
  scripts/run_web_scrape.sh   # Example launcher
  README.md
```

## Quick start
```bash
# 0) Prereqs: Docker + Docker Compose

# 1) Infra: Postgres + MinIO
cp .env.example .env
docker compose up -d

# 2) Install dependencies (local)
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 3) Create tables
psql "$POSTGRES_DSN" -f sql/init.sql  # or: python -c "from common.db import ensure_schema; ensure_schema()"

# 4) Run the scraper (locally)
python flows/web_scrape_flow.py

# 5) Run the ETL (load latest CSVs from MinIO)
python flows/etl_csv_to_db_flow.py

# 6) Optional: run file-watch to load any CSV dropped in ./data/inbox
echo "id,title,url" > data/inbox/sample.csv && python flows/file_watch_flow.py
```

## Dockerized worker (optional)
```bash
# Build the worker that has Playwright + Chromium inside
docker build -t autom-hub-worker -f Dockerfile.worker .
docker run --rm --network=host --env-file .env -v "$PWD/data:/app/data" autom-hub-worker python flows/web_scrape_flow.py
```

## Prefect orchestration (optional)
```bash
# (Optional) Start Prefect server in a separate shell
prefect server start
# Register a deployment (example)
prefect deploy flows/web_scrape_flow.py:run --name web-scrape-depl
prefect deployment run 'run/web-scrape-depl'
```

## Notes
- The scraping target is a deterministic demo page. Replace the selector logic with your real target.
- LLM summarization requires `OPENAI_API_KEY`; otherwise the flow is skipped.
- MinIO console is available at http://localhost:9001 (user/pass from `.env`).
