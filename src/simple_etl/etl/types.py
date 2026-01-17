from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class NormalizedBrand:
    id: str
    name: str
    ad_count: int | None
    last_seen: date | None
    country_code: str | None
    source: str


@dataclass(frozen=True)
class ConflictEvent:
    brand_id: str
    sources: list[str]
    chosen: dict
    candidates: list[dict]

