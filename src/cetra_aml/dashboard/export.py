"""Deterministic formatting of approved evidence; no generated report or new prose."""

from __future__ import annotations

import csv
import io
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
                f"## {dict(risk='Model assessment and governance', explanation='Explanation', evidence='Evidence sources', provenance='Provenance', limitations='Unavailable capabilities and limitations').get(key, key.replace('_', ' ').title())}",
                "",
                *[
                    "    " + line
                    for line in json.dumps(value, indent=2, ensure_ascii=False).splitlines()
                ],
                "",
            ]
        )

    return "\n".join(lines)


def csv_records(rows: list[dict[str, Any]], columns: list[str]) -> str:
    """Export approved table cells, neutralizing spreadsheet formula injection."""

    stream = io.StringIO(newline="")

    writer = csv.DictWriter(stream, fieldnames=columns)

    writer.writeheader()

    for row in rows:
        safe = {}

        for key in columns:
            value = str(row.get(key, "Unavailable"))

            safe[key] = "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value

        writer.writerow(safe)

    return stream.getvalue()


def evidence_csv(view: DashboardCaseView) -> str:
    """Serialize only saved candidate metadata, never raw local source files."""

    return csv_records(
        view.display["evidence"],
        [
            "source_title",
            "authority",
            "jurisdiction",
            "publication_date",
            "procedural_status",
            "route",
            "pdf_pages",
            "reference_id",
            "citation_lineage",
        ],
    )


def notes_json(view: DashboardCaseView, events: list[dict[str, Any]]) -> str:
    """Export validated case-bound human notes separately from scientific evidence."""

    from cetra_aml.dashboard.feedback import validate_event
    from cetra_aml.dashboard.view_models import public_content

    notes = []

    for event in events:
        validate_event(event)

        if (
            event["package_hash"] == view.package_hash
            and event["package_id"] == view.package_id
            and event["event_type"] in ("FEEDBACK_SUBMITTED", "ANALYST_NOTE_SUBMITTED")
        ):
            notes.append(public_content(event))

    return json.dumps(
        {
            "notice": "Analyst notes — not model evidence or scientific labels",
            "case_id": view.case_id,
            "package_hash": view.package_hash,
            "notes": notes,
        },
        indent=2,
        ensure_ascii=False,
    )
