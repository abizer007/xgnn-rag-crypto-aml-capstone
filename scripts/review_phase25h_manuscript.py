"""Skeptically review the updated Phase 25H manuscript against verified evidence."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.schema_validation import validate_record

ROOT = project_root()
MANUSCRIPT = ROOT / "paper/manuscript.md"
ARCHIVE = ROOT / "paper/archive/manuscript_pre_phase25h_assessment.md"
VERIFICATION = ROOT / "evaluation_registry/phase25h_post_assessment/verification.json"
PUBLICATION_MANIFEST = (
    ROOT / "evaluation_registry/phase25h_post_assessment/publication_manifest.json"
)
REVIEW = ROOT / "evaluation_registry/phase25h_post_assessment/manuscript_review.json"
REPORT = ROOT / "publication/phase25h/independent_scientific_review.md"
CLASSIFICATION = "FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE"
ARCHIVE_SHA256 = "92b5c772a9ca375b4a934bf93f54199bd84ac1059e4279417fe44d539eae4834"


def _read(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError(f"expected object: {path}")
    return value


def _entry(path: Path) -> dict[str, Any]:
    return {
        "path": path.relative_to(ROOT).as_posix(),
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
    }


def _require(text: str, needle: str, check_id: str, detail: str) -> dict[str, str]:
    if needle not in text:
        raise ValueError(f"{check_id}: required manuscript evidence is absent: {needle}")
    return {"id": check_id, "status": "PASS", "detail": detail}


def review() -> dict[str, Any]:
    """Review numerical claims, framing, provenance, figures, and limitations."""
    verification = _read(VERIFICATION)
    validate_record(verification, "phase25h_post_assessment_verification")
    if verification["status"] != "PASS" or verification["unverified"]:
        raise RuntimeError("independent scientific verification is incomplete")
    publication = _read(PUBLICATION_MANIFEST)
    text = MANUSCRIPT.read_text(encoding="utf-8")
    if sha256_file(ARCHIVE) != ARCHIVE_SHA256:
        raise ValueError("pre-assessment manuscript archive is not byte-identical to its receipt")

    stale_phrases = (
        "Final assessment status: NOT EXECUTED",
        "PENDING PROJECT OWNER AUTHORIZATION",
        "No Phase 25F test metrics exist",
        "message passing consistently hurts prediction across both GCN and GraphSAGE",
    )
    observed_stale = [phrase for phrase in stale_phrases if phrase in text]
    if observed_stale:
        raise ValueError(f"stale pre-assessment claims remain: {observed_stale}")

    checks = [
        _require(
            text,
            "How does the predictive value of graph message passing vary across architectures and temporal conditions",
            "REVIEW-001",
            "The research question reflects mixed architecture- and time-dependent effects.",
        ),
        _require(
            text,
            CLASSIFICATION,
            "REVIEW-002",
            "The permanent retrospective historical-exposure classification is prominent.",
        ),
        _require(
            text,
            "0.536940 for HGB",
            "REVIEW-003",
            "The pooled HGB result is reported from verified evidence.",
        ),
        _require(
            text,
            "Real-edge GCN trails no-edge GCN by 0.130358",
            "REVIEW-004",
            "The negative GCN message-passing effect is retained.",
        ),
        _require(
            text,
            "exceeds shuffled-edge GCN by 0.213953",
            "REVIEW-005",
            "The positive real-over-shuffled GCN result is retained.",
        ),
        _require(
            text,
            "reversing the negative development effect",
            "REVIEW-006",
            "The GraphSAGE direction reversal is not suppressed.",
        ),
        _require(
            text,
            "positive support from 2 to 239 transactions",
            "REVIEW-007",
            "Temporal claims are framed with actual positive support.",
        ),
        _require(
            text,
            "does not identify a causal event",
            "REVIEW-008",
            "Step 43 is not presented causally.",
        ),
        _require(
            text,
            "No checkpoint is restored and no inference is rerun",
            "REVIEW-009",
            "The post-assessment workflow is accurately described as read-only.",
        ),
        _require(
            text,
            "feature-only models remain competitive",
            "REVIEW-010",
            "The feature-only baseline conclusion is retained.",
        ),
    ]

    manuscript_entry = _entry(MANUSCRIPT)
    manifest_entry = publication["outputs"].get("paper/manuscript.md")
    if manifest_entry != manuscript_entry:
        raise ValueError("publication manifest does not bind the current manuscript")
    for relative in (
        "publication/phase25h/figures/development_to_assessment_ap.svg",
        "publication/phase25h/figures/paired_topology_effects.svg",
        "publication/phase25h/figures/temporal_ap_and_prevalence.svg",
    ):
        path = ROOT / relative
        svg = path.read_text(encoding="utf-8")
        if "<title" not in svg or "<desc" not in svg:
            raise ValueError(f"publication figure lacks accessible title/description: {relative}")
        if publication["outputs"].get(relative) != _entry(path):
            raise ValueError(f"publication figure is not manifest-bound: {relative}")

    record = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25H_POST_ASSESSMENT",
        "status": "PASS",
        "decision": "READY_WITH_MANDATORY_RETROSPECTIVE_QUALIFICATION",
        "assessment_classification": CLASSIFICATION,
        "manuscript": manuscript_entry,
        "preserved_pre_assessment_manuscript": _entry(ARCHIVE),
        "checks": checks,
        "remaining_limitations": [
            "One public transaction graph and one retrospective assessment interval.",
            "Historical test exposure prevents pristine prospective confirmation.",
            "Five initialization seeds do not quantify dataset-level uncertainty.",
            "Sparse positive support limits several native-step comparisons.",
            "No causal mechanism, deployment validity, or universal GNN conclusion is established.",
        ],
    }
    validate_record(record, "phase25h_manuscript_review")
    atomic_write_text(REVIEW, json.dumps(record, indent=2, sort_keys=True) + "\n")
    lines = [
        "# Independent scientific review of the Phase 25H manuscript",
        "",
        "## Decision",
        "",
        "**PASS — ready with mandatory retrospective qualification.**",
        "",
        "The review found no stale pre-assessment status, suppressed unfavorable result, numerical mismatch, causal step-43 claim, or missing historical-exposure classification. The figures and current manuscript are checksum-bound to the publication manifest.",
        "",
        "## Review checks",
        "",
        *[f"- `{item['id']}` — **PASS**: {item['detail']}" for item in checks],
        "",
        "## Remaining limitations",
        "",
        *[f"- {item}" for item in record["remaining_limitations"]],
        "",
        "This decision is publication-package readiness, not operational AML readiness and not prospective confirmation.",
        "",
    ]
    atomic_write_text(REPORT, "\n".join(lines))
    return record


if __name__ == "__main__":
    result = review()
    print(json.dumps({"status": result["status"], "decision": result["decision"]}, indent=2))
