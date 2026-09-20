"""Deterministic formatting of approved evidence; no generated report or new prose."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any

from cetra_aml.dashboard.contracts import BANNER, DashboardCaseView
from cetra_aml.schema_validation import validate_record


def export_record(view: DashboardCaseView, timestamp: str | None = None) -> dict[str, Any]:
    """Export a redacted display projection with original hash explicitly identified."""
    record = {
        "schema_version": "1.0.0",
        "notice": BANNER,
        "legal_notice": "Investigation-support artifact. Not a legal determination. Human review required.",
        "export_type": "APPROVED_PACKAGE_PROJECTION_NOT_ORIGINAL_PACKAGE",
        "package_id": view.package_id,
        "package_hash": view.package_hash,
        "hash_scope": "ORIGINAL_PHASE19_CONTENT_NOT_THIS_REDACTED_EXPORT",
        "case_id": view.case_id,
        "dataset": view.dataset,
        "target_unit": view.target_unit,
        "pipeline_status": view.pipeline_status,
        "fixture_only": view.fixture_only,
        "export_timestamp": timestamp or datetime.now(UTC).isoformat(),
        "report_availability": "AVAILABLE"
        if view.capability("report").value
        else "NO GENERATED REPORT AVAILABLE FOR THIS CASE",
        "content": view.display,
    }
    validate_record(record, "phase20_export")
    return record


def export_json(view: DashboardCaseView, timestamp: str | None = None) -> str:
    """Serialize approved content; do not expose upstream filesystem bindings."""
    return json.dumps(export_record(view, timestamp), indent=2, ensure_ascii=False, sort_keys=True)


def export_markdown(view: DashboardCaseView, timestamp: str | None = None) -> str:
    """Render fixed labels and literal evidence with no markdown execution from source text."""
    record = export_record(view, timestamp)
    lines = [
        "# CETRA-AML RESEARCH PROTOTYPE",
        "",
        record["legal_notice"],
        "",
        "SYNTHETIC UI FIXTURE" if view.fixture_only else "Provisional saved investigation evidence",
        "",
    ]
    for key, value in record.items():
        if key != "content":
            lines.extend([f"{key}: {value}", ""])
    for key, value in view.display.items():
        # Indented literal blocks prevent active images, links or HTML in passages.
        lines.extend(
            [
                f"## {key}",
                "",
                *[
                    "    " + line
                    for line in json.dumps(value, indent=2, ensure_ascii=False).splitlines()
                ],
                "",
            ]
        )
    return "\n".join(lines)
