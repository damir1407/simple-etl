## Simple ETL

Backend-only ETL pipeline that ingests multiple JSON “sources”, normalizes them to a unified schema, deduplicates, stores into Postgres, and exposes a small REST API.

### Repo layout

- **`src/simple_etl/`**: application package (API + ETL logic)
- **`data/`**: input JSON files (created locally here)
- **`docker/`**: docker assets (compose, init SQL, etc.)

### Requirements

- Python **3.11+**
- [`uv`](https://docs.astral.sh/uv/) for dependency management
- Docker (for Postgres via `docker-compose`)

### Quickstart (dev)

Create a virtual environment and install deps:

```bash
uv venv
uv sync --extra dev
uv pip install -e .
```

Start Postgres (Docker):

```bash
docker compose up -d
```

Environment variables:

- Copy `example.env` to `.env`. The app will load `.env` automatically.
- You can either set `DATABASE_URL` directly, or set `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT` and the app will build `DATABASE_URL`.

Run DB migrations:

```bash
uv run alembic upgrade head
```

Run the API:

```bash
uv run uvicorn --app-dir src simple_etl.main:app --reload
```

### Example API calls

DB connectivity:

```bash
curl -s http://localhost:8000/db-health | jq
```

Trigger sync:

```bash
curl -s -X POST http://localhost:8000/sync | jq
```

List brands (optional filters + sorting):

```bash
curl -s "http://localhost:8000/brands?country=US&min_ads=100&sort=ad_count&order=desc" | jq
```

Get brand detail:

```bash
curl -s http://localhost:8000/brands/sleepwell-co | jq
```

List sync runs:

```bash
curl -s "http://localhost:8000/sync-runs?limit=20&offset=0" | jq
```

List conflict logs (optionally filter by sync run or brand):

```bash
curl -s "http://localhost:8000/conflict-logs?sync_run_id=1&limit=50" | jq
curl -s "http://localhost:8000/conflict-logs?brand_id=sleepwell-co&limit=50" | jq
```

### Input files + validation rules

- The sync traverses `data/*.json` (filename doesn’t matter; extension must be `.json`).
- Each file must contain a JSON list of objects matching **exactly one** of the allowed schemas (A/B/C).
- Files that fail validation are **skipped**, and reported back in the `/sync` response as:
  - `files_skipped`
  - `file_errors` (map of filename → error)

### Run tests

```bash
uv run pytest
```

### Creating new migrations (when models change)

```bash
uv run alembic revision --autogenerate -m "your message"
uv run alembic upgrade head
```
