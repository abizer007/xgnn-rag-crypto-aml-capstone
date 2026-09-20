"""Deterministic P122-P126 engineering fixtures, containing no real measurements."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from cetra_aml.knowledge.grounded_context import text_hash
from cetra_aml.knowledge.grounded_fixtures import FakeProvider, fixture_context
from cetra_aml.knowledge.grounded_generation import citations, output_schema
from cetra_aml.knowledge.provenance import fingerprint, require
from cetra_aml.knowledge.report_blinding import (
    DIMENSIONS,
    build_blinded_package,
    ingest_synthetic_assessments,
    ingest_synthetic_support,
)
from cetra_aml.knowledge.report_claims import ClaimRecord
from cetra_aml.knowledge.report_comparison import build_comparison_matrix, render_model_only
from cetra_aml.knowledge.report_metrics import compute_report_metrics
from cetra_aml.knowledge.report_regeneration import (
    create_regeneration,
    preserve_regeneration,
    report_staleness,
)


def fixture_report(context: dict[str, Any]) -> dict[str, Any]:
    """Call only a deterministic fake provider and bind its output to exact context."""
    response = FakeProvider().generate_structured(context, output_schema())
    content = json.loads(response.text)
    return {
        "report_id": "synthetic-" + fingerprint(context),
        "content": content,
        "provenance": {"context_fingerprint": fingerprint(context)},
        "citations": citations(content, context),
        "assessment_citations": [
            {"evidence_id": p["evidence_id"], "text": p["text"]}
            for p in context["RETRIEVED_EVIDENCE"]
        ],
    }


def run_evaluation_fixtures() -> dict[str, Any]:
    """Exercise hand-calculated metrics, fake regeneration, ingestion and isolation."""
    context = fixture_context()

    def claim(cid: str, refs: tuple[str, ...] = ("E1",)) -> ClaimRecord:
        return ClaimRecord(
            cid,
            "external_evidence_findings",
            "Synthetic external claim.",
            "EXTERNAL_EVIDENCE_SUMMARY",
            refs,
            refs,
        )

    specs = [
        ("perfect", [claim("a")], {"a": "SUPPORTED"}, 1.0, 1.0, 0.0),
        (
            "high_precision_low_coverage",
            [claim("a"), claim("b", ())],
            {"a": "SUPPORTED", "b": "NOT_SUPPORTED"},
            1.0,
            0.5,
            0.5,
        ),
        (
            "low_precision_high_coverage",
            [claim("a"), claim("b")],
            {"a": "SUPPORTED", "b": "NOT_SUPPORTED"},
            0.5,
            1.0,
            0.5,
        ),
        ("zero_citations", [claim("a", ())], {"a": "NOT_SUPPORTED"}, None, 0.0, 1.0),
        ("all_unsupported", [claim("a", ("E99",))], {"a": "SUPPORTED"}, 0.0, 0.0, 1.0),
    ]
    metrics = {}
    for name, claims, labels, precision, coverage, unsupported in specs:
        result = compute_report_metrics(claims, context, labels)
        require(result["citation_precision"]["value"] == precision, "FIXTURE_PRECISION_FAILED")
        require(result["citation_coverage"]["value"] == coverage, "FIXTURE_COVERAGE_FAILED")
        require(
            result["unsupported_claim_rate"]["value"] == unsupported, "FIXTURE_UNSUPPORTED_FAILED"
        )
        metrics[name] = result
    missing = compute_report_metrics([claim("a")], context)
    require(
        missing["citation_precision"]["status"] == "NOT_AVAILABLE", "SEMANTIC_FAIL_CLOSED_FAILED"
    )
    metrics["missing_semantic_labels"] = missing
    separated = compute_report_metrics(
        [claim("p"), claim("c"), claim("u")],
        context,
        {"p": "PARTIALLY_SUPPORTED", "c": "CONTRADICTED", "u": "CANNOT_JUDGE"},
    )
    for field in ("partially_supported_rate", "contradicted_claim_rate", "unverifiable_claim_rate"):
        require(separated[field]["value"] == 1 / 3, "SUPPORT_STATE_SEPARATION_FAILED")
    metrics["separated_support_states"] = separated
    old = copy.deepcopy(context)
    for eid in ("E2", "E3"):
        passage = copy.deepcopy(old["RETRIEVED_EVIDENCE"][0])
        passage["evidence_id"] = eid
        old["RETRIEVED_EVIDENCE"].append(passage)
    parent = fixture_report(old)
    new = copy.deepcopy(old)
    new["RETRIEVED_EVIDENCE"] = [p for p in new["RETRIEVED_EVIDENCE"] if p["evidence_id"] != "E2"]
    new["RETRIEVED_EVIDENCE"][1]["text"] = "Replacement fictional engineering passage."
    new["RETRIEVED_EVIDENCE"][1]["text_sha256"] = text_hash(new["RETRIEVED_EVIDENCE"][1]["text"])
    new["RETRIEVED_EVIDENCE"][0]["metadata"]["currentness"] = "CURRENT"
    new["GOVERNANCE"]["value"]["confidence"] = 0.2
    replacement = fixture_report(new)
    lineage = create_regeneration(
        parent,
        old,
        new,
        replacement,
        policy={"schema_version": "1.0.0"},
        timestamp="2026-09-09T00:00:00Z",
    )
    require(lineage["changed_evidence_ids"] == ["E1", "E2", "E3"], "EVIDENCE_DIFF_FAILED")
    require("M2" in lineage["changed_model_references"], "GOVERNANCE_DIFF_FAILED")
    require(
        report_staleness(fingerprint(old), new) == "STALE_REPORT_EVIDENCE_CHANGED",
        "INVALIDATION_FAILED",
    )
    with TemporaryDirectory(prefix="phase18-fixture-") as folder:
        directory = Path(folder)
        preserve_regeneration(directory, parent, replacement, lineage)
        original_bytes = {p.name: p.read_bytes() for p in directory.iterdir()}
        preserve_regeneration(directory, parent, replacement, lineage)
        require(
            original_bytes == {p.name: p.read_bytes() for p in directory.iterdir()},
            "PRESERVATION_FAILED",
        )
    package, sealed = build_blinded_package(
        "Fictional case for engineering tests.",
        [parent, replacement],
        identity_tokens=["fictional-model", "fake_fixture"],
        seed=18,
    )
    assessments = [
        {
            "schema_version": "1.0.0",
            "scope": "SYNTHETIC_TEST_ONLY",
            "package_fingerprint": fingerprint(package),
            "report_label": r["label"],
            "assessor_id": assessor,
            "scores": {d: 3 for d in DIMENSIONS},
            "comment": "Synthetic test row; no human assessment.",
        }
        for r in package["reports"]
        for assessor in ("fixture-a", "fixture-b")
    ]
    ingested = ingest_synthetic_assessments(assessments, package)
    support = ingest_synthetic_support(
        [
            {
                "schema_version": "1.0.0",
                "scope": "SYNTHETIC_TEST_ONLY",
                "report_fingerprint": fingerprint(parent),
                "claim_id": "C1",
                "assessor_id": "fixture-a",
                "label": "SUPPORTED",
                "rationale": "Hand-authored synthetic oracle.",
            }
        ],
        report_fingerprint=fingerprint(parent),
        claim_ids={"C1"},
    )
    comparison = build_comparison_matrix(
        context, output_schema_id="phase17_investigation_report", max_output_tokens=2048
    )
    require(
        [bool(r["context"]["RETRIEVED_EVIDENCE"]) for r in comparison["conditions"]]
        == [False, False, True],
        "COMPARISON_ISOLATION_FAILED",
    )
    model_only = render_model_only(context, max_output_tokens=2048)
    return {
        "schema_version": "1.0.0",
        "scope": "SYNTHETIC_TEST_ONLY",
        "status": "FIXTURE_ONLY_METRIC_VALIDATION",
        "metrics": metrics,
        "regeneration": lineage,
        "original_preserved": True,
        "blinded_package": package,
        "sealed_mapping": sealed,
        "synthetic_assessment_rows_ingested": len(ingested),
        "synthetic_support_labels": support,
        "comparison": comparison,
        "model_only_fixture_content": model_only,
        "real_human_assessments": 0,
        "real_report_measurements": "NOT_AVAILABLE",
        "real_model_calls": 0,
    }
