## Simple ETL (Interview Exercise)

Backend-only ETL pipeline that ingests multiple JSON “sources”, normalizes them to a unified schema, deduplicates, stores into Postgres, and exposes a small REST API.

### Repo layout

- **`src/simple_etl/`**: application package (API + ETL logic)
- **`data/`**: input JSON files (provided by the exercise; created locally here)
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
```

Run the API (once implemented):

```bash
uv run uvicorn simple_etl.main:app --reload
```

### Next steps

This README will be expanded with:

- Postgres `docker-compose` instructions
- how to run `POST /sync`
- example `GET /brands` calls
