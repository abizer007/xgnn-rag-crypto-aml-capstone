"""Offline validator for Phase 6 causal temporal contracts and evidence."""

from __future__ import annotations

import json

import torch
import yaml

from cetra_aml.data.local import project_root
from cetra_aml.models.temporal import TEMPORAL_MODELS, build_temporal_model, temporal_model_metadata
from cetra_aml.schema_validation import validate_record


def main() -> int:
    """Validate tracked Phase 6 coverage without requiring ignored real arrays."""
    root = project_root()
    evidence = json.loads(
        (root / "evaluation_registry" / "phase6_evidence.json").read_text(encoding="utf-8")
    )
    validate_record(evidence, "phase6_evidence")
    if evidence["scope"] != "FULL_REGISTERED_AMLSIM_SINGLE_SEED_TEMPORAL_FOUNDATION":
        raise ValueError("Phase 6 real-data evidence is not frozen as complete")
    models = yaml.safe_load(
        (root / "configs" / "models" / "phase6" / "models.yaml").read_text(encoding="utf-8")
    )
    if set(models["models"]) != set(TEMPORAL_MODELS):
        raise ValueError("Phase 6 model configuration does not cover the common API")
    for profile in ("smoke", "full"):
        document = yaml.safe_load(
            (root / "configs" / "models" / "phase6" / f"{profile}.yaml").read_text(encoding="utf-8")
        )
        if document.get("profile") != profile or set(document.get("row_limits", {})) != {
            "train",
            "validation",
            "test",
        }:
            raise ValueError(f"invalid Phase 6 {profile} profile")
    expected = {
        (model, split)
        for model in TEMPORAL_MODELS
        for split in ("amlsim_stratified_random_v1", "amlsim_temporal_v1")
    }
    runs = evidence["runs"]
    if {(run["model_name"], run["split_id"]) for run in runs} != expected:
        raise ValueError("Phase 6 evidence does not contain the canonical eight-run matrix")
    if any(
        run["status"] != "SUCCEEDED"
        or run["full_data_result"] is not True
        or run["leakage_status"] != "PASS"
        for run in runs
    ):
        raise ValueError("Phase 6 evidence is incomplete, non-full, or leakage-invalid")
    common = models["common"]
    for name in TEMPORAL_MODELS:
        config = {**common, **models["models"][name]}
        model = build_temporal_model(
            name, config, node_feature_dim=1, history_feature_dim=4, edge_feature_dim=3
        )
        endpoints = torch.tensor([[0, 1], [1, 2]], dtype=torch.long)
        history = torch.zeros((2, int(config["history_size"]), 4))
        mask = torch.zeros((2, int(config["history_size"])), dtype=torch.bool)
        logits = model(
            torch.ones((3, 1)), endpoints, torch.ones((2, 3)), history, history, mask, mask
        )
        if logits.shape != (2,) or not torch.isfinite(logits).all():
            raise ValueError(f"{name} failed offline forward validation")
        counts = {run["parameter_count"] for run in runs if run["model_name"] == name}
        if counts != {temporal_model_metadata(model, config).parameter_count}:
            raise ValueError(f"{name} parameter count differs from frozen evidence")
    feature_policy = yaml.safe_load(
        (root / "evaluation_registry" / "phase6_feature_policy.yaml").read_text(encoding="utf-8")
    )
    if (
        feature_policy.get("ordering") != "timestamp_ascending_then_transaction_id_ascending"
        or feature_policy.get("temporal_split_training_cutoff") != 139
    ):
        raise ValueError("Phase 6 temporal feature policy is incomplete")
    for path in sorted((root / "experiments" / "registry").glob("phase6-full-*.json")):
        validate_record(json.loads(path.read_text(encoding="utf-8")), "phase6_experiment")
    ledger = yaml.safe_load(
        (root / "planning" / "master_work_breakdown.yaml").read_text(encoding="utf-8")
    )
    tasks = {task["id"]: task for task in ledger["tasks"]}
    for identifier in ("P026", "P027", "P028"):
        if tasks[identifier]["status"] != "complete" or not tasks[identifier]["artifacts"]:
            raise ValueError(f"{identifier} is not complete with artifact evidence")
    report = (root / "docs" / "phase_6_report.md").read_text(encoding="utf-8")
    for token in (
        "P026",
        "P027",
        "P028",
        "predict-before-update",
        "native-step delta",
        "FULL_REGISTERED_AMLSIM_SINGLE_SEED_TEMPORAL_FOUNDATION",
    ):
        if token not in report:
            raise ValueError(f"Phase 6 report missing required token: {token}")
    print(
        "Phase 6 validation passed: 4 causal temporal models, 8 full AMLSim runs, "
        "wavelet and contrastive leakage policies, P026-P028 complete."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
