from fastapi import FastAPI
from sqlalchemy import text

from simple_etl.api.brands import router as brands_router
from simple_etl.api.ops import router as ops_router
from simple_etl.db import get_engine

app = FastAPI(title="Simple ETL", version="0.1.0")
app.include_router(brands_router)
app.include_router(ops_router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/db-health")
def db_health() -> dict:
    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok", "db": "ok"}
    except Exception as e:  # noqa: BLE001
        return {"status": "degraded", "db": "error", "error": str(e)}

