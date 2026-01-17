from __future__ import annotations

import hashlib
import time
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from simple_etl.etl.extract import detect_source_schema, read_json_list, validate_records
from simple_etl.etl.transform import dedup, normalize_record
from simple_etl.models.conflict_log import ConflictLog
from simple_etl.models.brand import Brand
from simple_etl.models.sync_run import SyncRun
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
        start_perf = time.perf_counter()
        started_at = datetime.now(timezone.utc)

        files = self._discover_files()
        if not files:
            finished_at = datetime.now(timezone.utc)
            elapsed_ms = int((time.perf_counter() - start_perf) * 1000)
            sync_run = SyncRun(
                started_at=started_at,
                finished_at=finished_at,
                sources_processed=0,
                files_skipped=0,
                records_ingested=0,
                records_after_dedup=0,
                duplicates_merged=0,
                inserted=0,
                updated=0,
                unchanged=0,
            )
            self.db.add(sync_run)
            self.db.commit()
            return SyncOut(
                status="completed",
                sources_processed=0,
                records_ingested=0,
                records_after_dedup=0,
                duplicates_merged=0,
                sync_time_ms=elapsed_ms,
                files_skipped=0,
                file_errors={},
                sync_run_id=sync_run.id,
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
            finished_at = datetime.now(timezone.utc)
            elapsed_ms = int((time.perf_counter() - start_perf) * 1000)
            sync_run = SyncRun(
                started_at=started_at,
                finished_at=finished_at,
                sources_processed=0,
                files_skipped=len(file_errors),
                records_ingested=0,
                records_after_dedup=0,
                duplicates_merged=0,
                inserted=0,
                updated=0,
                unchanged=0,
            )
            self.db.add(sync_run)
            self.db.commit()
            return SyncOut(
                status="completed",
                sources_processed=0,
                records_ingested=0,
                records_after_dedup=0,
                duplicates_merged=0,
                sync_time_ms=elapsed_ms,
                files_skipped=len(file_errors),
                file_errors=file_errors,
                sync_run_id=sync_run.id,
            )

        merged, duplicates_merged, conflict_events = dedup(normalized)

        def compute_hash(b: Brand) -> str:
            payload = "|".join(
                [
                    b.id,
                    b.name,
                    str(b.ad_count) if b.ad_count is not None else "",
                    b.last_seen.isoformat() if b.last_seen else "",
                    b.country_code or "",
                    b.source,
                ]
            ).encode("utf-8")
            return hashlib.blake2b(payload, digest_size=16).hexdigest()

        brands = [
            Brand(
                id=b.id,
                name=b.name,
                ad_count=b.ad_count,
                last_seen=b.last_seen,
                country_code=b.country_code,
                source=b.source,
                data_hash="",  # set below
            )
            for b in merged
        ]

        for b in brands:
            b.data_hash = compute_hash(b)

        existing_hashes = self.repo.get_hashes([b.id for b in brands])
        to_upsert = [b for b in brands if existing_hashes.get(b.id) != b.data_hash]
        unchanged = len(brands) - len(to_upsert)

        inserted, updated = self.repo.upsert_many(to_upsert)

        finished_at = datetime.now(timezone.utc)
        elapsed_ms = int((time.perf_counter() - start_perf) * 1000)

        sync_run = SyncRun(
            started_at=started_at,
            finished_at=finished_at,
            sources_processed=sources_processed,
            files_skipped=len(file_errors),
            records_ingested=records_ingested,
            records_after_dedup=len(merged),
            duplicates_merged=duplicates_merged,
            inserted=inserted,
            updated=updated,
            unchanged=unchanged,
        )
        self.db.add(sync_run)
        self.db.flush()  # populate sync_run.id

        for ev in conflict_events:
            self.db.add(
                ConflictLog(
                    sync_run_id=sync_run.id,
                    brand_id=ev.brand_id,
                    sources=",".join(ev.sources),
                    details={"chosen": ev.chosen, "candidates": ev.candidates},
                )
            )

        self.db.commit()

        return SyncOut(
            status="completed",
            sources_processed=sources_processed,
            records_ingested=records_ingested,
            records_after_dedup=len(merged),
            duplicates_merged=duplicates_merged,
            sync_time_ms=elapsed_ms,
            files_skipped=len(file_errors),
            file_errors=file_errors,
            sync_run_id=sync_run.id,
        )

