"""Allowlisted display transformations; no inference or source-file fallbacks."""

from __future__ import annotations

import json
import re
from typing import Any

from cetra_aml.dashboard.contracts import DashboardCaseView
from cetra_aml.integration.package import validate_package
from cetra_aml.knowledge.provenance import fingerprint, require
from cetra_aml.schema_validation import validate_record


def public_content(value: Any) -> Any:
    """Remove operational paths/secrets from display and export copies recursively."""
    if isinstance(value, dict):
        return {
            k: public_content(v)
            for k, v in value.items()
            if not any(
                s in k.lower()
                for s in ("path", "api_key", "secret", "password", "environment", "token")
            )
            and not re.search(r"[\\/]|^[a-zA-Z]:", k)
        }
    if isinstance(value, list):
        return [public_content(v) for v in value]
    if isinstance(value, str):
        return re.sub(r"(?:[A-Za-z]:[\\/]|\\\\)[^\s\"<>]+", "[LOCAL_PATH_REDACTED]", value)
    return value


def absent(reason: str) -> dict[str, Any]:
    """An absent display capability carries no replacement numeric value."""
    return {"status": "UNAVAILABLE_ARTIFACT_NOT_PERSISTED", "reason": reason, "value": None}


def build_view(package: dict[str, Any], sources: dict[str, Any] | None = None) -> DashboardCaseView:
    """Project validated saved content; each call validates, preventing stale-hash caching."""
    validate_package(package)
    c = package["content"]
    if c["report"]["value"] is not None:
        report = c["report"]["value"]
        validate_record(report, "phase17_investigation_report")
        require(
            report["report_hash"]
            == fingerprint({k: v for k, v in report.items() if k != "report_hash"}),
            "REPORT_HASH_MISMATCH",
        )
        require(
            report["content"]["case_id_hash"] == c["case_id"]
            and report["content"]["dataset"] == c["dataset"],
            "REPORT_CASE_BINDING",
        )
    p = c["prediction"]["value"] or {}
    g = c["governance"]["value"] or {}
    saved = g.get("saved_case", {})
    policy = g.get("saved_policy", {})
    risk = {
        k: saved.get(k)
        for k in (
            "base_score",
            "calibrated_probability",
            "confidence",
            "normalized_entropy",
            "alert",
            "alert_tier",
            "alert_budget_status",
            "abstain",
            "escalation_required",
            "reasons",
        )
    }
    risk.update(
        {
            "base_score": p.get("raw_score"),
            "model_id": p.get("model_id"),
            "task_id": p.get("task_id"),
            "calibration_id": p.get("calibration_id"),
            "calibration_method": g.get("calibration_method", "UNAVAILABLE_IN_PACKAGE"),
            "review_status": g.get("review_status", "UNAVAILABLE"),
            "frozen_threshold": policy.get("threshold"),
            "frozen_budget": policy.get("budget"),
        }
    )
    structure = c["structure"]["value"] or {}
    display: dict[str, Any] = {
        "risk": {
            "status": c["prediction"]["status"],
            "reason": c["prediction"]["reason"],
            "value": risk if p else None,
        },
        **{k: c[k] for k in ("explanation", "structure", "motifs", "report", "report_safety")},
        "graph": absent("GRAPH TOPOLOGY NOT MATERIALIZED IN INVESTIGATION PACKAGE"),
        "transactions": absent("TRANSACTION DETAIL NOT AVAILABLE IN THIS PACKAGE"),
        "timeline": absent("EVENT-LEVEL TIMESTAMPS NOT AVAILABLE IN THIS PACKAGE"),
        "limitations": c["limitations"],
        "pipeline": {
            key: {"status": c[key]["status"], "reason": c[key]["reason"]}
            for key in (
                "prediction",
                "governance",
                "explanation",
                "query_alignment",
                "retrieval",
                "investigation_context",
                "report",
                "report_safety",
            )
        },
        "provenance": {
            "integration_status": c["integration_status"],
            "integration_config_fingerprint": c["provenance"]["integration_config_fingerprint"],
            "input_fingerprint": c["input_fingerprint"],
            "package_schema_version": package["schema_version"],
            "retrieval_status": (c["retrieval"]["value"] or {}).get(
                "selection_status", "PROVISIONAL_PENDING_PHASE16"
            ),
            "retrieval_method": (c["retrieval"]["value"] or {}).get("method", "UNAVAILABLE"),
            "phase15_snapshot": (c["retrieval"]["value"] or {}).get(
                "parent_fingerprint", "UNAVAILABLE"
            ),
            "model_id": p.get("model_id"),
            "calibration_id": p.get("calibration_id"),
            "phase18_policy_version": "UNAVAILABLE_IN_PACKAGE",
        },
        "evidence": [],
    }
    # Only the explicitly versioned fixture display contract materializes extra UI views.
    # Real packages remain at their existing capability boundary.
    payload = (
        structure.get("content", {}).get("dashboard_display")
        if isinstance(structure.get("content"), dict)
        else None
    )
    if payload and c["fixture_only"]:
        from cetra_aml.dashboard.visuals import validate_display

        validate_display(payload)
        for key in ("graph", "transactions", "timeline"):
            display[key] = {"status": "SUPPORTED", "reason": None, "value": payload[key]}
    context = (c["investigation_context"]["value"] or {}).get("context", {})
    references = {
        item.get("chunk_id"): item.get("evidence_id")
        for item in context.get("RETRIEVED_EVIDENCE", [])
    }
    for passage in (c["retrieval"]["value"] or {}).get("passages", []):
        metadata = passage.get("metadata", {})
        registered = (sources or {}).get(passage.get("source_id"), {})
        if registered:
            require(
                registered["raw_sha256"] == passage["source_sha256"], "SOURCE_IDENTITY_CHECKSUM"
            )
        display["evidence"].append(
            {
                **{
                    k: metadata.get(k, "UNKNOWN")
                    for k in (
                        "authority",
                        "publication_date",
                        "jurisdiction",
                        "currentness",
                        "procedural_status",
                    )
                },
                **{
                    k: passage.get(k, "UNAVAILABLE")
                    for k in (
                        "route",
                        "source_id",
                        "source_sha256",
                        "chunk_id",
                        "pdf_pages",
                        "text",
                    )
                },
                "source_title": passage.get(
                    "source_title",
                    metadata.get(
                        "title", registered.get("canonical_title", "UNAVAILABLE_IN_PACKAGE")
                    ),
                ),
                "section": passage.get("section", "UNAVAILABLE"),
                "reference_id": passage.get(
                    "reference_id",
                    references.get(passage.get("chunk_id")) or "NOT_PACKED_IN_CONTEXT",
                ),
                "rights_status": registered.get("licensing_status", "UNAVAILABLE_IN_PACKAGE"),
                "rank": passage.get("origin", {}).get("value", {}).get("rank"),
                "citation_lineage": "SAVED_SOURCE_REFERENCE — SEMANTIC SUPPORT NOT ASSESSED",
            }
        )
    return DashboardCaseView(
        package["package_id"],
        package["content_hash"],
        c["case_id"],
        c["dataset"],
        c["target_unit"],
        c["pipeline_status"],
        c["fixture_only"],
        json.dumps(public_content(display), sort_keys=True, ensure_ascii=False),
    )


def filter_cases(
    views: list[DashboardCaseView],
    dataset: str = "All",
    search: str = "",
    governance: str = "All",
    pipeline: str = "All",
    capability: str = "All",
) -> list[DashboardCaseView]:
    """Sort by dataset and pseudonymous ID, never by heterogeneous probabilities."""
    aliases = case_aliases(views)
    return sorted(
        (
            v
            for v in views
            if (dataset == "All" or v.dataset == dataset)
            and search.lower() in (v.case_id + " " + v.dataset + " " + aliases[v.case_id]).lower()
            and (pipeline == "All" or v.pipeline_status == pipeline)
            and (
                governance == "All"
                or (v.capability("risk").value or {}).get("alert_tier", "UNAVAILABLE") == governance
            )
            and (capability == "All" or v.capability(capability).status == "SUPPORTED")
        ),
        key=lambda v: (v.dataset, v.case_id),
    )


def case_aliases(views: list[DashboardCaseView]) -> dict[str, str]:
    """Assign stable presentation aliases before filtering; canonical IDs remain intact."""
    prefixes = {"ethereum": "ETH", "elliptic2": "BTC", "amlsim": "SIM"}
    counts: dict[str, int] = {}
    aliases = {}
    for view in sorted(views, key=lambda v: (v.dataset, v.case_id)):
        counts[view.dataset] = counts.get(view.dataset, 0) + 1
        aliases[view.case_id] = f"{prefixes[view.dataset]}-{counts[view.dataset]:02d}"
    return aliases
