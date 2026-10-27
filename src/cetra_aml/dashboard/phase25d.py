"""Read-only Phase 25D scientific-status projection for the local dashboard."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from jsonschema.exceptions import ValidationError  # type: ignore[import-untyped]

from cetra_aml.data.local import project_root
from cetra_aml.schema_validation import validate_record

REGISTRY_PATH = Path("evaluation_registry/phase25d/dashboard_integration.json")


def phase25d_status(root: Path | None = None) -> dict[str, Any]:
    """Return a validated, display-safe status projection or explicit unavailability."""
    base = root or project_root()
    path = base / REGISTRY_PATH
    if not path.is_file():
        return {
            "status": "UNAVAILABLE",
            "reason": "PHASE25D_DASHBOARD_INTEGRATION_RECORD_MISSING",
            "path": REGISTRY_PATH.as_posix(),
        }
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        validate_record(value, "phase25d_evidence")
        record = cast(dict[str, Any], value)
        payload = cast(dict[str, Any], record["payload"])
        return {
            "status": record["status"],
            "classification": record["evidence_classification"],
            "test_partition_accessed": record["test_partition_accessed"],
            "integration_mode": payload["integration_mode"],
            "capabilities": payload["capabilities"],
            "case_package_binding": payload["case_package_binding"],
            "limitations": record["limitations"],
        }
    except (OSError, ValueError, TypeError, KeyError, ValidationError) as exc:
        return {
            "status": "UNAVAILABLE",
            "reason": "PHASE25D_DASHBOARD_INTEGRATION_RECORD_INVALID",
            "path": REGISTRY_PATH.as_posix(),
            "detail": str(exc),
        }
