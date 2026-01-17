from __future__ import annotations

import pytest

from simple_etl.etl.extract import detect_source_schema, validate_records


def test_detect_source_schema_rejects_mixed_schema_file() -> None:
    # One record looks like source A, the other like source B -> should be rejected.
    records = [
        {"brand_name": "SleepWell Co", "ad_count": 150, "last_seen": "2025-01-10", "country": "US"},
        {
            "name": "DreamNight",
            "activeAds": 200,
            "lastActivity": "2025-01-11T09:00:00Z",
            "region": "Germany",
        },
    ]
    with pytest.raises(ValueError, match="does not match any allowed schema"):
        detect_source_schema(records)


def test_validate_records_rejects_extra_fields() -> None:
    records = [
        {
            "brand_name": "SleepWell Co",
            "ad_count": 150,
            "last_seen": "2025-01-10",
            "country": "US",
            "extra": "nope",
        }
    ]
    with pytest.raises(ValueError, match="Invalid record"):
        validate_records("source_a", records)

