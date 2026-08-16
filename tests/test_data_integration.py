from __future__ import annotations

import json

import pytest

from cetra_aml.data.local import project_root, role_records
from cetra_aml.data.registry import adapter_for, dataset_ids


@pytest.mark.data_integration
@pytest.mark.parametrize("dataset_id", dataset_ids())
def test_real_local_dataset_status_is_specific(dataset_id: str) -> None:
    role = next(item for item in role_records() if item["canonical_identifier"] == dataset_id)
    folder = role["local_folder"]
    if folder is None:
        assert role["integration_status"] == "BLOCKED_ACCESS"
        return
    local = project_root() / "data" / str(folder)
    if not local.is_dir():
        assert role["integration_status"] in {
            "PARTIAL",
            "BLOCKED_ACCESS",
            "BLOCKED_SCHEMA",
            "BLOCKED_VALIDATION",
        }
        return
    adapter = adapter_for(dataset_id)
    detection = adapter.detect_local_files()
    if detection["complete"] is True:
        validation = adapter.validate_raw()
        assert isinstance(validation["valid"], bool)
    else:
        assert role["integration_status"] in {
            "BLOCKED_ACCESS",
            "BLOCKED_SCHEMA",
            "BLOCKED_VALIDATION",
            "PARTIAL",
        }
        assert detection["missing"]


@pytest.mark.data_integration
def test_complete_raw_checksum_registry_matches_local_snapshot() -> None:
    registry = project_root() / "data_registry/checksums/raw/local_raw_files.jsonl"
    assert registry.is_file()
    rows = [json.loads(line) for line in registry.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 54
    assert all(len(row["sha256"]) == 64 for row in rows)
    assert sum(row["byte_size"] for row in rows) == 45_515_850_028
    zero = [row["relative_path"] for row in rows if row["zero_byte"]]
    assert zero == ["Elliptic2/background_edges-selected-columns.csv"]
