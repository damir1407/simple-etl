from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class SyncRunOut(BaseModel):
    id: int
    status: str
    started_at: datetime
    finished_at: datetime
    sources_processed: int
    files_skipped: int
    records_ingested: int
    records_after_dedup: int
    duplicates_merged: int
    inserted: int
    updated: int
    unchanged: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class SyncRunListOut(BaseModel):
    sync_runs: list[SyncRunOut]
    total: int = Field(ge=0)


class ConflictLogOut(BaseModel):
    id: int
    sync_run_id: int
    brand_id: str
    sources: str
    details: dict
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class ConflictLogListOut(BaseModel):
    conflict_logs: list[ConflictLogOut]
    total: int = Field(ge=0)

