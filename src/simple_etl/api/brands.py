from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from simple_etl.db import get_db
from simple_etl.repositories.brands import BrandRepository
from simple_etl.schemas.brands import BrandListOut, BrandOut, SortField, SortOrder, SyncOut
from simple_etl.services.sync_service import SyncService

router = APIRouter()


@router.post("/sync", response_model=SyncOut)
def sync(db: Session = Depends(get_db)) -> SyncOut:
    service = SyncService(db, data_dir=Path("data"))
    return service.run()


@router.get("/brands", response_model=BrandListOut)
def list_brands(
    country: str | None = Query(default=None),
    min_ads: int | None = Query(default=None, ge=0),
    sort: SortField = Query(default="name"),
    order: SortOrder = Query(default="asc"),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> BrandListOut:
    repo = BrandRepository(db)
    brands, total = repo.list(
        country=country, min_ads=min_ads, sort=sort, order=order, limit=limit, offset=offset
    )
    return BrandListOut(brands=[BrandOut.model_validate(b) for b in brands], total=total)


@router.get("/brands/{brand_id}", response_model=BrandOut)
def get_brand(brand_id: str, db: Session = Depends(get_db)) -> BrandOut:
    repo = BrandRepository(db)
    brand = repo.get(brand_id)
    if brand is None:
        raise HTTPException(status_code=404, detail="Brand not found")
    return BrandOut.model_validate(brand)

