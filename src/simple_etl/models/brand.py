from __future__ import annotations

from datetime import date

from sqlalchemy import Date, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from simple_etl.models.base import Base, TimestampMixin


class Brand(TimestampMixin, Base):
    """Normalized brand entity (unified across all sources)."""

    __tablename__ = "brands"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    ad_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    last_seen: Mapped[date | None] = mapped_column(Date, nullable=True)
    country_code: Mapped[str | None] = mapped_column(String, nullable=True)
    source: Mapped[str] = mapped_column(String, nullable=False)
    data_hash: Mapped[str] = mapped_column(String, nullable=False, default="")

