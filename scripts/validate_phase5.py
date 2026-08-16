"""Offline validator for Phase 5 contracts, evidence and optional local artifacts."""

from __future__ import annotations

import json

import torch
import yaml

from cetra_aml.data.local import project_root
from cetra_aml.models.gnn import SUPPORTED_MODELS, build_model, model_metadata
from cetra_aml.schema_validation import validate_record


def main() -> int:
    """Validate tracked Phase 5 coverage without requiring ignored AMLSim arrays."""
    root = project_root()
    evidence = json.loads(
        (root / "evaluation_registry" / "phase5_evidence.json").read_text(encoding="utf-8")
    )
    validate_record(evidence, "phase5_evidence")
    models = yaml.safe_load(
        (root / "configs" / "models" / "phase5" / "models.yaml").read_text(encoding="utf-8")
    )
    if set(models["models"]) != set(SUPPORTED_MODELS):
        raise ValueError("Phase 5 model configuration does not cover the registered model API")
    for profile in ("smoke", "full"):
        document = yaml.safe_load(
            (root / "configs" / "models" / "phase5" / f"{profile}.yaml").read_text(encoding="utf-8")
        )
        if document.get("profile") != profile or set(document.get("row_limits", {})) != {
            "train",
            "validation",
            "test",
        }:
            raise ValueError(f"invalid Phase 5 {profile} profile")
    expected = {
        (model, split)
        for model in SUPPORTED_MODELS
        for split in ("amlsim_stratified_random_v1", "amlsim_temporal_v1")
    }
    runs = evidence["runs"]
    actual = {(run["model_name"], run["split_id"]) for run in runs}
    if actual != expected or any(
        run["status"] != "SUCCEEDED"
        or run["full_data_result"] is not True
        or run["leakage_status"] != "PASS"
        for run in runs
    ):
        raise ValueError("tracked Phase 5 evidence is incomplete, non-full, or leakage-invalid")
    feature_policy = yaml.safe_load(
        (root / "evaluation_registry" / "phase5_feature_policy.yaml").read_text(encoding="utf-8")
    )
    if feature_policy.get("graph_policy") != "STRICT_TRAIN_EDGES_ONLY" or {
        run["feature_fingerprint"] for run in runs
    } != {feature_policy.get("feature_fingerprint")}:
        raise ValueError("Phase 5 feature policy does not match tracked run fingerprints")
    common = models["common"]
    for name in SUPPORTED_MODELS:
        config = {**common, **models["models"][name]}
        model = build_model(name, config, node_feature_dim=4, edge_feature_dim=3)
        values = torch.ones((3, 4))
        edges = torch.tensor([[0, 1, 2], [1, 2, 0]], dtype=torch.long)
        logits = model(values, edges, edges, torch.ones((3, 3)))
        if logits.shape != (3,) or not torch.isfinite(logits).all():
            raise ValueError(f"{name} failed offline contract forward pass")
        registered_counts = {run["parameter_count"] for run in runs if run["model_name"] == name}
        if registered_counts != {model_metadata(model, config).parameter_count}:
            raise ValueError(f"{name} parameter count differs from tracked evidence")
    for path in sorted((root / "experiments" / "registry").glob("phase5-*.json")):
        validate_record(json.loads(path.read_text(encoding="utf-8")), "phase5_experiment")
    ledger = yaml.safe_load(
        (root / "planning" / "master_work_breakdown.yaml").read_text(encoding="utf-8")
    )
    tasks = {task["id"]: task for task in ledger["tasks"]}
    for identifier in ("P022", "P023", "P024", "P025"):
        if tasks[identifier]["status"] != "complete" or not tasks[identifier]["artifacts"]:
            raise ValueError(f"{identifier} is not complete with artifact evidence")
    report = (root / "docs" / "phase_5_report.md").read_text(encoding="utf-8")
    for token in (
        "P022",
        "P023",
        "P024",
        "P025",
        "STRICT_TRAIN_EDGES_ONLY",
        "FULL_REGISTERED_AMLSIM_SINGLE_SEED_BASELINES",
    ):
        if token not in report:
            raise ValueError(f"Phase 5 report missing required token: {token}")
    print(
        "Phase 5 validation passed: 5 sparse architectures, 10 full AMLSim runs, "
        "strict train-edge topology, P022-P025 complete."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
