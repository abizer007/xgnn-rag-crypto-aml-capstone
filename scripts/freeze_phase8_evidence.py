"""Freeze compact Phase 8 evidence and synchronize research registries."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

import yaml

from cetra_aml.data.integrity import sha256_file
from cetra_aml.data.local import atomic_write_text, project_root
from cetra_aml.evaluation.phase8 import PHASE8_METHODS
from cetra_aml.schema_validation import validate_record

SPLITS = ("amlsim_stratified_random_v1", "amlsim_temporal_v1")


def _canonical_records(root: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for path in sorted((root / "experiments" / "registry").glob("phase8-canonical-*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        validate_record(record, "phase8_experiment")
        if record["profile"] == "canonical" and record["mode"] == "canonical":
            record["_source_path"] = path
            records.append(record)
    matrix = {(record["method_name"], record["split_id"]) for record in records}
    expected = {(method, split) for method in PHASE8_METHODS for split in SPLITS}
    if len(records) != 20 or matrix != expected:
        raise RuntimeError("expected exactly one canonical Phase 8 run per method and split")
    if any(
        not record["full_data_result"]
        or not record["test_accessed"]
        or record["test_accessed_during_selection"]
        or record["threshold"] != 0.5
        for record in records
    ):
        raise RuntimeError("canonical Phase 8 test or threshold contract is invalid")
    return records


def _compact(record: dict[str, Any], root: Path) -> dict[str, Any]:
    source_path = cast(Path, record["_source_path"])
    return {
        "experiment_id": record["experiment_id"],
        "source_record": str(source_path.relative_to(root)).replace("\\", "/"),
        "source_record_sha256": sha256_file(source_path),
        "method_name": record["method_name"],
        "split_id": record["split_id"],
        "frozen_config_id": record["frozen_config_id"],
        "configuration_checksum": record["configuration_checksum"],
        "test_metrics": record["metrics"]["test"],
        "probability_diagnostics": record["probability_diagnostics"]["test"],
        "sampling_audit": record["sampling_audit"],
        "hard_negative_audit": record["hard_negative_audit"],
        "failure_cases": record["failure_cases"],
        "compute": record["compute"],
        "lineage": record["lineage"],
    }


def _phase7_references(root: Path) -> dict[str, Any]:
    evidence = json.loads(
        (root / "evaluation_registry" / "phase7_evidence.json").read_text(encoding="utf-8")
    )
    result: dict[str, Any] = {}
    for run in evidence["canonical_runs"]:
        metrics = run["transaction_test_metrics"]
        result[run["split_id"]] = {
            "experiment_id": run["experiment_id"],
            "frozen_config_id": run["frozen_config_id"],
            "configuration_fingerprint": (
                "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9"
            ),
            "test_metrics": metrics,
            "compute": run["compute"],
        }
    if set(result) != set(SPLITS):
        raise RuntimeError("frozen Phase 7 comparison evidence is incomplete")
    return result


def _development_trials(root: Path) -> list[dict[str, Any]]:
    registry = yaml.safe_load(
        (root / "evaluation_registry" / "phase8_development_trials.yaml").read_text(
            encoding="utf-8"
        )
    )
    trials = [trial for trial in registry["trials"] if trial["profile"] == "development"]
    if len(trials) != 32 or any(trial["test_accessed"] is not False for trial in trials):
        raise RuntimeError("Phase 8 must have 32 test-free meaningful development trials")
    return cast(list[dict[str, Any]], trials)


def _run(
    records: list[dict[str, Any]], method: str, split: str = "amlsim_temporal_v1"
) -> dict[str, Any]:
    values = [
        record
        for record in records
        if record["method_name"] == method and record["split_id"] == split
    ]
    if len(values) != 1:
        raise RuntimeError(f"canonical evidence is not unique: {method}/{split}")
    return values[0]


def _findings(records: list[dict[str, Any]], references: dict[str, Any]) -> list[dict[str, Any]]:
    baseline = references["amlsim_temporal_v1"]["experiment_id"]
    ids = {method: _run(records, method)["experiment_id"] for method in PHASE8_METHODS}
    return [
        {
            "hypothesis_id": "H8.1",
            "status": "NOT_SUPPORTED",
            "evidence_ids": [
                baseline,
                ids["weighted_bce"],
                ids["inverse_frequency_bce"],
                ids["effective_number_bce"],
            ],
            "basis": "All three cost-sensitive methods retained zero recall and F1 at 0.5, although ranking improved.",
        },
        {
            "hypothesis_id": "H8.2",
            "status": "NOT_SUPPORTED",
            "evidence_ids": [baseline, ids["focal"], ids["asymmetric_focal"]],
            "basis": "Focal variants improved temporal PR-AUC but produced no positive decisions at 0.5.",
        },
        {
            "hypothesis_id": "H8.3",
            "status": "NOT_SUPPORTED",
            "evidence_ids": [baseline, ids["smote"], ids["smote_tomek"]],
            "basis": "Training-only embedding oversampling did not improve temporal PR-AUC or fixed-threshold decisions.",
        },
        {
            "hypothesis_id": "H8.4",
            "status": "INCONCLUSIVE",
            "evidence_ids": [ids["smote"], ids["graph_transmote_adapted"]],
            "basis": "Adapted graph-constrained interpolation differed by only 0.000003 PR-AUC and both methods had zero F1.",
        },
        {
            "hypothesis_id": "H8.5",
            "status": "INCONCLUSIVE",
            "evidence_ids": [baseline, ids["causal_augmentation"]],
            "basis": "Causal augmentation raised temporal PR-AUC but not fixed decisions; no multi-seed robustness study was run.",
        },
        {
            "hypothesis_id": "H8.6",
            "status": "INCONCLUSIVE",
            "evidence_ids": [
                "evaluation_registry/phase8_synthesis_evidence.json",
                "evaluation_registry/phase8_realism_evidence.json",
            ],
            "basis": "The provider interface and fixture audit executed, but real LLM generation was blocked and no synthetic training row was admitted.",
        },
        {
            "hypothesis_id": "H8.7",
            "status": "SUPPORTED_SINGLE_SEED",
            "evidence_ids": ["evaluation_registry/phase8_scarcity_evidence.json"],
            "basis": "CETRA-RARE head temporal PR-AUC remained 0.332082 at 5% labels with recorded ranking retention 1.042706; F1 remained zero.",
        },
        {
            "hypothesis_id": "H8.8",
            "status": "NOT_SUPPORTED",
            "evidence_ids": [baseline, ids["cetra_rare"]],
            "basis": "CETRA-RARE improved temporal PR-AUC from 0.333865 to 0.489978 but did not improve recall or F1 at 0.5.",
        },
    ]


def _sync_research_registries(
    root: Path, findings: list[dict[str, Any]], records: list[dict[str, Any]]
) -> None:
    hypotheses_path = root / "evaluation_registry" / "research_hypotheses_phase8.yaml"
    hypotheses = yaml.safe_load(hypotheses_path.read_text(encoding="utf-8"))
    by_id = {finding["hypothesis_id"]: finding for finding in findings}
    for hypothesis in hypotheses["hypotheses"]:
        finding = by_id[hypothesis["hypothesis_id"]]
        hypothesis["status"] = finding["status"]
        hypothesis["evidence_artifact_ids"] = finding["evidence_ids"]
    validate_record(hypotheses, "research_hypothesis_phase8")
    atomic_write_text(hypotheses_path, yaml.safe_dump(hypotheses, sort_keys=False))

    claim_status = {
        "C8.1": "NOT_SUPPORTED",
        "C8.2": "INCONCLUSIVE",
        "C8.3": "INCONCLUSIVE",
        "C8.4": "SUPPORTED_SINGLE_SEED",
        "C8.5": "NOT_SUPPORTED",
        "C8.6": "SUPPORTED_SINGLE_SEED",
    }
    claim_evidence = {
        "C8.1": by_id["H8.1"]["evidence_ids"],
        "C8.2": by_id["H8.2"]["evidence_ids"],
        "C8.3": by_id["H8.4"]["evidence_ids"],
        "C8.4": by_id["H8.6"]["evidence_ids"],
        "C8.5": by_id["H8.8"]["evidence_ids"],
        "C8.6": by_id["H8.7"]["evidence_ids"],
    }
    claims_path = root / "evaluation_registry" / "research_claims_phase8.yaml"
    claims = yaml.safe_load(claims_path.read_text(encoding="utf-8"))
    for claim in claims["claims"]:
        claim["status"] = claim_status[claim["claim_id"]]
        claim["evidence_ids"] = claim_evidence[claim["claim_id"]]
    validate_record(claims, "research_claims_phase8")
    atomic_write_text(claims_path, yaml.safe_dump(claims, sort_keys=False))

    novelty_path = root / "evaluation_registry" / "candidate_novelty_phase8.yaml"
    novelty = yaml.safe_load(novelty_path.read_text(encoding="utf-8"))
    rare_id = _run(records, "cetra_rare")["experiment_id"]
    for component in novelty["in_house_components"]:
        component["evidence_experiment"] = rare_id
    validate_record(novelty, "candidate_novelty_phase8")
    atomic_write_text(novelty_path, yaml.safe_dump(novelty, sort_keys=False))


def _figure_data(
    records: list[dict[str, Any]],
    references: dict[str, Any],
    scarcity: dict[str, Any],
    realism: dict[str, Any],
) -> dict[str, Any]:
    metric_rows: list[dict[str, Any]] = []
    compute_rows: list[dict[str, Any]] = []
    probability_rows: list[dict[str, Any]] = []
    for split in SPLITS:
        reference = references[split]
        metric_rows.append(
            {
                "method": "frozen_cetra_motif_unweighted",
                "split": split,
                "experiment_id": reference["experiment_id"],
                "metrics": reference["test_metrics"],
            }
        )
        compute_rows.append(
            {
                "method": "frozen_cetra_motif_unweighted",
                "split": split,
                "compute": reference["compute"],
            }
        )
    for record in records:
        metric_rows.append(
            {
                "method": record["method_name"],
                "split": record["split_id"],
                "experiment_id": record["experiment_id"],
                "metrics": record["metrics"]["test"],
            }
        )
        compute_rows.append(
            {
                "method": record["method_name"],
                "split": record["split_id"],
                "compute": record["compute"],
            }
        )
        probability_rows.append(
            {
                "method": record["method_name"],
                "split": record["split_id"],
                "diagnostics": record["probability_diagnostics"]["test"],
            }
        )
    tradeoffs: list[dict[str, Any]] = []
    for record in records:
        metrics = record["metrics"]["test"]
        baseline = references[record["split_id"]]["test_metrics"]
        tradeoffs.append(
            {
                "method": record["method_name"],
                "split": record["split_id"],
                "pr_auc_change": metrics["illicit_pr_auc"] - baseline["illicit_pr_auc"],
                "f1_change": metrics["illicit_f1"] - baseline["illicit_f1"],
                "recall_change": metrics["recall"] - baseline["recall"],
                "false_positive_count_change": (
                    metrics["confusion_matrix"]["fp"] - baseline["confusion_matrix"]["fp"]
                ),
            }
        )
    retention_rows = [
        {
            "method": item["method_name"],
            "split": item["split_id"],
            "retention": item["retention"],
            "labelled_positive_count": item["labelled_positive_count"],
            "labelled_negative_count": item["labelled_negative_count"],
            "ranking_retention": item["ranking_retention"],
            "metrics": item["test_metrics"],
        }
        for item in scarcity["results"]
    ]
    return {
        "schema_version": "1.0.0",
        "phase": 8,
        "tables": {
            "method_metrics": metric_rows,
            "rare_event_tradeoffs": tradeoffs,
            "probability_distributions": probability_rows,
            "label_retention_curves": retention_rows,
            "synthetic_realism": realism["realism"],
            "compute_performance": compute_rows,
        },
        "claim_limit": "single_seed_machine_readable_tables_for_later_plotting_not_publication_styling",
    }


def _write_failure_registry(
    root: Path, records: list[dict[str, Any]], realism: dict[str, Any]
) -> None:
    cases = []
    for record in records:
        metrics = record["metrics"]["test"]
        categories = ["high_scoring_negatives_after_imbalance_treatment"]
        if metrics["confusion_matrix"]["fn"] > 0:
            categories.append("positives_still_below_threshold")
        cases.append(
            {
                "experiment_id": record["experiment_id"],
                "method_name": record["method_name"],
                "split_id": record["split_id"],
                "categories": categories,
                "identifier_metadata": record["failure_cases"],
            }
        )
    contamination = realism["contamination"]
    registry = {
        "schema_version": "1.0.0",
        "phase": 8,
        "status": "CANONICAL_EVIDENCE_FROZEN",
        "categories": [
            "high_scoring_negatives_after_imbalance_treatment",
            "positives_still_below_threshold",
            "weighting_induced_false_positive_explosion",
            "synthetic_nearest_neighbor_contamination_rejection",
            "graph_transmote_structural_inconsistency",
            "focal_loss_collapse",
            "cetra_rare_ranking_loss_failure",
        ],
        "observations": {
            "weighting_induced_false_positive_explosion": "NOT_OBSERVED",
            "synthetic_nearest_neighbor_contamination_rejection": contamination[
                "near_validation_test_rejection_count"
            ],
            "graph_transmote_structural_inconsistency": "NOT_OBSERVED",
            "focal_loss_collapse": "FIXED_THRESHOLD_COLLAPSE_ONLY_RANKING_RETAINED",
            "cetra_rare_ranking_loss_failure": "NOT_OBSERVED_ON_TEMPORAL_PR_AUC",
        },
        "records": cases,
    }
    atomic_write_text(
        root / "evaluation_registry" / "phase8_failure_cases.yaml",
        yaml.safe_dump(registry, sort_keys=False),
    )


def main() -> int:
    """Freeze the complete, single-seed Phase 8 evidence package."""
    root = project_root()
    records = _canonical_records(root)
    compact = [_compact(record, root) for record in records]
    references = _phase7_references(root)
    trials = _development_trials(root)
    frozen = yaml.safe_load(
        (root / "configs" / "models" / "phase8" / "frozen_methods.yaml").read_text(encoding="utf-8")
    )
    firewall = yaml.safe_load(
        (root / "evaluation_registry" / "phase8_test_firewall.yaml").read_text(encoding="utf-8")
    )
    if (
        frozen["status"] != "CANONICAL_TEST_EXECUTED"
        or len(firewall["canonical_test_evaluations"]) != 20
        or firewall["invalidated_tests"]
        or any(item["status"] != "EXECUTED_ONCE" for item in firewall["canonical_test_evaluations"])
    ):
        raise RuntimeError("Phase 8 canonical test firewall is incomplete")
    configurations = [
        {
            "method_name": item["method_name"],
            "frozen_config_id": item["frozen_config_id"],
            "configuration_fingerprint": item["model_configuration_fingerprint"],
            "canonical_test_evaluation_count": item["canonical_test_evaluation_count"],
        }
        for item in frozen["methods"]
    ]
    synthesis = json.loads(
        (root / "evaluation_registry" / "phase8_synthesis_evidence.json").read_text(
            encoding="utf-8"
        )
    )
    realism = json.loads(
        (root / "evaluation_registry" / "phase8_realism_evidence.json").read_text(encoding="utf-8")
    )
    scarcity = json.loads(
        (root / "evaluation_registry" / "phase8_scarcity_evidence.json").read_text(encoding="utf-8")
    )
    validate_record(synthesis, "phase8_synthesis_evidence")
    validate_record(realism, "phase8_realism_evidence")
    validate_record(scarcity, "phase8_scarcity_evidence")
    findings = _findings(records, references)
    temporal_rare = _run(records, "cetra_rare")["metrics"]["test"]
    temporal_baseline = references["amlsim_temporal_v1"]["test_metrics"]
    task_methods = {
        "P034": ["weighted_bce", "inverse_frequency_bce", "effective_number_bce"],
        "P035": ["focal", "asymmetric_focal"],
        "P036": ["smote", "smote_tomek"],
        "P037": ["graph_transmote_adapted"],
        "P038": ["causal_augmentation"],
        "P042": list(PHASE8_METHODS),
    }
    task_completion = [
        {
            "task_id": task_id,
            "status": "COMPLETE",
            "evidence_ids": [_run(records, method)["experiment_id"] for method in methods],
            "blocker": None,
        }
        for task_id, methods in task_methods.items()
    ]
    task_completion.extend(
        [
            {
                "task_id": "P039",
                "status": "IMPLEMENTATION_COMPLETE_EXECUTION_BLOCKED",
                "evidence_ids": ["evaluation_registry/phase8_synthesis_evidence.json"],
                "blocker": "EXECUTION_BLOCKED_NO_PROVIDER",
            },
            {
                "task_id": "P040",
                "status": "COMPLETE",
                "evidence_ids": ["evaluation_registry/phase8_realism_evidence.json"],
                "blocker": None,
            },
            {
                "task_id": "P041",
                "status": "COMPLETE",
                "evidence_ids": ["evaluation_registry/phase8_scarcity_evidence.json"],
                "blocker": None,
            },
        ]
    )
    task_completion.sort(key=lambda item: item["task_id"])
    payload = {
        "schema_version": "1.0.0",
        "phase": 8,
        "scope": "FULL_REGISTERED_AMLSIM_SINGLE_SEED_CETRA_RARE",
        "seed": 42,
        "primary_endpoint": {
            "setting": "amlsim_temporal_v1",
            "dimensions": ["illicit_pr_auc", "illicit_f1_at_0_5"],
            "threshold": 0.5,
            "selection_data": "validation_only",
        },
        "frozen_phase7_references": references,
        "frozen_configurations": configurations,
        "canonical_runs": compact,
        "development_trials": trials,
        "synthesis": synthesis,
        "realism": realism,
        "scarcity": scarcity,
        "primary_effect": {
            "baseline_pr_auc": temporal_baseline["illicit_pr_auc"],
            "cetra_rare_pr_auc": temporal_rare["illicit_pr_auc"],
            "pr_auc_absolute_change": (
                temporal_rare["illicit_pr_auc"] - temporal_baseline["illicit_pr_auc"]
            ),
            "baseline_illicit_f1": temporal_baseline["illicit_f1"],
            "cetra_rare_illicit_f1": temporal_rare["illicit_f1"],
            "decision_collapse_resolved": temporal_rare["illicit_f1"] > 0.0,
        },
        "hypothesis_findings": findings,
        "task_completion": task_completion,
        "claim_limits": [
            "Single-seed AMLSim evidence is not statistical significance or generalization.",
            "CETRA-RARE is a candidate in-house name; global novelty is not established.",
            "Fixed-threshold decision collapse remains unresolved at threshold 0.5.",
            "The real LLM provider was unavailable; fixture diagnostics are not a synthetic model benchmark.",
            "Python tracemalloc excludes native tensor allocations.",
            "No calibration, threshold optimization, explanations, retrieval, report generation, or dashboard was implemented.",
        ],
    }
    validate_record(payload, "phase8_evidence")
    evidence_path = root / "evaluation_registry" / "phase8_evidence.json"
    atomic_write_text(evidence_path, json.dumps(payload, indent=2, sort_keys=True) + "\n")
    figures = _figure_data(records, references, scarcity, realism)
    validate_record(figures, "phase8_figure_data")
    figure_path = root / "evaluation_registry" / "phase8_figure_data.json"
    atomic_write_text(figure_path, json.dumps(figures, indent=2, sort_keys=True) + "\n")
    _sync_research_registries(root, findings, records)
    _write_failure_registry(root, records, realism)
    artifact_registry = {
        "schema_version": "1.0.0",
        "phase": 8,
        "scope": payload["scope"],
        "canonical_experiment_ids": [item["experiment_id"] for item in compact],
        "development_experiment_ids": [item["experiment_id"] for item in trials],
        "evidence_path": "evaluation_registry/phase8_evidence.json",
        "figure_data_path": "evaluation_registry/phase8_figure_data.json",
        "frozen_config_path": "configs/models/phase8/frozen_methods.yaml",
        "test_firewall_path": "evaluation_registry/phase8_test_firewall.yaml",
        "scarcity_evidence_path": "evaluation_registry/phase8_scarcity_evidence.json",
        "synthesis_evidence_path": "evaluation_registry/phase8_synthesis_evidence.json",
        "realism_evidence_path": "evaluation_registry/phase8_realism_evidence.json",
    }
    atomic_write_text(
        root / "evaluation_registry" / "phase8_artifact_registry.yaml",
        yaml.safe_dump(artifact_registry, sort_keys=False),
    )
    print(
        "Frozen 20 canonical runs, 32 validation-only trials, 30 scarcity cells, "
        f"and fixture realism evidence to {evidence_path.relative_to(root)}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
