from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


SortField = Literal["ad_count", "last_seen", "name"]
SortOrder = Literal["asc", "desc"]


class BrandOut(BaseModel):
    id: str
    name: str
    ad_count: int | None = None
    last_seen: date | None = None
    country_code: str | None = None
    source: str
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class BrandListOut(BaseModel):
    brands: list[BrandOut]
    total: int = Field(ge=0)


class SyncOut(BaseModel):
    status: Literal["completed"]
    sources_processed: int
    records_ingested: int
    records_after_dedup: int
    duplicates_merged: int
    sync_time_ms: int
    files_skipped: int = Field(default=0, ge=0)
    file_errors: dict[str, str] = Field(default_factory=dict)
    sync_run_id: int | None = None

