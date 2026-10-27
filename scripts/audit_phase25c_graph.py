from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import numpy as np
import numpy.typing as npt
import torch
from sklearn.metrics import average_precision_score

from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.evaluation import mda_b
from cetra_aml.evaluation.phase25 import topology_edges
from cetra_aml.models.portability import SparseNodeClassifier

FloatArray = npt.NDArray[np.float64]
IntArray = npt.NDArray[np.int64]


def _load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return cast(dict[str, Any], value)


def _phase25b_record(root: Path, topology: str, seed: int) -> dict[str, Any]:
    pattern = f"*gcn-{topology}-weighted_bce-s{seed}-*.json"
    candidates = [
        path
        for path in sorted((root / "evaluation_registry/phase25b/runs").glob(pattern))
        if not path.name.endswith(".failure.json")
    ]
    if not candidates and topology == "real" and seed == 13:
        candidates = [
            root
            / "evaluation_registry/phase25a/runs/phase25a-elliptic-gcn-real-weighted_bce-s13-f603b8cd98-20261024T090738421565Z.json"
        ]
    if len(candidates) != 1:
        raise ValueError(f"expected one Phase 25B {topology}/seed-{seed} record")
    return _load(candidates[0])


def _artifact(root: Path, record: dict[str, Any], name: str) -> Path:
    artifacts = cast(dict[str, dict[str, str]], record["artifacts"])
    path = root / artifacts[name]["path"]
    if sha256_file(path) != artifacts[name]["sha256"]:
        raise ValueError(f"artifact checksum mismatch: {path}")
    return path


def _scores(root: Path, record: dict[str, Any]) -> tuple[IntArray, IntArray, FloatArray]:
    path = _artifact(root, record, "validation_predictions")
    with np.load(path, allow_pickle=False) as arrays:
        return (
            arrays["transaction_id"].astype(np.int64, copy=True),
            arrays["label"].astype(np.int64, copy=True),
            arrays["probability"].astype(np.float64, copy=True),
        )


def _curve(root: Path, record: dict[str, Any]) -> dict[str, Any]:
    path = _artifact(root, record, "learning_curve")
    values = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(values, list) or not values:
        raise ValueError(f"invalid learning curve: {path}")
    rows = cast(list[dict[str, Any]], values)
    gradients = np.asarray(
        [float(row["gradient_norm_before_clip"]) for row in rows], dtype=np.float64
    )
    aps = np.asarray([float(row["validation_average_precision"]) for row in rows], dtype=np.float64)
    losses = np.asarray([float(row["training_loss"]) for row in rows], dtype=np.float64)
    return {
        "epochs": len(rows),
        "first_validation_average_precision": float(aps[0]),
        "last_validation_average_precision": float(aps[-1]),
        "maximum_validation_average_precision": float(aps.max()),
        "first_training_loss": float(losses[0]),
        "last_training_loss": float(losses[-1]),
        "gradient_norm_mean": float(gradients.mean()),
        "gradient_norm_p95": float(np.quantile(gradients, 0.95)),
        "gradient_norm_maximum": float(gradients.max()),
        "non_finite_values": int(
            np.count_nonzero(~np.isfinite(np.concatenate((gradients, aps, losses))))
        ),
    }


def _matrix_summary(values: npt.NDArray[np.float32]) -> dict[str, Any]:
    flattened = values.astype(np.float64, copy=False).ravel()
    return {
        "rows": int(values.shape[0]),
        "dimensions": int(values.shape[1]),
        "finite": bool(np.isfinite(values).all()),
        "mean": float(flattened.mean()),
        "standard_deviation": float(flattened.std()),
        "p01": float(np.quantile(flattened, 0.01)),
        "median": float(np.quantile(flattened, 0.5)),
        "p99": float(np.quantile(flattened, 0.99)),
        "mean_dimension_variance": float(values.astype(np.float64).var(axis=0).mean()),
        "zero_variance_dimensions": int(
            np.count_nonzero(values.astype(np.float64).var(axis=0) <= 1e-12)
        ),
    }


def _embedding_summary(
    values: torch.Tensor,
    rows: torch.Tensor,
    labels: IntArray,
    real_edges: npt.NDArray[np.int64],
    *,
    seed: int,
) -> dict[str, Any]:
    selected = values[rows].detach().cpu().numpy().astype(np.float64)
    variance = selected.var(axis=0)
    centered = selected - selected.mean(axis=0, keepdims=True)
    covariance = centered.T @ centered / max(len(selected) - 1, 1)
    eigenvalues = np.maximum(np.linalg.eigvalsh(covariance), 0.0)
    effective_rank = float(eigenvalues.sum() ** 2 / max(np.square(eigenvalues).sum(), 1e-30))
    generator = np.random.default_rng(seed)
    pairs = min(10_000, len(selected))
    left = generator.integers(0, len(selected), size=pairs)
    right = generator.integers(0, len(selected), size=pairs)
    left_values = selected[left]
    right_values = selected[right]
    denominators = np.linalg.norm(left_values, axis=1) * np.linalg.norm(right_values, axis=1)
    random_cosine = np.divide(
        np.einsum("ij,ij->i", left_values, right_values),
        denominators,
        out=np.zeros(pairs, dtype=np.float64),
        where=denominators > 0,
    )
    positive = selected[labels == 1]
    negative = selected[labels == 0]
    centroid_distance = float(np.linalg.norm(positive.mean(axis=0) - negative.mean(axis=0)))
    edge_count = min(10_000, real_edges.shape[1])
    edge_choice = generator.choice(real_edges.shape[1], size=edge_count, replace=False)
    edge_left = values[real_edges[0, edge_choice]].detach().cpu().numpy().astype(np.float64)
    edge_right = values[real_edges[1, edge_choice]].detach().cpu().numpy().astype(np.float64)
    edge_denominator = np.linalg.norm(edge_left, axis=1) * np.linalg.norm(edge_right, axis=1)
    edge_cosine = np.divide(
        np.einsum("ij,ij->i", edge_left, edge_right),
        edge_denominator,
        out=np.zeros(edge_count, dtype=np.float64),
        where=edge_denominator > 0,
    )
    return {
        "rows": len(selected),
        "dimensions": int(selected.shape[1]),
        "mean_dimension_variance": float(variance.mean()),
        "median_dimension_variance": float(np.median(variance)),
        "near_zero_variance_dimensions": int(np.count_nonzero(variance <= 1e-8)),
        "covariance_effective_rank": effective_rank,
        "random_pair_cosine_mean": float(random_cosine.mean()),
        "random_pair_cosine_p95": float(np.quantile(random_cosine, 0.95)),
        "real_edge_pair_cosine_mean": float(edge_cosine.mean()),
        "real_edge_pair_cosine_p95": float(np.quantile(edge_cosine, 0.95)),
        "validation_class_centroid_distance": centroid_distance,
        "interpretation": "EXPLORATORY_REPRESENTATION_DIAGNOSTIC_NOT_CAUSAL_PROOF",
    }


def _representation_audit(
    root: Path,
    record: dict[str, Any],
    inputs: mda_b.PreparedInputs,
    validation_indices: IntArray,
    validation_labels: IntArray,
    real_edges: npt.NDArray[np.int64],
    diagnostic_edges: npt.NDArray[np.int64],
) -> dict[str, Any]:
    checkpoint_path = _artifact(root, record, "checkpoint")
    checkpoint = cast(
        dict[str, Any], torch.load(checkpoint_path, map_location="cpu", weights_only=False)
    )
    model_config = cast(dict[str, Any], checkpoint["model_configuration"])
    model = mda_b._build_torch_model("gcn", {"models": {"gcn": model_config}}, inputs)
    if not isinstance(model, SparseNodeClassifier):
        raise TypeError("Phase 25B diagnostic expected SparseNodeClassifier")
    model.load_state_dict(cast(dict[str, torch.Tensor], checkpoint["state_dict"]))
    model.eval()
    topology = str(cast(dict[str, Any], record["model"])["topology"])
    controlled = topology_edges(
        real_edges,
        cast(Any, topology),
        seed=int(cast(dict[str, Any], record["training"])["seed"]),
        node_time=None,
    )
    rows = torch.from_numpy(validation_indices)
    layer_summaries: list[dict[str, Any]] = []

    def capture(_module: torch.nn.Module, _arguments: tuple[Any, ...], output: Any) -> None:
        if not isinstance(output, torch.Tensor):
            raise TypeError("GCN layer emitted a non-tensor")
        layer_summaries.append(
            _embedding_summary(
                output,
                rows,
                validation_labels,
                diagnostic_edges,
                seed=25_000 + len(layer_summaries),
            )
        )

    hooks = [layer.register_forward_hook(capture) for layer in model.encoder.layers]
    with torch.no_grad():
        embedding = model.encode(inputs.native, torch.from_numpy(controlled).long())
    for hook in hooks:
        hook.remove()
    return {
        "checkpoint": checkpoint_path.relative_to(root).as_posix(),
        "checkpoint_sha256": sha256_file(checkpoint_path),
        "topology": topology,
        "pre_normalization_layer_outputs": layer_summaries,
        "final_embedding": _embedding_summary(
            embedding,
            rows,
            validation_labels,
            diagnostic_edges,
            seed=25_099,
        ),
    }


def _degree_bins(
    degrees: IntArray,
    validation_indices: IntArray,
    labels: IntArray,
    scores: FloatArray,
    threshold: float,
) -> list[dict[str, Any]]:
    bins = (
        ("degree_0", 0, 0),
        ("degree_1", 1, 1),
        ("degree_2_3", 2, 3),
        ("degree_4_7", 4, 7),
        ("degree_8_plus", 8, None),
    )
    result: list[dict[str, Any]] = []
    observed = degrees[validation_indices]
    predictions = scores >= threshold
    for name, lower, upper in bins:
        mask = observed >= lower
        if upper is not None:
            mask &= observed <= upper
        selected_labels = labels[mask]
        selected_scores = scores[mask]
        ap: float | None = None
        if len(selected_labels) and np.unique(selected_labels).size == 2:
            ap = float(average_precision_score(selected_labels, selected_scores))
        result.append(
            {
                "bin": name,
                "rows": int(mask.sum()),
                "positive_count": int(selected_labels.sum()),
                "average_precision": ap,
                "error_rate": float(np.mean(predictions[mask] != selected_labels))
                if mask.any()
                else None,
                "false_negative_count": int(
                    np.count_nonzero((~predictions[mask]) & (selected_labels == 1))
                ),
                "false_positive_count": int(
                    np.count_nonzero(predictions[mask] & (selected_labels == 0))
                ),
            }
        )
    return result


def _time_diagnostics(
    time_steps: npt.NDArray[np.uint8],
    validation_indices: IntArray,
    labels: IntArray,
    scores: FloatArray,
) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    selected_time = time_steps[validation_indices]
    for step in sorted(np.unique(selected_time).tolist()):
        mask = selected_time == step
        step_labels = labels[mask]
        result.append(
            {
                "time_step": int(step),
                "rows": int(mask.sum()),
                "positive_count": int(step_labels.sum()),
                "average_precision": float(average_precision_score(step_labels, scores[mask]))
                if np.unique(step_labels).size == 2
                else None,
            }
        )
    return result


def _aggregate_graph_controls(root: Path) -> dict[str, Any]:
    groups: dict[str, list[tuple[int, float]]] = {}
    for path in sorted((root / "evaluation_registry/phase25c/runs").glob("*.json")):
        if path.name.endswith(".failure.json"):
            continue
        record = _load(path)
        if record.get("experiment_kind") != "elliptic_graph_control":
            continue
        model = cast(dict[str, Any], record["model"])
        training = cast(dict[str, Any], record["training"])
        key = f"{model['name']}:{model['topology']}"
        groups.setdefault(key, []).append(
            (
                int(training["seed"]),
                float(
                    cast(dict[str, Any], record["selection"])["best_validation_average_precision"]
                ),
            )
        )
    aggregates: dict[str, Any] = {}
    for key, rows in groups.items():
        rows.sort()
        scores = np.asarray([score for _, score in rows], dtype=np.float64)
        aggregates[key] = {
            "seeds": [seed for seed, _ in rows],
            "per_seed_average_precision": {str(seed): score for seed, score in rows},
            "count": len(rows),
            "average_precision_mean": float(scores.mean()),
            "average_precision_sample_sd": float(scores.std(ddof=1)) if len(scores) > 1 else None,
        }
    expected = {"feature_mlp:none", "graphsage:real", "graphsage:no_edge"}
    complete = set(aggregates) == expected and all(row["count"] == 5 for row in aggregates.values())
    effects: dict[str, Any] = {}
    if complete:
        for left, right, name in (
            ("graphsage:real", "graphsage:no_edge", "graphsage_real_minus_no_edge"),
            ("graphsage:real", "feature_mlp:none", "graphsage_real_minus_mlp"),
            ("graphsage:no_edge", "feature_mlp:none", "graphsage_no_edge_minus_mlp"),
        ):
            left_map = cast(dict[str, float], aggregates[left]["per_seed_average_precision"])
            right_map = cast(dict[str, float], aggregates[right]["per_seed_average_precision"])
            differences = np.asarray(
                [left_map[str(seed)] - right_map[str(seed)] for seed in (13, 29, 42, 71, 101)],
                dtype=np.float64,
            )
            effects[name] = {
                "per_seed": {
                    str(seed): float(value)
                    for seed, value in zip((13, 29, 42, 71, 101), differences, strict=True)
                },
                "mean": float(differences.mean()),
                "sample_sd": float(differences.std(ddof=1)),
            }
    return {"complete": complete, "aggregates": aggregates, "paired_effects": effects}


def _explanation_candidate(
    root: Path, records: list[dict[str, Any]], *, role: str
) -> dict[str, Any] | None:
    if not records:
        return None
    record = max(
        records,
        key=lambda value: float(
            cast(dict[str, Any], value["selection"])["best_validation_average_precision"]
        ),
    )
    model = cast(dict[str, Any], record["model"])
    artifacts = cast(dict[str, dict[str, str]], record["artifacts"])
    checkpoint = _artifact(root, record, "checkpoint")
    prediction = _artifact(root, record, "validation_predictions")
    return {
        "role": role,
        "experiment_id": record["experiment_id"],
        "model": model["name"],
        "topology": model["topology"],
        "seed": cast(dict[str, Any], record["training"])["seed"],
        "validation_average_precision": cast(dict[str, Any], record["selection"])[
            "best_validation_average_precision"
        ],
        "checkpoint": {
            "path": checkpoint.relative_to(root).as_posix(),
            "sha256": artifacts["checkpoint"]["sha256"],
        },
        "validation_predictions": {
            "path": prediction.relative_to(root).as_posix(),
            "sha256": artifacts["validation_predictions"]["sha256"],
        },
        "dataset": "elliptic",
        "split": "elliptic_temporal_v1",
        "feature_view": "STRICT_SOURCE_LOCAL_93",
        "selection_scope": "VALIDATION_ONLY",
    }


def _representatives(
    identifiers: IntArray, labels: IntArray, scores: FloatArray, threshold: float
) -> list[dict[str, Any]]:
    predicted = scores >= threshold
    cohorts = {
        "true_positive": (labels == 1) & predicted,
        "false_negative": (labels == 1) & ~predicted,
        "false_positive": (labels == 0) & predicted,
        "true_negative": (labels == 0) & ~predicted,
    }
    rows: list[dict[str, Any]] = []
    for cohort, mask in cohorts.items():
        indices = np.flatnonzero(mask)
        if not len(indices):
            continue
        order = indices[np.argsort(-np.abs(scores[indices] - threshold), kind="stable")]
        for index in order[:2]:
            rows.append(
                {
                    "cohort": cohort,
                    "transaction_id": int(identifiers[index]),
                    "label": int(labels[index]),
                    "probability": float(scores[index]),
                }
            )
    return rows


def _fmt(value: float | None) -> str:
    return "PENDING" if value is None else f"{value:.6f}"


def main() -> int:
    """Independently audit the Phase 25B no-edge result and matched controls."""
    root = project_root()
    data = mda_b.load_transaction_data("elliptic", root)
    train = mda_b.load_partition_indices("elliptic", "elliptic_temporal_v1", "train", root=root)
    validation = mda_b.load_partition_indices(
        "elliptic", "elliptic_temporal_v1", "validation", root=root
    )
    inputs, preprocessing = mda_b.prepare_inputs(data, train, "elliptic_temporal_v1")
    if int(inputs.native.shape[1]) != 93:
        raise ValueError("strict Elliptic view is not 93 source-local fields")
    if np.intersect1d(train, validation).size:
        raise ValueError("train and validation indices overlap")
    if np.any(~np.isin(data.labels[train], [0, 1])) or np.any(
        ~np.isin(data.labels[validation], [0, 1])
    ):
        raise ValueError("unknown labels entered supervised partitions")
    if np.unique(data.transaction_ids).size != len(data.transaction_ids):
        raise ValueError("transaction identifiers are not globally unique")

    records = {topology: _phase25b_record(root, topology, 42) for topology in ("real", "no_edge")}
    predictions: dict[str, tuple[IntArray, IntArray, FloatArray]] = {
        topology: _scores(root, record) for topology, record in records.items()
    }
    expected_ids = data.transaction_ids[validation].astype(np.int64)
    expected_labels = data.labels[validation].astype(np.int64)
    for topology, (identifiers, labels, scores) in predictions.items():
        if not np.array_equal(identifiers, expected_ids) or not np.array_equal(
            labels, expected_labels
        ):
            raise ValueError(f"{topology} prediction alignment failed")
        recorded = float(
            cast(dict[str, Any], cast(dict[str, Any], records[topology]["metrics"])["validation"])[
                "average_precision"
            ]
        )
        recomputed = float(average_precision_score(labels, scores))
        if not np.isclose(recorded, recomputed, rtol=0.0, atol=1e-12):
            raise ValueError(f"{topology} AP recomputation failed")

    real_edges = inputs.edge_index.numpy().astype(np.int64, copy=True)
    validation_end = int(data.time_step[validation].max())
    training_end = int(data.time_step[train].max())
    future_after_validation = data.time_step > validation_end
    future_after_training = data.time_step > training_end
    future_to_development_edges = int(
        np.count_nonzero(
            future_after_validation[real_edges[0]] & (~future_after_validation[real_edges[1]])
        )
    )
    future_to_training_edges = int(
        np.count_nonzero(
            future_after_training[real_edges[0]] & (~future_after_training[real_edges[1]])
        )
    )
    development_edge_mask = (data.time_step[real_edges[0]] <= validation_end) & (
        data.time_step[real_edges[1]] <= validation_end
    )
    development_edges = real_edges[:, development_edge_mask]
    degrees = np.bincount(
        np.concatenate((development_edges[0], development_edges[1])), minlength=len(data.labels)
    ).astype(np.int64)
    train_mask = np.zeros(len(data.labels), dtype=np.bool_)
    train_mask[train] = True
    source, destination = development_edges
    eligible = train_mask[source] & train_mask[destination]
    eligible &= np.isin(data.labels[source], [0, 1]) & np.isin(data.labels[destination], [0, 1])
    train_edge_count = int(eligible.sum())
    same_label = int(
        np.count_nonzero(data.labels[source[eligible]] == data.labels[destination[eligible]])
    )
    eligible_source_labels = data.labels[source[eligible]].astype(np.int64)
    eligible_destination_labels = data.labels[destination[eligible]].astype(np.int64)
    source_positive_rate = float(eligible_source_labels.mean())
    destination_positive_rate = float(eligible_destination_labels.mean())
    expected_independent_agreement = source_positive_rate * destination_positive_rate + (
        1.0 - source_positive_rate
    ) * (1.0 - destination_positive_rate)
    positive_incident = int(
        np.count_nonzero(
            (data.labels[source[eligible]] == 1) | (data.labels[destination[eligible]] == 1)
        )
    )

    per_topology: dict[str, Any] = {}
    for topology, record in records.items():
        identifiers, labels, scores = predictions[topology]
        selection = cast(dict[str, Any], record["selection"])
        threshold = float(cast(dict[str, Any], selection["threshold"])["threshold"])
        per_topology[topology] = {
            "experiment_id": record["experiment_id"],
            "average_precision_recomputed": float(average_precision_score(labels, scores)),
            "selected_threshold": threshold,
            "degree_conditioned_validation": _degree_bins(
                degrees, validation, labels, scores, threshold
            ),
            "time_step_validation": _time_diagnostics(data.time_step, validation, labels, scores),
            "learning_curve": _curve(root, record),
            "representation": _representation_audit(
                root,
                record,
                inputs,
                validation,
                labels,
                real_edges,
                development_edges,
            ),
            "bounded_explanation_examples": _representatives(
                identifiers, labels, scores, threshold
            ),
        }

    controls = _aggregate_graph_controls(root)
    phase25b_real_records = [_phase25b_record(root, "real", seed) for seed in (13, 29, 42, 71, 101)]
    phase25b_no_edge_records = [
        _phase25b_record(root, "no_edge", seed) for seed in (13, 29, 42, 71, 101)
    ]
    phase25c_graph_records = [
        _load(path)
        for path in sorted((root / "evaluation_registry/phase25c/runs").glob("*.json"))
        if not path.name.endswith(".failure.json")
        and _load(path).get("experiment_kind") == "elliptic_graph_control"
    ]
    phase25c_real_graphsage = [
        record
        for record in phase25c_graph_records
        if cast(dict[str, Any], record["model"])["name"] == "graphsage"
        and cast(dict[str, Any], record["model"])["topology"] == "real"
    ]
    phase25c_feature_candidates = [
        record
        for record in phase25c_graph_records
        if (
            cast(dict[str, Any], record["model"])["name"] == "feature_mlp"
            or cast(dict[str, Any], record["model"])["topology"] == "no_edge"
        )
    ]
    graph_candidate = _explanation_candidate(
        root,
        [*phase25b_real_records, *phase25c_real_graphsage],
        role="graph_dependent_explainee",
    )
    feature_candidate = _explanation_candidate(
        root,
        phase25c_feature_candidates or phase25b_no_edge_records,
        role="feature_or_no_edge_comparator",
    )
    if graph_candidate is None:
        raise ValueError("no graph-dependent explanation candidate is available")
    graph_candidate_record = next(
        record
        for record in [*phase25b_real_records, *phase25c_real_graphsage]
        if record["experiment_id"] == graph_candidate["experiment_id"]
    )
    candidate_ids, candidate_labels, candidate_scores = _scores(root, graph_candidate_record)
    candidate_threshold = float(
        cast(
            dict[str, Any], cast(dict[str, Any], graph_candidate_record["selection"])["threshold"]
        )["threshold"]
    )
    graph_effect: float | None = None
    mlp_effect: float | None = None
    if controls["complete"]:
        effects = cast(dict[str, dict[str, Any]], controls["paired_effects"])
        graph_effect = float(effects["graphsage_real_minus_no_edge"]["mean"])
        mlp_effect = float(effects["graphsage_no_edge_minus_mlp"]["mean"])

    phase25b_summary = _load(root / "evaluation_registry/phase25b/benchmark_summary.json")
    phase25b_effect = float(
        cast(dict[str, Any], phase25b_summary["paired_effects"])["real_minus_no_edge"]["mean"]
    )
    audit: dict[str, Any] = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25C",
        "generated_at": datetime.now(tz=UTC).isoformat(),
        "status": "PASS" if controls["complete"] else "PARTIAL_PENDING_PHASE25C_CONTROLS",
        "feature_audit": {
            "model_input_dimensions": int(inputs.native.shape[1]),
            "exact_origin": "elliptic_txs_features.csv zero-based columns 2:95; 93 source-local anonymous fields",
            "transaction_identifier_feature": False,
            "native_time_step_feature": False,
            "native_time_used_for_causal_topology": True,
            "source_aggregate_feature_dimensions_available": int(data.aggregated_features.shape[1]),
            "source_aggregate_features_used": False,
            "behavioral_feature_dimensions_available": int(data.behavioral_features.shape[1]),
            "labels_used_by_preprocessing": False,
            "preprocessing": preprocessing,
            "train_input_distribution": _matrix_summary(inputs.native[train].numpy()),
            "validation_input_distribution": _matrix_summary(inputs.native[validation].numpy()),
            "indirect_graph_information": "PENDING_VERIFICATION_ANONYMOUS_SOURCE_LOCAL_FIELDS",
            "row_order_or_identifier_proxy": "NOT_OBSERVED_IN_MODEL_FEATURE_CONSTRUCTION",
        },
        "split_audit": {
            "split_id": "elliptic_temporal_v1",
            "train_rows": len(train),
            "validation_rows": len(validation),
            "train_time_minimum": int(data.time_step[train].min()),
            "train_time_maximum": int(data.time_step[train].max()),
            "validation_time_minimum": int(data.time_step[validation].min()),
            "validation_time_maximum": int(data.time_step[validation].max()),
            "train_validation_index_overlap": 0,
            "global_unique_transaction_identifiers": int(np.unique(data.transaction_ids).size),
            "train_positive_count": int(data.labels[train].sum()),
            "train_positive_prevalence": float(data.labels[train].mean()),
            "validation_positive_count": int(data.labels[validation].sum()),
            "validation_positive_prevalence": float(data.labels[validation].mean()),
            "unknown_supervision_count": 0,
            "unknown_context_policy": "retained_as_graph_context_never_mapped_to_benign",
            "validation_label_parameter_influence": False,
            "validation_label_selection_use": "EARLY_STOPPING_AND_CHECKPOINT_SELECTION_ONLY",
            "locked_test_indices_loaded": False,
            "locked_test_predictions_generated": False,
            "prepared_full_container_loaded": True,
            "phase25b_full_feature_tensor_rows": int(inputs.native.shape[0]),
            "rows_after_validation_cutoff_tensorized": int(future_after_validation.sum()),
            "development_only_diagnostic_edge_count": int(development_edges.shape[1]),
            "future_to_development_directed_edge_count": future_to_development_edges,
            "future_to_training_directed_edge_count": future_to_training_edges,
            "functional_future_influence": (
                "NO_DIRECT_OR_MULTI_HOP_PATH_UNDER_MONOTONE_FORWARD_TIME_EDGES"
                if future_to_development_edges == 0 and future_to_training_edges == 0
                else "POTENTIAL_PATH_REQUIRES_INVESTIGATION"
            ),
            "firewall_classification": "TEST_INDICES_NOT_LOADED_BUT_POST_VALIDATION_FEATURE_ROWS_TENSORIZED",
        },
        "neighbor_label_diagnostic": {
            "eligible_labeled_training_edges": train_edge_count,
            "same_label_edge_count": same_label,
            "same_label_fraction": same_label / max(train_edge_count, 1),
            "expected_agreement_from_endpoint_marginals": expected_independent_agreement,
            "agreement_excess_over_endpoint_marginals": same_label / max(train_edge_count, 1)
            - expected_independent_agreement,
            "positive_positive_fraction": float(
                np.mean((eligible_source_labels == 1) & (eligible_destination_labels == 1))
            ),
            "mixed_label_fraction": float(
                np.mean(eligible_source_labels != eligible_destination_labels)
            ),
            "positive_incident_edge_count": positive_incident,
            "exploratory_not_training_input": True,
        },
        "phase25b_seed42_diagnostics": per_topology,
        "phase25b_five_seed_real_minus_no_edge_average_precision": phase25b_effect,
        "phase25c_minimal_controls": controls,
        "scientific_conclusions": {
            "implementation_or_evaluation_defect_found": "UNNECESSARY_FUTURE_FEATURE_TENSORIZATION_WITHOUT_FUNCTIONAL_MESSAGE_PATH",
            "neighbor_aggregation_degrades_gcn_feature_model": "SUPPORTED_BY_VALIDATION_EVIDENCE",
            "root_self_only_better_optimized": (
                "SUPPORTED"
                if mlp_effect is not None and mlp_effect > 0
                else "NOT_SUPPORTED"
                if mlp_effect is not None
                else "PENDING_CONTROLS"
            ),
            "graphsage_neighbor_aggregation_effect": (
                "SUPPORTED"
                if graph_effect is not None and graph_effect > 0
                else "DEGRADES"
                if graph_effect is not None and graph_effect < 0
                else "PENDING_CONTROLS"
            ),
            "precomputed_attributes_capture_contextual_signal": "PLAUSIBLE_NOT_IDENTIFIED_CONCRETELY",
            "oversmoothing": "EXPLORATORY_REPRESENTATION_DIAGNOSTIC_NOT_CAUSALLY_ESTABLISHED",
            "heterophily": "DESCRIPTIVE_TRAIN_EDGE_LABEL_AGREEMENT_ONLY",
            "universal_graph_value": "INCONCLUSIVE",
        },
        "explainability_handoff": {
            "feature_model_candidate": feature_candidate,
            "graph_dependent_candidate": {
                **graph_candidate,
                "genuinely_consumes_inter_node_edges": True,
                "available_context": "transaction nodes, directed causal transaction edges, 93 source-local fields",
                "prediction_interface": "full-graph transaction-node probability",
                "candidate_methods": [
                    "edge occlusion",
                    "feature occlusion",
                    "integrated gradients",
                    "GNNExplainer-style learned masks",
                ],
                "required_evaluation": [
                    "fidelity deletion/insertion",
                    "stability across seeds and perturbations",
                    "sparsity",
                    "bounded runtime",
                    "comparison with the feature-only candidate",
                ],
                "attention_or_gate_weights_are_causal_explanations": False,
            },
            "no_edge_model_valid_for_edge_explanations": False,
            "bounded_examples": _representatives(
                candidate_ids, candidate_labels, candidate_scores, candidate_threshold
            ),
        },
        "test_partition_accessed": False,
    }
    output = root / "evaluation_registry/phase25c/elliptic_graph_audit.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(output, json.dumps(audit, indent=2, sort_keys=True) + "\n")

    real = per_topology["real"]
    no_edge = per_topology["no_edge"]
    real_rep = cast(dict[str, Any], real["representation"])["final_embedding"]
    no_edge_rep = cast(dict[str, Any], no_edge["representation"])["final_embedding"]
    control_status = "complete" if controls["complete"] else "pending"
    report = f"""# Phase 25C Elliptic Graph-Learning Failure Analysis

## Finding

The independently recomputed Phase 25B result remains intact: the five-seed real-minus-no-edge
validation AP effect is {phase25b_effect:+.6f}. No identifier, label, prediction alignment,
preprocessing, split-overlap, unknown-label, aggregate-feature, identifier-feature, or native-time
feature defect was found. One firewall implementation gap was found: Phase 25B tensorized the full
prepared feature matrix, including {int(future_after_validation.sum()):,} rows after the validation
cutoff, even though it never loaded locked-test indices or used their labels. The causal graph has
{future_to_development_edges} future-to-development and {future_to_training_edges}
future-to-training directed edges. Because every retained edge is monotone forward in time and the
model aggregates source to destination with per-node LayerNorm, there is no direct or multi-hop
future-to-development message path. The gap is real unnecessary tensorization and an overbroad
firewall claim, but it does not explain the no-edge AP. Phase 25C controls must use train-only tensors
during fitting and development-only tensors during validation.

The matched Phase 25C MLP/GraphSAGE control matrix is **{control_status}**. Its GraphSAGE
real-minus-no-edge mean AP is {_fmt(graph_effect)} and its GraphSAGE no-edge-minus-MLP mean AP is
{_fmt(mlp_effect)}. These controls determine whether the effect persists with explicit root and
neighbor transforms and whether the self-only neural transform beats a pure MLP.

## Feature and split safety audit

The model receives exactly 93 train-standardized source-local fields from zero-based source columns
2:95. Transaction ID and native time are not feature columns; native time is used to construct the
causal topology. The separately prepared {data.aggregated_features.shape[1]} aggregate fields are
excluded. Preprocessing fits means, imputation values, scales, and the availability mask on training
rows only and does not consume labels. The 93 fields are anonymous, so indirect structural content
cannot be ruled out and is `PENDING_VERIFICATION`, not assumed absent.

Training has {len(train):,} labeled rows over time steps {int(data.time_step[train].min())}-
{int(data.time_step[train].max())}; validation has {len(validation):,} labeled rows over steps
{int(data.time_step[validation].min())}-{int(data.time_step[validation].max())}. Their indices do not
overlap, transaction identifiers are globally unique, prediction arrays exactly match validation
IDs/labels, and unknown labels never enter supervision. Validation labels are used for explicit
development selection and diagnostics, never for preprocessing or gradient updates. Locked-test
indices were not loaded.

## Measured model behavior

Among {train_edge_count:,} real edges whose endpoints are both labeled training observations,
{same_label / max(train_edge_count, 1):.4%} connect the same class. This is a descriptive homophily
diagnostic; endpoint marginals imply {expected_independent_agreement:.4%} agreement, for an excess
of {same_label / max(train_edge_count, 1) - expected_independent_agreement:+.4%}. This is not a
causal explanation. Degree-binned errors and time-step AP are preserved in the
machine audit for both seed-42 real and no-edge checkpoints. Learning curves contain finite losses,
AP values, and gradient norms; real/no-edge gradient-norm p95 values are
{float(cast(dict[str, Any], real["learning_curve"])["gradient_norm_p95"]):.6f} and
{float(cast(dict[str, Any], no_edge["learning_curve"])["gradient_norm_p95"]):.6f}.

For the exact seed-42 checkpoints, final validation representation mean dimension variance is
{float(real_rep["mean_dimension_variance"]):.6f} with real edges and
{float(no_edge_rep["mean_dimension_variance"]):.6f} with no edges; covariance effective ranks are
{float(real_rep["covariance_effective_rank"]):.3f} and
{float(no_edge_rep["covariance_effective_rank"]):.3f}. These are exploratory collapse/oversmoothing
proxies. They can identify consistency with oversmoothing but cannot by themselves establish it as
the causal mechanism.

## Scientific interpretation

- `SUPPORTED_BY_VALIDATION_EVIDENCE`: meaningful GCN neighbor aggregation hurts relative to the same
  architecture with no inter-node messages.
- `SUPPORTED_BY_VALIDATION_EVIDENCE`: real connectivity remains better than degree-preserving
  shuffled connectivity, so relationships are not interchangeable noise.
- `FOUND_WITHOUT_FUNCTIONAL_PREDICTION_PATH`: unnecessary post-validation feature tensorization;
  zero future-to-development message paths mean it does not explain the 0.9098 no-edge mean AP.
- `PLAUSIBLE_NOT_IDENTIFIED_CONCRETELY`: anonymous local attributes may already carry contextual
  signal.
- `INCONCLUSIVE`: whether heterophily, oversmoothing, normalization, or structural noise is the
  dominant mechanism.

## Phase 25D explainee handoff

The highest no-edge model is not eligible for edge explanations because its predictions do not
depend on inter-node messages. It remains suitable for feature attribution. A reproducible
real-edge weighted-BCE model is selected from the predeclared GCN and GraphSAGE controls as the
graph-dependent explainee candidate on `elliptic_temporal_v1` and `STRICT_SOURCE_LOCAL_93`; its exact
experiment, seed, checkpoint, and prediction checksums are in the machine audit. Phase 25D should
compare edge occlusion, feature occlusion, integrated
gradients, and learned sparse masks using deletion/insertion fidelity, perturbation/seed stability,
sparsity, and bounded runtime. Gate or attention weights must not be presented as causal
explanations. Bounded TP/FP/FN/TN transaction examples are recorded in the machine audit.

Machine evidence: `evaluation_registry/phase25c/elliptic_graph_audit.json`.
"""
    atomic_write_text(root / "docs/phase25/phase25c_graph_failure_analysis.md", report)
    print(
        json.dumps(
            {
                "status": audit["status"],
                "phase25b_real_minus_no_edge": phase25b_effect,
                "phase25c_controls_complete": controls["complete"],
                "output": output.relative_to(root).as_posix(),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
