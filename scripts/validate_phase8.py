"""Offline validation for Phase 8 CETRA-RARE contracts and frozen evidence."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import torch
import yaml

from cetra_aml import __version__
from cetra_aml.data.integrity import sha256_file, stable_sha256
from cetra_aml.data.local import project_root
from cetra_aml.evaluation.phase8 import PHASE8_METHODS
from cetra_aml.losses.rare_event import cetra_rare_transaction_loss, training_class_weights
from cetra_aml.schema_validation import validate_record

SPLITS = {"amlsim_stratified_random_v1", "amlsim_temporal_v1"}
RETENTIONS = {1.0, 0.5, 0.25, 0.1, 0.05}
SCARCITY_METHODS = {"unweighted_head", "strongest_standard_head", "cetra_rare_head"}


def _validate_configs(root: Path, evidence: dict[str, Any]) -> None:
    directory = root / "configs" / "models" / "phase8"
    expected = {
        "models.yaml",
        "smoke.yaml",
        "development.yaml",
        "canonical.yaml",
        "scarcity.yaml",
        "synthesis.yaml",
        "realism.yaml",
        "unified_benchmark.yaml",
        "frozen_methods.yaml",
        "frozen_scarcity.yaml",
    }
    if not expected <= {path.name for path in directory.glob("*.yaml")}:
        raise ValueError("Phase 8 configuration set is incomplete")
    models = yaml.safe_load((directory / "models.yaml").read_text(encoding="utf-8"))
    if set(models["methods"]) != set(PHASE8_METHODS):
        raise ValueError("Phase 8 method configuration does not cover the registered API")
    if (
        models["backbone"]["phase7_fingerprint"]
        != "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9"
        or models["common"]["threshold"] != 0.5
        or models["common"]["test_metrics_available_during_selection"] is not False
    ):
        raise ValueError("Phase 8 changed the frozen backbone, threshold, or firewall")
    frozen = yaml.safe_load((directory / "frozen_methods.yaml").read_text(encoding="utf-8"))
    if (
        frozen["status"] != "CANONICAL_TEST_EXECUTED"
        or frozen["test_accessed_before_freeze"] is not False
        or len(frozen["methods"]) != 10
    ):
        raise ValueError("Phase 8 frozen method registry is incomplete")
    for method in frozen["methods"]:
        if (
            stable_sha256(method["model_configuration"])
            != method["model_configuration_fingerprint"]
            or method["canonical_test_evaluation_count"] != 2
        ):
            raise ValueError(f"frozen configuration mismatch: {method['method_name']}")
    if {
        (item["method_name"], item["frozen_config_id"])
        for item in evidence["frozen_configurations"]
    } != {(item["method_name"], item["frozen_config_id"]) for item in frozen["methods"]}:
        raise ValueError("compact evidence and frozen methods disagree")


def _validate_firewalls(root: Path) -> None:
    firewall = yaml.safe_load(
        (root / "evaluation_registry" / "phase8_test_firewall.yaml").read_text(encoding="utf-8")
    )
    entries = firewall["canonical_test_evaluations"]
    if (
        firewall["status"] != "CANONICAL_TEST_EXECUTED"
        or firewall["test_accessed_before_freeze"] is not False
        or len(entries) != 20
        or firewall["invalidated_tests"]
        or any(item["status"] != "EXECUTED_ONCE" for item in entries)
    ):
        raise ValueError("Phase 8 main test firewall is invalid")
    if len({(item["method_name"], item["split_id"]) for item in entries}) != 20:
        raise ValueError("Phase 8 main firewall contains a duplicate method/split")
    scarcity = yaml.safe_load(
        (root / "evaluation_registry" / "phase8_scarcity_firewall.yaml").read_text(encoding="utf-8")
    )
    scarcity_entries = scarcity["canonical_test_evaluations"]
    if (
        len(scarcity_entries) != 30
        or scarcity["invalidated_tests"]
        or any(item["status"] != "EXECUTED_ONCE" for item in scarcity_entries)
    ):
        raise ValueError("Phase 8 scarcity firewall is invalid")
    matrix = {
        (item["method_name"], float(item["retention"]), item["split_id"])
        for item in scarcity_entries
    }
    expected = {
        (method, retention, split)
        for method in SCARCITY_METHODS
        for retention in RETENTIONS
        for split in SPLITS
    }
    if matrix != expected:
        raise ValueError("Phase 8 scarcity firewall matrix is incomplete")


def _validate_registries(root: Path, evidence: dict[str, Any]) -> None:
    for path, schema in (
        ("research_hypotheses_phase8.yaml", "research_hypothesis_phase8"),
        ("research_claims_phase8.yaml", "research_claims_phase8"),
        ("candidate_novelty_phase8.yaml", "candidate_novelty_phase8"),
    ):
        record = yaml.safe_load((root / "evaluation_registry" / path).read_text(encoding="utf-8"))
        validate_record(record, schema)
        if "PROVEN" in str(record):
            raise ValueError(f"Phase 8 registry contains a prohibited proof claim: {path}")
    novelty = yaml.safe_load(
        (root / "evaluation_registry" / "candidate_novelty_phase8.yaml").read_text(encoding="utf-8")
    )
    if novelty["global_novelty_claim"] or not novelty["literature_audit_still_required"]:
        raise ValueError("CETRA-RARE novelty limitations are not preserved")
    if any(item["evidence_experiment"] is None for item in novelty["in_house_components"]):
        raise ValueError("CETRA-RARE components lack canonical evidence")
    failure = yaml.safe_load(
        (root / "evaluation_registry" / "phase8_failure_cases.yaml").read_text(encoding="utf-8")
    )
    if failure["status"] != "CANONICAL_EVIDENCE_FROZEN" or len(failure["records"]) != 20:
        raise ValueError("Phase 8 failure registry is incomplete")
    if len(evidence["hypothesis_findings"]) != 8:
        raise ValueError("Phase 8 hypotheses are incomplete")


def _validate_external_evidence(root: Path, evidence: dict[str, Any]) -> None:
    synthesis = evidence["synthesis"]
    realism = evidence["realism"]
    scarcity = evidence["scarcity"]
    validate_record(synthesis, "phase8_synthesis_evidence")
    validate_record(realism, "phase8_realism_evidence")
    validate_record(scarcity, "phase8_scarcity_evidence")
    if (
        synthesis["real_llm_execution"]["real_llm_execution_status"]
        != "EXECUTION_BLOCKED_NO_PROVIDER"
        or synthesis["credentials_recorded"]
        or synthesis["fixture_scenario_count"] != 10
        or synthesis["canonical_synthetic_benchmark_available"]
    ):
        raise ValueError("Phase 8 synthesis status is overstated or incomplete")
    contamination = realism["contamination"]
    if (
        contamination["status"] != "PASS"
        or contamination["synthetic_count"] != 10
        or contamination["exact_graph_fingerprint_matches"] != 0
        or contamination["near_validation_test_rejection_count"] != 0
        or realism["real_llm_training_admission"]
    ):
        raise ValueError("Phase 8 fixture contamination evidence is invalid")
    if len(scarcity["results"]) != 30 or {
        (item["method_name"], float(item["retention"]), item["split_id"])
        for item in scarcity["results"]
    } != {
        (method, retention, split)
        for method in SCARCITY_METHODS
        for retention in RETENTIONS
        for split in SPLITS
    }:
        raise ValueError("Phase 8 scarcity evidence matrix is incomplete")
    if any(
        not item["validation_unchanged"]
        or not item["test_unchanged"]
        or not item["graph_context_retained"]
        for item in scarcity["results"]
    ):
        raise ValueError("Phase 8 scarcity changed evaluation data or graph context")


def _validate_loss_smoke() -> None:
    logits = torch.tensor([-20.0, -1.0, 1.0, 20.0], requires_grad=True)
    labels = torch.tensor([0.0, 1.0, 0.0, 1.0])
    structure = torch.zeros((4, 5))
    weights = training_class_weights(labels, strategy="effective_number", beta=0.9999)
    losses, audit = cetra_rare_transaction_loss(
        logits,
        labels,
        structure,
        weights,
        split="train",
        alpha_positive=0.9,
        alpha_negative=0.1,
        gamma_positive=1.0,
        gamma_negative=4.0,
        lambda_ranking=1.0,
        ranking_temperature=1.0,
        maximum_pairs=4,
        hard_fraction=0.5,
        seed=42,
    )
    loss = losses["total"]
    loss.backward()
    if not torch.isfinite(loss) or logits.grad is None or not torch.isfinite(logits.grad).all():
        raise ValueError("CETRA-RARE loss failed finite-gradient validation")
    if len(audit.positive_indices) > 4 or audit.random_count < 1:
        raise ValueError("CETRA-RARE bounded mixed negative selection failed")


def main() -> int:
    """Validate tracked Phase 8 evidence without network or external providers."""
    root = project_root()
    evidence_path = root / "evaluation_registry" / "phase8_evidence.json"
    evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
    validate_record(evidence, "phase8_evidence")
    figures = json.loads(
        (root / "evaluation_registry" / "phase8_figure_data.json").read_text(encoding="utf-8")
    )
    validate_record(figures, "phase8_figure_data")
    if __version__ != "0.8.0":
        raise ValueError("package version does not identify Phase 8")
    runs = evidence["canonical_runs"]
    if len(runs) != 20 or {(run["method_name"], run["split_id"]) for run in runs} != {
        (method, split) for method in PHASE8_METHODS for split in SPLITS
    }:
        raise ValueError("canonical Phase 8 benchmark matrix is incomplete")
    for run in runs:
        source = root / run["source_record"]
        if not source.is_file() or sha256_file(source) != run["source_record_sha256"]:
            raise ValueError(f"canonical source record checksum mismatch: {source}")
    temporal = next(
        run
        for run in runs
        if run["method_name"] == "cetra_rare" and run["split_id"] == "amlsim_temporal_v1"
    )
    metrics = temporal["test_metrics"]
    if (
        metrics["illicit_pr_auc"] != 0.48997803942242024
        or metrics["illicit_f1"] != 0.0
        or metrics["positive_prediction_count"] != 0
    ):
        raise ValueError("canonical temporal CETRA-RARE endpoint changed")
    reference = evidence["frozen_phase7_references"]["amlsim_temporal_v1"]
    if (
        reference["configuration_fingerprint"]
        != "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9"
        or reference["test_metrics"]["illicit_pr_auc"] != 0.333865428138755
    ):
        raise ValueError("frozen Phase 7 comparison changed")
    if evidence["primary_effect"]["decision_collapse_resolved"]:
        raise ValueError("Phase 8 evidence falsely claims threshold collapse was resolved")
    if len(evidence["development_trials"]) != 32 or any(
        trial["test_accessed"] is not False for trial in evidence["development_trials"]
    ):
        raise ValueError("Phase 8 development firewall evidence is invalid")
    _validate_configs(root, evidence)
    _validate_firewalls(root)
    _validate_registries(root, evidence)
    _validate_external_evidence(root, evidence)
    _validate_loss_smoke()
    ledger = yaml.safe_load(
        (root / "planning" / "master_work_breakdown.yaml").read_text(encoding="utf-8")
    )
    tasks = {task["id"]: task for task in ledger["tasks"]}
    for identifier in ("P034", "P035", "P036", "P037", "P038", "P039", "P040", "P041", "P042"):
        if tasks[identifier]["status"] != "complete" or not tasks[identifier]["artifacts"]:
            raise ValueError(f"{identifier} is not complete with artifact evidence")
    report = (root / "docs" / "phase_8_report.md").read_text(encoding="utf-8")
    architecture = (root / "docs" / "cetra_rare_architecture.md").read_text(encoding="utf-8")
    for token in (
        "P034-P042",
        "0.489978",
        "0.333865",
        "EXECUTION_BLOCKED_NO_PROVIDER",
        "decision collapse remains unresolved",
        "Phase 9 readiness",
    ):
        if token not in report:
            raise ValueError(f"Phase 8 report missing required token: {token}")
    for token in ("L_{RARE}", "softplus", "structure-aware", "training only", "0.5"):
        if token not in architecture:
            raise ValueError(f"CETRA-RARE architecture document missing token: {token}")
    print(
        "Phase 8 validation passed: 10 frozen methods, 32 test-free development trials, "
        "20 one-shot canonical runs, 30 scarcity cells, 10 audited fixtures, P034-P042 complete."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
