from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from simple_etl.etl.ingest_schemas import (
    AllowedSource,
    SourceARecord,
    SourceBRecord,
    SourceCRecord,
)


def read_json_list(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not all(isinstance(x, dict) for x in data):
        raise ValueError(f"Expected a JSON list of objects in {path}")
    return data  # type: ignore[return-value]


def _try_parse_all(model: type, records: Sequence[dict[str, Any]]) -> bool:
    try:
        for r in records:
            model.model_validate(r)
        return True
    except ValidationError:
        return False


def detect_source_schema(records: Sequence[dict[str, Any]]) -> AllowedSource:
    """
    Detect which of the 3 allowed schemas a file conforms to.

    - If none match: reject.
    - If multiple match (unlikely with extra=forbid): reject.
    """
    matches: list[AllowedSource] = []
    if _try_parse_all(SourceARecord, records):
        matches.append("source_a")
    if _try_parse_all(SourceBRecord, records):
        matches.append("source_b")
    if _try_parse_all(SourceCRecord, records):
        matches.append("source_c")

    if len(matches) == 1:
        return matches[0]
    if len(matches) == 0:
        raise ValueError("Input JSON does not match any allowed schema (A/B/C).")
    raise ValueError("Input JSON ambiguously matches multiple schemas (A/B/C).")


def validate_records(source: AllowedSource, records: Sequence[dict[str, Any]]) -> None:
    model_by_source = {
        "source_a": SourceARecord,
        "source_b": SourceBRecord,
        "source_c": SourceCRecord,
    }
    model = model_by_source[source]
    for idx, r in enumerate(records):
        try:
            model.model_validate(r)
        except ValidationError as e:
            raise ValueError(f"Invalid record at index {idx} for {source}: {e}") from e

