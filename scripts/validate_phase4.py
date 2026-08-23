"""Validate Phase 4 non-GNN contracts, configuration and recorded experiments."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import jsonschema
import yaml

from cetra_aml.data.integrity import sha256_file, stable_sha256
from cetra_aml.schema_validation import load_schema

ROOT = Path(__file__).resolve().parents[1]


def _registry_checksum_matches(path: Path, expected: str) -> bool:
    """Accept byte-exact or Git-LF tracked-text hashes without changing content checks."""
    payload = path.read_bytes()
    checksums = {hashlib.sha256(payload).hexdigest()}
    if path.suffix.lower() in {".json", ".yaml", ".yml"} and b"\r\n" in payload:
        checksums.add(hashlib.sha256(payload.replace(b"\r\n", b"\n")).hexdigest())
    return expected in checksums


def _yaml(relative: str) -> dict[str, Any]:
    value = yaml.safe_load((ROOT / relative).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected mapping: {relative}")
    return value


def main() -> int:
    """Run the complete offline Phase 4 contract validator."""
    readiness = _yaml("evaluation_registry/phase4_model_readiness.yaml")
    jsonschema.Draft202012Validator(load_schema("phase4_model_readiness")).validate(readiness)
    datasets = readiness["datasets"]
    if len(datasets) != 11 or [
        row["dataset_identifier"] for row in datasets if row["phase4_eligible"]
    ] != ["amlsim"]:
        raise ValueError("exactly AMLSim must be Phase 4 eligible in the current local state")
    task = _yaml("evaluation_registry/prediction_tasks/amlsim_transaction_alert_membership_v1.yaml")
    jsonschema.Draft202012Validator(load_schema("prediction_task")).validate(task)
    views = _yaml("evaluation_registry/feature_views/amlsim.yaml")
    jsonschema.Draft202012Validator(load_schema("feature_view_registry")).validate(views)
    by_id = {view["feature_view_identifier"]: view for view in views["feature_views"]}
    if set(by_id) != {f"F{index}" for index in range(8)}:
        raise ValueError("feature views must cover F0-F7 exactly")
    if (
        by_id["F7"]["status"] != "UNSUPPORTED"
        or "temporal" in by_id["F6"]["eligible_split_strategies"]
    ):
        raise ValueError("motif and temporal structural leakage controls are not fail closed")
    for view in views["feature_views"]:
        expected_hash = stable_sha256(
            {key: value for key, value in view.items() if key != "configuration_hash"}
        )
        if view["configuration_hash"] != expected_hash:
            raise ValueError(
                f"invalid feature-view configuration hash: {view['feature_view_identifier']}"
            )
    for relative, checksum in (
        (
            "data/prepared/amlsim/transactions.npz",
            "fc4e10b21b2e6efab65777e7c4b5db1f9c4573dc08805f78ab58c805124193d6",
        ),
        (
            "data_registry/split_indices/amlsim/indices.npz",
            "7fc1bfc62c845d4eb0eab13b9d02f82dd0aa07b26d5acf2e39741a9b5cebdf84",
        ),
    ):
        if sha256_file(ROOT / relative) != checksum:
            raise ValueError(f"Phase 4 input checksum mismatch: {relative}")
    model_config = _yaml("configs/models/phase4/models.yaml")
    required = {
        "dummy_most_frequent",
        "dummy_stratified",
        "logistic_regression",
        "linear_sgd_margin",
        "decision_tree",
        "random_forest",
        "extra_trees",
        "histogram_gradient_boosting",
        "mlp_transaction",
        "mlp_structural",
        "mlp_temporal",
        "mlp_hybrid",
    }
    if not required <= set(model_config["models"]):
        raise ValueError("required Phase 4 model configuration is incomplete")
    for profile in ("smoke", "development", "full"):
        document = _yaml(f"configs/models/phase4/{profile}.yaml")
        if document["profile"] != profile or not document["suite"]:
            raise ValueError(f"invalid profile: {profile}")
    artifacts = _yaml("evaluation_registry/phase4_artifact_registry.yaml")
    jsonschema.Draft202012Validator(load_schema("phase4_artifact_registry")).validate(artifacts)
    for artifact in artifacts["artifacts"]:
        if "sha256" in artifact and (ROOT / artifact["path"]).is_file():
            if not _registry_checksum_matches(ROOT / artifact["path"], artifact["sha256"]):
                raise ValueError(f"artifact registry checksum mismatch: {artifact['path']}")
    evidence_path = ROOT / "evaluation_registry/phase4_smoke_evidence.json"
    evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator(load_schema("phase4_smoke_evidence")).validate(evidence)
    expected_evidence_hash = stable_sha256(
        {key: value for key, value in evidence.items() if key != "evidence_checksum"}
    )
    if evidence["evidence_checksum"] != expected_evidence_hash:
        raise ValueError("Phase 4 aggregate evidence checksum mismatch")
    source_text = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (ROOT / "src/cetra_aml/evaluation").glob("*.py")
    )
    prohibited = ("torch_geometric", "GCNConv", "SAGEConv", "GATConv", "GINConv")
    if any(token in source_text for token in prohibited):
        raise ValueError("Phase 4 contains prohibited GNN behavior")
    result_files = sorted((ROOT / "experiments/registry").glob("phase4-*.json"))
    for path in result_files:
        result = json.loads(path.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator(load_schema("experiment_result")).validate(result)
        if result["phase_boundary"] != "NO_GRAPH_MESSAGE_PASSING_NO_CALIBRATION_NO_EXPLAINERS":
            raise ValueError(f"invalid phase boundary in {path.name}")
    report = (ROOT / "docs/phase_4_report.md").read_text(encoding="utf-8")
    for fact in ("P020", "P021", "P022 remains planned", "No graph neural network"):
        if fact not in report:
            raise ValueError(f"Phase 4 report missing fact: {fact}")
    print(
        f"Phase 4 validation passed: 11 readiness records, AMLSim eligible, "
        f"F0-F7 registered, {len(result_files)} local experiment records schema-valid."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        print(f"Phase 4 validation failed: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
