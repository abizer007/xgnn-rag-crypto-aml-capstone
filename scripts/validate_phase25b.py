from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, cast

import numpy as np

from cetra_aml.data.local import project_root, sha256_file
from cetra_aml.evaluation.phase25 import load_phase25_config, validation_metrics
from cetra_aml.schema_validation import validate_record

SEEDS = (13, 29, 42, 71, 101)
REQUIRED_DOCS = (
    "docs/phase25/phase25b_convergence_benchmark.md",
    "docs/phase25/phase25b_graph_value_study.md",
    "docs/phase25/phase25b_motif_rehabilitation.md",
    "docs/phase25/phase25b_completion_report.md",
)


def _load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain an object")
    return cast(dict[str, Any], value)


def _validate_artifacts(root: Path, record: dict[str, Any]) -> None:
    artifacts = cast(dict[str, dict[str, str]], record["artifacts"])
    for artifact in artifacts.values():
        path = root / artifact["path"]
        if not path.exists() or sha256_file(path) != artifact["sha256"]:
            raise ValueError(f"artifact checksum mismatch: {path}")
    curve_path = root / artifacts["learning_curve"]["path"]
    curve = json.loads(curve_path.read_text(encoding="utf-8"))
    training = cast(dict[str, Any], record["training"])
    if not isinstance(curve, list) or len(curve) != int(training["stopped_epoch"]):
        raise ValueError(f"learning curve length mismatch: {curve_path}")
    required = {
        "epoch",
        "training_loss",
        "validation_loss",
        "validation_average_precision",
        "validation_roc_auc",
        "gradient_norm_before_clip",
        "seconds",
    }
    for row in curve:
        if not isinstance(row, dict) or not required <= row.keys():
            raise ValueError(f"learning curve field mismatch: {curve_path}")
        if not all(math.isfinite(float(row[field])) for field in required - {"epoch"}):
            raise ValueError(f"non-finite learning curve value: {curve_path}")
    prediction_path = root / artifacts["validation_predictions"]["path"]
    with np.load(prediction_path, allow_pickle=False) as arrays:
        labels = arrays["label"].astype(np.int64, copy=True)
        scores = arrays["probability"].astype(np.float64, copy=True)
        identifiers = arrays["transaction_id"]
    if labels.shape != scores.shape or labels.shape != identifiers.shape:
        raise ValueError(f"prediction alignment mismatch: {prediction_path}")
    selection = cast(dict[str, Any], record["selection"])
    threshold = float(cast(dict[str, Any], selection["threshold"])["threshold"])
    recomputed = validation_metrics(
        labels, scores, threshold=threshold, bins=10, budgets=[25, 100, 500]
    )
    saved = cast(dict[str, Any], cast(dict[str, Any], record["metrics"])["validation"])
    for name in ("average_precision", "roc_auc"):
        if not np.isclose(float(recomputed[name]), float(saved[name]), rtol=0.0, atol=1e-12):
            raise ValueError(f"metric mismatch for {record['experiment_id']}: {name}")


def validate_phase25b(*, real_local: bool, require_complete: bool) -> dict[str, Any]:
    """Validate Phase 25B contracts, evidence, topology semantics, and frozen Phase 25A hashes."""
    root = project_root()
    config = load_phase25_config(root / "configs/models/phase25b/gcn_convergence_and_topology.yaml")
    if config["phase"] != "PHASE_25B" or config["seeds"] != list(SEEDS):
        raise ValueError("Phase 25B configuration identity or seed set changed")
    for relative in REQUIRED_DOCS:
        path = root / relative
        if not path.exists() or path.stat().st_size < 200:
            raise ValueError(f"missing Phase 25B document: {relative}")

    preservation = _load(root / "evaluation_registry/phase25b/phase25a_preservation_manifest.json")
    for relative, expected in cast(dict[str, str], preservation["files"]).items():
        if sha256_file(root / relative) != expected:
            raise ValueError(f"frozen Phase 25A evidence changed: {relative}")

    run_paths = sorted((root / "evaluation_registry/phase25b/runs").glob("*.json"))
    failures = [path for path in run_paths if path.name.endswith(".failure.json")]
    if failures:
        raise ValueError(f"Phase 25B contains visible failure records: {len(failures)}")
    records = [_load(path) for path in run_paths]
    keys: set[tuple[int, str, str]] = set()
    feature_fingerprints: set[str] = set()
    split_fingerprints: set[str] = set()
    gpu_names: set[str] = set()
    for record in records:
        validate_record(record, "phase25b_experiment")
        training = cast(dict[str, Any], record["training"])
        model = cast(dict[str, Any], record["model"])
        dataset = cast(dict[str, Any], record["dataset"])
        split = cast(dict[str, Any], record["split"])
        gpu = cast(dict[str, Any], record["gpu"])
        selection = cast(dict[str, Any], record["selection"])
        key = (int(training["seed"]), str(model["topology"]), str(training["loss"]))
        if key in keys:
            raise ValueError(f"duplicate completed experiment identity: {key}")
        keys.add(key)
        feature_fingerprints.add(str(dataset["feature_fingerprint"]))
        split_fingerprints.add(str(split["split_fingerprint"]))
        gpu_names.add(str(gpu["name"]))
        if int(training["stopped_epoch"]) < 100 or int(training["maximum_epochs"]) > 200:
            raise ValueError(f"convergence budget violation: {record['experiment_id']}")
        if float(selection["checkpoint_restore_maximum_score_delta"]) > 1e-6:
            raise ValueError(f"checkpoint restoration mismatch: {record['experiment_id']}")
        if (
            record["test_partition_accessed"] is not False
            or split["test_partition_loaded"] is not False
        ):
            raise ValueError(f"test firewall violation: {record['experiment_id']}")
        audit = cast(dict[str, Any], model["topology_audit"])
        topology = str(model["topology"])
        if topology == "no_edge" and (
            dataset["controlled_edge_count"] != 0
            or audit["literal_no_inter_node_edges"] is not True
        ):
            raise ValueError(f"no-edge semantics failed: {record['experiment_id']}")
        if topology == "shuffled" and (
            audit["in_degree_preserved"] is not True
            or audit["out_degree_preserved"] is not True
            or audit["temporal_order_violation_count"] != 0
            or float(audit["destination_changed_fraction"]) <= 0.0
        ):
            raise ValueError(f"shuffled semantics failed: {record['experiment_id']}")
        if real_local:
            _validate_artifacts(root, record)

    phase25a = _load(
        root / "evaluation_registry/phase25a/runs/"
        "phase25a-elliptic-gcn-real-weighted_bce-s13-f603b8cd98-20261024T090738421565Z.json"
    )
    validate_record(phase25a, "phase25_experiment")
    phase25a_training = cast(dict[str, Any], phase25a["training"])
    phase25a_model = cast(dict[str, Any], phase25a["model"])
    keys.add(
        (
            int(phase25a_training["seed"]),
            str(phase25a_model["topology"]),
            str(phase25a_training["loss"]),
        )
    )
    if real_local:
        artifacts = cast(dict[str, dict[str, str]], phase25a["artifacts"])
        for artifact in artifacts.values():
            if sha256_file(root / artifact["path"]) != artifact["sha256"]:
                raise ValueError("reused Phase 25A artifact checksum mismatch")

    expected = {
        *(
            (seed, "real", loss)
            for seed in SEEDS
            for loss in ("bce", "weighted_bce", "effective_number_bce")
        ),
        *(
            (seed, topology, "weighted_bce")
            for seed in SEEDS
            for topology in ("real", "no_edge", "shuffled")
        ),
    }
    if require_complete and keys != expected:
        raise ValueError(
            f"incomplete Phase 25B matrix: expected {len(expected)}, observed {len(keys)}"
        )
    if len(feature_fingerprints) != 1 or len(split_fingerprints) != 1 or len(gpu_names) != 1:
        raise ValueError("matched protocol fingerprint or GPU identity diverged")
    summary = _load(root / "evaluation_registry/phase25b/benchmark_summary.json")
    validate_record(summary, "phase25b_benchmark_summary")
    motif_smoke = _load(root / "evaluation_registry/phase25b/motif_cuda_smoke.json")
    validate_record(motif_smoke, "phase25b_motif_cuda_smoke")
    if motif_smoke["source_sha256"] != sha256_file(root / "src/cetra_aml/models/cetra_motif.py"):
        raise ValueError("MoTIF CUDA smoke does not bind the current repaired implementation")
    return {
        "status": "PASS",
        "real_local": real_local,
        "require_complete": require_complete,
        "new_run_count": len(records),
        "matrix_identity_count": len(keys),
        "failure_record_count": len(failures),
        "feature_fingerprint": next(iter(feature_fingerprints)),
        "split_fingerprint": next(iter(split_fingerprints)),
        "gpu_name": next(iter(gpu_names)),
        "motif_cuda_smoke": motif_smoke["status"],
        "test_partition_accessed": False,
        "phase25a_preserved_file_count": len(cast(dict[str, str], preservation["files"])),
    }


def main() -> int:
    """CLI for Phase 25B contract and artifact validation."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--real-local", action="store_true")
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args()
    print(
        json.dumps(
            validate_phase25b(real_local=args.real_local, require_complete=args.require_complete),
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
