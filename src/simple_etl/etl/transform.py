from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date, datetime
from typing import Any

from dateutil import parser as date_parser
from slugify import slugify

from simple_etl.etl.types import ConflictEvent, NormalizedBrand


def _parse_date(value: str) -> date | None:
    value = value.strip()
    if not value:
        return None
    # Handles: YYYY-MM-DD, ISO timestamps, and MM/DD/YYYY.
    dt = date_parser.parse(value)
    return dt.date()


def _country_to_iso2(value: str | None) -> str | None:
    if not value:
        return None
    v = value.strip()
    if not v:
        return None

    mapping = {
        "US": "US",
        "USA": "US",
        "United States": "US",
        "DE": "DE",
        "Germany": "DE",
        "GB": "GB",
        "UK": "GB",
        "United Kingdom": "GB",
    }
    return mapping.get(v, v if len(v) == 2 else None)


def _clean_name(name: str) -> str:
    # Remove trailing punctuation like "Co." → "Co"
    n = " ".join(name.strip().split())
    while n.endswith("."):
        n = n[:-1]
    return n


def normalize_record(source: str, record: dict[str, Any]) -> NormalizedBrand:
    """
    Normalize a single record from a given source into the unified shape.
    """
    if source == "source_a":
        raw_name = str(record.get("brand_name", "")).strip()
        ad_count = record.get("ad_count")
        last_seen = record.get("last_seen")
        country = record.get("country")
    elif source == "source_b":
        raw_name = str(record.get("name", "")).strip()
        ad_count = record.get("activeAds")
        last_seen = record.get("lastActivity")
        country = record.get("region")
    elif source == "source_c":
        raw_name = str(record.get("company", "")).strip()
        ad_count = record.get("ads")
        last_seen = record.get("date")
        country = record.get("market")
    else:
        raise ValueError(f"Unknown source: {source}")

    name = _clean_name(raw_name)
    brand_id = slugify(name, lowercase=True)
    return NormalizedBrand(
        id=brand_id,
        name=name,
        ad_count=int(ad_count) if ad_count is not None else None,
        last_seen=_parse_date(str(last_seen)) if last_seen is not None else None,
        country_code=_country_to_iso2(str(country)) if country is not None else None,
        source=source,
    )


def dedup(normalized: list[NormalizedBrand]) -> tuple[list[NormalizedBrand], int, list[ConflictEvent]]:
    """
    Deduplicate across sources by id.

    Rules:
    - name: use most common capitalization (heuristic tie-breakers)
    - ad_count: highest
    - last_seen: most recent
    - source: union of sources (comma-separated)
    """
    by_id: dict[str, list[NormalizedBrand]] = defaultdict(list)
    for b in normalized:
        by_id[b.id].append(b)

    merged: list[NormalizedBrand] = []
    duplicates_merged = 0
    conflicts: list[ConflictEvent] = []

    for brand_id, items in by_id.items():
        if len(items) > 1:
            duplicates_merged += len(items) - 1

        # name: most common cleaned name variant; tie-breakers prefer non-all-caps.
        candidates = [_clean_name(x.name) for x in items if x.name]
        counts = Counter(candidates)
        best_names = [n for n, c in counts.items() if c == max(counts.values())]

        def name_rank(n: str) -> tuple[int, int, str]:
            is_all_upper = int(n.upper() == n and n.lower() != n)
            # prefer not-all-upper (0) over all-upper (1); then longer; then lexicographic.
            return (is_all_upper, -len(n), n)

        chosen_name = sorted(best_names, key=name_rank)[0] if best_names else brand_id

        # ad_count: highest (ignore None)
        ad_counts = [x.ad_count for x in items if x.ad_count is not None]
        chosen_ads = max(ad_counts) if ad_counts else None

        # last_seen: most recent (ignore None)
        last_seens = [x.last_seen for x in items if x.last_seen is not None]
        chosen_last_seen = max(last_seens) if last_seens else None

        # country_code: pick most common non-null (fallback None)
        countries = [x.country_code for x in items if x.country_code]
        chosen_country = Counter(countries).most_common(1)[0][0] if countries else None

        # source: union sorted for determinism
        sources = sorted({x.source for x in items if x.source})
        chosen_source = ",".join(sources)

        if len(items) > 1:
            conflicts.append(
                ConflictEvent(
                    brand_id=brand_id,
                    sources=sources,
                    chosen={
                        "id": brand_id,
                        "name": chosen_name,
                        "ad_count": chosen_ads,
                        "last_seen": chosen_last_seen.isoformat() if chosen_last_seen else None,
                        "country_code": chosen_country,
                        "source": chosen_source,
                    },
                    candidates=[
                        {
                            "name": x.name,
                            "ad_count": x.ad_count,
                            "last_seen": x.last_seen.isoformat() if x.last_seen else None,
                            "country_code": x.country_code,
                            "source": x.source,
                        }
                        for x in items
                    ],
                )
            )

        merged.append(
            NormalizedBrand(
                id=brand_id,
                name=chosen_name,
                ad_count=chosen_ads,
                last_seen=chosen_last_seen,
                country_code=chosen_country,
                source=chosen_source,
            )
        )

    return merged, duplicates_merged, conflicts

