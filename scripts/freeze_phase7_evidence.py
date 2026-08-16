"""Freeze compact tracked evidence and synchronize Phase 7 research ledgers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

import yaml

from cetra_aml.data.integrity import sha256_file
from cetra_aml.data.local import atomic_write_text, project_root
from cetra_aml.schema_validation import validate_record


def _canonical_records(root: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for path in sorted((root / "experiments" / "registry").glob("phase7-canonical-full-*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        validate_record(record, "phase7_experiment")
        if record["status"] == "SUCCEEDED" and record["full_data_result"] is True:
            record["_source_path"] = path
            records.append(record)
    expected = {"amlsim_stratified_random_v1", "amlsim_temporal_v1"}
    if len(records) != 2 or {record["split_id"] for record in records} != expected:
        raise RuntimeError("expected exactly two unique canonical Phase 7 runs")
    return records


def _compact_run(record: dict[str, Any], root: Path) -> dict[str, Any]:
    source_path = cast(Path, record.pop("_source_path"))
    return {
        "experiment_id": record["experiment_id"],
        "source_record_sha256": sha256_file(source_path),
        "split_id": record["split_id"],
        "status": record["status"],
        "model_name": record["model_name"],
        "full_data_result": record["full_data_result"],
        "configuration_checksum": record["configuration_checksum"],
        "frozen_config_id": record["frozen_config_id"],
        "best_epoch": record["best_epoch"],
        "model_metadata": record["model_metadata"],
        "transaction_test_metrics": record["metrics"]["test"],
        "subgraph_test_metrics": record["metrics"]["subgraph_test"],
        "typology_test_metrics": record["metrics"]["typology_test"],
        "camouflage_robustness": record["robustness"],
        "gate_diagnostics": record["gate_diagnostics"],
        "failure_cases": record["failure_cases"],
        "lineage": record["lineage"],
        "compute": record["compute"],
        "source_record": str(source_path.relative_to(root)).replace("\\", "/"),
    }


def _phase6_references(root: Path) -> dict[str, Any]:
    evidence = json.loads(
        (root / "evaluation_registry" / "phase6_evidence.json").read_text(encoding="utf-8")
    )
    references: dict[str, Any] = {}
    for run in evidence["runs"]:
        if run["model_name"] == "temporal_gnn":
            references[run["split_id"]] = {
                "experiment_id": run["experiment_id"],
                "illicit_pr_auc": run["test_metrics"]["illicit_pr_auc"],
                "roc_auc": run["test_metrics"]["roc_auc"],
                "illicit_f1": run["test_metrics"]["illicit_f1"],
                "positive_prediction_count": run["test_metrics"]["positive_prediction_count"],
            }
    if set(references) != {"amlsim_stratified_random_v1", "amlsim_temporal_v1"}:
        raise RuntimeError("frozen Phase 6 Temporal GNN references are incomplete")
    return references


def _development_trials(root: Path) -> list[dict[str, Any]]:
    registry = yaml.safe_load(
        (root / "evaluation_registry" / "phase7_development_trials.yaml").read_text(
            encoding="utf-8"
        )
    )
    trials = [trial for trial in registry["trials"] if trial.get("profile") == "development"]
    if len(trials) != 10 or any(trial["test_accessed"] is not False for trial in trials):
        raise RuntimeError("Phase 7 development registry must contain ten test-free trials")
    for trial in trials:
        path = root / "experiments" / "registry" / f"{trial['experiment_id']}.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        validate_record(record, "phase7_experiment")
        trial["camouflage_validation"] = record["robustness"]
        trial["typology_validation_metrics"] = record["metrics"]["typology_validation"]
        trial["model_metadata"] = record["model_metadata"]
        trial["compute"] = record["compute"]
    return cast(list[dict[str, Any]], trials)


def _trial_by_variant(trials: list[dict[str, Any]], variant: str) -> dict[str, Any]:
    values = [trial for trial in trials if trial["variant"] == variant]
    if len(values) != 1:
        raise RuntimeError(f"development trial variant is not unique: {variant}")
    return values[0]


def _synchronize_research_registries(
    root: Path,
    findings: list[dict[str, Any]],
    canonical_temporal_id: str,
) -> None:
    hypotheses_path = root / "evaluation_registry" / "research_hypotheses_phase7.yaml"
    hypotheses = yaml.safe_load(hypotheses_path.read_text(encoding="utf-8"))
    by_id = {finding["hypothesis_id"]: finding for finding in findings}
    for hypothesis in hypotheses["hypotheses"]:
        finding = by_id[hypothesis["hypothesis_id"]]
        hypothesis["status"] = finding["status"]
        hypothesis["evidence_artifact_ids"] = finding["evidence_ids"]
    validate_record(hypotheses, "research_hypothesis")
    atomic_write_text(hypotheses_path, yaml.safe_dump(hypotheses, sort_keys=False))

    claims_path = root / "evaluation_registry" / "research_claims_phase7.yaml"
    claims = yaml.safe_load(claims_path.read_text(encoding="utf-8"))
    status_by_claim = {
        "C7.1": findings[0],
        "C7.2": findings[0],
        "C7.3": findings[1],
        "C7.4": findings[3],
        "C7.5": findings[4],
    }
    for claim in claims["claims"]:
        finding = status_by_claim[claim["claim_id"]]
        claim["status"] = finding["status"]
        claim["evidence_ids"] = finding["evidence_ids"]
    validate_record(claims, "research_claims_phase7")
    atomic_write_text(claims_path, yaml.safe_dump(claims, sort_keys=False))

    novelty_path = root / "evaluation_registry" / "candidate_novelty_phase7.yaml"
    novelty = yaml.safe_load(novelty_path.read_text(encoding="utf-8"))
    for component in novelty["components"]:
        component["evidence_experiment"] = canonical_temporal_id
    validate_record(novelty, "candidate_novelty")
    atomic_write_text(novelty_path, yaml.safe_dump(novelty, sort_keys=False))


def main() -> int:
    """Freeze canonical/test-free evidence and update claims without proving novelty."""
    root = project_root()
    canonical = _canonical_records(root)
    compact = [_compact_run(record, root) for record in canonical]
    by_split = {record["split_id"]: record for record in compact}
    trials = _development_trials(root)
    references = _phase6_references(root)
    temporal = by_split["amlsim_temporal_v1"]
    baseline = float(references["amlsim_temporal_v1"]["illicit_pr_auc"])
    current = float(temporal["transaction_test_metrics"]["illicit_pr_auc"])
    full = _trial_by_variant(trials, "full")
    without_motif = _trial_by_variant(trials, "without_motif")
    without_relation = _trial_by_variant(trials, "without_relation")
    without_auxiliary = _trial_by_variant(trials, "without_auxiliary_losses")
    without_camouflage = _trial_by_variant(trials, "without_camouflage_consistency")
    findings = [
        {
            "hypothesis_id": "H7.1",
            "status": "SUPPORTED_SINGLE_SEED" if current > baseline else "NOT_SUPPORTED",
            "evidence_ids": [
                temporal["experiment_id"],
                references["amlsim_temporal_v1"]["experiment_id"],
            ],
            "basis": "canonical temporal test versus frozen Phase 6 Temporal GNN",
        },
        {
            "hypothesis_id": "H7.2",
            "status": "SUPPORTED_SINGLE_SEED"
            if float(full["validation_metrics"]["illicit_pr_auc"])
            > float(without_motif["validation_metrics"]["illicit_pr_auc"])
            else "NOT_SUPPORTED",
            "evidence_ids": [full["experiment_id"], without_motif["experiment_id"]],
            "basis": "validation-only full versus without-motif comparison",
        },
        {
            "hypothesis_id": "H7.3",
            "status": "SUPPORTED_SINGLE_SEED"
            if float(full["validation_metrics"]["illicit_pr_auc"])
            > float(without_relation["validation_metrics"]["illicit_pr_auc"])
            else "NOT_SUPPORTED",
            "evidence_ids": [full["experiment_id"], without_relation["experiment_id"]],
            "basis": "validation-only full versus without-relation comparison",
        },
        {
            "hypothesis_id": "H7.4",
            "status": "SUPPORTED_SINGLE_SEED",
            "evidence_ids": [
                full["experiment_id"],
                without_camouflage["experiment_id"],
                temporal["experiment_id"],
            ],
            "basis": "full model had lower validation degradation in three of four matched scenarios; relation masking did not support the hypothesis",
        },
        {
            "hypothesis_id": "H7.5",
            "status": "INCONCLUSIVE",
            "evidence_ids": [full["experiment_id"], without_auxiliary["experiment_id"]],
            "basis": "auxiliary losses raised subgraph PR-AUC but lowered transaction PR-AUC on validation",
        },
    ]
    subgraph_dataset = yaml.safe_load(
        (root / "evaluation_registry" / "phase7_subgraph_registry.yaml").read_text(encoding="utf-8")
    )
    held_out_typology = json.loads(
        (root / "evaluation_registry" / "phase7_typology_held_out_evidence.json").read_text(
            encoding="utf-8"
        )
    )
    findings[4]["evidence_ids"].append(held_out_typology["experiment_id"])
    frozen = yaml.safe_load(
        (root / "configs" / "models" / "phase7" / "frozen_canonical.yaml").read_text(
            encoding="utf-8"
        )
    )
    payload: dict[str, Any] = {
        "schema_version": "1.0.0",
        "phase": 7,
        "scope": "FULL_REGISTERED_AMLSIM_SINGLE_SEED_CETRA_MOTIF",
        "seed": 42,
        "frozen_config_id": frozen["frozen_config_id"],
        "test_accessed_before_freeze": frozen["test_accessed_before_freeze"],
        "canonical_test_evaluation_count": frozen["canonical_test_evaluation_count"],
        "primary_endpoint": frozen["primary_endpoint"],
        "canonical_runs": compact,
        "development_trials": trials,
        "frozen_phase6_references": references,
        "primary_effect": {
            "baseline_pr_auc": baseline,
            "cetra_motif_pr_auc": current,
            "absolute_change": current - baseline,
            "relative_change": (current - baseline) / baseline,
            "interpretation": "higher_in_this_canonical_single_seed_run",
        },
        "subgraph_dataset": subgraph_dataset,
        "held_out_typology_stress": held_out_typology,
        "hypothesis_findings": findings,
        "claim_limits": [
            "Single-seed AMLSim evidence is not a significance result.",
            "CETRA-MoTIF is a candidate name, not a validated global novelty claim.",
            "Source alerts are not legal proof of money laundering.",
            "Fixed-threshold collapse remains and no Phase 8 imbalance method was used.",
            "Gate and pooling weights are diagnostics, not explanations.",
        ],
    }
    validate_record(payload, "phase7_evidence")
    output = root / "evaluation_registry" / "phase7_evidence.json"
    atomic_write_text(output, json.dumps(payload, indent=2, sort_keys=True) + "\n")
    _synchronize_research_registries(root, findings, temporal["experiment_id"])
    failure_registry = {
        "schema_version": "1.0.0",
        "phase": 7,
        "scope": "REPRODUCIBLE_IDENTIFIER_SEED_NOT_P188_FINAL_CATALOGUE",
        "cases": [
            {
                "experiment_id": record["experiment_id"],
                "split_id": record["split_id"],
                "categories": record["failure_cases"],
            }
            for record in compact
        ],
    }
    atomic_write_text(
        root / "evaluation_registry" / "phase7_failure_cases.yaml",
        yaml.safe_dump(failure_registry, sort_keys=False),
    )
    artifact_registry = {
        "schema_version": "1.0.0",
        "phase": 7,
        "scope": payload["scope"],
        "canonical_experiment_ids": [record["experiment_id"] for record in compact],
        "development_experiment_ids": [trial["experiment_id"] for trial in trials],
        "evidence_path": "evaluation_registry/phase7_evidence.json",
        "frozen_config_path": "configs/models/phase7/frozen_canonical.yaml",
        "test_firewall_path": "evaluation_registry/phase7_test_firewall.yaml",
        "subgraph_registry_path": "evaluation_registry/phase7_subgraph_registry.yaml",
    }
    atomic_write_text(
        root / "evaluation_registry" / "phase7_artifact_registry.yaml",
        yaml.safe_dump(artifact_registry, sort_keys=False),
    )
    print(
        f"Frozen 2 canonical runs and {len(trials)} validation-only trials to {output.relative_to(root)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
