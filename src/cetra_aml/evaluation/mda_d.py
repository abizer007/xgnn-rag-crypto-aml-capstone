"""MDA-D granularity-aware development, freeze, and exactly-once test workflow."""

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
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from torch import nn

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.data.mda_d import (
    Elliptic2Core,
    controlled_component_edges,
    fit_train_preprocessing,
    load_elliptic2_core,
    load_ethereum_accounts,
    load_partition_indices,
    split_manifest,
)
from cetra_aml.evaluation.metrics import evaluate_binary
from cetra_aml.models.subgraph import (
    DeepSetsSubgraphClassifier,
    SparseSubgraphClassifier,
    subgraph_parameter_counts,
)

FloatArray = npt.NDArray[np.float64]
Float32Array = npt.NDArray[np.float32]
IntArray = npt.NDArray[np.int64]
Dataset = Literal["ethereum_fraud", "elliptic2"]
GraphControl = Literal["real", "none", "shuffled"]

SPRINT_ID = "MULTI_DATASET_ACTIVATION_D"
ETHEREUM_MODELS = (
    "logistic_regression",
    "random_forest",
    "histogram_gradient_boosting",
    "mlp",
)
ELLIPTIC2_MODELS = (
    "summary_hgb",
    "deepsets",
    "gin_subgraph",
    "graphsage_subgraph",
    "boundary_gin",
)
DEVELOPMENT_PATH = Path("evaluation_registry/mda_d_development_trials.yaml")
FROZEN_PATH = Path("evaluation_registry/mda_d_frozen_configs.yaml")
FIREWALL_PATH = Path("evaluation_registry/mda_d_test_firewall.yaml")
EVIDENCE_PATH = Path("evaluation_registry/mda_d_evidence.json")


@dataclass(frozen=True, slots=True)
class MdaDRunRequest:
    """One bounded dataset/model/context/topology request."""

    dataset_id: str
    model_name: str
    graph_control: str = "real"
    context_regime: str = "core_only"
    seed: int = 42


@dataclass(frozen=True, slots=True)
class SubgraphBatch:
    """One sparse mini-batch of independently labelled core subgraphs."""

    node_features: torch.Tensor
    edge_index: torch.Tensor
    batch: torch.Tensor
    roles: torch.Tensor
    labels: torch.Tensor
    component_indices: IntArray


def _root(root: Path | None = None) -> Path:
    return root if root is not None else project_root()


def _now() -> str:
    return datetime.now(tz=UTC).isoformat()


def _seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def _read_yaml(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a mapping")
    return cast(dict[str, Any], value)


def _write_yaml(path: Path, value: object) -> None:
    atomic_write_text(path, yaml.safe_dump(value, sort_keys=False, width=110))


def _write_json(path: Path, value: object) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def load_mda_d_config(root: Path | None = None) -> dict[str, Any]:
    """Load the preregistered MDA-D bounded-search configuration."""
    return _read_yaml(_root(root) / "configs/models/mda_d/canonical.yaml")


def _configurations(config: dict[str, Any], request: MdaDRunRequest) -> list[dict[str, Any]]:
    track = "ethereum" if request.dataset_id == "ethereum_fraud" else "elliptic2"
    models = cast(dict[str, Any], cast(dict[str, Any], config[track])["models"])
    values = models.get(request.model_name)
    if not isinstance(values, list) or not values:
        raise KeyError(f"unregistered MDA-D model: {request.dataset_id}/{request.model_name}")
    return cast(list[dict[str, Any]], values)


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
    return result


def _artifact_dir(root: Path) -> Path:
    path = root / "artifacts" / "mda_d"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _git_revision(root: Path) -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=root, check=True, capture_output=True, text=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "UNAVAILABLE"


def _environment(device: str) -> dict[str, Any]:
    return {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "torch": torch.__version__,
        "device": device,
        "cuda_available": torch.cuda.is_available(),
        "cuda_device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        "mixed_precision": "fp32",
        "cpu_fallback_used": False,
    }


def _require_cuda() -> torch.device:
    if not torch.cuda.is_available():
        raise RuntimeError("MDA-D canonical neural models require CUDA; CPU fallback is prohibited")
    return torch.device("cuda")


def _balanced_weights(labels: IntArray) -> FloatArray:
    positives = max(int(labels.sum()), 1)
    negatives = max(int((labels == 0).sum()), 1)
    return np.where(labels == 1, labels.size / (2 * positives), labels.size / (2 * negatives))


def _fit_classical(
    model_name: str,
    config: dict[str, Any],
    features: Float32Array,
    labels: IntArray,
) -> object:
    if model_name == "logistic_regression":
        estimator: object = LogisticRegression(random_state=42, **config)
        cast(Any, estimator).fit(features, labels)
        return estimator
    if model_name == "random_forest":
        estimator = RandomForestClassifier(random_state=42, n_jobs=-1, **config)
        cast(Any, estimator).fit(features, labels)
        return estimator
    estimator = HistGradientBoostingClassifier(random_state=42, **config)
    cast(Any, estimator).fit(features, labels, sample_weight=_balanced_weights(labels))
    return estimator


def _classical_probabilities(estimator: object, features: Float32Array) -> FloatArray:
    values = cast(Any, estimator).predict_proba(features)
    return cast(FloatArray, np.asarray(values[:, 1], dtype=np.float64))


def _train_account_mlp(
    config: dict[str, Any],
    features: Float32Array,
    labels: IntArray,
) -> tuple[nn.Module, dict[str, Any]]:
    device = _require_cuda()
    model = nn.Sequential(
        nn.Linear(features.shape[1], int(config["hidden_dim"])),
        nn.ReLU(),
        nn.Dropout(float(config["dropout"])),
        nn.Linear(int(config["hidden_dim"]), 1),
    ).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=float(config["learning_rate"]))
    positive_weight = float((labels == 0).sum() / max(labels.sum(), 1))
    criterion = nn.BCEWithLogitsLoss(pos_weight=torch.tensor(positive_weight, device=device))
    generator = np.random.default_rng(42)
    torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    for _ in range(int(config["epochs"])):
        model.train()
        for start in range(0, labels.size, int(config["batch_size"])):
            selected = generator.permutation(labels.size)[start : start + int(config["batch_size"])]
            x = torch.from_numpy(features[selected]).to(device)
            y = torch.from_numpy(labels[selected].astype(np.float32)).to(device)
            optimizer.zero_grad(set_to_none=True)
            loss = criterion(model(x).squeeze(1), y)
            loss.backward()
            optimizer.step()
    metadata = {
        "training_seconds": time.perf_counter() - started,
        "peak_allocated_mib": torch.cuda.max_memory_allocated() / 2**20,
        "peak_reserved_mib": torch.cuda.max_memory_reserved() / 2**20,
        "parameter_count": sum(value.numel() for value in model.parameters()),
    }
    return model.eval(), metadata


def _account_mlp_probabilities(model: nn.Module, features: Float32Array) -> FloatArray:
    device = next(model.parameters()).device
    started = time.perf_counter()
    with torch.no_grad():
        values = torch.sigmoid(model(torch.from_numpy(features).to(device)).squeeze(1))
    probabilities = values.cpu().numpy().astype(np.float64)
    probabilities.setflags(write=True)
    # Synchronize so reported inference time includes device completion.
    if device.type == "cuda":
        torch.cuda.synchronize()
    _ = started
    return probabilities


def _node_train_indices(core: Elliptic2Core, train_components: IntArray) -> IntArray:
    return np.flatnonzero(np.isin(core.node_component, train_components)).astype(np.int64)


def iter_subgraph_batches(
    core: Elliptic2Core,
    component_indices: IntArray,
    node_features: Float32Array,
    edge_source: IntArray,
    edge_target: IntArray,
    *,
    batch_size: int,
    shuffle: bool,
    seed: int,
) -> list[SubgraphBatch]:
    """Create bounded sparse batches; no edge may cross a labelled component."""
    selected = component_indices.copy()
    if shuffle:
        selected = np.random.default_rng(seed).permutation(selected)
    batches: list[SubgraphBatch] = []
    no_edges = edge_source.size == 0
    for batch_start in range(0, selected.size, batch_size):
        graph_indices = selected[batch_start : batch_start + batch_size]
        feature_parts: list[Float32Array] = []
        role_parts: list[npt.NDArray[np.int8]] = []
        batch_parts: list[IntArray] = []
        source_parts: list[IntArray] = []
        target_parts: list[IntArray] = []
        node_cursor = 0
        for graph_position, component in enumerate(graph_indices.tolist()):
            node_start, node_end = core.node_offsets[component : component + 2]
            count = int(node_end - node_start)
            feature_parts.append(node_features[node_start:node_end])
            role_parts.append(core.roles[node_start:node_end])
            batch_parts.append(np.full(count, graph_position, dtype=np.int64))
            if not no_edges:
                edge_start, edge_end = core.edge_offsets[component : component + 2]
                source_parts.append(edge_source[edge_start:edge_end] - node_start + node_cursor)
                target_parts.append(edge_target[edge_start:edge_end] - node_start + node_cursor)
            node_cursor += count
        sources = np.concatenate(source_parts) if source_parts else np.empty(0, dtype=np.int64)
        targets = np.concatenate(target_parts) if target_parts else np.empty(0, dtype=np.int64)
        batches.append(
            SubgraphBatch(
                node_features=torch.from_numpy(np.concatenate(feature_parts)),
                edge_index=torch.from_numpy(np.vstack((sources, targets))).long(),
                batch=torch.from_numpy(np.concatenate(batch_parts)).long(),
                roles=torch.from_numpy(np.concatenate(role_parts)).long(),
                labels=torch.from_numpy(core.labels[graph_indices].astype(np.float32)),
                component_indices=graph_indices,
            )
        )
    return batches


def _build_subgraph_model(model_name: str, input_dim: int, config: dict[str, Any]) -> nn.Module:
    if model_name == "deepsets":
        return DeepSetsSubgraphClassifier(
            input_dim, int(config["hidden_dim"]), float(config["dropout"])
        )
    architecture: Literal["gin", "graphsage"] = (
        "graphsage" if model_name == "graphsage_subgraph" else "gin"
    )
    return SparseSubgraphClassifier(
        architecture,
        input_dim,
        int(config["hidden_dim"]),
        layers=int(config["layers"]),
        dropout=float(config["dropout"]),
        boundary_pooling=model_name == "boundary_gin",
    )


def _train_subgraph_model(
    model_name: str,
    config: dict[str, Any],
    core: Elliptic2Core,
    train_indices: IntArray,
    node_features: Float32Array,
    edge_source: IntArray,
    edge_target: IntArray,
) -> tuple[nn.Module, dict[str, Any]]:
    device = _require_cuda()
    model = _build_subgraph_model(model_name, node_features.shape[1], config).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=float(config["learning_rate"]))
    train_labels = core.labels[train_indices].astype(np.int64)
    positive_weight = float((train_labels == 0).sum() / max(train_labels.sum(), 1))
    criterion = nn.BCEWithLogitsLoss(pos_weight=torch.tensor(positive_weight, device=device))
    torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    batch_count = 0
    for epoch in range(int(config["epochs"])):
        model.train()
        batches = iter_subgraph_batches(
            core,
            train_indices,
            node_features,
            edge_source,
            edge_target,
            batch_size=int(config["batch_size"]),
            shuffle=True,
            seed=42 + epoch,
        )
        for batch in batches:
            optimizer.zero_grad(set_to_none=True)
            logits, _ = model(
                batch.node_features.to(device),
                batch.edge_index.to(device),
                batch.batch.to(device),
                batch.roles.to(device),
                int(batch.component_indices.size),
            )
            loss = criterion(logits, batch.labels.to(device))
            if not bool(torch.isfinite(loss)):
                raise FloatingPointError("non-finite subgraph training loss")
            loss.backward()
            optimizer.step()
            batch_count += 1
    torch.cuda.synchronize()
    metadata = {
        "training_seconds": time.perf_counter() - started,
        "peak_allocated_mib": torch.cuda.max_memory_allocated() / 2**20,
        "peak_reserved_mib": torch.cuda.max_memory_reserved() / 2**20,
        "parameters": subgraph_parameter_counts(model),
        "training_batches": batch_count,
        "oom_count": 0,
    }
    return model.eval(), metadata


def _subgraph_probabilities(
    model: nn.Module,
    core: Elliptic2Core,
    indices: IntArray,
    node_features: Float32Array,
    edge_source: IntArray,
    edge_target: IntArray,
    *,
    batch_size: int,
) -> tuple[FloatArray, Float32Array, float]:
    device = next(model.parameters()).device
    probabilities = np.empty(indices.size, dtype=np.float64)
    representations: list[Float32Array] = []
    started = time.perf_counter()
    model.eval()
    with torch.no_grad():
        cursor = 0
        for batch in iter_subgraph_batches(
            core,
            indices,
            node_features,
            edge_source,
            edge_target,
            batch_size=batch_size,
            shuffle=False,
            seed=42,
        ):
            logits, representation = model(
                batch.node_features.to(device),
                batch.edge_index.to(device),
                batch.batch.to(device),
                batch.roles.to(device),
                int(batch.component_indices.size),
            )
            end = cursor + batch.component_indices.size
            probabilities[cursor:end] = torch.sigmoid(logits).cpu().numpy()
            cursor = end
            representations.append(representation.cpu().numpy().astype(np.float32))
    if device.type == "cuda":
        torch.cuda.synchronize()
    return probabilities, np.concatenate(representations), time.perf_counter() - started


def _development_registry(root: Path) -> dict[str, Any]:
    path = root / DEVELOPMENT_PATH
    if path.exists():
        return _read_yaml(path)
    return {"schema_version": "1.0.0", "sprint_id": SPRINT_ID, "trials": []}


def _register_trial(root: Path, record: dict[str, Any]) -> None:
    registry = _development_registry(root)
    trials = cast(list[dict[str, Any]], registry["trials"])
    if not any(value["trial_id"] == record["trial_id"] for value in trials):
        trials.append(record)
        _write_yaml(root / DEVELOPMENT_PATH, registry)


def develop_mda_d(request: MdaDRunRequest, root: Path | None = None) -> list[dict[str, Any]]:
    """Run bounded train/validation-only model development and persist artifacts."""
    base = _root(root)
    if request.context_regime != "core_only":
        raise NotImplementedError("bounded background context is preregistered but not activated")
    if request.dataset_id == "ethereum_fraud" and request.model_name not in ETHEREUM_MODELS:
        raise ValueError("unsupported Ethereum model")
    if request.dataset_id == "elliptic2" and request.model_name not in ELLIPTIC2_MODELS:
        raise ValueError("unsupported Elliptic2 model")
    if request.dataset_id == "ethereum_fraud" and request.graph_control != "real":
        raise ValueError("Ethereum has no native graph; graph controls are inapplicable")
    _seed(request.seed)
    config = load_mda_d_config(base)
    candidates = _configurations(config, request)
    track = "ethereum" if request.dataset_id == "ethereum_fraud" else "elliptic2"
    split_id = str(cast(dict[str, Any], config[track])["split_id"])
    train_indices = load_partition_indices(request.dataset_id, split_id, "train", root=base)
    validation_indices = load_partition_indices(
        request.dataset_id, split_id, "validation", root=base
    )
    split = split_manifest(request.dataset_id, split_id, base)
    records: list[dict[str, Any]] = []
    if request.dataset_id == "ethereum_fraud":
        data = load_ethereum_accounts(base)
        transformed, preprocessing = fit_train_preprocessing(data.features, train_indices)
        dataset_fingerprint = data.dataset_fingerprint
        prepared_checksum = data.prepared_checksum
        feature_fingerprint = str(preprocessing["fingerprint"])
    else:
        core = load_elliptic2_core(base)
        node_features, preprocessing = fit_train_preprocessing(
            core.node_features, _node_train_indices(core, train_indices)
        )
        edge_source, edge_target, topology_audit = controlled_component_edges(
            core, cast(GraphControl, request.graph_control), seed=request.seed
        )
        dataset_fingerprint = core.dataset_fingerprint
        prepared_checksum = core.prepared_checksum
        feature_fingerprint = stable_sha256(
            {
                "node_preprocessing": preprocessing,
                "summary_names": core.summary_names,
                "context_regime": request.context_regime,
            }
        )
    for candidate_index, candidate in enumerate(candidates):
        fingerprint = stable_sha256(
            {
                "sprint": SPRINT_ID,
                "dataset": request.dataset_id,
                "split": split["fingerprint"],
                "model": request.model_name,
                "configuration": candidate,
                "feature_fingerprint": feature_fingerprint,
                "context": request.context_regime,
                "graph_control": request.graph_control,
                "seed": request.seed,
            }
        )
        trial_id = (
            f"mda-d-{request.dataset_id}-{request.model_name}-{request.graph_control}-"
            f"c{candidate_index}-s{request.seed}-{fingerprint[:10]}"
        )
        artifact = _artifact_dir(base) / f"{trial_id}.pkl"
        started = time.perf_counter()
        estimator: object
        parameters: dict[str, Any]
        if request.dataset_id == "ethereum_fraud":
            labels = data.labels.astype(np.int64)
            if request.model_name == "mlp":
                estimator, runtime = _train_account_mlp(
                    candidate, transformed[train_indices], labels[train_indices]
                )
                inference_started = time.perf_counter()
                probabilities = _account_mlp_probabilities(
                    estimator, transformed[validation_indices]
                )
                inference_seconds = time.perf_counter() - inference_started
                torch.save({"model_state": estimator.state_dict()}, artifact)
                parameters = {"total": int(runtime["parameter_count"])}
                device = "cuda"
            else:
                estimator = _fit_classical(
                    request.model_name,
                    candidate,
                    transformed[train_indices],
                    labels[train_indices],
                )
                inference_started = time.perf_counter()
                probabilities = _classical_probabilities(estimator, transformed[validation_indices])
                inference_seconds = time.perf_counter() - inference_started
                with artifact.open("wb") as stream:
                    pickle.dump(estimator, stream)
                runtime = {
                    "training_seconds": inference_started - started,
                    "peak_allocated_mib": 0.0,
                    "peak_reserved_mib": 0.0,
                    "oom_count": 0,
                }
                parameters = {"total": 0, "estimator_parameters": "implementation_specific"}
                device = "cpu"
            validation_labels = labels[validation_indices]
            topology = {"control": "INAPPLICABLE_NO_NATIVE_GRAPH", "edge_count": 0}
        else:
            labels = core.labels.astype(np.int64)
            if request.model_name == "summary_hgb":
                estimator = _fit_classical(
                    request.model_name,
                    candidate,
                    core.summaries[train_indices],
                    labels[train_indices],
                )
                inference_started = time.perf_counter()
                probabilities = _classical_probabilities(
                    estimator, core.summaries[validation_indices]
                )
                inference_seconds = time.perf_counter() - inference_started
                with artifact.open("wb") as stream:
                    pickle.dump(estimator, stream)
                runtime = {
                    "training_seconds": inference_started - started,
                    "peak_allocated_mib": 0.0,
                    "peak_reserved_mib": 0.0,
                    "oom_count": 0,
                }
                parameters = {"total": 0, "estimator_parameters": "implementation_specific"}
                device = "cpu"
            else:
                estimator, runtime = _train_subgraph_model(
                    request.model_name,
                    candidate,
                    core,
                    train_indices,
                    node_features,
                    edge_source,
                    edge_target,
                )
                probabilities, _, inference_seconds = _subgraph_probabilities(
                    estimator,
                    core,
                    validation_indices,
                    node_features,
                    edge_source,
                    edge_target,
                    batch_size=int(candidate["batch_size"]),
                )
                torch.save({"model_state": estimator.state_dict()}, artifact)
                parameters = cast(dict[str, Any], runtime["parameters"])
                device = "cuda"
            validation_labels = labels[validation_indices]
            topology = topology_audit
        metrics = _metrics(validation_labels, probabilities, inference_seconds)
        record = {
            "trial_id": trial_id,
            "sprint_id": SPRINT_ID,
            "status": "DEVELOPMENT_COMPLETE",
            "dataset_id": request.dataset_id,
            "prediction_unit": "ACCOUNT_ADDRESS"
            if request.dataset_id == "ethereum_fraud"
            else "CONNECTED_COMPONENT_SUBGRAPH_CLASSIFICATION",
            "model_name": request.model_name,
            "model_provenance": _model_provenance(request.model_name),
            "candidate_configuration": candidate,
            "configuration_fingerprint": fingerprint,
            "dataset_fingerprint": dataset_fingerprint,
            "prepared_checksum": prepared_checksum,
            "split_id": split_id,
            "split_fingerprint": split["fingerprint"],
            "feature_fingerprint": feature_fingerprint,
            "preprocessing": preprocessing,
            "context_regime": request.context_regime,
            "graph_control": request.graph_control,
            "topology_audit": topology,
            "validation_metrics": metrics,
            "parameters": parameters,
            "runtime": {**runtime, "inference_seconds": inference_seconds},
            "device": device,
            "seed": request.seed,
            "test_accessed": False,
            "checkpoint_artifact": artifact.relative_to(base).as_posix(),
            "checkpoint_checksum": sha256_file(artifact),
            "completed_at": _now(),
        }
        _register_trial(base, record)
        records.append(record)
    return records


def _model_provenance(model_name: str) -> str:
    if model_name in {
        "logistic_regression",
        "random_forest",
        "histogram_gradient_boosting",
        "summary_hgb",
    }:
        return "REPOSITORY_BASELINE"
    if model_name == "deepsets":
        return "STANDARD_ARCHITECTURE"
    if model_name in {"gin_subgraph", "graphsage_subgraph"}:
        return "LITERATURE_STANDARD_ARCHITECTURE"
    if model_name == "boundary_gin":
        return "LITERATURE_ADAPTED_REVCLASSIFY_STYLE"
    return "STANDARD_ARCHITECTURE"


def _frozen_registry(root: Path) -> dict[str, Any]:
    path = root / FROZEN_PATH
    if path.exists():
        return _read_yaml(path)
    return {"schema_version": "1.0.0", "sprint_id": SPRINT_ID, "frozen_configurations": []}


def _firewall(root: Path) -> dict[str, Any]:
    return _read_yaml(root / FIREWALL_PATH)


def freeze_mda_d(request: MdaDRunRequest, root: Path | None = None) -> dict[str, Any]:
    """Select by validation PR-AUC and register an immutable TEST_READY configuration."""
    base = _root(root)
    trials = [
        value
        for value in cast(list[dict[str, Any]], _development_registry(base)["trials"])
        if value["dataset_id"] == request.dataset_id
        and value["model_name"] == request.model_name
        and value["graph_control"] == request.graph_control
        and value["context_regime"] == request.context_regime
    ]
    if not trials:
        raise FileNotFoundError("no matching validation-only development trial")
    chosen = max(trials, key=lambda value: float(value["validation_metrics"]["illicit_pr_auc"]))
    registry = _frozen_registry(base)
    frozen = cast(list[dict[str, Any]], registry["frozen_configurations"])
    prior = [
        value
        for value in frozen
        if value["dataset_id"] == request.dataset_id
        and value["model_name"] == request.model_name
        and value["graph_control"] == request.graph_control
        and value["context_regime"] == request.context_regime
    ]
    if prior:
        if prior[0]["configuration_fingerprint"] != chosen["configuration_fingerprint"]:
            raise PermissionError("a different MDA-D configuration is already frozen")
        return prior[0]
    freeze_id = f"mda-d-{request.dataset_id}-{request.model_name}-{str(chosen['configuration_fingerprint'])[:12]}"
    record = {
        "freeze_id": freeze_id,
        "dataset_id": request.dataset_id,
        "task": chosen["prediction_unit"],
        "model_name": request.model_name,
        "graph_control": request.graph_control,
        "context_regime": request.context_regime,
        "development_trial_ids": [value["trial_id"] for value in trials],
        "selection_metric": "validation_illicit_pr_auc",
        "selected_trial_id": chosen["trial_id"],
        "selected_configuration": chosen["candidate_configuration"],
        "configuration_fingerprint": chosen["configuration_fingerprint"],
        "dataset_fingerprint": chosen["dataset_fingerprint"],
        "prepared_checksum": chosen["prepared_checksum"],
        "split_id": chosen["split_id"],
        "split_fingerprint": chosen["split_fingerprint"],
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
            "dataset": request.dataset_id,
            "task": record["task"],
            "model": request.model_name,
            "development_trial_ids": record["development_trial_ids"],
            "selection_metric": record["selection_metric"],
            "selected_configuration": record["selected_configuration"],
            "configuration_fingerprint": record["configuration_fingerprint"],
            "freeze_timestamp": record["freeze_timestamp"],
            "test_accessed_before_freeze": False,
            "canonical_test_count": 0,
            "invalidated_tests": 0,
            "reason": "validation-selected fingerprint frozen before locked-test access",
            "status": "TEST_READY",
        }
    )
    firewall["status"] = "TEST_READY"
    _write_yaml(base / FIREWALL_PATH, firewall)
    return record


def _frozen_for(root: Path, request: MdaDRunRequest) -> dict[str, Any]:
    matches = [
        value
        for value in cast(list[dict[str, Any]], _frozen_registry(root)["frozen_configurations"])
        if value["dataset_id"] == request.dataset_id
        and value["model_name"] == request.model_name
        and value["graph_control"] == request.graph_control
        and value["context_regime"] == request.context_regime
    ]
    if len(matches) != 1 or matches[0]["status"] != "TEST_READY":
        raise PermissionError("canonical MDA-D test requires exactly one TEST_READY fingerprint")
    return matches[0]


def _reserve_test(root: Path, frozen: dict[str, Any]) -> str:
    firewall = _firewall(root)
    evaluations = cast(list[dict[str, Any]], firewall["canonical_test_evaluations"])
    if any(
        value["dataset"] == frozen["dataset_id"]
        and value["model"] == frozen["model_name"]
        and value["status"] in {"RESERVED", "EXECUTED_ONCE"}
        for value in evaluations
    ):
        raise PermissionError("duplicate canonical MDA-D locked-test access rejected")
    run_id = f"mda-d-test-{frozen['freeze_id']}-{stable_sha256(_now())[:8]}"
    evaluations.append(
        {
            "experiment_id": run_id,
            "dataset": frozen["dataset_id"],
            "model": frozen["model_name"],
            "configuration_fingerprint": frozen["configuration_fingerprint"],
            "status": "RESERVED",
            "reserved_at": _now(),
        }
    )
    firewall["status"] = "CANONICAL_TEST_IN_PROGRESS"
    _write_yaml(root / FIREWALL_PATH, firewall)
    return run_id


def _complete_test(root: Path, frozen: dict[str, Any], run_id: str) -> None:
    firewall = _firewall(root)
    evaluation = next(
        value
        for value in cast(list[dict[str, Any]], firewall["canonical_test_evaluations"])
        if value["experiment_id"] == run_id
    )
    evaluation.update({"status": "EXECUTED_ONCE", "completed_at": _now()})
    method = next(
        value
        for value in cast(list[dict[str, Any]], firewall["methods"])
        if value["dataset"] == frozen["dataset_id"] and value["model"] == frozen["model_name"]
    )
    method["canonical_test_count"] = 1
    method["status"] = "TEST_EXECUTED"
    firewall["status"] = "CANONICAL_TEST_EXECUTED"
    _write_yaml(root / FIREWALL_PATH, firewall)
    registry = _frozen_registry(root)
    selected = next(
        value
        for value in cast(list[dict[str, Any]], registry["frozen_configurations"])
        if value["freeze_id"] == frozen["freeze_id"]
    )
    selected["status"] = "TEST_EXECUTED"
    _write_yaml(root / FROZEN_PATH, registry)


def _invalidate_test(root: Path, frozen: dict[str, Any], run_id: str, reason: str) -> None:
    firewall = _firewall(root)
    evaluation = next(
        value
        for value in cast(list[dict[str, Any]], firewall["canonical_test_evaluations"])
        if value["experiment_id"] == run_id
    )
    evaluation.update({"status": "INVALIDATED", "reason": reason, "invalidated_at": _now()})
    cast(list[dict[str, Any]], firewall["invalidated_test_runs"]).append(
        {
            "experiment_id": run_id,
            "dataset": frozen["dataset_id"],
            "model": frozen["model_name"],
            "configuration_fingerprint": frozen["configuration_fingerprint"],
            "reason": reason,
            "requires_new_fingerprint": True,
        }
    )
    firewall["status"] = "INVALIDATED_TEST_RECORDED"
    _write_yaml(root / FIREWALL_PATH, firewall)


def _append_evidence(root: Path, record: dict[str, Any]) -> None:
    path = root / EVIDENCE_PATH
    if path.exists():
        registry = cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))
    else:
        registry = {
            "schema_version": "1.0.0",
            "sprint_id": SPRINT_ID,
            "primary_metric": "illicit_pr_auc",
            "seed_policy": "single_seed_42_no_significance_claim",
            "results": [],
        }
    cast(list[dict[str, Any]], registry["results"]).append(record)
    _write_json(path, registry)


def _hash_ids(values: npt.NDArray[Any]) -> npt.NDArray[np.bytes_]:
    return np.asarray(
        [
            hashlib.sha256(str(value).encode("utf-8")).hexdigest()[:16].encode("ascii")
            for value in values
        ],
        dtype="S16",
    )


def test_mda_d(request: MdaDRunRequest, root: Path | None = None) -> dict[str, Any]:
    """Execute one preregistered locked test and export hashed prediction evidence."""
    base = _root(root)
    frozen = _frozen_for(base, request)
    run_id = _reserve_test(base, frozen)
    try:
        test_indices = load_partition_indices(
            request.dataset_id,
            str(frozen["split_id"]),
            "test",
            test_authorized=True,
            root=base,
        )
        train_indices = load_partition_indices(
            request.dataset_id, str(frozen["split_id"]), "train", root=base
        )
        config = cast(dict[str, Any], frozen["selected_configuration"])
        artifact = base / str(frozen["checkpoint_artifact"])
        if sha256_file(artifact) != frozen["checkpoint_checksum"]:
            raise ValueError("frozen model artifact checksum changed")
        representations: Float32Array | None = None
        parameters: dict[str, Any]
        if request.dataset_id == "ethereum_fraud":
            data = load_ethereum_accounts(base)
            features, preprocessing = fit_train_preprocessing(data.features, train_indices)
            if preprocessing["fingerprint"] != frozen["feature_fingerprint"]:
                raise ValueError("frozen Ethereum feature policy changed")
            labels = data.labels[test_indices].astype(np.int64)
            if request.model_name == "mlp":
                account_model = nn.Sequential(
                    nn.Linear(features.shape[1], int(config["hidden_dim"])),
                    nn.ReLU(),
                    nn.Dropout(float(config["dropout"])),
                    nn.Linear(int(config["hidden_dim"]), 1),
                ).to(_require_cuda())
                checkpoint = torch.load(artifact, map_location="cuda", weights_only=True)
                account_model.load_state_dict(checkpoint["model_state"])
                started = time.perf_counter()
                probabilities = _account_mlp_probabilities(
                    account_model.eval(), features[test_indices]
                )
                inference_seconds = time.perf_counter() - started
                parameters = {"total": sum(value.numel() for value in account_model.parameters())}
                device = "cuda"
            else:
                with artifact.open("rb") as stream:
                    estimator = pickle.load(stream)
                started = time.perf_counter()
                probabilities = _classical_probabilities(estimator, features[test_indices])
                inference_seconds = time.perf_counter() - started
                parameters = {"total": 0, "estimator_parameters": "implementation_specific"}
                device = "cpu"
            identifiers = _hash_ids(data.identifiers[test_indices])
            prediction_unit = "ACCOUNT_ADDRESS"
            context = "same_account_row_only"
        else:
            core = load_elliptic2_core(base)
            node_features, preprocessing = fit_train_preprocessing(
                core.node_features, _node_train_indices(core, train_indices)
            )
            feature_fingerprint = stable_sha256(
                {
                    "node_preprocessing": preprocessing,
                    "summary_names": core.summary_names,
                    "context_regime": request.context_regime,
                }
            )
            if feature_fingerprint != frozen["feature_fingerprint"]:
                raise ValueError("frozen Elliptic2 feature policy changed")
            edge_source, edge_target, _ = controlled_component_edges(
                core, cast(GraphControl, request.graph_control), seed=request.seed
            )
            labels = core.labels[test_indices].astype(np.int64)
            if request.model_name == "summary_hgb":
                with artifact.open("rb") as stream:
                    estimator = pickle.load(stream)
                started = time.perf_counter()
                probabilities = _classical_probabilities(estimator, core.summaries[test_indices])
                inference_seconds = time.perf_counter() - started
                parameters = {"total": 0, "estimator_parameters": "implementation_specific"}
                device = "cpu"
            else:
                subgraph_model = _build_subgraph_model(
                    request.model_name, node_features.shape[1], config
                ).to(_require_cuda())
                checkpoint = torch.load(artifact, map_location="cuda", weights_only=True)
                subgraph_model.load_state_dict(checkpoint["model_state"])
                probabilities, representations, inference_seconds = _subgraph_probabilities(
                    subgraph_model.eval(),
                    core,
                    test_indices,
                    node_features,
                    edge_source,
                    edge_target,
                    batch_size=int(config["batch_size"]),
                )
                parameters = subgraph_parameter_counts(subgraph_model)
                device = "cuda"
            identifiers = _hash_ids(core.component_ids[test_indices])
            prediction_unit = "CONNECTED_COMPONENT_SUBGRAPH_CLASSIFICATION"
            context = request.context_regime
        metrics = _metrics(labels, probabilities, inference_seconds)
        logits = np.log(
            np.clip(probabilities, 1e-12, 1 - 1e-12) / np.clip(1 - probabilities, 1e-12, 1)
        )
        prediction_path = _artifact_dir(base) / f"{run_id}.predictions.npz"
        np.savez_compressed(
            prediction_path,
            identifier_hash=identifiers,
            label=labels.astype(np.int8),
            score=logits,
            probability=probabilities,
            prediction=(probabilities >= 0.5).astype(np.int8),
        )
        representation_manifest: dict[str, Any] | None = None
        if representations is not None:
            representation_path = _artifact_dir(base) / f"{run_id}.representations.npz"
            np.savez_compressed(
                representation_path,
                identifier_hash=identifiers,
                pooling_output=representations,
            )
            representation_manifest = {
                "artifact": representation_path.relative_to(base).as_posix(),
                "checksum": sha256_file(representation_path),
                "future_explainers": (
                    ["PERMUTATION_INVARIANT_POOLING_DIAGNOSTICS"]
                    if request.model_name == "deepsets"
                    else ["GNNExplainer", "PGExplainer", "GraphLIME"]
                ),
            }
        record = {
            "experiment_id": run_id,
            "sprint_id": SPRINT_ID,
            "status": "CANONICAL_TEST_EXECUTED_ONCE",
            "dataset_id": request.dataset_id,
            "prediction_unit": prediction_unit,
            "dataset_fingerprint": frozen["dataset_fingerprint"],
            "prepared_checksum": frozen["prepared_checksum"],
            "split_id": frozen["split_id"],
            "split_fingerprint": frozen["split_fingerprint"],
            "feature_fingerprint": frozen["feature_fingerprint"],
            "configuration_fingerprint": frozen["configuration_fingerprint"],
            "model_name": request.model_name,
            "model_provenance": _model_provenance(request.model_name),
            "context_regime": context,
            "graph_control": request.graph_control,
            "seed": request.seed,
            "threshold": 0.5,
            "metrics": metrics,
            "parameters": parameters,
            "runtime": {
                "inference_seconds": inference_seconds,
                "throughput_per_second": labels.size / max(inference_seconds, 1e-12),
                "peak_allocated_mib": torch.cuda.max_memory_allocated() / 2**20
                if device == "cuda"
                else 0.0,
                "peak_reserved_mib": torch.cuda.max_memory_reserved() / 2**20
                if device == "cuda"
                else 0.0,
                "oom_count": 0,
            },
            "environment": _environment(device),
            "commit": _git_revision(base),
            "artifacts": {
                "predictions": prediction_path.relative_to(base).as_posix(),
                "prediction_checksum": sha256_file(prediction_path),
                "raw_identifiers_exported": False,
                "representation": representation_manifest,
            },
            "completed_at": _now(),
        }
        _append_evidence(base, record)
        _complete_test(base, frozen, run_id)
        return record
    except Exception as error:
        _invalidate_test(
            base, frozen, run_id, f"SOFTWARE_OR_EXECUTION_FAILURE: {type(error).__name__}: {error}"
        )
        raise


def firewall_summary(root: Path | None = None) -> dict[str, Any]:
    """Return the machine-record fresh-test and exactly-once audit."""
    firewall = _firewall(_root(root))
    return {
        "status": firewall["status"],
        "fresh_test_audit": firewall["fresh_test_audit"],
        "method_count": len(cast(list[Any], firewall["methods"])),
        "canonical_test_count": sum(
            value["status"] == "EXECUTED_ONCE"
            for value in cast(list[dict[str, Any]], firewall["canonical_test_evaluations"])
        ),
        "invalidated_test_count": len(cast(list[Any], firewall["invalidated_test_runs"])),
    }
