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
uv run alembic revision --autogenerate -m "create brands"
uv run alembic upgrade head
```

Run the API (once implemented):

```bash
uv run uvicorn --app-dir src simple_etl.main:app --reload
```

### Next steps

This README will be expanded with:

- Postgres `docker-compose` instructions
- how to run `POST /sync`
- example `GET /brands` calls
