from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from simple_etl.settings import settings


def get_engine() -> Engine:
    # Lazy-create per call; fine for a small service and keeps commit 2 small.
    return create_engine(settings.database_url, pool_pre_ping=True)

