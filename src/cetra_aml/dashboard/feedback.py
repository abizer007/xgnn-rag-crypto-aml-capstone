"""Local append-only workflow records; no scientific writes or label promotion."""

from __future__ import annotations

import json
import os
import tempfile
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from cetra_aml.dashboard import VERSION
from cetra_aml.dashboard.contracts import DashboardCaseView
from cetra_aml.knowledge.provenance import require
from cetra_aml.schema_validation import validate_record

FEEDBACK_TYPES = (
    "USEFUL",
    "UNCLEAR",
    "MISSING_CONTEXT",
    "VISUALIZATION_ISSUE",
    "EVIDENCE_ISSUE",
    "OTHER",
)
REVIEW_STATES = ("UNREVIEWED", "IN_REVIEW", "REVIEWED", "FOLLOW_UP_REQUIRED")


def append_event(
    root: Path,
    view: DashboardCaseView,
    event_type: str,
    *,
    panel: str = "Overview",
    feedback_type: str | None = None,
    rating: int | None = None,
    comment: str = "",
    analyst_pseudonym: str = "",
    workflow_action: str = "UNREVIEWED",
    note_category: str | None = None,
) -> dict[str, Any]:
    """Atomically publish one unique immutable event; fixture and real stores are separate."""
    event: dict[str, Any] = {
        "schema_version": "1.0.0",
        "event_id": uuid.uuid4().hex,
        "package_id": view.package_id,
        "package_hash": view.package_hash,
        "case_id": view.case_id,
        "fixture_only": view.fixture_only,
        "timestamp": datetime.now(UTC).isoformat(),
        "event_type": event_type,
        "panel": panel,
        "feedback_type": feedback_type,
        "rating": rating,
        "comment": comment,
        "analyst_pseudonym": analyst_pseudonym,
        "workflow_action": workflow_action,
        "dashboard_version": VERSION,
        "purpose": "WORKFLOW_FEEDBACK_NOT_SCIENTIFIC_LABEL",
    }
    if event_type == "ANALYST_NOTE_SUBMITTED":
        event["schema_version"] = "1.1.0"
        event["note_category"] = note_category
    validate_event(event)
    base = (root / "data/dashboard/phase20_feedback").resolve()
    require(root.resolve() in base.parents, "FEEDBACK_PATH_ESCAPE")
    directory = base / ("fixture" if view.fixture_only else "real")
    directory.mkdir(parents=True, exist_ok=True)
    require(base in directory.resolve().parents, "FEEDBACK_PATH_ESCAPE")
    final = directory / (event["event_id"] + ".json")
    # Exclusive per-ID reservation prevents replacement even if UUIDs collide.
    # A stale reservation fails closed; it never permits an existing event overwrite.
    lock = directory / (event["event_id"] + ".lock")
    temporary: Path | None = None
    reservation = lock.open("x")
    try:
        require(not final.exists(), "EVENT_ID_ALREADY_EXISTS")
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", suffix=".tmp", dir=directory, delete=False
        ) as stream:
            temporary = Path(stream.name)
            stream.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        # Close the handle before Windows atomic replacement.
        os.replace(temporary, final)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
        reservation.close()
        lock.unlink(missing_ok=True)
    return event


def history(root: Path, view: DashboardCaseView) -> list[dict[str, Any]]:
    """Read validated local workflow events for this exact package and fixture mode."""
    base = (root / "data/dashboard/phase20_feedback").resolve()
    require(root.resolve() in base.parents, "FEEDBACK_PATH_ESCAPE")
    directory = base / ("fixture" if view.fixture_only else "real")
    require(base in directory.resolve().parents, "FEEDBACK_PATH_ESCAPE")
    events = []
    for path in directory.glob("*.json"):
        require(directory.resolve() in path.resolve().parents, "FEEDBACK_PATH_ESCAPE")
        event = json.loads(path.read_text(encoding="utf-8"))
        validate_event(event)
        if event["package_id"] == view.package_id and event["package_hash"] == view.package_hash:
            events.append(event)
    return sorted(events, key=lambda e: (e["timestamp"], e["event_id"]))


def review_state(root: Path, view: DashboardCaseView) -> str:
    """Resume dashboard-only state, leaving frozen model governance untouched."""
    states = [
        e["workflow_action"]
        for e in history(root, view)
        if e["event_type"] == "REVIEW_STATE_CHANGED"
    ]
    return states[-1] if states else "UNREVIEWED"


def validate_event(event: dict[str, Any]) -> None:
    """Accept the immutable legacy format and versioned analyst-note extension."""
    require(event.get("schema_version") in ("1.0.0", "1.1.0"), "FEEDBACK_SCHEMA_UNSUPPORTED")
    validate_record(
        event, "phase20_feedback_v1_1" if event["schema_version"] == "1.1.0" else "phase20_feedback"
    )
