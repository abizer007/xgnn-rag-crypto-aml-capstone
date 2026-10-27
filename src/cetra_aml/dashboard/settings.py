"""Versioned presentation settings and pinned, read-only publication status."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from cetra_aml.dashboard.loader import bounded_path, read_json
from cetra_aml.knowledge.provenance import file_sha256, require
from cetra_aml.schema_validation import validate_record


def ui_settings(root: Path) -> dict[str, Any]:
    """Read presentation-only settings without altering scientific configuration."""
    config = read_json(bounded_path(root, "configs/dashboard/productization_ui.json"))
    validate_record(config, "dashboard_productization_ui")
    return config


def publication_status(root: Path, config: dict[str, Any]) -> dict[str, Any]:
    """Project existing Phase23/24 status after matching the pinned byte checksums."""
    allowed = (
        "PUBLICATION_ARTIFACTS_READY",
        "AUDITS_COMPLETED",
        "FULL_SCIENTIFIC_EVIDENCE_COMPLETE",
        "FULL_PROJECT_SCIENTIFIC_READY",
        "CLEAN_REPRODUCTION_STATUS",
    )
    output = {}
    for source in config["status_sources"]:
        path = bounded_path(root, source["path"])
        require(file_sha256(path) == source["sha256"], "PUBLICATION_STATUS_CHECKSUM")
        record = read_json(path)
        phase = "Publication" if "phase23" in path.name else "Final audit"
        output[phase] = {key: record[key] for key in allowed if key in record}
    return output
