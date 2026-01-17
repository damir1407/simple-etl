from __future__ import annotations

from simple_etl.etl.transform import normalize_record


def test_country_mapping_variants() -> None:
    b_usa = normalize_record(
        "source_c",
        {"company": "X", "ads": 1, "date": "01/10/2025", "market": "USA"},
    )
    b_uk = normalize_record(
        "source_c",
        {"company": "Y", "ads": 1, "date": "01/10/2025", "market": "UK"},
    )
    assert b_usa.country_code == "US"
    assert b_uk.country_code == "GB"


def test_date_parsing_iso_and_us_format() -> None:
    a = normalize_record(
        "source_a",
        {"brand_name": "A", "ad_count": 1, "last_seen": "2025-01-10", "country": "US"},
    )
    b = normalize_record(
        "source_b",
        {"name": "B", "activeAds": 1, "lastActivity": "2025-01-10T14:30:00Z", "region": "US"},
    )
    c = normalize_record(
        "source_c",
        {"company": "C", "ads": 1, "date": "01/10/2025", "market": "USA"},
    )
    assert str(a.last_seen) == "2025-01-10"
    assert str(b.last_seen) == "2025-01-10"
    assert str(c.last_seen) == "2025-01-10"

