from __future__ import annotations

from simple_etl.etl.transform import dedup, normalize_record


def test_dedup_merges_across_sources() -> None:
    # Same brand across 3 sources with variations:
    rec_a = {"brand_name": "SleepWell Co", "ad_count": 150, "last_seen": "2025-01-10", "country": "US"}
    rec_b = {
        "name": "SleepWell Co.",
        "activeAds": 145,
        "lastActivity": "2025-01-10T14:30:00Z",
        "region": "United States",
    }
    rec_c = {"company": "SLEEPWELL CO", "ads": 148, "date": "01/10/2025", "market": "USA"}

    normalized = [
        normalize_record("source_a", rec_a),
        normalize_record("source_b", rec_b),
        normalize_record("source_c", rec_c),
    ]

    merged, duplicates_merged, conflicts = dedup(normalized)
    assert duplicates_merged == 2
    assert len(merged) == 1
    assert len(conflicts) == 1

    b = merged[0]
    assert b.id == "sleepwell-co"
    assert b.ad_count == 150  # highest wins
    assert str(b.last_seen) == "2025-01-10"  # most recent (same day here)
    assert b.country_code == "US"
    assert b.source == "source_a,source_b,source_c"

