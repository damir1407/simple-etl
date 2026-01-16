from __future__ import annotations

import time
from pathlib import Path

from sqlalchemy.orm import Session

from simple_etl.etl.extract import detect_source_schema, read_json_list, validate_records
from simple_etl.etl.transform import dedup, normalize_record
from simple_etl.models.brand import Brand
from simple_etl.repositories.brands import BrandRepository
from simple_etl.schemas.brands import SyncOut


class SyncService:
    def __init__(self, db: Session, *, data_dir: Path) -> None:
        self.db = db
        self.data_dir = data_dir
        self.repo = BrandRepository(db)

    def _discover_files(self) -> list[Path]:
        """Accept any filenames as long as they are JSON."""
        return sorted(self.data_dir.glob("*.json"))

    def run(self) -> SyncOut:
        start = time.perf_counter()

        files = self._discover_files()
        if not files:
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            return SyncOut(
                status="completed",
                sources_processed=0,
                records_ingested=0,
                records_after_dedup=0,
                duplicates_merged=0,
                sync_time_ms=elapsed_ms,
                files_skipped=0,
                file_errors={},
            )

        normalized = []
        records_ingested = 0
        sources_processed = 0
        file_errors: dict[str, str] = {}
        for path in files:
            try:
                rows = read_json_list(path)
                if not rows:
                    continue

                source = detect_source_schema(rows)
                validate_records(source, rows)

                records_ingested += len(rows)
                normalized.extend(normalize_record(source, r) for r in rows)
                sources_processed += 1
            except ValueError as e:
                file_errors[path.name] = str(e)
                continue

        # If nothing valid passed validation, treat it like an empty folder (but report errors).
        if sources_processed == 0:
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            return SyncOut(
                status="completed",
                sources_processed=0,
                records_ingested=0,
                records_after_dedup=0,
                duplicates_merged=0,
                sync_time_ms=elapsed_ms,
                files_skipped=len(file_errors),
                file_errors=file_errors,
            )

        merged, duplicates_merged = dedup(normalized)
        brands = [
            Brand(
                id=b.id,
                name=b.name,
                ad_count=b.ad_count,
                last_seen=b.last_seen,
                country_code=b.country_code,
                source=b.source,
            )
            for b in merged
        ]

        self.repo.upsert_many(brands)
        self.db.commit()

        elapsed_ms = int((time.perf_counter() - start) * 1000)
        return SyncOut(
            status="completed",
            sources_processed=sources_processed,
            records_ingested=records_ingested,
            records_after_dedup=len(merged),
            duplicates_merged=duplicates_merged,
            sync_time_ms=elapsed_ms,
            files_skipped=len(file_errors),
            file_errors=file_errors,
        )

