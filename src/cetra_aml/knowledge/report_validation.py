"""Explicit Phase18 artifact allowlist and immutable engineering replay validation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import jsonschema  # type: ignore[import-untyped]

from cetra_aml.knowledge.provenance import ROOT, file_sha256, fingerprint, read, require
from cetra_aml.knowledge.report_run import EVIDENCE, POLICY, RESULTS, audit, policy
from cetra_aml.schema_validation import validate_record


def validate(
    root: Path = ROOT,
    *,
    real_local: bool = False,
    require_engineering_ready: bool = False,
    require_scientific_ready: bool = False,
) -> dict[str, Any]:
    """Check only allowlisted artifacts; scientific acceptance deliberately stays closed."""
    state = audit(root)
    evidence = read(root / EVIDENCE)
    schema = read(root / "src/cetra_aml/schemas/phase18_evaluation.schema.json")
    jsonschema.validate(evidence, schema)
    require(evidence["policy_fingerprint"] == policy(root)["policy_fingerprint"], "POLICY_BINDING")
    for relative, checksum in evidence["parent_bindings"].items():
        require(
            "phase17" in relative
            or "phase_17" in relative
            or "grounded_report_contract" in relative,
            "PARENT_ALLOWLIST",
        )
        require(file_sha256(root / relative) == checksum, "FROZEN_PARENT_CHANGED: " + relative)
    for relative, checksum in evidence["implementation_bindings"].items():
        require(
            relative.startswith(
                (
                    "src/cetra_aml/knowledge/report_",
                    "src/cetra_aml/schemas/phase18_",
                    "scripts/run_phase18",
                    "scripts/validate_phase18",
                    "tests/test_phase18",
                    "tests/fixtures/phase18/",
                    "knowledge_registry/phase18_",
                )
            ),
            "IMPLEMENTATION_ALLOWLIST",
        )
        require(file_sha256(root / relative) == checksum, "IMPLEMENTATION_CHANGED: " + relative)
    firewall = read(root / "evaluation_registry/phase18_firewall.yaml")
    require(all(value is False for value in firewall["checks"].values()), "FIREWALL_VIOLATION")
    require(
        evidence["real_reports"] == evidence["human_assessments"] == 0, "REAL_EVIDENCE_BOUNDARY"
    )
    require(all(v == 0 for v in evidence["compute"].values()), "MODEL_COMPUTE_BOUNDARY")
    require(all(t["status"] == "partial" for t in state["tasks"]), "TASK_STATUS_BOUNDARY")
    results = read(root / RESULTS)
    require(
        fingerprint(results) == evidence["fixture_results_fingerprint"], "FIXTURE_RESULTS_CHANGED"
    )
    require(
        results["safety"]["fixture_count"] == results["safety"]["passed"] == 40
        and results["safety"]["failed"] == 0,
        "FIXTURE_ACCEPTANCE_FAILED",
    )
    from cetra_aml.knowledge.report_claims import CLAIM_TYPES

    require(list(CLAIM_TYPES) == policy(root)["claim_taxonomy"], "CLAIM_TAXONOMY_CHANGED")
    from cetra_aml.knowledge.report_evaluation_fixtures import run_evaluation_fixtures
    from cetra_aml.knowledge.report_fixtures import run_fixtures

    require(run_fixtures() == results["safety"], "SAFETY_FIXTURE_REPLAY_MISMATCH")
    require(
        run_evaluation_fixtures() == results["evaluation"], "EVALUATION_FIXTURE_REPLAY_MISMATCH"
    )
    for path in (root / "evaluation_registry/phase18_runs").glob("*.json"):
        validate_record(read(path), "experiment_result")
    require(evidence["decision"] == "SAFETY-PATH-1", "ENGINEERING_NOT_READY")
    if require_scientific_ready:
        raise ValueError(
            "SCIENTIFIC_EVALUATION_PENDING: Phase16 human judgments, selected retriever, successful Phase17 reports, semantic support labels and blinded human assessment required"
        )
    return {
        "status": "ENGINEERING_READY",
        "decision": evidence["decision"],
        "scientific_status": "SCIENTIFIC_EVALUATION_PENDING",
        "real_local": real_local,
        "real_local_scope": "Fixture replay and parent hashes only; no judgments or real generation",
        "engineering_required": require_engineering_ready,
        "policy": POLICY,
        "state": state,
    }
