"""MDA-B validation-first development, test firewall, and Elliptic evidence.

All model selection consumes training and validation partitions only.  Locked-test
indices are loaded only after an immutable configuration/checkpoint fingerprint has
been reserved in the sprint firewall.
"""

from __future__ import annotations

import hashlib
import json
import pickle
import platform
import random
import subprocess
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal, cast

import numpy as np
import numpy.typing as npt
import torch
import yaml
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, log_loss, precision_recall_curve
from torch import nn

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.evaluation.classical import model_scores
from cetra_aml.evaluation.metrics import evaluate_binary
from cetra_aml.losses.rare_event import (
    cetra_rare_transaction_loss,
    training_class_weights,
)
from cetra_aml.models.portability import (
    CHANNELS,
    PortableTransactionModel,
    SparseNodeClassifier,
    build_causal_context,
    parameter_counts,
    task_adapter,
)

FloatArray = npt.NDArray[np.float64]
Float32Array = npt.NDArray[np.float32]
IntArray = npt.NDArray[np.int64]

SPRINT_ID = "MULTI_DATASET_ACTIVATION_B"
MDA_B_MODELS = (
    "feature_baseline",
    "gcn",
    "graphsage",
    "gat",
    "temporal_gnn",
    "cetra_motif_elliptic",
    "cetra_rare_frozen",
    "cetra_rare_adapted",
)
ELLIPTIC_SPLITS = ("elliptic_stratified_random_v1", "elliptic_temporal_v1")
DEVELOPMENT_PATH = Path("evaluation_registry/mda_b_development_trials.yaml")
FROZEN_PATH = Path("evaluation_registry/mda_b_frozen_configs.yaml")
FIREWALL_PATH = Path("evaluation_registry/mda_b_test_firewall.yaml")
EVIDENCE_PATH = Path("evaluation_registry/mda_b_evidence.json")


@dataclass(frozen=True, slots=True)
class MdaBRunRequest:
    """One dataset/model/split MDA-B request."""

    dataset_id: str
    model_name: str
    split_id: str
    seed: int = 42
    profile: Literal["smoke", "development", "canonical"] = "development"


@dataclass(frozen=True, slots=True)
class TransactionData:
    """Prepared transaction-node view with labels preserved exactly as sourced."""

    dataset_id: str
    transaction_ids: npt.NDArray[np.uint64]
    time_step: npt.NDArray[np.uint8]
    local_features: Float32Array
    aggregated_features: Float32Array
    behavioral_features: Float32Array
    labels: npt.NDArray[np.int8]
    edge_index: npt.NDArray[np.int64]
    dataset_fingerprint: str
    prepared_checksum: str


@dataclass(slots=True)
class PreparedInputs:
    """Train-only-transformed model inputs and cached causal contexts."""

    native: torch.Tensor
    temporal: torch.Tensor
    structural: torch.Tensor
    motif: torch.Tensor
    edge_index: torch.Tensor
    feature_policy: str
    feature_fingerprint: str
    topology_policy: str


def _root(root: Path | None = None) -> Path:
    return root if root is not None else project_root()


def _now() -> str:
    return datetime.now(tz=UTC).isoformat()


def _seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def _read_yaml(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a mapping")
    return cast(dict[str, Any], value)


def _write_yaml(path: Path, value: object) -> None:
    atomic_write_text(path, yaml.safe_dump(value, sort_keys=False, width=100))


def _write_json(path: Path, value: object) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def load_mda_b_config(root: Path | None = None) -> dict[str, Any]:
    """Load the predeclared MDA-B canonical search/configuration contract."""
    return _read_yaml(_root(root) / "configs/models/mda_b/canonical.yaml")


def _dataset_directory(dataset_id: str) -> str:
    if dataset_id not in {"elliptic", "elliptic_plus_plus"}:
        raise ValueError("scientific MDA-B transaction runs support Elliptic views only")
    return dataset_id


def load_transaction_data(dataset_id: str, root: Path | None = None) -> TransactionData:
    """Load one independently prepared MDA-A transaction view without relabeling unknowns."""
    base = _root(root)
    directory = _dataset_directory(dataset_id)
    manifest = json.loads(
        (base / "data/prepared" / directory / "manifest.json").read_text(encoding="utf-8")
    )
    artifact = base / str(manifest["artifact"])
    if sha256_file(artifact) != manifest["artifact_sha256"]:
        raise ValueError(f"{dataset_id} prepared checksum mismatch")
    with np.load(artifact, allow_pickle=False) as arrays:
        labels = arrays["label"].astype(np.int8, copy=True)
        if np.any(~np.isin(labels, [-2, -1, 0, 1])):
            raise ValueError("source labels contain unsupported values")
        return TransactionData(
            dataset_id=dataset_id,
            transaction_ids=arrays["transaction_ids"].astype(np.uint64, copy=True),
            time_step=arrays["time_step"].astype(np.uint8, copy=True),
            local_features=arrays["local_features"].astype(np.float32, copy=True),
            aggregated_features=arrays["aggregated_features"].astype(np.float32, copy=True),
            behavioral_features=arrays["behavioral_features"].astype(np.float32, copy=True),
            labels=labels,
            edge_index=arrays["edge_index"].astype(np.int64, copy=True),
            dataset_fingerprint=str(manifest["fingerprint"]),
            prepared_checksum=str(manifest["artifact_sha256"]),
        )


def _split_manifest(dataset_id: str, split_id: str, root: Path) -> dict[str, Any]:
    path = root / "data_registry/split_indices" / dataset_id / f"{split_id}.json"
    if not path.exists():
        raise FileNotFoundError(f"immutable split manifest unavailable: {path}")
    manifest = cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))
    if not manifest.get("immutable"):
        raise ValueError("MDA-B requires an immutable MDA-A split")
    return manifest


def load_partition_indices(
    dataset_id: str,
    split_id: str,
    partition: Literal["train", "validation", "test"],
    *,
    test_authorized: bool = False,
    root: Path | None = None,
) -> IntArray:
    """Load one split member; locked-test access requires an explicit firewall authorization."""
    if partition == "test" and not test_authorized:
        raise PermissionError("locked test is inaccessible before configuration freeze/reservation")
    base = _root(root)
    manifest = _split_manifest(dataset_id, split_id, base)
    path = base / str(manifest["indices_artifact"])
    if sha256_file(path) != manifest["indices_sha256"]:
        raise ValueError("immutable split indices checksum mismatch")
    with np.load(path, allow_pickle=False) as arrays:
        return cast(IntArray, arrays[partition].astype(np.int64, copy=True))


def _feature_view(dataset_id: str, split_id: str) -> str:
    if dataset_id == "elliptic_plus_plus" and "stratified_random" in split_id:
        return "EPP_TRANSDUCTIVE_LOCAL_AGGREGATE_BEHAVIORAL"
    return "STRICT_SOURCE_LOCAL_93"


def _fit_transform(
    values: Float32Array, train_indices: IntArray
) -> tuple[Float32Array, dict[str, Any]]:
    train = values[train_indices].astype(np.float64, copy=False)
    finite = np.isfinite(train)
    counts = finite.sum(axis=0)
    means = np.divide(
        np.where(finite, train, 0.0).sum(axis=0),
        counts,
        out=np.zeros(train.shape[1], dtype=np.float64),
        where=counts > 0,
    )
    centered = np.where(finite, train - means, 0.0)
    variance = np.divide(
        (centered * centered).sum(axis=0),
        counts,
        out=np.zeros(train.shape[1], dtype=np.float64),
        where=counts > 0,
    )
    scales = np.sqrt(variance)
    keep = (counts > 0) & (scales > 0)
    if not keep.any():
        raise ValueError("feature view has no train-available nonconstant fields")
    scales[~keep] = 1.0
    imputed = np.where(np.isfinite(values), values, means)
    transformed = ((imputed[:, keep] - means[keep]) / scales[keep]).astype(np.float32)
    audit = {
        "fit_partition": "train_only",
        "input_dimension": int(values.shape[1]),
        "output_dimension": int(keep.sum()),
        "mean_checksum": stable_sha256(means.tolist()),
        "scale_checksum": stable_sha256(scales.tolist()),
        "available_feature_mask": keep.tolist(),
        "validation_or_test_statistics_used": False,
    }
    return transformed, audit


def prepare_inputs(
    data: TransactionData,
    train_indices: IntArray,
    split_id: str,
) -> tuple[PreparedInputs, dict[str, Any]]:
    """Fit preprocessing on training only and build the registered sparse topology/context."""
    view = _feature_view(data.dataset_id, split_id)
    if view == "STRICT_SOURCE_LOCAL_93":
        raw_native = data.local_features
    else:
        raw_native = np.column_stack(
            (data.local_features, data.aggregated_features, data.behavioral_features)
        ).astype(np.float32)
    native, preprocessing = _fit_transform(raw_native, train_indices)
    # Context is always derived from the local view so richer E++ source aggregates are not
    # silently reinterpreted as causal graph structure.
    local, local_audit = _fit_transform(data.local_features, train_indices)
    strict = "temporal" in split_id
    context = build_causal_context(
        local,
        data.time_step,
        data.edge_index,
        strict_temporal=strict,
    )
    topology_policy = (
        "STRICT_CAUSAL_TRANSACTION_SUBGRAPH" if strict else "TRANSDUCTIVE_TOPOLOGY_LABEL_MASKED"
    )
    fingerprint_payload = {
        "dataset_fingerprint": data.dataset_fingerprint,
        "split_id": split_id,
        "view": view,
        "preprocessing": preprocessing,
        "local_preprocessing": local_audit,
        "topology_policy": topology_policy,
        "edge_checksum": hashlib.sha256(
            np.ascontiguousarray(context.edge_index).tobytes()
        ).hexdigest(),
    }
    inputs = PreparedInputs(
        native=torch.from_numpy(native),
        temporal=torch.from_numpy(context.temporal),
        structural=torch.from_numpy(context.structural),
        motif=torch.from_numpy(context.motif),
        edge_index=torch.from_numpy(context.edge_index).long(),
        feature_policy=view,
        feature_fingerprint=stable_sha256(fingerprint_payload),
        topology_policy=topology_policy,
    )
    return inputs, {"native": preprocessing, "local_context": local_audit}


def _profile(config: dict[str, Any], profile: str) -> tuple[int, int]:
    if profile == "smoke":
        return 1, 2048
    return int(config["maximum_epochs"]), 0


def _model_config(config: dict[str, Any], model_name: str) -> dict[str, Any]:
    models = config.get("models")
    if not isinstance(models, dict) or not isinstance(models.get(model_name), dict):
        raise KeyError(f"MDA-B model configuration unavailable: {model_name}")
    return cast(dict[str, Any], models[model_name])


def _build_torch_model(
    model_name: str, config: dict[str, Any], inputs: PreparedInputs
) -> nn.Module:
    model = _model_config(config, model_name)
    if model_name in {"gcn", "graphsage", "gat"}:
        return SparseNodeClassifier(
            cast(Literal["gcn", "graphsage", "gat"], model_name),
            int(inputs.native.shape[1]),
            int(model["hidden_dim"]),
            layers=int(model["layers"]),
            dropout=float(model["dropout"]),
        )
    available = tuple(str(value) for value in cast(list[Any], model["available_channels"]))
    return PortableTransactionModel(
        int(inputs.native.shape[1]),
        int(inputs.temporal.shape[1]),
        int(inputs.structural.shape[1]),
        int(inputs.motif.shape[1]),
        latent_dim=int(model["hidden_dim"]),
        available_channels=cast(tuple[Any, ...], available),
        dropout=float(model["dropout"]),
    )


def _forward(
    model: nn.Module, model_name: str, inputs: PreparedInputs
) -> tuple[torch.Tensor, torch.Tensor | None, torch.Tensor | None]:
    if isinstance(model, SparseNodeClassifier):
        embedding = model.encode(inputs.native, inputs.edge_index)
        return model.head(embedding).squeeze(1), embedding, None
    if isinstance(model, PortableTransactionModel):
        output = model(inputs.native, inputs.temporal, inputs.structural, inputs.motif)
        return cast(tuple[torch.Tensor, torch.Tensor, torch.Tensor], output)
    raise TypeError(f"unsupported MDA-B model type for {model_name}")


def _metrics(labels: IntArray, probabilities: FloatArray, seconds: float) -> dict[str, Any]:
    result = evaluate_binary(
        labels,
        probabilities,
        threshold=0.5,
        score_kind="illicit_probability_uncalibrated",
        inference_seconds=seconds,
    )
    prevalence = float(labels.mean())
    result["positive_prevalence"] = prevalence
    result["pr_lift_over_prevalence"] = float(result["illicit_pr_auc"]) / prevalence
    result["bce"] = float(log_loss(labels, probabilities, labels=[0, 1]))
    return result


def _probability_diagnostics(labels: IntArray, probabilities: FloatArray) -> dict[str, Any]:
    def summary(values: FloatArray) -> dict[str, Any]:
        quantiles = np.quantile(values, [0.05, 0.25, 0.5, 0.75, 0.95, 0.99, 0.999])
        return {
            "mean": float(values.mean()),
            "median": float(quantiles[2]),
            "p05": float(quantiles[0]),
            "p25": float(quantiles[1]),
            "p75": float(quantiles[3]),
            "p95": float(quantiles[4]),
            "p99": float(quantiles[5]),
            "p999": float(quantiles[6]),
            "maximum": float(values.max()),
            "fraction_above_0_1": float((values > 0.1).mean()),
            "fraction_above_0_25": float((values > 0.25).mean()),
            "fraction_above_0_5": float((values > 0.5).mean()),
        }

    positive = probabilities[labels == 1]
    negative = probabilities[labels == 0]
    order = np.argsort(-probabilities, kind="stable")
    ranks = np.empty(len(order), dtype=np.int64)
    ranks[order] = np.arange(1, len(order) + 1)
    return {
        "positive_probability": summary(positive),
        "negative_probability": summary(negative),
        "positive_mean_rank": float(ranks[labels == 1].mean()),
        "median_positive_percentile": float(
            np.median(1.0 - (ranks[labels == 1] - 1) / len(labels))
        ),
    }


def _artifact_dir(root: Path) -> Path:
    path = root / "artifacts/mda_b"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _checkpoint_path(root: Path, run_id: str, suffix: str) -> Path:
    return _artifact_dir(root) / f"{run_id}.{suffix}"


def _train_classical(
    estimator_config: dict[str, Any],
    inputs: PreparedInputs,
    labels: npt.NDArray[np.int8],
    train_indices: IntArray,
    validation_indices: IntArray,
    *,
    seed: int,
    run_id: str,
    root: Path,
) -> dict[str, Any]:
    name = str(estimator_config["estimator"])
    if name == "logistic_regression":
        estimator = LogisticRegression(
            C=float(estimator_config["C"]),
            max_iter=int(estimator_config["max_iter"]),
            solver="liblinear",
            random_state=seed,
        )
    elif name == "histogram_gradient_boosting":
        estimator = HistGradientBoostingClassifier(
            learning_rate=float(estimator_config["learning_rate"]),
            max_iter=int(estimator_config["max_iter"]),
            max_leaf_nodes=int(estimator_config["max_leaf_nodes"]),
            random_state=seed,
        )
    else:
        raise ValueError(f"unsupported classical MDA-B estimator: {name}")
    values = inputs.native.numpy().astype(np.float64, copy=False)
    started = time.perf_counter()
    estimator.fit(values[train_indices], labels[train_indices].astype(np.int64))
    train_seconds = time.perf_counter() - started
    inference_started = time.perf_counter()
    scores, score_kind, _ = model_scores(estimator, values[validation_indices])
    inference_seconds = time.perf_counter() - inference_started
    checkpoint = _checkpoint_path(root, run_id, "pkl")
    with checkpoint.open("wb") as stream:
        pickle.dump(estimator, stream, protocol=pickle.HIGHEST_PROTOCOL)
    return {
        "checkpoint": checkpoint,
        "checkpoint_checksum": sha256_file(checkpoint),
        "validation_probabilities": scores,
        "validation_metrics": _metrics(
            labels[validation_indices].astype(np.int64), scores, inference_seconds
        ),
        "score_kind": score_kind,
        "train_seconds": train_seconds,
        "best_epoch": int(getattr(estimator, "n_iter_", 1)),
        "parameters": {"encoder": 0, "head": 0, "total": 0, "estimator_parameters": "N/A"},
    }


def _train_torch(
    model_name: str,
    config: dict[str, Any],
    inputs: PreparedInputs,
    labels: npt.NDArray[np.int8],
    train_indices: IntArray,
    validation_indices: IntArray,
    *,
    seed: int,
    profile: str,
    run_id: str,
    root: Path,
) -> dict[str, Any]:
    _seed(seed)
    model = _build_torch_model(model_name, config, inputs)
    epochs, sample_limit = _profile(config, profile)
    if sample_limit:
        train_indices = train_indices[:sample_limit]
        validation_indices = validation_indices[:sample_limit]
    train_rows = torch.from_numpy(train_indices)
    validation_rows = torch.from_numpy(validation_indices)
    targets = torch.from_numpy(labels.astype(np.float32))
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=float(config["learning_rate"]),
        weight_decay=float(config["weight_decay"]),
    )
    rare = model_name in {"cetra_rare_frozen", "cetra_rare_adapted"}
    rare_config = _model_config(config, model_name) if rare else {}
    weights = (
        training_class_weights(
            targets[train_rows],
            strategy="effective_number",
            beta=float(rare_config["beta"]),
            split="train",
        )
        if rare
        else None
    )
    best_ap = -1.0
    best_epoch = 0
    best_state: dict[str, torch.Tensor] = {}
    best_probabilities = np.empty(0, dtype=np.float64)
    patience = 0
    started = time.perf_counter()
    final_loss = float("nan")
    for epoch in range(1, epochs + 1):
        model.train()
        optimizer.zero_grad(set_to_none=True)
        logits, _, _ = _forward(model, model_name, inputs)
        selected_logits = logits[train_rows]
        selected_labels = targets[train_rows]
        if rare:
            assert weights is not None
            losses, _ = cetra_rare_transaction_loss(
                selected_logits,
                selected_labels,
                inputs.structural[train_rows],
                weights,
                split="train",
                alpha_positive=float(rare_config["alpha_positive"]),
                alpha_negative=float(rare_config["alpha_negative"]),
                gamma_positive=float(rare_config["gamma_positive"]),
                gamma_negative=float(rare_config["gamma_negative"]),
                lambda_ranking=float(rare_config["lambda_ranking"]),
                ranking_temperature=float(rare_config["ranking_temperature"]),
                maximum_pairs=int(rare_config["maximum_pairs"]),
                hard_fraction=float(rare_config["hard_fraction"]),
                seed=seed + epoch,
            )
            loss = losses["total"]
        else:
            loss = torch.nn.functional.binary_cross_entropy_with_logits(
                selected_logits, selected_labels
            )
        if not torch.isfinite(loss):
            raise FloatingPointError(f"{model_name} produced non-finite training loss")
        loss.backward()  # type: ignore[no-untyped-call]
        torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
        optimizer.step()
        final_loss = float(loss.detach())
        model.eval()
        with torch.no_grad():
            validation_logits, _, _ = _forward(model, model_name, inputs)
            probabilities = (
                torch.sigmoid(validation_logits[validation_rows]).cpu().numpy().astype(np.float64)
            )
        ap = float(
            average_precision_score(labels[validation_indices].astype(np.int64), probabilities)
        )
        if ap > best_ap:
            best_ap = ap
            best_epoch = epoch
            best_probabilities = probabilities
            best_state = {
                name: value.detach().cpu().clone() for name, value in model.state_dict().items()
            }
            patience = 0
        else:
            patience += 1
            if patience >= int(config["early_stopping_patience"]):
                break
    train_seconds = time.perf_counter() - started
    model.load_state_dict(best_state)
    checkpoint = _checkpoint_path(root, run_id, "pt")
    torch.save(
        {
            "model_state": best_state,
            "model_name": model_name,
            "native_dim": int(inputs.native.shape[1]),
            "feature_fingerprint": inputs.feature_fingerprint,
        },
        checkpoint,
    )
    validation_labels = labels[validation_indices].astype(np.int64)
    return {
        "checkpoint": checkpoint,
        "checkpoint_checksum": sha256_file(checkpoint),
        "validation_probabilities": best_probabilities,
        "validation_metrics": _metrics(validation_labels, best_probabilities, 0.0),
        "score_kind": "illicit_probability_uncalibrated",
        "train_seconds": train_seconds,
        "best_epoch": best_epoch,
        "final_training_loss": final_loss,
        "parameters": parameter_counts(model),
        "training_class_weights": (
            {
                "negative": weights.negative,
                "positive": weights.positive,
                "negative_count": weights.negative_count,
                "positive_count": weights.positive_count,
                "source": weights.source,
                "derived_from": "train_only",
            }
            if weights is not None
            else None
        ),
        "evaluated_validation_count": len(validation_indices),
    }


def _development_registry(root: Path) -> dict[str, Any]:
    path = root / DEVELOPMENT_PATH
    if path.exists():
        return _read_yaml(path)
    return {
        "schema_version": "1.0.0",
        "sprint_id": SPRINT_ID,
        "selection_metric": "validation_illicit_pr_auc",
        "test_metrics_available_during_selection": False,
        "maximum_meaningful_trials": {
            "classical": 6,
            "static_gnn_total": 12,
            "temporal_gnn": 8,
            "cetra_portable": 12,
            "cetra_rare": 10,
        },
        "trials": [],
    }


def _register_trial(root: Path, record: dict[str, Any]) -> None:
    registry = _development_registry(root)
    trials = cast(list[dict[str, Any]], registry["trials"])
    existing = [item for item in trials if item["trial_id"] == record["trial_id"]]
    if existing:
        trials[trials.index(existing[0])] = record
    else:
        trials.append(record)
    _write_yaml(root / DEVELOPMENT_PATH, registry)


def _candidate_configs(config: dict[str, Any], model_name: str) -> list[dict[str, Any]]:
    model = _model_config(config, model_name)
    candidates = model.get("candidates")
    if candidates is not None:
        if not isinstance(candidates, list) or not candidates:
            raise ValueError(f"{model_name} has an invalid bounded candidate registry")
        if model_name == "feature_baseline":
            return [cast(dict[str, Any], candidate) for candidate in candidates]
        base = {key: value for key, value in model.items() if key != "candidates"}
        return [{**base, **cast(dict[str, Any], candidate)} for candidate in candidates]
    return [model]


def develop_mda_b(request: MdaBRunRequest, root: Path | None = None) -> list[dict[str, Any]]:
    """Run bounded validation-only development without loading locked-test indices."""
    base = _root(root)
    if request.model_name not in MDA_B_MODELS:
        raise ValueError(f"unsupported MDA-B model: {request.model_name}")
    task_adapter(request.dataset_id, strict_temporal="temporal" in request.split_id)
    config = load_mda_b_config(base)
    data = load_transaction_data(request.dataset_id, base)
    train_indices = load_partition_indices(request.dataset_id, request.split_id, "train", root=base)
    validation_indices = load_partition_indices(
        request.dataset_id, request.split_id, "validation", root=base
    )
    if np.any(~np.isin(data.labels[train_indices], [0, 1])) or np.any(
        ~np.isin(data.labels[validation_indices], [0, 1])
    ):
        raise ValueError("unknown or ambiguous labels entered supervised development")
    inputs, preprocessing = prepare_inputs(data, train_indices, request.split_id)
    split_manifest = _split_manifest(request.dataset_id, request.split_id, base)
    records: list[dict[str, Any]] = []
    for candidate_index, candidate in enumerate(_candidate_configs(config, request.model_name)):
        fingerprint_payload = {
            "sprint_id": SPRINT_ID,
            "dataset_id": request.dataset_id,
            "model_name": request.model_name,
            "split_id": request.split_id,
            "seed": request.seed,
            "profile": request.profile,
            "candidate": candidate,
            "global": {
                key: config[key]
                for key in (
                    "threshold",
                    "latent_dim",
                    "maximum_epochs",
                    "early_stopping_patience",
                    "learning_rate",
                    "weight_decay",
                )
            },
            "feature_fingerprint": inputs.feature_fingerprint,
        }
        fingerprint = stable_sha256(fingerprint_payload)
        trial_id = (
            f"mda-b-dev-{request.dataset_id}-{request.model_name}-{request.split_id}-"
            f"c{candidate_index}-s{request.seed}-{fingerprint[:10]}"
        )
        result = (
            _train_classical(
                candidate,
                inputs,
                data.labels,
                train_indices,
                validation_indices,
                seed=request.seed,
                run_id=trial_id,
                root=base,
            )
            if request.model_name == "feature_baseline"
            else _train_torch(
                request.model_name,
                {
                    **config,
                    "models": {
                        **cast(dict[str, Any], config["models"]),
                        request.model_name: candidate,
                    },
                },
                inputs,
                data.labels,
                train_indices,
                validation_indices,
                seed=request.seed,
                profile=request.profile,
                run_id=trial_id,
                root=base,
            )
        )
        checkpoint = cast(Path, result.pop("checkpoint"))
        probabilities = cast(FloatArray, result.pop("validation_probabilities"))
        evaluated_validation_count = int(
            result.pop("evaluated_validation_count", len(validation_indices))
        )
        record: dict[str, Any] = {
            "trial_id": trial_id,
            "dataset_id": request.dataset_id,
            "model_name": request.model_name,
            "candidate_index": candidate_index,
            "candidate_configuration": candidate,
            "configuration_fingerprint": fingerprint,
            "split_id": request.split_id,
            "split_fingerprint": split_manifest["fingerprint"],
            "feature_policy": inputs.feature_policy,
            "feature_fingerprint": inputs.feature_fingerprint,
            "topology_policy": inputs.topology_policy,
            "seed": request.seed,
            "profile": request.profile,
            "development_partitions": ["train", "validation"],
            "test_accessed": False,
            "selection_metric": "validation_illicit_pr_auc",
            "preprocessing": preprocessing,
            "checkpoint_artifact": checkpoint.relative_to(base).as_posix(),
            "created_at": _now(),
            **result,
            "validation_probability_diagnostics": _probability_diagnostics(
                data.labels[validation_indices[:evaluated_validation_count]].astype(np.int64),
                probabilities,
            ),
            "status": "DEVELOPMENT_COMPLETE_TEST_UNACCESSED",
        }
        _register_trial(base, record)
        records.append(record)
    return records


def _trials_for(
    root: Path, dataset_id: str, model_name: str, split_id: str
) -> list[dict[str, Any]]:
    registry = _development_registry(root)
    return [
        item
        for item in cast(list[dict[str, Any]], registry["trials"])
        if item["dataset_id"] == dataset_id
        and item["model_name"] == model_name
        and item["split_id"] == split_id
        and item["profile"] == "development"
        and item["status"] == "DEVELOPMENT_COMPLETE_TEST_UNACCESSED"
    ]


def _frozen_registry(root: Path) -> dict[str, Any]:
    path = root / FROZEN_PATH
    if path.exists():
        return _read_yaml(path)
    return {
        "schema_version": "1.0.0",
        "sprint_id": SPRINT_ID,
        "selection_metric": "validation_illicit_pr_auc",
        "test_accessed_before_freeze": False,
        "frozen_configurations": [],
    }


def _firewall(root: Path) -> dict[str, Any]:
    path = root / FIREWALL_PATH
    if path.exists():
        return _read_yaml(path)
    return {
        "schema_version": "1.0.0",
        "sprint_id": SPRINT_ID,
        "status": "DEVELOPMENT_ONLY",
        "primary_dataset": "elliptic",
        "primary_split": "elliptic_temporal_v1",
        "selection_metric": "validation_illicit_pr_auc",
        "test_accessed_before_freeze": False,
        "methods": [],
        "canonical_test_evaluations": [],
        "invalidated_test_runs": [],
    }


def freeze_mda_b(
    dataset_id: str, model_name: str, split_id: str, root: Path | None = None
) -> dict[str, Any]:
    """Freeze the validation-selected configuration and checkpoint before test access."""
    base = _root(root)
    trials = _trials_for(base, dataset_id, model_name, split_id)
    if not trials:
        raise ValueError("no completed validation-only development trial is available")
    chosen = max(
        trials,
        key=lambda item: (
            float(cast(dict[str, Any], item["validation_metrics"])["illicit_pr_auc"]),
            -int(item["candidate_index"]),
        ),
    )
    checkpoint = base / str(chosen["checkpoint_artifact"])
    if not checkpoint.exists() or sha256_file(checkpoint) != chosen["checkpoint_checksum"]:
        raise ValueError("selected development checkpoint is missing or changed")
    registry = _frozen_registry(base)
    frozen = cast(list[dict[str, Any]], registry["frozen_configurations"])
    prior = [
        item
        for item in frozen
        if item["dataset_id"] == dataset_id
        and item["model_name"] == model_name
        and item["split_id"] == split_id
    ]
    if prior:
        if prior[0]["configuration_fingerprint"] != chosen["configuration_fingerprint"]:
            raise PermissionError(
                "a different configuration is already frozen for this method/split"
            )
        return prior[0]
    freeze_id = (
        f"mda-b-{dataset_id}-{model_name}-{split_id}-"
        f"{str(chosen['configuration_fingerprint'])[:12]}"
    )
    record = {
        "freeze_id": freeze_id,
        "dataset_id": dataset_id,
        "model_name": model_name,
        "split_id": split_id,
        "development_trial_ids": [item["trial_id"] for item in trials],
        "selection_metric": "validation_illicit_pr_auc",
        "selected_trial_id": chosen["trial_id"],
        "selected_config": chosen["candidate_configuration"],
        "configuration_fingerprint": chosen["configuration_fingerprint"],
        "feature_fingerprint": chosen["feature_fingerprint"],
        "checkpoint_artifact": chosen["checkpoint_artifact"],
        "checkpoint_checksum": chosen["checkpoint_checksum"],
        "freeze_timestamp": _now(),
        "test_accessed_before_freeze": False,
        "status": "TEST_READY",
    }
    frozen.append(record)
    _write_yaml(base / FROZEN_PATH, registry)
    firewall = _firewall(base)
    methods = cast(list[dict[str, Any]], firewall["methods"])
    methods.append(
        {
            "model": model_name,
            "dataset": dataset_id,
            "split": split_id,
            "development_trial_ids": record["development_trial_ids"],
            "selection_metric": record["selection_metric"],
            "selected_config": record["selected_config"],
            "config_fingerprint": record["configuration_fingerprint"],
            "freeze_timestamp": record["freeze_timestamp"],
            "test_accessed_before_freeze": False,
            "canonical_test_count": 0,
            "invalidated_test_runs": 0,
            "reason": "validation-selected configuration frozen before locked-test access",
            "status": "TEST_READY",
        }
    )
    firewall["status"] = "TEST_READY"
    _write_yaml(base / FIREWALL_PATH, firewall)
    return record


def _frozen_for(root: Path, dataset_id: str, model_name: str, split_id: str) -> dict[str, Any]:
    registry = _frozen_registry(root)
    matches = [
        item
        for item in cast(list[dict[str, Any]], registry["frozen_configurations"])
        if item["dataset_id"] == dataset_id
        and item["model_name"] == model_name
        and item["split_id"] == split_id
    ]
    if len(matches) != 1 or matches[0]["status"] not in {"TEST_READY", "TEST_EXECUTED"}:
        raise PermissionError("canonical test requires exactly one frozen TEST_READY configuration")
    return matches[0]


def _reserve_test(root: Path, frozen: dict[str, Any]) -> str:
    firewall = _firewall(root)
    evaluations = cast(list[dict[str, Any]], firewall["canonical_test_evaluations"])
    duplicates = [
        item
        for item in evaluations
        if item["dataset"] == frozen["dataset_id"]
        and item["model"] == frozen["model_name"]
        and item["split"] == frozen["split_id"]
        and item["status"] in {"RESERVED", "EXECUTED_ONCE"}
    ]
    if duplicates:
        raise PermissionError("duplicate canonical locked-test access is rejected")
    run_id = f"mda-b-test-{frozen['freeze_id']}-{stable_sha256(_now())[:8]}"
    evaluations.append(
        {
            "experiment_id": run_id,
            "model": frozen["model_name"],
            "dataset": frozen["dataset_id"],
            "split": frozen["split_id"],
            "config_fingerprint": frozen["configuration_fingerprint"],
            "status": "RESERVED",
            "reserved_at": _now(),
        }
    )
    firewall["status"] = "CANONICAL_TEST_IN_PROGRESS"
    _write_yaml(root / FIREWALL_PATH, firewall)
    return run_id


def _complete_test(root: Path, frozen: dict[str, Any], run_id: str) -> None:
    firewall = _firewall(root)
    evaluations = cast(list[dict[str, Any]], firewall["canonical_test_evaluations"])
    evaluation = next(item for item in evaluations if item["experiment_id"] == run_id)
    evaluation["status"] = "EXECUTED_ONCE"
    evaluation["completed_at"] = _now()
    method = next(
        item
        for item in cast(list[dict[str, Any]], firewall["methods"])
        if item["model"] == frozen["model_name"]
        and item["dataset"] == frozen["dataset_id"]
        and item["split"] == frozen["split_id"]
    )
    method["canonical_test_count"] = int(method["canonical_test_count"]) + 1
    method["status"] = "TEST_EXECUTED"
    firewall["status"] = "CANONICAL_TEST_EXECUTED"
    _write_yaml(root / FIREWALL_PATH, firewall)
    registry = _frozen_registry(root)
    match = next(
        item
        for item in cast(list[dict[str, Any]], registry["frozen_configurations"])
        if item["freeze_id"] == frozen["freeze_id"]
    )
    match["status"] = "TEST_EXECUTED"
    _write_yaml(root / FROZEN_PATH, registry)


def _invalidate_test(root: Path, frozen: dict[str, Any], run_id: str, reason: str) -> None:
    firewall = _firewall(root)
    evaluations = cast(list[dict[str, Any]], firewall["canonical_test_evaluations"])
    evaluation = next(item for item in evaluations if item["experiment_id"] == run_id)
    evaluation["status"] = "INVALIDATED"
    evaluation["invalidated_at"] = _now()
    evaluation["reason"] = reason
    invalidated = cast(list[dict[str, Any]], firewall["invalidated_test_runs"])
    invalidated.append(
        {
            "experiment_id": run_id,
            "model": frozen["model_name"],
            "dataset": frozen["dataset_id"],
            "split": frozen["split_id"],
            "config_fingerprint": frozen["configuration_fingerprint"],
            "reason": reason,
            "requires_new_fingerprint": True,
        }
    )
    method = next(
        item
        for item in cast(list[dict[str, Any]], firewall["methods"])
        if item["model"] == frozen["model_name"]
        and item["dataset"] == frozen["dataset_id"]
        and item["split"] == frozen["split_id"]
    )
    method["invalidated_test_runs"] = int(method["invalidated_test_runs"]) + 1
    method["status"] = "INVALIDATED_REQUIRES_NEW_FINGERPRINT"
    firewall["status"] = "INVALIDATED_TEST_RECORDED"
    _write_yaml(root / FIREWALL_PATH, firewall)


def _load_frozen_estimator(
    root: Path,
    frozen: dict[str, Any],
    config: dict[str, Any],
    inputs: PreparedInputs,
) -> object:
    path = root / str(frozen["checkpoint_artifact"])
    if sha256_file(path) != frozen["checkpoint_checksum"]:
        raise ValueError("frozen checkpoint checksum changed")
    if frozen["model_name"] == "feature_baseline":
        with path.open("rb") as stream:
            return pickle.load(stream)
    checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    frozen_config = {
        **config,
        "models": {
            **cast(dict[str, Any], config["models"]),
            str(frozen["model_name"]): cast(dict[str, Any], frozen["selected_config"]),
        },
    }
    model = _build_torch_model(str(frozen["model_name"]), frozen_config, inputs)
    model.load_state_dict(checkpoint["model_state"])
    model.eval()
    return model


def _gate_diagnostics(gates: FloatArray, labels: IntArray) -> dict[str, Any]:
    result: dict[str, Any] = {"role": "DESCRIPTIVE_DIAGNOSTIC_NOT_EXPLANATION"}
    for label, name in ((0, "licit"), (1, "illicit")):
        selected = gates[labels == label]
        result[name] = {
            channel: {
                "mean": float(selected[:, index].mean()),
                "median": float(np.median(selected[:, index])),
            }
            for index, channel in enumerate(CHANNELS)
        }
    return result


def _time_step_diagnostics(
    time_steps: npt.NDArray[np.uint8], labels: IntArray, probabilities: FloatArray
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for step in sorted(np.unique(time_steps).tolist()):
        selected = time_steps == step
        step_labels = labels[selected]
        record: dict[str, Any] = {
            "time_step": int(step),
            "positive_count": int(step_labels.sum()),
            "negative_count": int((step_labels == 0).sum()),
            "mean_probability": float(probabilities[selected].mean()),
            "pr_auc": None,
            "roc_auc": None,
        }
        if set(np.unique(step_labels).tolist()) == {0, 1}:
            metric = _metrics(step_labels, probabilities[selected], 0.0)
            record["pr_auc"] = metric["illicit_pr_auc"]
            record["roc_auc"] = metric["roc_auc"]
        records.append(record)
    return records


def _git_revision(root: Path) -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "UNAVAILABLE"


def _append_evidence(root: Path, record: dict[str, Any]) -> None:
    path = root / EVIDENCE_PATH
    if path.exists():
        registry = cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))
    else:
        registry = {
            "schema_version": "1.0.0",
            "sprint_id": SPRINT_ID,
            "primary_dataset": "elliptic",
            "primary_split": "elliptic_temporal_v1",
            "primary_metric": "illicit_pr_auc",
            "canonical_seed_policy": "single_seed_42",
            "results": [],
        }
    results = cast(list[dict[str, Any]], registry["results"])
    results.append(record)
    _write_json(path, registry)


def test_mda_b(request: MdaBRunRequest, root: Path | None = None) -> dict[str, Any]:
    """Execute exactly one locked test after freeze and export reproducible diagnostics."""
    base = _root(root)
    frozen = _frozen_for(base, request.dataset_id, request.model_name, request.split_id)
    run_id = _reserve_test(base, frozen)
    try:
        config = load_mda_b_config(base)
        data = load_transaction_data(request.dataset_id, base)
        train_indices = load_partition_indices(
            request.dataset_id, request.split_id, "train", root=base
        )
        test_indices = load_partition_indices(
            request.dataset_id,
            request.split_id,
            "test",
            test_authorized=True,
            root=base,
        )
        if np.any(~np.isin(data.labels[test_indices], [0, 1])):
            raise ValueError("unknown labels entered locked-test supervision")
        inputs, preprocessing = prepare_inputs(data, train_indices, request.split_id)
        if inputs.feature_fingerprint != frozen["feature_fingerprint"]:
            raise ValueError("frozen feature policy fingerprint changed")
        estimator = _load_frozen_estimator(base, frozen, config, inputs)
        started = time.perf_counter()
        embeddings: Float32Array | None = None
        gates: FloatArray | None = None
        if request.model_name == "feature_baseline":
            values = inputs.native.numpy().astype(np.float64, copy=False)
            probabilities, _, _ = model_scores(cast(Any, estimator), values[test_indices])
            parameters: dict[str, Any] = {
                "encoder": 0,
                "head": 0,
                "total": 0,
                "estimator_parameters": "N/A",
            }
        else:
            model = cast(nn.Module, estimator)
            with torch.no_grad():
                logits, representation, gate_tensor = _forward(model, request.model_name, inputs)
            probabilities = (
                torch.sigmoid(logits[torch.from_numpy(test_indices)])
                .cpu()
                .numpy()
                .astype(np.float64)
            )
            embeddings = (
                representation[torch.from_numpy(test_indices)].cpu().numpy().astype(np.float32)
                if representation is not None
                else None
            )
            gates = (
                gate_tensor[torch.from_numpy(test_indices)].cpu().numpy().astype(np.float64)
                if gate_tensor is not None
                else None
            )
            parameters = parameter_counts(model)
        inference_seconds = time.perf_counter() - started
        test_labels = data.labels[test_indices].astype(np.int64)
        metrics = _metrics(test_labels, probabilities, inference_seconds)
        predictions = (probabilities >= 0.5).astype(np.int8)
        artifact_base = _artifact_dir(base) / run_id
        prediction_path = artifact_base.with_suffix(".predictions.npz")
        np.savez_compressed(
            prediction_path,
            transaction_id=data.transaction_ids[test_indices],
            label=test_labels.astype(np.int8),
            probability=probabilities,
            logit=np.log(
                np.clip(probabilities, 1e-12, 1 - 1e-12) / np.clip(1 - probabilities, 1e-12, 1)
            ),
            predicted_label=predictions,
            time_step=data.time_step[test_indices],
        )
        precision, recall, thresholds = precision_recall_curve(test_labels, probabilities)
        curve_path = artifact_base.with_suffix(".pr_curve.npz")
        np.savez_compressed(curve_path, precision=precision, recall=recall, threshold=thresholds)
        representation_manifest: dict[str, Any] | None = None
        if embeddings is not None:
            representation_path = artifact_base.with_suffix(".representations.npz")
            np.savez_compressed(
                representation_path,
                transaction_id=data.transaction_ids[test_indices],
                split=np.full(len(test_indices), "locked_test"),
                embedding=embeddings,
            )
            representation_manifest = {
                "artifact": representation_path.relative_to(base).as_posix(),
                "checksum": sha256_file(representation_path),
                "embedding_dimension": int(embeddings.shape[1]),
                "model_fingerprint": frozen["configuration_fingerprint"],
                "dataset_fingerprint": data.dataset_fingerprint,
                "feature_fingerprint": inputs.feature_fingerprint,
            }
        split_manifest = _split_manifest(request.dataset_id, request.split_id, base)
        record: dict[str, Any] = {
            "experiment_id": run_id,
            "sprint_id": SPRINT_ID,
            "status": "CANONICAL_TEST_EXECUTED_ONCE",
            "dataset_id": request.dataset_id,
            "dataset_fingerprint": data.dataset_fingerprint,
            "prepared_checksum": data.prepared_checksum,
            "split_id": request.split_id,
            "split_fingerprint": split_manifest["fingerprint"],
            "feature_policy": inputs.feature_policy,
            "feature_fingerprint": inputs.feature_fingerprint,
            "topology_policy": inputs.topology_policy,
            "model_name": request.model_name,
            "method_provenance": (
                "ADAPTED_CETRA_METHOD"
                if request.model_name.startswith("cetra_")
                else (
                    "LITERATURE_STANDARD_ARCHITECTURE"
                    if request.model_name in {"gcn", "graphsage", "gat"}
                    else "REPOSITORY_BASELINE"
                )
            ),
            "freeze_id": frozen["freeze_id"],
            "configuration_fingerprint": frozen["configuration_fingerprint"],
            "checkpoint_checksum": frozen["checkpoint_checksum"],
            "seed": request.seed,
            "single_seed_evidence": True,
            "threshold": 0.5,
            "threshold_tuned": False,
            "calibration_applied": False,
            "metrics": metrics,
            "probability_diagnostics": _probability_diagnostics(test_labels, probabilities),
            "time_step_diagnostics": _time_step_diagnostics(
                data.time_step[test_indices], test_labels, probabilities
            ),
            "channel_diagnostics": _gate_diagnostics(gates, test_labels)
            if gates is not None
            else None,
            "parameters": parameters,
            "runtime": {
                "inference_seconds": inference_seconds,
                "nodes_per_second": len(test_indices) / max(inference_seconds, 1e-12),
                "graph_nodes": len(data.labels),
                "graph_edges": int(data.edge_index.shape[1]),
                "peak_python_memory": "NOT_MEASURED_PORTABLY",
                "device": "cpu",
            },
            "preprocessing": preprocessing,
            "artifacts": {
                "prediction_manifest": {
                    "artifact": prediction_path.relative_to(base).as_posix(),
                    "checksum": sha256_file(prediction_path),
                },
                "pr_curve_manifest": {
                    "artifact": curve_path.relative_to(base).as_posix(),
                    "checksum": sha256_file(curve_path),
                    "points": len(precision),
                },
                "representation_manifest": representation_manifest,
            },
            "environment": {
                "python": platform.python_version(),
                "platform": platform.platform(),
                "torch": torch.__version__,
                "numpy": np.__version__,
            },
            "commit": _git_revision(base),
            "completed_at": _now(),
        }
        _append_evidence(base, record)
        _complete_test(base, frozen, run_id)
        return record
    except Exception as exc:
        _invalidate_test(
            base, frozen, run_id, f"software execution failure: {type(exc).__name__}: {exc}"
        )
        raise


def run_mda_b_suite(
    *, dataset_id: str, profile: Literal["development", "canonical"], root: Path | None = None
) -> list[dict[str, Any]]:
    """Run the bounded MDA-B ladder while respecting freeze and duplicate-test guards."""
    base = _root(root)
    if dataset_id != "elliptic":
        raise ValueError("the canonical MDA-B suite is defined for Elliptic")
    results: list[dict[str, Any]] = []
    for split_id in ELLIPTIC_SPLITS:
        for model_name in MDA_B_MODELS:
            request = MdaBRunRequest(dataset_id, model_name, split_id, 42, "development")
            if profile == "development":
                results.extend(develop_mda_b(request, base))
                continue
            if not _trials_for(base, dataset_id, model_name, split_id):
                develop_mda_b(request, base)
            freeze_mda_b(dataset_id, model_name, split_id, base)
            results.append(test_mda_b(MdaBRunRequest(dataset_id, model_name, split_id), base))
    return results


def secondary_adapter_smoke(dataset_id: str) -> dict[str, Any]:
    """Exercise target/head/channel dispatch without accessing any secondary locked test."""
    adapter = task_adapter(dataset_id, strict_temporal=False)
    adapter.require_supported_head(adapter.prediction_head)
    return {
        "dataset_id": dataset_id,
        "target_unit": adapter.target_unit,
        "graph_unit": adapter.graph_unit,
        "available_channels": list(adapter.available_channels),
        "availability_mask": adapter.availability().tolist(),
        "prediction_head": adapter.prediction_head,
        "test_accessed": False,
        "status": "COMPATIBILITY_PASS_NO_SCIENTIFIC_CLAIM",
    }


def firewall_summary(root: Path | None = None) -> dict[str, Any]:
    """Return a compact, read-only test-firewall audit."""
    firewall = _firewall(_root(root))
    return {
        "status": firewall["status"],
        "test_accessed_before_freeze": firewall["test_accessed_before_freeze"],
        "method_count": len(cast(list[Any], firewall["methods"])),
        "canonical_test_count": sum(
            int(item["status"] == "EXECUTED_ONCE")
            for item in cast(list[dict[str, Any]], firewall["canonical_test_evaluations"])
        ),
        "invalidated_test_count": len(cast(list[Any], firewall["invalidated_test_runs"])),
    }
