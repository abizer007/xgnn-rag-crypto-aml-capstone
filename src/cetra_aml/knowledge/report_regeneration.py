"""Immutable report regeneration lineage; no provider execution or semantic repairs."""

from __future__ import annotations

import copy
from datetime import datetime
from pathlib import Path
from typing import Any

from cetra_aml.knowledge.grounded_generation import citations
from cetra_aml.knowledge.provenance import fingerprint, freeze_json, require
from cetra_aml.schema_validation import validate_record


def context_diff(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    """Compare all context fields, including removed/changed evidence and governance."""
    old = {p["evidence_id"]: p for p in before.get("RETRIEVED_EVIDENCE", [])}
    new = {p["evidence_id"]: p for p in after.get("RETRIEVED_EVIDENCE", [])}
    require(len(old) == len(before.get("RETRIEVED_EVIDENCE", [])), "DUPLICATE_EVIDENCE_ID")
    require(len(new) == len(after.get("RETRIEVED_EVIDENCE", [])), "DUPLICATE_EVIDENCE_ID")
    changed_fields = sorted(
        k for k in before.keys() | after.keys() if before.get(k) != after.get(k)
    )
    model_refs: set[str] = set()
    for key in changed_fields:
        if key == "RETRIEVED_EVIDENCE":
            continue
        for context in (before, after):
            value = context.get(key)
            if isinstance(value, dict) and isinstance(value.get("reference_id"), str):
                model_refs.add(value["reference_id"])
    return {
        "changed_evidence_ids": sorted(
            k for k in old.keys() | new.keys() if old.get(k) != new.get(k)
        ),
        "changed_model_references": sorted(model_refs),
        "changed_context_fields": changed_fields,
        "old_context_fingerprint": fingerprint(before),
        "new_context_fingerprint": fingerprint(after),
    }


def report_staleness(report_context_fingerprint: str, context: dict[str, Any]) -> str:
    """An old context fingerprint is never canonical for changed supporting context."""
    return (
        "CURRENT"
        if report_context_fingerprint == fingerprint(context)
        else "STALE_REPORT_EVIDENCE_CHANGED"
    )


def create_regeneration(
    parent_report: dict[str, Any],
    old_context: dict[str, Any],
    new_context: dict[str, Any],
    generated_report: dict[str, Any],
    *,
    policy: dict[str, Any],
    timestamp: str,
) -> dict[str, Any]:
    """Bind a supplied replacement to immutable originals and the exact new citation set.

    This function performs no generation. Callers must supply a separately validated
    replacement. Synthetic tests use deterministic report construction only.
    """
    parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    require(parsed.tzinfo is not None, "TIMESTAMP_REQUIRES_TIMEZONE")
    diff = context_diff(old_context, new_context)
    require(diff["old_context_fingerprint"] != diff["new_context_fingerprint"], "UNCHANGED_CONTEXT")
    require(parent_report["report_id"] != generated_report["report_id"], "REPORT_ID_REUSED")
    provenance = parent_report.get("provenance", {})
    require(
        provenance.get("context_fingerprint") == fingerprint(old_context), "PARENT_CONTEXT_MISMATCH"
    )
    require(
        generated_report.get("provenance", {}).get("context_fingerprint")
        == fingerprint(new_context),
        "REPLACEMENT_CONTEXT_MISMATCH",
    )
    evidence = {p["evidence_id"]: p for p in new_context.get("RETRIEVED_EVIDENCE", [])}
    content = generated_report.get("content", generated_report)
    ids = {eid for c in content.get("external_evidence_findings", []) for eid in c["evidence_ids"]}
    require(ids <= evidence.keys(), "STALE_OR_UNKNOWN_REGENERATED_CITATION")
    require(
        generated_report.get("citations") == citations(content, new_context),
        "REPLACEMENT_CITATIONS_NOT_REFRESHED",
    )
    refreshed = []
    for eid in sorted(ids):
        passage = evidence[eid]
        refreshed.append({"evidence_id": eid, "passage_fingerprint": fingerprint(passage)})
    record = {
        "schema_version": "1.0.0",
        "parent_report_id": parent_report["report_id"],
        "report_id": generated_report["report_id"],
        "parent_report_fingerprint": fingerprint(parent_report),
        "report_fingerprint": fingerprint(generated_report),
        "policy_fingerprint": fingerprint(policy),
        "policy_version": str(policy["schema_version"]),
        "timestamp": timestamp,
        "status": "STALE_REPORT_EVIDENCE_CHANGED",
        "citation_bindings": refreshed,
        **diff,
    }
    record["run_id"] = "phase18-regeneration-" + fingerprint(record)
    validate_record(record, "phase18_regeneration")
    return copy.deepcopy(record)


def preserve_regeneration(
    directory: Path,
    parent_report: dict[str, Any],
    replacement: dict[str, Any],
    lineage: dict[str, Any],
) -> None:
    """Persist content-addressed originals/replacements without overwriting prior artifacts."""
    validate_record(lineage, "phase18_regeneration")
    require(
        fingerprint(parent_report) == lineage["parent_report_fingerprint"], "PARENT_HASH_MISMATCH"
    )
    require(fingerprint(replacement) == lineage["report_fingerprint"], "REPORT_HASH_MISMATCH")
    freeze_json(directory / (fingerprint(parent_report) + ".report.json"), parent_report)
    freeze_json(directory / (fingerprint(replacement) + ".report.json"), replacement)
    freeze_json(directory / (fingerprint(lineage) + ".lineage.json"), lineage)
