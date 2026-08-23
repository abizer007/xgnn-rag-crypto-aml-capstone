"""Offline validation for Phase 7 CETRA-MoTIF contracts and frozen evidence."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import torch
import yaml

from cetra_aml import __version__
from cetra_aml.data.integrity import sha256_file
from cetra_aml.data.local import project_root
from cetra_aml.models.cetra_motif import (
    PHASE7_MODELS,
    build_cetra_motif_model,
    phase7_model_metadata,
)
from cetra_aml.schema_validation import validate_record


def _validate_model_forward(root: Path, evidence: dict[str, Any]) -> None:
    models = yaml.safe_load(
        (root / "configs" / "models" / "phase7" / "models.yaml").read_text(encoding="utf-8")
    )
    if set(models["models"]) != set(PHASE7_MODELS):
        raise ValueError("Phase 7 model configuration does not cover the registered API")
    common = models["common"]
    if common["weighted_loss"] is not False or common["threshold"] != 0.5:
        raise ValueError("Phase 7 changed the unweighted loss or comparison threshold")
    batch = 6
    endpoints = torch.tensor([[0, 0, 1, 1, 2, 2], [1, 2, 2, 0, 0, 1]])
    history = torch.zeros((batch, 4, 4))
    mask = torch.zeros((batch, 4), dtype=torch.bool)
    group_index = torch.tensor([0, 0, 0, 1, 1, 1])
    for name in PHASE7_MODELS:
        config = {**common, **models["models"][name], "maximum_epochs": 1}
        model = build_cetra_motif_model(name, config)
        output = model(
            torch.ones((3, 1)),
            endpoints,
            torch.ones((batch, 3)),
            history,
            history,
            mask,
            mask,
            torch.zeros((batch, 8)),
            torch.zeros((batch, 10)),
            torch.zeros((batch, 4)),
            group_index,
            2,
        )
        if (
            output.transaction_logits.shape != (batch,)
            or output.subgraph_logits is None
            or output.subgraph_logits.shape != (2,)
            or not torch.isfinite(output.transaction_logits).all()
        ):
            raise ValueError(f"{name} failed offline dual-resolution forward validation")
        if name == "cetra_motif":
            count = phase7_model_metadata(model, config).parameter_count
            evidence_counts = {
                run["model_metadata"]["parameter_count"] for run in evidence["canonical_runs"]
            }
            if count != 6826 or evidence_counts != {count}:
                raise ValueError("CETRA-MoTIF parameter count differs from frozen evidence")


def _validate_optional_subgraph_artifacts(root: Path, registry: dict[str, Any]) -> None:
    for name, schema in (
        ("source_alerts", "subgraph_manifest"),
        ("matched_negatives", "negative_subgraph_manifest"),
    ):
        specification = registry["artifacts"][name]
        path = root / specification["path"]
        if not path.is_file():
            continue
        if sha256_file(path) != specification["sha256"]:
            raise ValueError(f"Phase 7 subgraph checksum mismatch: {path}")
        for line in path.read_text(encoding="utf-8").splitlines():
            validate_record(json.loads(line), schema)


def main() -> int:
    """Validate tracked Phase 7 evidence without requiring ignored real arrays."""
    root = project_root()
    evidence = json.loads(
        (root / "evaluation_registry" / "phase7_evidence.json").read_text(encoding="utf-8")
    )
    validate_record(evidence, "phase7_evidence")
    if __version__ not in {"0.7.0", "0.8.0"}:
        raise ValueError("package version is incompatible with frozen Phase 7 evidence")
    if evidence["canonical_test_evaluation_count"] != 2 or evidence["test_accessed_before_freeze"]:
        raise ValueError("Phase 7 test firewall evidence is invalid")
    if {run["split_id"] for run in evidence["canonical_runs"]} != {
        "amlsim_stratified_random_v1",
        "amlsim_temporal_v1",
    }:
        raise ValueError("canonical Phase 7 split matrix is incomplete")
    if len(evidence["development_trials"]) != 10 or any(
        trial["test_accessed"] is not False for trial in evidence["development_trials"]
    ):
        raise ValueError("development trial budget or test isolation is invalid")
    temporal = next(
        run for run in evidence["canonical_runs"] if run["split_id"] == "amlsim_temporal_v1"
    )
    if temporal["transaction_test_metrics"]["illicit_pr_auc"] != 0.333865428138755:
        raise ValueError("canonical temporal primary endpoint changed")
    if evidence["frozen_phase6_references"]["amlsim_temporal_v1"]["illicit_pr_auc"] != (
        0.03935036504537743
    ):
        raise ValueError("frozen Phase 6 reference changed")
    if evidence["primary_effect"]["absolute_change"] <= 0:
        raise ValueError("recorded primary effect is inconsistent")

    frozen = yaml.safe_load(
        (root / "configs" / "models" / "phase7" / "frozen_canonical.yaml").read_text(
            encoding="utf-8"
        )
    )
    validate_record(frozen, "cetra_motif_config")
    firewall = yaml.safe_load(
        (root / "evaluation_registry" / "phase7_test_firewall.yaml").read_text(encoding="utf-8")
    )
    if (
        firewall["test_accessed_before_freeze"] is not False
        or len(firewall["canonical_test_evaluations"]) != 2
        or frozen["canonical_test_evaluation_count"] != 2
    ):
        raise ValueError("tracked firewall and frozen configuration disagree")
    if len(firewall.get("secondary_post_freeze_evaluations", [])) != 1:
        raise ValueError("held-out typology stress is not separately registered")

    for profile in ("smoke", "development", "full"):
        document = yaml.safe_load(
            (root / "configs" / "models" / "phase7" / f"{profile}.yaml").read_text(encoding="utf-8")
        )
        if document["profile"] != profile or set(document["row_limits"]) != {
            "train",
            "validation",
            "test",
        }:
            raise ValueError(f"invalid Phase 7 {profile} profile")
    camouflage = yaml.safe_load(
        (root / "configs" / "models" / "phase7" / "camouflage.yaml").read_text(encoding="utf-8")
    )
    validate_record(camouflage, "camouflage_config")

    for path, schema in (
        ("evaluation_registry/research_hypotheses_phase7.yaml", "research_hypothesis"),
        ("evaluation_registry/research_claims_phase7.yaml", "research_claims_phase7"),
        ("evaluation_registry/candidate_novelty_phase7.yaml", "candidate_novelty"),
    ):
        record = yaml.safe_load((root / path).read_text(encoding="utf-8"))
        validate_record(record, schema)
        if "PROVEN" in str(record):
            raise ValueError(f"Phase 7 registry contains a prohibited proof claim: {path}")
    novelty = yaml.safe_load(
        (root / "evaluation_registry" / "candidate_novelty_phase7.yaml").read_text(encoding="utf-8")
    )
    if novelty["global_novelty_claim"] is not False or any(
        item["literature_audit_still_required"] is not True for item in novelty["components"]
    ):
        raise ValueError("candidate novelty limitations are not preserved")

    held_out = evidence["held_out_typology_stress"]
    counts = held_out["source_typology_counts"]
    if (
        counts["train"]["fan_in"] != 0
        or counts["test"]["cycle"] != 0
        or held_out["ordinary_supervised_unseen_class_metric"] != "NOT_APPLICABLE"
        or held_out["unseen_class_success_claimed"] is not False
    ):
        raise ValueError("held-out typology semantics are overstated")

    subgraph_registry = yaml.safe_load(
        (root / "evaluation_registry" / "phase7_subgraph_registry.yaml").read_text(encoding="utf-8")
    )
    if (
        subgraph_registry["source_alert_count"] != 391
        or subgraph_registry["matched_non_alert_count"] != 391
        or subgraph_registry["overlap_audit"]["status"] != "PASS"
        or subgraph_registry["overlap_audit"]["entity_disjoint_claimed"] is not False
    ):
        raise ValueError("Phase 7 subgraph registry is incomplete or misleading")
    _validate_optional_subgraph_artifacts(root, subgraph_registry)
    _validate_model_forward(root, evidence)

    ledger = yaml.safe_load(
        (root / "planning" / "master_work_breakdown.yaml").read_text(encoding="utf-8")
    )
    tasks = {task["id"]: task for task in ledger["tasks"]}
    for identifier in ("P029", "P030", "P031", "P032", "P033"):
        if tasks[identifier]["status"] != "complete" or not tasks[identifier]["artifacts"]:
            raise ValueError(f"{identifier} is not complete with artifact evidence")
    report = (root / "docs" / "phase_7_report.md").read_text(encoding="utf-8")
    architecture = (root / "docs" / "cetra_motif_architecture.md").read_text(encoding="utf-8")
    for token in (
        "P029-P033",
        "phase7-canonical-a4adeffb59cc",
        "0.333865",
        "SUPPORTED_SINGLE_SEED",
        "NOT_APPLICABLE",
        "Phase 8 readiness",
    ):
        if token not in report:
            raise ValueError(f"Phase 7 report missing required token: {token}")
    for token in ("predict-before-update", "L_{cam}", "L_{cross}", "6,826"):
        if token not in architecture:
            raise ValueError(f"architecture document missing required token: {token}")
    print(
        "Phase 7 validation passed: 5 registered models, 10 validation-only trials, "
        "2 frozen canonical AMLSim runs, 782 subgraphs, P029-P033 complete."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
