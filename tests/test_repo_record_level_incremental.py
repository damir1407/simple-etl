from __future__ import annotations

from dataclasses import dataclass

from simple_etl.models.brand import Brand
from simple_etl.repositories.brands import BrandRepository


@dataclass
class _FakeSession:
    by_id: dict[str, Brand]
    added: list[Brand]

    def get(self, model: type[Brand], pk: str) -> Brand | None:  # noqa: ARG002
        return self.by_id.get(pk)

    def add(self, obj: Brand) -> None:
        self.added.append(obj)
        self.by_id[obj.id] = obj


def test_upsert_many_skips_when_hash_unchanged() -> None:
    existing = Brand(
        id="x",
        name="X",
        ad_count=1,
        last_seen=None,
        country_code="US",
        source="source_a",
        data_hash="same",
    )
    db = _FakeSession(by_id={"x": existing}, added=[])
    repo = BrandRepository(db)  # type: ignore[arg-type]

    incoming = Brand(
        id="x",
        name="CHANGED",
        ad_count=999,
        last_seen=None,
        country_code="GB",
        source="source_b",
        data_hash="same",  # unchanged hash => skip
    )
    inserted, updated = repo.upsert_many([incoming])

    assert inserted == 0
    assert updated == 0
    # Existing object should not be overwritten when hash says "unchanged"
    assert existing.name == "X"
    assert existing.ad_count == 1
    assert existing.country_code == "US"


def test_upsert_many_updates_when_hash_changes() -> None:
    existing = Brand(
        id="x",
        name="X",
        ad_count=1,
        last_seen=None,
        country_code="US",
        source="source_a",
        data_hash="old",
    )
    db = _FakeSession(by_id={"x": existing}, added=[])
    repo = BrandRepository(db)  # type: ignore[arg-type]

    incoming = Brand(
        id="x",
        name="X2",
        ad_count=2,
        last_seen=None,
        country_code="GB",
        source="source_a",
        data_hash="new",
    )
    inserted, updated = repo.upsert_many([incoming])

    assert inserted == 0
    assert updated == 1
    assert existing.name == "X2"
    assert existing.ad_count == 2
    assert existing.country_code == "GB"
    assert existing.data_hash == "new"

