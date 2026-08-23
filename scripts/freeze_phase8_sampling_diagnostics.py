"""Backfill training-only real/synthetic diagnostics into frozen Phase 8 sampler records."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any, cast

import numpy as np
import torch
import yaml

from cetra_aml.data.local import atomic_write_text, project_root
from cetra_aml.evaluation.phase8 import (
    SAMPLING_METHODS,
    _load_phase7_model,
    _load_phase8_data,
    _oversample,
    _partition_outputs,
    _sampling_training_diagnostics,
)
from cetra_aml.schema_validation import validate_record

SPLITS = ("amlsim_stratified_random_v1", "amlsim_temporal_v1")


def _canonical_records(root: Path) -> dict[tuple[str, str], tuple[Path, dict[str, Any]]]:
    records: dict[tuple[str, str], tuple[Path, dict[str, Any]]] = {}
    for path in sorted((root / "experiments" / "registry").glob("phase8-canonical-*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        if record["method_name"] in SAMPLING_METHODS:
            records[(record["method_name"], record["split_id"])] = (path, record)
    expected = {(method, split) for method in SAMPLING_METHODS for split in SPLITS}
    if set(records) != expected:
        raise RuntimeError("expected six frozen canonical sampling records")
    return records


def _phase7_references(root: Path) -> dict[str, dict[str, Any]]:
    evidence = json.loads(
        (root / "evaluation_registry" / "phase7_evidence.json").read_text(encoding="utf-8")
    )
    return {run["split_id"]: run for run in evidence["canonical_runs"]}


def main() -> int:
    """Compute selected-checkpoint diagnostics from training tensors only."""
    root = project_root()
    records = _canonical_records(root)
    references = _phase7_references(root)
    profile = yaml.safe_load(
        (root / "configs" / "models" / "phase8" / "canonical.yaml").read_text(encoding="utf-8")
    )
    updated = 0
    for split in SPLITS:
        first_record = records[("smote", split)][1]
        first_configuration = cast(dict[str, Any], first_record["configuration"])
        data, _ = _load_phase8_data(root, split, profile, first_configuration, seed=42)
        model, _ = _load_phase7_model(root, split, first_configuration, torch.device("cpu"))
        model.eval()
        with torch.no_grad():
            _, embeddings_np, _, _ = _partition_outputs(
                model,
                data.temporal.node_features,
                data.train,
                device=torch.device("cpu"),
                batch_size=int(first_configuration["event_batch_size"]),
            )
        embeddings = torch.from_numpy(embeddings_np.astype(np.float32))
        for method in sorted(SAMPLING_METHODS):
            path, record = records[(method, split)]
            configuration = cast(dict[str, Any], record["configuration"])
            generated = _oversample(method, embeddings, data, configuration, seed=42)
            checkpoint_path = root / str(record["lineage"]["checkpoint_path"])
            checkpoint = torch.load(
                checkpoint_path, map_location=torch.device("cpu"), weights_only=False
            )
            model.load_state_dict(checkpoint["state_dict"])
            diagnostics = _sampling_training_diagnostics(
                model,
                generated,
                batch_size=int(configuration["head_batch_size"]),
                device=torch.device("cpu"),
            )
            baseline = references[split]
            sampling_audit = copy.deepcopy(record["sampling_audit"])
            sampling_audit.update(diagnostics)
            sampling_audit.update(
                {
                    "diagnostic_partitions": ["train"],
                    "test_metrics_used_for_diagnostic_computation": False,
                    "performance_without_synthetic": {
                        "experiment_id": baseline["experiment_id"],
                        "comparison_scope": "frozen_full_cetra_motif_reference",
                        "illicit_pr_auc": baseline["transaction_test_metrics"]["illicit_pr_auc"],
                        "illicit_f1": baseline["transaction_test_metrics"]["illicit_f1"],
                    },
                    "performance_with_synthetic": {
                        "experiment_id": record["experiment_id"],
                        "comparison_scope": "frozen_encoder_head_only_sampling_method",
                        "illicit_pr_auc": record["metrics"]["test"]["illicit_pr_auc"],
                        "illicit_f1": record["metrics"]["test"]["illicit_f1"],
                    },
                }
            )
            record["sampling_audit"] = sampling_audit
            for epoch in record["learning_curve"]:
                epoch.pop("real_positive_loss_reported_separately", None)
                epoch.pop("synthetic_positive_loss_reported_separately", None)
                epoch["separate_positive_loss_scope"] = (
                    "final_selected_checkpoint_in_sampling_audit"
                )
            validate_record(record, "phase8_experiment")
            atomic_write_text(path, json.dumps(record, indent=2, sort_keys=True) + "\n")
            updated += 1
    print(f"Frozen training-only real/synthetic diagnostics into {updated} sampling records.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
