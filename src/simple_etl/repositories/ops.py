from __future__ import annotations

from sqlalchemy import Select, desc, func, select
from sqlalchemy.orm import Session

from simple_etl.models.conflict_log import ConflictLog
from simple_etl.models.sync_run import SyncRun


class SyncRunRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, *, limit: int = 100, offset: int = 0) -> tuple[list[SyncRun], int]:
        stmt: Select[tuple[SyncRun]] = select(SyncRun).order_by(desc(SyncRun.started_at), desc(SyncRun.id))
        stmt = stmt.limit(limit).offset(offset)
        total_stmt = select(func.count()).select_from(select(SyncRun.id).subquery())
        total = int(self.db.execute(total_stmt).scalar_one())
        rows = list(self.db.scalars(stmt).all())
        return rows, total


class ConflictLogRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(
        self,
        *,
        sync_run_id: int | None = None,
        brand_id: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> tuple[list[ConflictLog], int]:
        stmt: Select[tuple[ConflictLog]] = select(ConflictLog).order_by(
            desc(ConflictLog.created_at), desc(ConflictLog.id)
        )
        if sync_run_id is not None:
            stmt = stmt.where(ConflictLog.sync_run_id == sync_run_id)
        if brand_id is not None:
            stmt = stmt.where(ConflictLog.brand_id == brand_id)

        stmt = stmt.limit(limit).offset(offset)

        total_stmt = select(func.count()).select_from(stmt.order_by(None).subquery())
        total = int(self.db.execute(total_stmt).scalar_one())
        rows = list(self.db.scalars(stmt).all())
        return rows, total

