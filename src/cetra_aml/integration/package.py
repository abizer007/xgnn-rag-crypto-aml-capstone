"""Authoritative deterministic package validation, separate from runtime envelopes."""

from __future__ import annotations

from typing import Any

from cetra_aml.integration.contracts import PROVISIONAL
from cetra_aml.knowledge.provenance import fingerprint, require
from cetra_aml.schema_validation import validate_record


def validate_package(package: dict[str, Any], expected_input: str | None = None) -> None:
    """Enforce schema, content digest, blocked-stage semantics and blinding."""
    validate_record(package, "phase19_investigation_package")
    content = package["content"]
    require(package["content_hash"] == fingerprint(content), "PACKAGE_HASH_MISMATCH")
    require(package["package_id"] == "p19-" + package["content_hash"][:24], "PACKAGE_ID_MISMATCH")
    if expected_input is not None:
        require(content["input_fingerprint"] == expected_input, "STALE_PACKAGE_INPUT")
    if content["dataset"] == "amlsim":
        require(
            content["prediction"]["value"] is None and content["governance"]["value"] is None,
            "AMLSIM_SCORE_SUBSTITUTION",
        )
    if content["report"]["value"] is None:
        require(
            content["report_safety"]["reason"] == "NOT_APPLICABLE_NO_REPORT", "FALSE_SAFETY_PASS"
        )
    forbidden = {
        "ground_truth",
        "source_label",
        "true_label",
        "fraud_label",
        "illicit_label",
        "prediction_correctness",
        "relevance_label",
        "tp",
        "fp",
        "tn",
        "fn",
        "qrels",
    }

    def scan(value: Any) -> None:
        if isinstance(value, dict):
            require(
                not (set(str(k).lower() for k in value) & forbidden), "INVESTIGATOR_LABEL_LEAKAGE"
            )
            for child in value.values():
                scan(child)
        elif isinstance(value, list):
            for child in value:
                scan(child)

    scan(content)


def make_package(
    case: dict[str, Any], values: dict[str, Any], source: Any, input_hash: str
) -> dict[str, Any]:
    """Compose inference evidence; timestamps/profiles remain in separate run artifacts."""
    context = values["investigation_context"]["value"]["context"]
    content = {
        "schema_version": "1.0.0",
        "case_id": case["case_id"],
        "dataset": case["dataset"],
        "target_unit": context["CASE"]["value"]["target_unit"],
        "pipeline_status": "PARTIAL_PROVIDER_BLOCKED"
        if values["report"]["value"] is None
        else "COMPLETE_WITH_UNAVAILABLE_OPTIONAL_CAPABILITIES",
        "integration_status": PROVISIONAL,
        "fixture_only": source.fixture,
        "input_fingerprint": input_hash,
        **{
            k: values[k]
            for k in (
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
        "structure": values["explanation"]["value"]["structure"],
        "motifs": values["explanation"]["value"]["motifs"],
        "citations": values["report"]["value"]["citations"] if values["report"]["value"] else None,
        "limitations": context["LIMITATIONS"]["value"]
        + ["REAL_REPORTS_ZERO", "REAL_TIME_NOT_ESTABLISHED"]
        if not source.fixture
        else ["FIXTURE_ONLY"],
        "provenance": {
            "parent_bindings": source.config.get("parent_bindings", {}),
            "case_source_bindings": source.case_bindings(case)
            if hasattr(source, "case_bindings")
            else getattr(source, "source_bindings", {}),
            "integration_config_fingerprint": fingerprint(source.config),
        },
        "runtime": {"authority": "SEPARATE_PIPELINE_RUN_ENVELOPE"},
        "audit": {"authority": "APPEND_ONLY_HASH_CHAIN"},
    }
    digest = fingerprint(content)
    package = {
        "schema_version": "1.0.0",
        "package_id": "p19-" + digest[:24],
        "content_hash": digest,
        "content": content,
    }
    validate_package(package, input_hash)
    return package
