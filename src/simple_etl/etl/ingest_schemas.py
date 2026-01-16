from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict


class SourceARecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    brand_name: str
    ad_count: int
    last_seen: str
    country: str


class SourceBRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    activeAds: int
    lastActivity: str
    region: str


class SourceCRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    company: str
    ads: int
    date: str
    market: str


AllowedSource = Literal["source_a", "source_b", "source_c"]

