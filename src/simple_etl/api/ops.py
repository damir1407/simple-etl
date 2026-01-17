from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from simple_etl.db import get_db
from simple_etl.repositories.ops import ConflictLogRepository, SyncRunRepository
from simple_etl.schemas.ops import ConflictLogListOut, ConflictLogOut, SyncRunListOut, SyncRunOut

router = APIRouter()


@router.get("/sync-runs", response_model=SyncRunListOut)
def list_sync_runs(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> SyncRunListOut:
    repo = SyncRunRepository(db)
    runs, total = repo.list(limit=limit, offset=offset)
    return SyncRunListOut(sync_runs=[SyncRunOut.model_validate(r) for r in runs], total=total)


@router.get("/conflict-logs", response_model=ConflictLogListOut)
def list_conflict_logs(
    sync_run_id: int | None = Query(default=None, ge=1),
    brand_id: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> ConflictLogListOut:
    repo = ConflictLogRepository(db)
    logs, total = repo.list(
        sync_run_id=sync_run_id, brand_id=brand_id, limit=limit, offset=offset
    )
    return ConflictLogListOut(
        conflict_logs=[ConflictLogOut.model_validate(l) for l in logs], total=total
    )

