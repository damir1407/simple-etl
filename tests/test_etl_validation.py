from __future__ import annotations

import pytest

from simple_etl.etl.extract import detect_source_schema


def test_detect_source_schema_a() -> None:
    records = [
        {"brand_name": "SleepWell Co", "ad_count": 150, "last_seen": "2025-01-10", "country": "US"}
    ]
    assert detect_source_schema(records) == "source_a"


def test_detect_source_schema_rejects_unknown() -> None:
    records = [{"foo": "bar"}]
    with pytest.raises(ValueError, match="does not match any allowed schema"):
        detect_source_schema(records)

