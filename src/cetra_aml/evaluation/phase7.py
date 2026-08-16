"""Validation-first training, firewall controls, and evidence for CETRA-MoTIF."""

from __future__ import annotations

import copy
import json
import platform
import subprocess
import time
import tracemalloc
from collections.abc import Mapping
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal, cast

import numpy as np
import torch
import yaml
from numpy.typing import NDArray
from sklearn.metrics import confusion_matrix, f1_score, precision_recall_fscore_support
from torch import nn

from cetra_aml.data.integrity import sha256_file, stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root
from cetra_aml.evaluation.metrics import evaluate_binary
from cetra_aml.evaluation.phase7_data import (
    CAMOUFLAGE_TYPES,
    MOTIF_ROLE_NAMES,
    CamouflageConfig,
    Phase7Data,
    Phase7Partition,
    Phase7SubgraphData,
    SubgraphEventPartition,
    SubgraphRecord,
    apply_camouflage,
    audit_subgraph_splits,
    build_phase7_subgraph_records,
    load_amlsim_phase7,
    load_amlsim_phase7_subgraphs,
    write_phase7_subgraph_artifacts,
)
from cetra_aml.models.cetra_motif import (
    PHASE7_MODELS,
    CetraMotifModel,
    CetraMotifOutput,
    build_cetra_motif_model,
    multitask_loss,
    phase7_metadata_dict,
)
from cetra_aml.schema_validation import validate_record

Float64Array = NDArray[np.float64]
RunMode = Literal["development", "canonical"]


@dataclass(frozen=True, slots=True)
class Phase7RunRequest:
    """One registered Phase 7 development or canonical request."""

    model_name: str
    split_id: str
    profile: str = "smoke"
    seed: int = 42
    mode: RunMode = "development"
    variant: str = "configured"


@dataclass(slots=True)
class Phase7TrainingResult:
    """Best-validation model and recorded learning curve."""

    model: CetraMotifModel
    best_epoch: int
    stopped_epoch: int
    history: list[dict[str, float | int]]
    training_seconds: float
    checkpoint_path: Path
    device: torch.device


def _seed(seed: int) -> None:
    torch.manual_seed(seed)
    np.random.seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)


def _device(requested: str) -> torch.device:
    if requested == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if requested == "cuda" and not torch.cuda.is_available():
        raise ValueError("CUDA requested but unavailable")
    if requested not in {"cpu", "cuda"}:
        raise ValueError(f"unsupported device: {requested}")
    return torch.device(requested)


def load_phase7_config(
    model_name: str, profile: str, root: Path | None = None
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Merge the common, model-specific, and bounded Phase 7 configurations."""
    if model_name not in PHASE7_MODELS:
        raise ValueError(f"unsupported Phase 7 model: {model_name}")
    if profile not in {"smoke", "development", "full"}:
        raise ValueError("Phase 7 profile must be smoke, development, or full")
    directory = (root or project_root()) / "configs" / "models" / "phase7"
    models = yaml.safe_load((directory / "models.yaml").read_text(encoding="utf-8"))
    profile_data = yaml.safe_load((directory / f"{profile}.yaml").read_text(encoding="utf-8"))
    if not isinstance(models, dict) or not isinstance(profile_data, dict):
        raise ValueError("Phase 7 configurations must be mappings")
    common = cast(dict[str, Any], models["common"])
    specific = cast(dict[str, Any], cast(dict[str, Any], models["models"])[model_name])
    training = cast(dict[str, Any], profile_data["training"])
    return {**common, **specific, **training}, cast(dict[str, Any], profile_data)


def _apply_development_variant(config: dict[str, Any], variant: str) -> dict[str, Any]:
    """Apply one registered validation-only component removal without test access."""
    value = copy.deepcopy(config)
    if variant == "without_motif":
        value["active_channels"] = ["temporal", "subgraph", "relation"]
    elif variant == "without_subgraph":
        value["active_channels"] = ["temporal", "motif", "relation"]
        value["lambda_subgraph"] = 0.0
        value["lambda_cross_scale"] = 0.0
    elif variant == "without_relation":
        value["active_channels"] = ["temporal", "subgraph", "motif"]
    elif variant == "without_camouflage_consistency":
        value["lambda_camouflage"] = 0.0
    elif variant == "without_auxiliary_losses":
        value["lambda_subgraph"] = 0.0
        value["lambda_typology"] = 0.0
        value["lambda_cross_scale"] = 0.0
    elif variant not in {"configured", "v1", "v2", "v3", "v4", "full"}:
        raise ValueError(f"unsupported Phase 7 development variant: {variant}")
    return value


def _slice_partition(partition: Phase7Partition, start: int, stop: int) -> Phase7Partition:
    temporal = partition.temporal
    return Phase7Partition(
        temporal=type(temporal)(
            rows=temporal.rows[start:stop],
            identifiers=temporal.identifiers[start:stop],
            timestamps=temporal.timestamps[start:stop],
            endpoints=temporal.endpoints[:, start:stop],
            edge_features=temporal.edge_features[start:stop],
            labels=temporal.labels[start:stop],
            source_history=temporal.source_history[start:stop],
            destination_history=temporal.destination_history[start:stop],
            source_mask=temporal.source_mask[start:stop],
            destination_mask=temporal.destination_mask[start:stop],
            original_count=temporal.original_count,
            sampled=temporal.sampled,
        ),
        motif_roles=partition.motif_roles[start:stop],
        subgraph_features=partition.subgraph_features[start:stop],
        relation_features=partition.relation_features[start:stop],
    )


def _forward(
    model: CetraMotifModel,
    node_features: torch.Tensor,
    partition: Phase7Partition,
    device: torch.device,
    *,
    group_index: torch.Tensor | None = None,
    group_count: int | None = None,
) -> CetraMotifOutput:
    temporal = partition.temporal
    return cast(
        CetraMotifOutput,
        model(
            node_features,
            temporal.endpoints.to(device),
            temporal.edge_features.to(device),
            temporal.source_history.to(device),
            temporal.destination_history.to(device),
            temporal.source_mask.to(device),
            temporal.destination_mask.to(device),
            partition.subgraph_features.to(device),
            partition.motif_roles.to(device),
            partition.relation_features.to(device),
            group_index.to(device) if group_index is not None else None,
            group_count,
        ),
    )


def _partition_outputs(
    model: CetraMotifModel,
    node_features: torch.Tensor,
    partition: Phase7Partition,
    *,
    device: torch.device,
    batch_size: int,
) -> tuple[Float64Array, Float64Array, Float64Array, float]:
    scores: list[Float64Array] = []
    embeddings: list[Float64Array] = []
    gates: list[Float64Array] = []
    started = time.perf_counter()
    for start in range(0, len(partition.temporal.labels), batch_size):
        stop = min(start + batch_size, len(partition.temporal.labels))
        output = _forward(model, node_features, _slice_partition(partition, start, stop), device)
        scores.append(torch.sigmoid(output.transaction_logits).cpu().numpy().astype(np.float64))
        embeddings.append(output.transaction_embeddings.cpu().numpy().astype(np.float64))
        gates.append(output.channel_gates.cpu().numpy().astype(np.float64))
    return (
        np.concatenate(scores),
        np.concatenate(embeddings),
        np.concatenate(gates),
        time.perf_counter() - started,
    )


def _subgraph_output(
    model: CetraMotifModel,
    node_features: torch.Tensor,
    partition: SubgraphEventPartition,
    device: torch.device,
) -> CetraMotifOutput:
    return _forward(
        model,
        node_features,
        partition.events,
        device,
        group_index=partition.group_index,
        group_count=len(partition.labels),
    )


def _typology_metrics(
    output: CetraMotifOutput, partition: SubgraphEventPartition
) -> dict[str, Any]:
    if output.typology_logits is None:
        return {"status": "DISABLED", "macro_f1": None}
    labels = partition.typology_labels.cpu().numpy().astype(np.int64)
    known = labels >= 0
    if not known.any():
        return {"status": "UNAVAILABLE", "macro_f1": None}
    predictions = output.typology_logits.argmax(dim=1).cpu().numpy().astype(np.int64)[known]
    known_labels = labels[known]
    precision, recall, f1, support = precision_recall_fscore_support(
        known_labels, predictions, labels=[0, 1], zero_division=0
    )
    matrix = confusion_matrix(known_labels, predictions, labels=[0, 1])
    names = ("cycle", "fan_in")
    return {
        "status": "CLOSED_SET_SOURCE_VERIFIED",
        "macro_f1": float(f1_score(known_labels, predictions, average="macro")),
        "per_class": {
            name: {
                "precision": float(precision[index]),
                "recall": float(recall[index]),
                "f1": float(f1[index]),
                "support": int(support[index]),
            }
            for index, name in enumerate(names)
        },
        "confusion_matrix": matrix.tolist(),
        "unknown_examples_excluded": int((~known).sum()),
        "motif_detector_labels_used": False,
    }


def _evaluate_subgraphs(
    output: CetraMotifOutput, partition: SubgraphEventPartition, seconds: float
) -> dict[str, Any]:
    if output.subgraph_logits is None:
        raise ValueError("subgraph evaluation requires subgraph logits")
    scores = torch.sigmoid(output.subgraph_logits).cpu().numpy().astype(np.float64)
    labels = partition.labels.cpu().numpy().astype(np.int64)
    result = evaluate_binary(
        labels,
        scores,
        threshold=0.5,
        score_kind="source_alert_subgraph_probability",
        inference_seconds=seconds,
    )
    result["f1"] = result["illicit_f1"]
    return result


def _optimizer(model: nn.Module, config: Mapping[str, Any]) -> torch.optim.Optimizer:
    return torch.optim.AdamW(
        model.parameters(),
        lr=float(config.get("learning_rate", 1e-3)),
        weight_decay=float(config.get("weight_decay", 1e-4)),
    )


def train_phase7(
    data: Phase7Data,
    subgraphs: Phase7SubgraphData,
    model_name: str,
    config: dict[str, Any],
    *,
    seed: int,
    checkpoint_path: Path,
) -> Phase7TrainingResult:
    """Train with validation PR-AUC as the sole checkpoint-selection metric."""
    _seed(seed)
    device = _device(str(config.get("device", "cpu")))
    model = build_cetra_motif_model(model_name, config).to(device)
    optimizer = _optimizer(model, config)
    node_features = data.temporal.node_features.to(device)
    subgraph_node_features = subgraphs.node_features.to(device)
    batch_size = int(config.get("event_batch_size", 16_384))
    maximum_epochs = int(config.get("maximum_epochs", 3))
    patience = int(config.get("early_stopping_patience", 2))
    best_pr_auc = -1.0
    best_epoch = 0
    best_state: dict[str, torch.Tensor] | None = None
    stale = 0
    history: list[dict[str, float | int]] = []
    stopped_epoch = maximum_epochs
    started = time.perf_counter()
    use_camouflage = float(config.get("lambda_camouflage", 0.0)) > 0.0
    for epoch in range(1, maximum_epochs + 1):
        model.train()
        total_loss = 0.0
        processed = 0
        train = data.train
        for start in range(0, len(train.temporal.labels), batch_size):
            stop = min(start + batch_size, len(train.temporal.labels))
            clean_partition = _slice_partition(train, start, stop)
            optimizer.zero_grad(set_to_none=True)
            clean = _forward(model, node_features, clean_partition, device)
            camouflage = None
            if use_camouflage:
                camouflaged = apply_camouflage(
                    clean_partition,
                    CamouflageConfig(
                        "historical_edge_masking",
                        float(config.get("camouflage_probability", 0.15)),
                        seed + epoch * 1_000_003 + start,
                    ),
                )
                camouflage = _forward(model, node_features, camouflaged, device)
            losses = multitask_loss(
                clean,
                transaction_labels=clean_partition.temporal.labels.to(device),
                config=config,
                camouflage=camouflage,
            )
            torch.autograd.backward(losses["total"])
            nn.utils.clip_grad_norm_(model.parameters(), float(config.get("gradient_clip", 1.0)))
            optimizer.step()
            count = stop - start
            total_loss += float(losses["total"].detach().cpu()) * count
            processed += count
        # One compact auxiliary batch keeps transaction/subgraph/typology gradients shared.
        optimizer.zero_grad(set_to_none=True)
        auxiliary = _subgraph_output(model, subgraph_node_features, subgraphs.train, device)
        auxiliary_losses = multitask_loss(
            auxiliary,
            transaction_labels=subgraphs.train.events.temporal.labels.to(device),
            subgraph_labels=subgraphs.train.labels.to(device),
            typology_labels=(
                subgraphs.train.typology_labels.to(device) if model.typology_enabled else None
            ),
            group_index=subgraphs.train.group_index.to(device),
            config=config,
        )
        torch.autograd.backward(auxiliary_losses["total"])
        nn.utils.clip_grad_norm_(model.parameters(), float(config.get("gradient_clip", 1.0)))
        optimizer.step()
        model.eval()
        with torch.no_grad():
            validation_scores, _, _, validation_seconds = _partition_outputs(
                model,
                node_features,
                data.validation,
                device=device,
                batch_size=batch_size,
            )
            validation_metrics = evaluate_binary(
                data.validation.temporal.labels.cpu().numpy().astype(np.int64),
                validation_scores,
                threshold=0.5,
                score_kind="illicit_probability",
                inference_seconds=validation_seconds,
            )
            validation_subgraph_started = time.perf_counter()
            validation_subgraph_output = _subgraph_output(
                model, subgraph_node_features, subgraphs.validation, device
            )
            validation_subgraph_metrics = _evaluate_subgraphs(
                validation_subgraph_output,
                subgraphs.validation,
                time.perf_counter() - validation_subgraph_started,
            )
            typology = _typology_metrics(validation_subgraph_output, subgraphs.validation)
        epoch_record: dict[str, float | int] = {
            "epoch": epoch,
            "training_loss": total_loss / max(processed, 1),
            "auxiliary_loss": float(auxiliary_losses["total"].detach().cpu()),
            "validation_pr_auc": float(validation_metrics["illicit_pr_auc"]),
            "validation_roc_auc": float(validation_metrics["roc_auc"]),
            "validation_illicit_f1": float(validation_metrics["illicit_f1"]),
            "validation_predicted_positives": int(validation_metrics["positive_prediction_count"]),
            "validation_subgraph_pr_auc": float(validation_subgraph_metrics["illicit_pr_auc"]),
            "validation_typology_macro_f1": float(typology["macro_f1"] or 0.0),
        }
        history.append(epoch_record)
        current = float(validation_metrics["illicit_pr_auc"])
        if current > best_pr_auc + 1e-12:
            best_pr_auc = current
            best_epoch = epoch
            best_state = copy.deepcopy(model.state_dict())
            stale = 0
        else:
            stale += 1
            if stale >= patience:
                stopped_epoch = epoch
                break
    if best_state is None:
        raise RuntimeError("Phase 7 training produced no validation checkpoint")
    model.load_state_dict(best_state)
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = checkpoint_path.with_suffix(".tmp")
    torch.save(
        {
            "state_dict": best_state,
            "model_name": model_name,
            "model_config": config,
            "best_epoch": best_epoch,
            "stopped_epoch": stopped_epoch,
            "seed": seed,
            "split_fingerprint": data.temporal.split_fingerprint,
            "feature_fingerprint": data.context_fingerprint,
            "subgraph_fingerprint": subgraphs.records_fingerprint,
        },
        temporary,
    )
    temporary.replace(checkpoint_path)
    return Phase7TrainingResult(
        model=model,
        best_epoch=best_epoch,
        stopped_epoch=stopped_epoch,
        history=history,
        training_seconds=time.perf_counter() - started,
        checkpoint_path=checkpoint_path,
        device=device,
    )


def _rank_correlation(first: Float64Array, second: Float64Array) -> float:
    first_rank = np.empty(len(first), dtype=np.float64)
    second_rank = np.empty(len(second), dtype=np.float64)
    first_rank[np.argsort(first, kind="stable")] = np.arange(len(first), dtype=np.float64)
    second_rank[np.argsort(second, kind="stable")] = np.arange(len(second), dtype=np.float64)
    value = float(np.corrcoef(first_rank, second_rank)[0, 1])
    return value if np.isfinite(value) else 0.0


def evaluate_camouflage_robustness(
    model: CetraMotifModel,
    node_features: torch.Tensor,
    partition: Phase7Partition,
    *,
    device: torch.device,
    batch_size: int,
    probability: float,
    seed: int,
) -> dict[str, Any]:
    """Measure matched clean/perturbed degradation under registered budgets."""
    model.eval()
    labels = partition.temporal.labels.cpu().numpy().astype(np.int64)
    with torch.no_grad():
        clean_scores, _, _, clean_seconds = _partition_outputs(
            model, node_features, partition, device=device, batch_size=batch_size
        )
    clean = evaluate_binary(
        labels,
        clean_scores,
        threshold=0.5,
        score_kind="illicit_probability",
        inference_seconds=clean_seconds,
    )
    scenarios: dict[str, Any] = {}
    for offset, perturbation in enumerate(CAMOUFLAGE_TYPES):
        view = apply_camouflage(
            partition, CamouflageConfig(perturbation, probability, seed + offset)
        )
        with torch.no_grad():
            scores, _, _, seconds = _partition_outputs(
                model, node_features, view, device=device, batch_size=batch_size
            )
        metrics = evaluate_binary(
            labels,
            scores,
            threshold=0.5,
            score_kind="camouflaged_illicit_probability",
            inference_seconds=seconds,
        )
        absolute = float(clean["illicit_pr_auc"] - metrics["illicit_pr_auc"])
        scenarios[perturbation] = {
            "perturbation_budget": probability,
            "clean_pr_auc": clean["illicit_pr_auc"],
            "perturbed_pr_auc": metrics["illicit_pr_auc"],
            "absolute_pr_auc_drop": absolute,
            "relative_pr_auc_drop": absolute / max(float(clean["illicit_pr_auc"]), 1e-12),
            "roc_auc_drop": float(clean["roc_auc"] - metrics["roc_auc"]),
            "prediction_rank_correlation": _rank_correlation(clean_scores, scores),
            "mean_absolute_probability_difference": float(np.mean(np.abs(clean_scores - scores))),
            "causal_validity": True,
            "split_validity": True,
        }
    return {"clean_metrics": clean, "scenarios": scenarios}


def _gate_diagnostics(gates: Float64Array, labels: NDArray[np.int64]) -> dict[str, Any]:
    names = ("temporal", "subgraph", "motif", "relation")
    return {
        "interpretation": "DESCRIPTIVE_DIAGNOSTIC_NOT_EXPLANATION",
        "overall_mean": {name: float(gates[:, index].mean()) for index, name in enumerate(names)},
        "illicit_mean": {
            name: float(gates[labels == 1, index].mean()) for index, name in enumerate(names)
        },
        "licit_mean": {
            name: float(gates[labels == 0, index].mean()) for index, name in enumerate(names)
        },
    }


def _failure_cases(
    identifiers: NDArray[np.int64],
    labels: NDArray[np.int64],
    scores: Float64Array,
    clean_scores: Float64Array | None = None,
) -> dict[str, list[int]]:
    false_positive = np.flatnonzero(labels == 0)
    illicit = np.flatnonzero(labels == 1)
    result = {
        "highest_scoring_false_positives": [
            int(identifiers[index])
            for index in false_positive[np.argsort(scores[false_positive])[-10:][::-1]]
        ],
        "lowest_scoring_illicit_transactions": [
            int(identifiers[index]) for index in illicit[np.argsort(scores[illicit])[:10]]
        ],
        "highest_ranked_illicit_transactions": [
            int(identifiers[index]) for index in illicit[np.argsort(scores[illicit])[-10:][::-1]]
        ],
    }
    if clean_scores is not None:
        sensitivity = np.abs(scores - clean_scores)
        result["largest_camouflage_sensitivity"] = [
            int(identifiers[index]) for index in np.argsort(sensitivity)[-10:][::-1]
        ]
    return result


def _git_revision(root: Path) -> str:
    completed = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )
    return completed.stdout.strip() if completed.returncode == 0 else "UNAVAILABLE"


def _frozen_config(root: Path) -> dict[str, Any]:
    path = root / "configs" / "models" / "phase7" / "frozen_canonical.yaml"
    if not path.is_file():
        raise PermissionError("canonical Phase 7 test requires a frozen TEST_READY configuration")
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("status") not in {
        "TEST_READY",
        "CANONICAL_TEST_EXECUTED",
    }:
        raise PermissionError("canonical configuration is not frozen for test")
    return cast(dict[str, Any], value)


def freeze_canonical_configuration(
    *,
    selected_trial_id: str | None = None,
    root: Path | None = None,
) -> dict[str, Any]:
    """Freeze a full V5 config only from validation-only registered trials."""
    base = root or project_root()
    trials_path = base / "evaluation_registry" / "phase7_development_trials.yaml"
    registry = yaml.safe_load(trials_path.read_text(encoding="utf-8"))
    trials = cast(list[dict[str, Any]], registry["trials"])
    if len(trials) > 12 or any(trial.get("test_accessed") is not False for trial in trials):
        raise ValueError("development budget or test firewall violation")
    candidates = [
        trial
        for trial in trials
        if trial["model_name"] == "cetra_motif"
        and trial["variant"] == "full"
        and trial.get("profile") == "development"
        and trial["status"] == "SUCCEEDED"
    ]
    if selected_trial_id is not None:
        candidates = [trial for trial in candidates if trial["experiment_id"] == selected_trial_id]
    if not candidates:
        raise ValueError("no eligible validation-only full CETRA-MoTIF trial exists")
    selected = max(candidates, key=lambda item: float(item["validation_metrics"]["illicit_pr_auc"]))
    config, _ = load_phase7_config("cetra_motif", "full", base)
    fingerprint = stable_sha256(cast(Any, config))
    frozen: dict[str, Any] = {
        "schema_version": "1.0.0",
        "frozen_config_id": f"phase7-canonical-{fingerprint[:12]}",
        "status": "TEST_READY",
        "model_name": "cetra_motif",
        "human_name": "CETRA-MoTIF",
        "selection_metric": "validation_illicit_pr_auc",
        "selected_development_trial_id": selected["experiment_id"],
        "selected_validation_pr_auc": selected["validation_metrics"]["illicit_pr_auc"],
        "model_configuration": config,
        "model_configuration_fingerprint": fingerprint,
        "test_accessed_before_freeze": False,
        "primary_endpoint": "amlsim_temporal_v1_transaction_illicit_pr_auc",
        "canonical_test_evaluation_count": 0,
        "frozen_at": datetime.now(UTC).isoformat(),
    }
    output = base / "configs" / "models" / "phase7" / "frozen_canonical.yaml"
    atomic_write_text(output, yaml.safe_dump(frozen, sort_keys=False))
    firewall = {
        "schema_version": "1.0.0",
        "status": "TEST_READY",
        "frozen_config_id": frozen["frozen_config_id"],
        "test_accessed_before_freeze": False,
        "selection_metric": "validation_illicit_pr_auc",
        "allowed_canonical_splits": [
            "amlsim_stratified_random_v1",
            "amlsim_temporal_v1",
        ],
        "canonical_test_evaluations": [],
    }
    atomic_write_text(
        base / "evaluation_registry" / "phase7_test_firewall.yaml",
        yaml.safe_dump(firewall, sort_keys=False),
    )
    return frozen


def _record_test_access(root: Path, experiment_id: str, split_id: str) -> None:
    path = root / "evaluation_registry" / "phase7_test_firewall.yaml"
    firewall = yaml.safe_load(path.read_text(encoding="utf-8"))
    accesses = cast(list[dict[str, str]], firewall["canonical_test_evaluations"])
    if any(item["split_id"] == split_id for item in accesses):
        raise PermissionError(f"canonical test for {split_id} was already evaluated")
    accesses.append({"experiment_id": experiment_id, "split_id": split_id})
    firewall["status"] = "CANONICAL_TEST_EXECUTED"
    atomic_write_text(path, yaml.safe_dump(firewall, sort_keys=False))
    synchronize_frozen_firewall(root)


def synchronize_frozen_firewall(root: Path | None = None) -> dict[str, Any]:
    """Synchronize the frozen counter from the append-only canonical access ledger."""
    base = root or project_root()
    firewall_path = base / "evaluation_registry" / "phase7_test_firewall.yaml"
    frozen_path = base / "configs" / "models" / "phase7" / "frozen_canonical.yaml"
    firewall = yaml.safe_load(firewall_path.read_text(encoding="utf-8"))
    frozen = yaml.safe_load(frozen_path.read_text(encoding="utf-8"))
    accesses = cast(list[dict[str, str]], firewall["canonical_test_evaluations"])
    frozen["canonical_test_evaluation_count"] = len(accesses)
    frozen["status"] = "CANONICAL_TEST_EXECUTED" if accesses else "TEST_READY"
    atomic_write_text(frozen_path, yaml.safe_dump(frozen, sort_keys=False))
    return cast(dict[str, Any], frozen)


def run_phase7_experiment(request: Phase7RunRequest, root: Path | None = None) -> dict[str, Any]:
    """Run one trial while enforcing development/canonical test separation."""
    if request.model_name not in PHASE7_MODELS:
        raise ValueError("unregistered Phase 7 model")
    if request.mode == "development" and request.profile == "full":
        raise ValueError("development trials must use a bounded profile")
    if request.mode == "canonical" and (
        request.model_name != "cetra_motif" or request.profile != "full"
    ):
        raise ValueError("only the frozen full CETRA-MoTIF configuration may access test")
    base = root or project_root()
    config, profile = load_phase7_config(request.model_name, request.profile, base)
    if request.mode == "development":
        config = _apply_development_variant(config, request.variant)
    frozen = None
    if request.mode == "canonical":
        frozen = _frozen_config(base)
        firewall = yaml.safe_load(
            (base / "evaluation_registry" / "phase7_test_firewall.yaml").read_text(encoding="utf-8")
        )
        if any(
            item["split_id"] == request.split_id for item in firewall["canonical_test_evaluations"]
        ):
            raise PermissionError(f"canonical test for {request.split_id} was already evaluated")
        expected = str(frozen["model_configuration_fingerprint"])
        if stable_sha256(cast(Any, config)) != expected:
            raise PermissionError("current full configuration differs from the frozen fingerprint")
    limits = {
        name: None if value is None else int(value)
        for name, value in cast(dict[str, int | None], profile["row_limits"]).items()
    }
    write_phase7_subgraph_artifacts(base, seed=request.seed)
    records, subgraph_audit = build_phase7_subgraph_records(base, seed=request.seed)
    data = load_amlsim_phase7(
        split_id=request.split_id,
        row_limits=limits,
        history_size=int(config["history_size"]),
        seed=request.seed,
        root=base,
    )
    subgraphs = load_amlsim_phase7_subgraphs(
        records, history_size=int(config["history_size"]), root=base
    )
    experiment_id = (
        f"phase7-{request.mode}-{request.profile}-{request.model_name}-{request.split_id}-"
        f"s{request.seed}-{stable_sha256(cast(Any, asdict(request)))[:10]}"
    )
    artifact_root = base / "artifacts" / "phase7" / experiment_id
    tracemalloc.start()
    wall_started = time.perf_counter()
    trained = train_phase7(
        data,
        subgraphs,
        request.model_name,
        config,
        seed=request.seed,
        checkpoint_path=artifact_root / "checkpoint.pt",
    )
    model = trained.model
    model.eval()
    batch_size = int(config["event_batch_size"])
    node_features = data.temporal.node_features.to(trained.device)
    with torch.no_grad():
        validation_scores, _, _, validation_seconds = _partition_outputs(
            model,
            node_features,
            data.validation,
            device=trained.device,
            batch_size=batch_size,
        )
        subgraph_started = time.perf_counter()
        validation_subgraph_output = _subgraph_output(
            model, subgraphs.node_features.to(trained.device), subgraphs.validation, trained.device
        )
        validation_subgraph_seconds = time.perf_counter() - subgraph_started
    validation_metrics = evaluate_binary(
        data.validation.temporal.labels.cpu().numpy().astype(np.int64),
        validation_scores,
        threshold=0.5,
        score_kind="illicit_probability",
        inference_seconds=validation_seconds,
    )
    metrics: dict[str, Any] = {
        "validation": validation_metrics,
        "test": None,
        "subgraph_validation": _evaluate_subgraphs(
            validation_subgraph_output, subgraphs.validation, validation_subgraph_seconds
        ),
        "typology_validation": _typology_metrics(validation_subgraph_output, subgraphs.validation),
    }
    robustness = evaluate_camouflage_robustness(
        model,
        node_features,
        data.validation,
        device=trained.device,
        batch_size=batch_size,
        probability=float(config["camouflage_probability"]),
        seed=request.seed + 60_000,
    )
    robustness["evaluation_partition"] = "validation"
    gate_diagnostics: dict[str, Any] | None = None
    failure_cases: dict[str, list[int]] | None = None
    embedding_artifact: dict[str, Any] | None = None
    test_seconds = 0.0
    if request.mode == "canonical":
        with torch.no_grad():
            test_scores, test_embeddings, test_gates, test_seconds = _partition_outputs(
                model,
                node_features,
                data.test,
                device=trained.device,
                batch_size=batch_size,
            )
            subgraph_test_started = time.perf_counter()
            subgraph_test_output = _subgraph_output(
                model, subgraphs.node_features.to(trained.device), subgraphs.test, trained.device
            )
            subgraph_test_seconds = time.perf_counter() - subgraph_test_started
        test_labels = data.test.temporal.labels.cpu().numpy().astype(np.int64)
        metrics["test"] = evaluate_binary(
            test_labels,
            test_scores,
            threshold=0.5,
            score_kind="illicit_probability",
            inference_seconds=test_seconds,
        )
        metrics["subgraph_test"] = _evaluate_subgraphs(
            subgraph_test_output, subgraphs.test, subgraph_test_seconds
        )
        metrics["typology_test"] = _typology_metrics(subgraph_test_output, subgraphs.test)
        robustness = evaluate_camouflage_robustness(
            model,
            node_features,
            data.test,
            device=trained.device,
            batch_size=batch_size,
            probability=float(config["camouflage_probability"]),
            seed=request.seed + 70_000,
        )
        robustness["evaluation_partition"] = "test"
        gate_diagnostics = _gate_diagnostics(test_gates, test_labels)
        failure_cases = _failure_cases(
            data.test.temporal.identifiers.cpu().numpy().astype(np.int64),
            test_labels,
            test_scores,
        )
        artifact_root.mkdir(parents=True, exist_ok=True)
        embedding_path = artifact_root / "embeddings.npz"
        export_count = min(len(test_embeddings), int(config.get("embedding_export_limit", 10_000)))
        np.savez_compressed(
            embedding_path,
            transaction_id=data.test.temporal.identifiers[:export_count].cpu().numpy(),
            embedding=test_embeddings[:export_count].astype(np.float32),
        )
        embedding_artifact = {
            "path": str(embedding_path.relative_to(base)).replace("\\", "/"),
            "sha256": sha256_file(embedding_path),
            "embedding_dimension": int(test_embeddings.shape[1]),
            "exported_transaction_count": export_count,
            "retrieval_index_created": False,
        }
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    metadata = phase7_metadata_dict(model, config)
    record: dict[str, Any] = {
        "schema_version": "1.0.0",
        "experiment_id": experiment_id,
        "phase": 7,
        "task_ids": ["P029", "P030", "P031", "P032", "P033"],
        "dataset_id": "amlsim",
        "model_name": request.model_name,
        "variant": request.variant,
        "split_id": data.temporal.split_id,
        "profile": request.profile,
        "mode": request.mode,
        "full_data_result": request.profile == "full",
        "seed": request.seed,
        "status": "SUCCEEDED",
        "commit": _git_revision(base),
        "created_at": datetime.now(UTC).isoformat(),
        "configuration": config,
        "configuration_checksum": stable_sha256(cast(Any, config)),
        "frozen_config_id": frozen["frozen_config_id"] if frozen else None,
        "test_accessed": request.mode == "canonical",
        "primary_selection_metric": "validation_illicit_pr_auc",
        "early_stopping_test_metric_available": False,
        "best_epoch": trained.best_epoch,
        "stopped_epoch": trained.stopped_epoch,
        "learning_curve": trained.history,
        "metrics": metrics,
        "robustness": robustness,
        "gate_diagnostics": gate_diagnostics,
        "failure_cases": failure_cases,
        "model_metadata": metadata,
        "lineage": {
            "dataset_checksum": data.temporal.dataset_checksum,
            "prepared_checksum": data.temporal.prepared_checksum,
            "graph_checksum": data.temporal.graph_checksum,
            "split_fingerprint": data.temporal.split_fingerprint,
            "feature_fingerprint": data.context_fingerprint,
            "motif_policy_fingerprint": stable_sha256(cast(Any, list(MOTIF_ROLE_NAMES))),
            "subgraph_fingerprint": subgraphs.records_fingerprint,
            "checkpoint_path": str(trained.checkpoint_path.relative_to(base)).replace("\\", "/"),
            "checkpoint_sha256": sha256_file(trained.checkpoint_path),
            "embedding_artifact": embedding_artifact,
        },
        "subgraph_audit": subgraph_audit,
        "compute": {
            "device": str(trained.device),
            "python": platform.python_version(),
            "torch": torch.__version__,
            "cuda_available": torch.cuda.is_available(),
            "training_seconds": trained.training_seconds,
            "history_build_seconds": data.temporal.history_build_seconds,
            "context_build_seconds": data.context_build_seconds,
            "test_inference_seconds": test_seconds if request.mode == "canonical" else None,
            "elapsed_seconds": time.perf_counter() - wall_started,
            "python_peak_memory_megabytes": peak / (1024 * 1024),
            "memory_scope": "python_tracemalloc_excludes_native_tensor_allocations",
        },
        "claim_limit": "single_seed_candidate_evidence_not_significance_or_novelty_proof",
    }
    validate_record(record, "phase7_experiment")
    registry_path = base / "experiments" / "registry" / f"{experiment_id}.json"
    atomic_write_text(registry_path, json.dumps(record, indent=2, sort_keys=True) + "\n")
    if request.mode == "development":
        _register_development_trial(base, record)
    else:
        _record_test_access(base, experiment_id, request.split_id)
    return record


def _register_development_trial(root: Path, record: Mapping[str, Any]) -> None:
    path = root / "evaluation_registry" / "phase7_development_trials.yaml"
    if path.is_file():
        registry = yaml.safe_load(path.read_text(encoding="utf-8"))
    else:
        registry = {
            "schema_version": "1.0.0",
            "maximum_meaningful_trials": 12,
            "selection_metric": "validation_illicit_pr_auc",
            "trials": [],
        }
    trials = cast(list[dict[str, Any]], registry["trials"])
    if len(trials) >= 12 and not any(
        trial["experiment_id"] == record["experiment_id"] for trial in trials
    ):
        raise RuntimeError("registered Phase 7 development budget is exhausted")
    compact = {
        "experiment_id": record["experiment_id"],
        "model_name": record["model_name"],
        "variant": record["variant"],
        "profile": record["profile"],
        "split_id": record["split_id"],
        "seed": record["seed"],
        "configuration_checksum": record["configuration_checksum"],
        "validation_metrics": record["metrics"]["validation"],
        "subgraph_validation_metrics": record["metrics"]["subgraph_validation"],
        "status": record["status"],
        "test_accessed": False,
    }
    trials[:] = [trial for trial in trials if trial["experiment_id"] != compact["experiment_id"]]
    trials.append(compact)
    atomic_write_text(path, yaml.safe_dump(registry, sort_keys=False))


def phase7_development_requests(profile: str = "development") -> list[Phase7RunRequest]:
    """Return the bounded V1-V5 plus minimal validation-only component comparisons."""
    base = [
        Phase7RunRequest("subgraph_temporal_baseline", "amlsim_temporal_v1", profile, variant="v1"),
        Phase7RunRequest("hetero_temporal", "amlsim_temporal_v1", profile, variant="v2"),
        Phase7RunRequest("motif_temporal_fusion", "amlsim_temporal_v1", profile, variant="v3"),
        Phase7RunRequest("motif_temporal_camouflage", "amlsim_temporal_v1", profile, variant="v4"),
        Phase7RunRequest("cetra_motif", "amlsim_temporal_v1", profile, variant="full"),
    ]
    base.extend(
        Phase7RunRequest("cetra_motif", "amlsim_temporal_v1", profile, variant=variant)
        for variant in (
            "without_motif",
            "without_subgraph",
            "without_relation",
            "without_camouflage_consistency",
            "without_auxiliary_losses",
        )
    )
    return base


def phase7_canonical_requests() -> list[Phase7RunRequest]:
    """Return the two frozen canonical transaction-split evaluations."""
    return [
        Phase7RunRequest("cetra_motif", split, "full", 42, "canonical", "full")
        for split in ("amlsim_stratified_random_v1", "amlsim_temporal_v1")
    ]


def run_typology_held_out_stress(root: Path | None = None) -> dict[str, Any]:
    """Train on cycle-only source typologies and stress-test test-only fan-in risk.

    The unseen ``fan_in`` class is not scored as ordinary supervised classification.
    The registered endpoints are binary source-alert risk and embedding distance to
    the known cycle centroid. This run occurs only after the V5 configuration freeze
    and cannot participate in architecture selection.
    """
    base = root or project_root()
    frozen = _frozen_config(base)
    if int(frozen["canonical_test_evaluation_count"]) != 2:
        raise PermissionError("held-out typology stress requires completed canonical tests")
    config, profile = load_phase7_config("cetra_motif", "full", base)
    if stable_sha256(cast(Any, config)) != frozen["model_configuration_fingerprint"]:
        raise PermissionError("held-out stress configuration differs from frozen V5")
    records, _ = build_phase7_subgraph_records(base, seed=42)
    assignments = json.loads(
        (base / "data_registry" / "split_indices" / "amlsim" / "typology_holdout.json").read_text(
            encoding="utf-8"
        )
    )["assignments"]
    names = {0: "train", 1: "validation", 2: "test"}
    reassigned: list[SubgraphRecord] = []
    for record in records:
        source_identifier = (
            record.subgraph_id
            if record.source_label_type == "SOURCE_ALERT_SUBGRAPH"
            else cast(str, record.matched_source_alert_id)
        )
        alert_id = source_identifier.split(":", maxsplit=1)[1]
        reassigned.append(
            replace(record, split_assignment=cast(Any, names[int(assignments[alert_id])]))
        )
    audit = audit_subgraph_splits(reassigned)
    if audit["status"] != "PASS":
        raise ValueError("held-out typology subgraph overlap audit failed")
    limits = {
        name: None if value is None else int(value)
        for name, value in cast(dict[str, int | None], profile["row_limits"]).items()
    }
    data = load_amlsim_phase7(
        split_id="amlsim_temporal_v1",
        row_limits=limits,
        history_size=int(config["history_size"]),
        seed=42,
        root=base,
    )
    subgraphs = load_amlsim_phase7_subgraphs(
        reassigned, history_size=int(config["history_size"]), root=base
    )
    identifier = "phase7-secondary-typology-held-out-amlsim-s42"
    trained = train_phase7(
        data,
        subgraphs,
        "cetra_motif",
        config,
        seed=42,
        checkpoint_path=base / "artifacts" / "phase7" / identifier / "checkpoint.pt",
    )
    trained.model.eval()
    node_features = subgraphs.node_features.to(trained.device)
    with torch.no_grad():
        train_output = _subgraph_output(
            trained.model, node_features, subgraphs.train, trained.device
        )
        test_started = time.perf_counter()
        test_output = _subgraph_output(trained.model, node_features, subgraphs.test, trained.device)
        inference_seconds = time.perf_counter() - test_started
    risk_metrics = _evaluate_subgraphs(test_output, subgraphs.test, inference_seconds)
    if train_output.subgraph_embeddings is None or test_output.subgraph_embeddings is None:
        raise RuntimeError("held-out typology stress did not produce subgraph embeddings")
    train_known = subgraphs.train.typology_labels >= 0
    test_known = subgraphs.test.typology_labels >= 0
    train_centroid = train_output.subgraph_embeddings[train_known.to(trained.device)].mean(dim=0)
    test_distances = torch.linalg.vector_norm(
        test_output.subgraph_embeddings[test_known.to(trained.device)] - train_centroid,
        dim=1,
    )
    typology_counts = {
        split: {
            "cycle": int((partition.typology_labels == 0).sum()),
            "fan_in": int((partition.typology_labels == 1).sum()),
            "unavailable_matched_negative": int((partition.typology_labels < 0).sum()),
        }
        for split, partition in (
            ("train", subgraphs.train),
            ("validation", subgraphs.validation),
            ("test", subgraphs.test),
        )
    }
    if typology_counts["train"]["fan_in"] != 0 or typology_counts["test"]["cycle"] != 0:
        raise ValueError("registered held-out typology semantics were not preserved")
    payload: dict[str, Any] = {
        "schema_version": "1.0.0",
        "phase": 7,
        "experiment_id": identifier,
        "status": "SUCCEEDED",
        "frozen_config_id": frozen["frozen_config_id"],
        "configuration_checksum": stable_sha256(cast(Any, config)),
        "split_id": "amlsim_typology_held_out_v1",
        "selection_role": "POST_FREEZE_SECONDARY_STRESS_ONLY",
        "test_influenced_selection": False,
        "source_typology_counts": typology_counts,
        "test_only_source_typology": "fan_in",
        "ordinary_supervised_unseen_class_metric": "NOT_APPLICABLE",
        "unseen_class_success_claimed": False,
        "risk_metrics_on_unseen_typology_alerts_and_matched_negatives": risk_metrics,
        "representation_stress": {
            "known_train_typology": "cycle",
            "held_out_test_typology": "fan_in",
            "mean_distance_to_known_cycle_centroid": float(test_distances.mean().cpu()),
            "standard_deviation": float(test_distances.std(unbiased=False).cpu()),
            "distance": "euclidean_in_frozen_width_subgraph_embedding_space",
            "ood_threshold_selected": False,
        },
        "checkpoint_sha256": sha256_file(trained.checkpoint_path),
        "best_epoch": trained.best_epoch,
        "training_seconds": trained.training_seconds,
        "subgraph_overlap_audit": audit,
        "limitations": [
            "fan_in has zero source examples in held-out training",
            "embedding distance has no calibrated OOD threshold",
            "single seed and synthetic AMLSim data",
        ],
    }
    output = base / "evaluation_registry" / "phase7_typology_held_out_evidence.json"
    atomic_write_text(output, json.dumps(payload, indent=2, sort_keys=True) + "\n")
    firewall_path = base / "evaluation_registry" / "phase7_test_firewall.yaml"
    firewall = yaml.safe_load(firewall_path.read_text(encoding="utf-8"))
    firewall["secondary_post_freeze_evaluations"] = [
        {"experiment_id": identifier, "split_id": "amlsim_typology_held_out_v1"}
    ]
    atomic_write_text(firewall_path, yaml.safe_dump(firewall, sort_keys=False))
    return payload
