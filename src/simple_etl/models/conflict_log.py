from __future__ import annotations

from sqlalchemy import Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from simple_etl.models.base import Base, TimestampMixin


class ConflictLog(TimestampMixin, Base):
    __tablename__ = "conflict_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    sync_run_id: Mapped[int] = mapped_column(Integer, nullable=False)
    brand_id: Mapped[str] = mapped_column(String, nullable=False)
    sources: Mapped[str] = mapped_column(String, nullable=False)

    details: Mapped[dict] = mapped_column(JSON, nullable=False)

