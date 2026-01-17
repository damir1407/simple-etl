from __future__ import annotations

from collections.abc import Iterable

from sqlalchemy import Select, asc, desc, func, select
from sqlalchemy.orm import Session

from simple_etl.models.brand import Brand
from simple_etl.schemas.brands import SortField, SortOrder


class BrandRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, brand_id: str) -> Brand | None:
        return self.db.get(Brand, brand_id)

    def list(
        self,
        *,
        country: str | None = None,
        min_ads: int | None = None,
        sort: SortField = "name",
        order: SortOrder = "asc",
        limit: int = 100,
        offset: int = 0,
    ) -> tuple[list[Brand], int]:
        stmt: Select[tuple[Brand]] = select(Brand)

        if country:
            stmt = stmt.where(Brand.country_code == country)
        if min_ads is not None:
            stmt = stmt.where(Brand.ad_count >= min_ads)

        sort_col = {
            "name": Brand.name,
            "ad_count": Brand.ad_count,
            "last_seen": Brand.last_seen,
        }[sort]

        order_fn = asc if order == "asc" else desc
        stmt = stmt.order_by(order_fn(sort_col), asc(Brand.id)).limit(limit).offset(offset)

        total_stmt = select(func.count()).select_from(stmt.order_by(None).subquery())
        total = int(self.db.execute(total_stmt).scalar_one())
        brands = list(self.db.scalars(stmt).all())
        return brands, total

    def get_hashes(self, ids: Iterable[str]) -> dict[str, str]:
        ids = list(ids)
        if not ids:
            return {}
        stmt = select(Brand.id, Brand.data_hash).where(Brand.id.in_(ids))
        rows = self.db.execute(stmt).all()
        return {str(r[0]): str(r[1]) for r in rows}

    def upsert_many(self, brands: Iterable[Brand]) -> tuple[int, int]:
        """
        Returns (inserted, updated).

        Incremental-ish behavior: only updates when a value actually changed.
        """
        inserted = 0
        updated = 0

        for incoming in brands:
            existing = self.db.get(Brand, incoming.id)
            if existing is None:
                self.db.add(incoming)
                inserted += 1
                continue

            # Record-level incremental: if hash is unchanged, skip quickly.
            if existing.data_hash == incoming.data_hash:
                continue

            changed = False
            for field in ("name", "ad_count", "last_seen", "country_code", "source", "data_hash"):
                new_val = getattr(incoming, field)
                if getattr(existing, field) != new_val:
                    setattr(existing, field, new_val)
                    changed = True

            if changed:
                updated += 1

        return inserted, updated

