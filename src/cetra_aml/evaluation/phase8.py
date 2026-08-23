"""Phase 8 validation-first rare-event training, freezing, and canonical evaluation."""

from __future__ import annotations

import copy
import json
import platform
import subprocess
import time
import tracemalloc
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal, cast

import numpy as np
import torch
import yaml
from numpy.typing import NDArray
from sklearn.neighbors import NearestNeighbors
from torch import nn
from torch.nn import functional as F

from cetra_aml.augmentation.rare_event import (
    OversamplingResult,
    apply_causal_augmentation,
    graph_transmote_embeddings,
    smote_embeddings,
    smote_tomek_embeddings,
)
from cetra_aml.data.integrity import sha256_file, stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root
from cetra_aml.evaluation.metrics import evaluate_binary
from cetra_aml.evaluation.phase7_data import (
    CamouflageConfig,
    Phase7Data,
    Phase7Partition,
    Phase7SubgraphData,
    apply_camouflage,
    build_phase7_subgraph_records,
    load_amlsim_phase7,
    load_amlsim_phase7_subgraphs,
    write_phase7_subgraph_artifacts,
)
from cetra_aml.losses.rare_event import (
    ClassWeights,
    HardNegativeSelection,
    asymmetric_focal_binary_cross_entropy,
    cetra_rare_transaction_loss,
    focal_binary_cross_entropy,
    mine_hard_negative_pairs,
    pairwise_ranking_loss,
    training_class_weights,
    weighted_binary_cross_entropy,
)
from cetra_aml.models.cetra_motif import (
    CetraMotifModel,
    CetraMotifOutput,
    build_cetra_motif_model,
    multitask_loss,
    phase7_metadata_dict,
)
from cetra_aml.schema_validation import validate_record

Float64Array = NDArray[np.float64]
RunMode = Literal["development", "canonical"]

PHASE8_METHODS = (
    "weighted_bce",
    "inverse_frequency_bce",
    "effective_number_bce",
    "focal",
    "asymmetric_focal",
    "smote",
    "smote_tomek",
    "graph_transmote_adapted",
    "causal_augmentation",
    "cetra_rare",
)

SAMPLING_METHODS = frozenset({"smote", "smote_tomek", "graph_transmote_adapted"})


@dataclass(frozen=True, slots=True)
class Phase8RunRequest:
    """One registered validation-only or frozen canonical Phase 8 request."""

    method_name: str
    split_id: str
    profile: str = "smoke"
    seed: int = 42
    mode: RunMode = "development"
    variant: str = "configured"
    overrides: Mapping[str, Any] | None = None


@dataclass(slots=True)
class Phase8TrainingResult:
    """Best validation checkpoint plus rare-event and sampling diagnostics."""

    model: CetraMotifModel
    best_epoch: int
    stopped_epoch: int
    history: list[dict[str, Any]]
    training_seconds: float
    preprocessing_seconds: float
    augmentation_seconds: float
    checkpoint_path: Path
    device: torch.device
    sampling_audit: dict[str, Any] | None
    hard_negative_audit: list[dict[str, Any]]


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


def load_phase8_config(
    method_name: str,
    profile: str,
    root: Path | None = None,
    *,
    overrides: Mapping[str, Any] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Merge frozen Phase 7 architecture, Phase 8 method, and bounded profile settings."""
    if method_name not in PHASE8_METHODS:
        raise ValueError(f"unsupported Phase 8 method: {method_name}")
    if profile not in {"smoke", "development", "canonical"}:
        raise ValueError("Phase 8 profile must be smoke, development, or canonical")
    base = root or project_root()
    directory = base / "configs" / "models" / "phase8"
    models = yaml.safe_load((directory / "models.yaml").read_text(encoding="utf-8"))
    profile_data = yaml.safe_load((directory / f"{profile}.yaml").read_text(encoding="utf-8"))
    phase7_frozen = yaml.safe_load(
        (base / "configs" / "models" / "phase7" / "frozen_canonical.yaml").read_text(
            encoding="utf-8"
        )
    )
    expected = str(models["backbone"]["phase7_fingerprint"])
    if str(phase7_frozen["model_configuration_fingerprint"]) != expected:
        raise ValueError("Phase 8 backbone differs from the frozen Phase 7 fingerprint")
    configuration = {
        **cast(dict[str, Any], phase7_frozen["model_configuration"]),
        **cast(dict[str, Any], models["common"]),
        **cast(dict[str, Any], models["methods"][method_name]),
        **cast(dict[str, Any], profile_data["training"]),
        "phase7_backbone_fingerprint": expected,
        "method_name": method_name,
        "profile": profile,
    }
    if overrides:
        configuration.update(copy.deepcopy(dict(overrides)))
    return configuration, cast(dict[str, Any], profile_data)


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
    logits: list[Float64Array] = []
    embeddings: list[Float64Array] = []
    gates: list[Float64Array] = []
    started = time.perf_counter()
    for start in range(0, len(partition.temporal.labels), batch_size):
        output = _forward(
            model,
            node_features,
            _slice_partition(
                partition, start, min(start + batch_size, len(partition.temporal.labels))
            ),
            device,
        )
        logits.append(output.transaction_logits.detach().cpu().numpy().astype(np.float64))
        embeddings.append(output.transaction_embeddings.detach().cpu().numpy().astype(np.float64))
        gates.append(output.channel_gates.detach().cpu().numpy().astype(np.float64))
    return (
        np.concatenate(logits),
        np.concatenate(embeddings),
        np.concatenate(gates),
        time.perf_counter() - started,
    )


def _structure_features(partition: Phase7Partition, device: torch.device) -> torch.Tensor:
    """Return label-free transaction, graph, motif, and relation similarity inputs."""
    return torch.cat(
        (
            partition.temporal.edge_features.to(device),
            partition.subgraph_features.to(device),
            partition.motif_roles.to(device),
            partition.relation_features.to(device),
        ),
        dim=1,
    )


def _load_phase7_model(
    root: Path,
    split_id: str,
    configuration: Mapping[str, Any],
    device: torch.device,
) -> tuple[CetraMotifModel, Path]:
    evidence = json.loads(
        (root / "evaluation_registry" / "phase7_evidence.json").read_text(encoding="utf-8")
    )
    matches = [run for run in evidence["canonical_runs"] if run["split_id"] == split_id]
    if len(matches) != 1:
        raise ValueError("split-matched frozen Phase 7 checkpoint is unavailable")
    checkpoint_path = root / str(matches[0]["lineage"]["checkpoint_path"])
    if not checkpoint_path.is_file() or sha256_file(checkpoint_path) != str(
        matches[0]["lineage"]["checkpoint_sha256"]
    ):
        raise ValueError("frozen Phase 7 checkpoint checksum mismatch")
    model = build_cetra_motif_model("cetra_motif", configuration).to(device)
    checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=False)
    model.load_state_dict(checkpoint["state_dict"])
    return model, checkpoint_path


def _class_weights(
    labels: torch.Tensor, configuration: Mapping[str, Any], strategy: str
) -> ClassWeights:
    mapped = {
        "weighted_bce": "weighted_bce",
        "inverse_frequency": "inverse_frequency",
        "effective_number": "effective_number",
        "cetra_rare": "effective_number",
    }[strategy]
    return training_class_weights(
        labels.detach().cpu(),
        strategy=cast(Any, mapped),
        positive_multiplier=float(configuration.get("positive_multiplier", 1.0)),
        beta=float(configuration.get("effective_number_beta", 0.99999)),
        split="train",
    )


def _selection_audit(selection: HardNegativeSelection) -> dict[str, Any]:
    return {
        "positive_pair_count": int(selection.positive_indices.numel()),
        "hard_negative_count": selection.hard_count,
        "random_negative_count": selection.random_count,
        "average_positive_logit": selection.average_positive_logit,
        "average_hard_negative_logit": selection.average_hard_negative_logit,
        "average_easy_negative_logit": selection.average_easy_negative_logit,
    }


def _transaction_loss(
    logits: torch.Tensor,
    labels: torch.Tensor,
    structure_features: torch.Tensor,
    configuration: Mapping[str, Any],
    class_weights: ClassWeights | None,
    *,
    seed: int,
) -> tuple[torch.Tensor, dict[str, Any] | None]:
    strategy = str(configuration["loss_strategy"])
    if strategy == "unweighted_bce":
        return F.binary_cross_entropy_with_logits(logits, labels.to(logits)), None
    if strategy in {"weighted_bce", "inverse_frequency", "effective_number"}:
        if class_weights is None:
            raise ValueError("weighted objective is missing training-derived class weights")
        return weighted_binary_cross_entropy(logits, labels, class_weights), None
    if strategy == "focal":
        return (
            focal_binary_cross_entropy(
                logits,
                labels,
                alpha=float(configuration["focal_alpha"]),
                gamma=float(configuration["focal_gamma"]),
            ),
            None,
        )
    if strategy == "asymmetric_focal":
        return (
            asymmetric_focal_binary_cross_entropy(
                logits,
                labels,
                alpha_positive=float(configuration["alpha_positive"]),
                alpha_negative=float(configuration["alpha_negative"]),
                gamma_positive=float(configuration["gamma_positive"]),
                gamma_negative=float(configuration["gamma_negative"]),
            ),
            None,
        )
    if strategy != "cetra_rare" or class_weights is None:
        raise ValueError(f"unsupported Phase 8 loss strategy: {strategy}")
    component = str(configuration.get("rare_component", "full"))
    maximum_pairs = int(configuration["ranking_maximum_pairs_per_batch"])
    hard_fraction = float(configuration["hard_negative_fraction"])
    if component == "full":
        losses, selection = cetra_rare_transaction_loss(
            logits,
            labels,
            structure_features,
            class_weights,
            split="train",
            alpha_positive=float(configuration["alpha_positive"]),
            alpha_negative=float(configuration["alpha_negative"]),
            gamma_positive=float(configuration["gamma_positive"]),
            gamma_negative=float(configuration["gamma_negative"]),
            lambda_ranking=float(configuration["lambda_ranking"]),
            ranking_temperature=float(configuration["ranking_temperature"]),
            maximum_pairs=maximum_pairs,
            hard_fraction=hard_fraction,
            seed=seed,
        )
        total = losses["total"]
        separation = logits.new_zeros(())
        if float(configuration.get("lambda_separation_margin", 0.0)) > 0.0:
            positive = logits[labels.to(logits) > 0.5]
            negative = logits[labels.to(logits) < 0.5]
            if positive.numel() and negative.numel():
                separation = F.softplus(
                    logits.new_tensor(float(configuration["logit_separation_margin"]))
                    - (positive.mean() - negative.mean())
                )
                total = total + float(configuration["lambda_separation_margin"]) * separation
        audit = {
            **_selection_audit(selection),
            "component": component,
            "separation_margin_loss": float(separation.detach().cpu()),
        }
        return total, audit
    unweighted = F.binary_cross_entropy_with_logits(logits, labels.to(logits))
    weighted = weighted_binary_cross_entropy(logits, labels, class_weights)
    focal = asymmetric_focal_binary_cross_entropy(
        logits,
        labels,
        alpha_positive=float(configuration["alpha_positive"]),
        alpha_negative=float(configuration["alpha_negative"]),
        gamma_positive=float(configuration["gamma_positive"]),
        gamma_negative=float(configuration["gamma_negative"]),
    )
    if component == "rarity_only":
        return weighted, {"component": component}
    if component == "focal_only":
        return focal, {"component": component}
    if component == "rarity_focal":
        return 0.5 * (weighted + focal), {"component": component}
    selection = mine_hard_negative_pairs(
        logits,
        labels,
        structure_features,
        split="train",
        maximum_pairs=maximum_pairs,
        hard_fraction=hard_fraction,
        seed=seed,
    )
    ranking = pairwise_ranking_loss(
        logits[selection.positive_indices],
        logits[selection.negative_indices],
        temperature=float(configuration["ranking_temperature"]),
    )
    lambda_ranking = float(configuration["lambda_ranking"])
    if component == "ranking_only":
        total = unweighted + lambda_ranking * ranking
    elif component == "rarity_ranking":
        total = weighted + lambda_ranking * ranking
    elif component == "focal_ranking":
        total = focal + lambda_ranking * ranking
    else:
        raise ValueError(f"unsupported CETRA-RARE component diagnostic: {component}")
    return total, {**_selection_audit(selection), "component": component}


def _probability_diagnostics(labels: NDArray[np.int64], logits: Float64Array) -> dict[str, Any]:
    probabilities = 1.0 / (1.0 + np.exp(-np.clip(logits, -60.0, 60.0)))

    def summary(values: Float64Array) -> dict[str, Any]:
        return {
            "mean": float(values.mean()),
            "median": float(np.median(values)),
            "p05": float(np.quantile(values, 0.05)),
            "p25": float(np.quantile(values, 0.25)),
            "p75": float(np.quantile(values, 0.75)),
            "p95": float(np.quantile(values, 0.95)),
            "p99": float(np.quantile(values, 0.99)),
            "p999": float(np.quantile(values, 0.999)),
            "maximum": float(values.max()),
            "fraction_above_0_1": float(np.mean(values > 0.1)),
            "fraction_above_0_25": float(np.mean(values > 0.25)),
            "fraction_above_0_5": float(np.mean(values > 0.5)),
        }

    positive_probability = probabilities[labels == 1]
    negative_probability = probabilities[labels == 0]
    positive_logits = logits[labels == 1]
    negative_logits = logits[labels == 0]
    return {
        "positive_probability": summary(positive_probability),
        "negative_probability": summary(negative_probability),
        "logit_mean_separation": float(positive_logits.mean() - negative_logits.mean()),
        "logit_median_separation": float(np.median(positive_logits) - np.median(negative_logits)),
        "positive_logit_histogram": np.histogram(positive_logits, bins=20)[0].tolist(),
        "negative_logit_histogram": np.histogram(negative_logits, bins=20)[0].tolist(),
    }


def _validation_metrics(
    model: CetraMotifModel,
    data: Phase7Data,
    device: torch.device,
    batch_size: int,
) -> tuple[dict[str, Any], Float64Array]:
    model.eval()
    with torch.no_grad():
        logits, _, _, seconds = _partition_outputs(
            model,
            data.temporal.node_features.to(device),
            data.validation,
            device=device,
            batch_size=batch_size,
        )
    labels = data.validation.temporal.labels.cpu().numpy().astype(np.int64)
    scores = 1.0 / (1.0 + np.exp(-np.clip(logits, -60.0, 60.0)))
    metrics = evaluate_binary(
        labels,
        scores.astype(np.float64),
        threshold=0.5,
        score_kind="illicit_probability",
        inference_seconds=seconds,
    )
    return metrics, logits


def _phase7_auxiliary_total(
    model: CetraMotifModel,
    subgraphs: Phase7SubgraphData,
    configuration: Mapping[str, Any],
    class_weights: ClassWeights | None,
    device: torch.device,
    *,
    seed: int,
) -> tuple[torch.Tensor, dict[str, Any] | None]:
    partition = subgraphs.train
    output = _forward(
        model,
        subgraphs.node_features.to(device),
        partition.events,
        device,
        group_index=partition.group_index,
        group_count=len(partition.labels),
    )
    phase7 = multitask_loss(
        output,
        transaction_labels=partition.events.temporal.labels.to(device),
        subgraph_labels=partition.labels.to(device),
        typology_labels=partition.typology_labels.to(device),
        group_index=partition.group_index.to(device),
        config=configuration,
    )
    transaction, audit = _transaction_loss(
        output.transaction_logits,
        partition.events.temporal.labels.to(device),
        _structure_features(partition.events, device),
        configuration,
        class_weights,
        seed=seed,
    )
    return phase7["total"] - phase7["transaction"] + transaction, audit


def _save_checkpoint(
    path: Path,
    model: CetraMotifModel,
    configuration: Mapping[str, Any],
    data: Phase7Data,
    subgraphs: Phase7SubgraphData,
    *,
    best_epoch: int,
    stopped_epoch: int,
    seed: int,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    torch.save(
        {
            "state_dict": model.state_dict(),
            "model_name": "cetra_motif",
            "phase8_method": configuration["method_name"],
            "model_config": dict(configuration),
            "best_epoch": best_epoch,
            "stopped_epoch": stopped_epoch,
            "seed": seed,
            "split_fingerprint": data.temporal.split_fingerprint,
            "feature_fingerprint": data.context_fingerprint,
            "subgraph_fingerprint": subgraphs.records_fingerprint,
        },
        temporary,
    )
    temporary.replace(path)


def _train_fine_tuned_method(
    data: Phase7Data,
    subgraphs: Phase7SubgraphData,
    configuration: dict[str, Any],
    *,
    seed: int,
    checkpoint_path: Path,
    root: Path,
) -> Phase8TrainingResult:
    _seed(seed)
    device = _device(str(configuration.get("device", "cpu")))
    model, _ = _load_phase7_model(root, data.temporal.split_id, configuration, device)
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=float(configuration["learning_rate"]),
        weight_decay=float(configuration["weight_decay"]),
    )
    batch_size = int(configuration["event_batch_size"])
    maximum_epochs = int(configuration["maximum_epochs"])
    patience = int(configuration["early_stopping_patience"])
    strategy = str(configuration["loss_strategy"])
    class_weights = (
        _class_weights(data.train.temporal.labels, configuration, strategy)
        if strategy in {"weighted_bce", "inverse_frequency", "effective_number", "cetra_rare"}
        else None
    )
    best_pr_auc = -1.0
    best_f1 = -1.0
    best_epoch = 0
    best_state: dict[str, torch.Tensor] | None = None
    stale = 0
    stopped_epoch = maximum_epochs
    history: list[dict[str, Any]] = []
    hard_negative_audit: list[dict[str, Any]] = []
    training_started = time.perf_counter()
    augmentation_seconds = 0.0
    node_features = data.temporal.node_features.to(device)
    for epoch in range(1, maximum_epochs + 1):
        model.train()
        total_loss = 0.0
        processed = 0
        epoch_audits: list[dict[str, Any]] = []
        for start in range(0, len(data.train.temporal.labels), batch_size):
            stop = min(start + batch_size, len(data.train.temporal.labels))
            partition = _slice_partition(data.train, start, stop)
            optimizer.zero_grad(set_to_none=True)
            clean = _forward(model, node_features, partition, device)
            camouflage_partition = apply_camouflage(
                partition,
                CamouflageConfig(
                    "historical_edge_masking",
                    float(configuration.get("camouflage_probability", 0.15)),
                    seed + epoch * 1_000_003 + start,
                ),
            )
            camouflage = _forward(model, node_features, camouflage_partition, device)
            phase7 = multitask_loss(
                clean,
                transaction_labels=partition.temporal.labels.to(device),
                config=configuration,
                camouflage=camouflage,
            )
            transaction, audit = _transaction_loss(
                clean.transaction_logits,
                partition.temporal.labels.to(device),
                _structure_features(partition, device),
                configuration,
                class_weights,
                seed=seed + epoch * 10_007 + start,
            )
            if audit is not None:
                epoch_audits.append(audit)
            if str(configuration["sampling_strategy"]) == "causal_augmentation":
                augmentation_started = time.perf_counter()
                augmented_partition = apply_causal_augmentation(
                    partition,
                    augmentation=str(configuration["augmentation"]),
                    probability=float(configuration["augmentation_probability"]),
                    seed=seed + epoch * 2_000_003 + start,
                    split="train",
                )
                augmentation_seconds += time.perf_counter() - augmentation_started
                augmented = _forward(model, node_features, augmented_partition, device)
                augmented_transaction, _ = _transaction_loss(
                    augmented.transaction_logits,
                    augmented_partition.temporal.labels.to(device),
                    _structure_features(augmented_partition, device),
                    configuration,
                    class_weights,
                    seed=seed + epoch * 30_011 + start,
                )
                transaction = 0.5 * (transaction + augmented_transaction)
            loss = phase7["total"] - phase7["transaction"] + transaction
            torch.autograd.backward(loss)
            nn.utils.clip_grad_norm_(
                model.parameters(), float(configuration.get("gradient_clip", 1.0))
            )
            optimizer.step()
            count = stop - start
            total_loss += float(loss.detach().cpu()) * count
            processed += count
        optimizer.zero_grad(set_to_none=True)
        auxiliary, auxiliary_audit = _phase7_auxiliary_total(
            model,
            subgraphs,
            configuration,
            class_weights,
            device,
            seed=seed + epoch * 50_021,
        )
        torch.autograd.backward(auxiliary)
        nn.utils.clip_grad_norm_(model.parameters(), float(configuration.get("gradient_clip", 1.0)))
        optimizer.step()
        if auxiliary_audit is not None:
            epoch_audits.append(auxiliary_audit)
        validation, validation_logits = _validation_metrics(model, data, device, batch_size)
        record: dict[str, Any] = {
            "epoch": epoch,
            "training_loss": total_loss / max(processed, 1),
            "auxiliary_loss": float(auxiliary.detach().cpu()),
            "validation_pr_auc": float(validation["illicit_pr_auc"]),
            "validation_roc_auc": float(validation["roc_auc"]),
            "validation_illicit_f1": float(validation["illicit_f1"]),
            "validation_predicted_positives": int(validation["positive_prediction_count"]),
            "validation_probability_diagnostics": _probability_diagnostics(
                data.validation.temporal.labels.cpu().numpy().astype(np.int64),
                validation_logits,
            ),
        }
        history.append(record)
        if epoch_audits:
            hard_negative_audit.append({"epoch": epoch, "batches": epoch_audits})
        current_pr_auc = float(validation["illicit_pr_auc"])
        current_f1 = float(validation["illicit_f1"])
        if current_pr_auc > best_pr_auc + 1e-12 or (
            abs(current_pr_auc - best_pr_auc) <= 1e-12 and current_f1 > best_f1
        ):
            best_pr_auc = current_pr_auc
            best_f1 = current_f1
            best_epoch = epoch
            best_state = copy.deepcopy(model.state_dict())
            stale = 0
        else:
            stale += 1
            if stale >= patience:
                stopped_epoch = epoch
                break
    if best_state is None:
        raise RuntimeError("Phase 8 fine-tuning produced no validation checkpoint")
    model.load_state_dict(best_state)
    _save_checkpoint(
        checkpoint_path,
        model,
        configuration,
        data,
        subgraphs,
        best_epoch=best_epoch,
        stopped_epoch=stopped_epoch,
        seed=seed,
    )
    return Phase8TrainingResult(
        model,
        best_epoch,
        stopped_epoch,
        history,
        time.perf_counter() - training_started,
        0.0,
        augmentation_seconds,
        checkpoint_path,
        device,
        None,
        hard_negative_audit,
    )


def _oversample(
    method_name: str,
    embeddings: torch.Tensor,
    data: Phase7Data,
    configuration: Mapping[str, Any],
    *,
    seed: int,
) -> OversamplingResult:
    labels = data.train.temporal.labels.cpu()
    identifiers = data.train.temporal.identifiers.cpu()
    ratio = float(configuration["synthetic_ratio"])
    neighbors = int(configuration["smote_neighbors"])
    confidence = float(configuration["synthetic_confidence_weight"])
    if method_name == "smote":
        return smote_embeddings(
            embeddings,
            labels,
            identifiers,
            split="train",
            ratio=ratio,
            neighbors=neighbors,
            seed=seed,
            synthetic_confidence_weight=confidence,
        )
    if method_name == "smote_tomek":
        return smote_tomek_embeddings(
            embeddings,
            labels,
            identifiers,
            split="train",
            ratio=ratio,
            neighbors=neighbors,
            seed=seed,
            synthetic_confidence_weight=confidence,
        )
    if method_name != "graph_transmote_adapted":
        raise ValueError("unsupported frozen-embedding sampler")
    return graph_transmote_embeddings(
        embeddings,
        labels,
        identifiers,
        structure_features=_structure_features(data.train, torch.device("cpu")),
        endpoints=data.train.temporal.endpoints.cpu(),
        timestamps=data.train.temporal.timestamps.cpu(),
        split="train",
        ratio=ratio,
        neighbors=neighbors,
        seed=seed,
        synthetic_confidence_weight=confidence,
    )


def _sampling_training_diagnostics(
    model: CetraMotifModel,
    generated: OversamplingResult,
    *,
    batch_size: int,
    device: torch.device,
) -> dict[str, float]:
    """Measure real/synthetic positive fit and latent proximity at a selected checkpoint."""
    logits: list[torch.Tensor] = []
    model.transaction_head.eval()
    with torch.no_grad():
        for start in range(0, len(generated.labels), batch_size):
            values = model.transaction_head(
                generated.embeddings[start : start + batch_size].to(device)
            ).squeeze(1)
            logits.append(values.cpu())
    all_logits = torch.cat(logits)
    losses = F.binary_cross_entropy_with_logits(
        all_logits, generated.labels.to(all_logits), reduction="none"
    )
    positive = generated.labels > 0.5
    real_positive = positive & (generated.sample_weights >= 1.0 - 1e-7)
    synthetic_positive = positive & (generated.sample_weights < 1.0 - 1e-7)
    if not torch.any(real_positive) or not torch.any(synthetic_positive):
        raise ValueError("sampling diagnostics require real and synthetic training positives")
    real_embeddings = generated.embeddings[real_positive].cpu().numpy().astype(np.float64)
    synthetic_embeddings = generated.embeddings[synthetic_positive].cpu().numpy().astype(np.float64)
    nearest = NearestNeighbors(n_neighbors=1, metric="euclidean")
    nearest.fit(real_embeddings)
    distances, _ = nearest.kneighbors(synthetic_embeddings, return_distance=True)
    return {
        "real_training_positive_loss": float(losses[real_positive].mean()),
        "synthetic_training_positive_loss": float(losses[synthetic_positive].mean()),
        "mean_nearest_real_positive_embedding_distance": float(distances[:, 0].mean()),
    }


def _train_sampling_method(
    data: Phase7Data,
    subgraphs: Phase7SubgraphData,
    configuration: dict[str, Any],
    *,
    seed: int,
    checkpoint_path: Path,
    root: Path,
) -> Phase8TrainingResult:
    _seed(seed)
    device = _device(str(configuration.get("device", "cpu")))
    model, _ = _load_phase7_model(root, data.temporal.split_id, configuration, device)
    model.eval()
    preprocessing_started = time.perf_counter()
    with torch.no_grad():
        _, train_embeddings_np, _, _ = _partition_outputs(
            model,
            data.temporal.node_features.to(device),
            data.train,
            device=device,
            batch_size=int(configuration["event_batch_size"]),
        )
    train_embeddings = torch.from_numpy(train_embeddings_np.astype(np.float32))
    preprocessing_seconds = time.perf_counter() - preprocessing_started
    augmentation_started = time.perf_counter()
    generated = _oversample(
        str(configuration["method_name"]),
        train_embeddings,
        data,
        configuration,
        seed=seed,
    )
    augmentation_seconds = time.perf_counter() - augmentation_started
    provenance_path = checkpoint_path.parent / "synthetic_provenance.jsonl"
    provenance_payload = "".join(
        json.dumps(asdict(item), sort_keys=True) + "\n" for item in generated.provenance
    )
    atomic_write_text(provenance_path, provenance_payload)
    for parameter in model.parameters():
        parameter.requires_grad_(False)
    for parameter in model.transaction_head.parameters():
        parameter.requires_grad_(True)
    optimizer = torch.optim.AdamW(
        model.transaction_head.parameters(),
        lr=float(configuration["head_learning_rate"]),
        weight_decay=float(configuration["weight_decay"]),
    )
    maximum_epochs = int(configuration["head_epochs"])
    batch_size = int(configuration["head_batch_size"])
    best_pr_auc = -1.0
    best_f1 = -1.0
    best_epoch = 0
    best_state: dict[str, torch.Tensor] | None = None
    history: list[dict[str, Any]] = []
    training_started = time.perf_counter()
    for epoch in range(1, maximum_epochs + 1):
        model.transaction_head.train()
        generator = torch.Generator(device="cpu")
        generator.manual_seed(seed + epoch * 100_003)
        order = torch.randperm(len(generated.labels), generator=generator)
        total = 0.0
        for start in range(0, len(order), batch_size):
            indices = order[start : start + batch_size]
            inputs = generated.embeddings[indices].to(device)
            labels = generated.labels[indices].to(device)
            weights = generated.sample_weights[indices].to(device)
            optimizer.zero_grad(set_to_none=True)
            logits = model.transaction_head(inputs).squeeze(1)
            losses = F.binary_cross_entropy_with_logits(logits, labels.to(logits), reduction="none")
            loss = (losses * weights.to(losses)).mean()
            torch.autograd.backward(loss)
            nn.utils.clip_grad_norm_(
                model.transaction_head.parameters(), float(configuration["gradient_clip"])
            )
            optimizer.step()
            total += float(loss.detach().cpu()) * len(indices)
        validation, validation_logits = _validation_metrics(
            model, data, device, int(configuration["event_batch_size"])
        )
        history.append(
            {
                "epoch": epoch,
                "training_loss": total / len(order),
                "separate_positive_loss_scope": "final_selected_checkpoint_in_sampling_audit",
                "validation_pr_auc": float(validation["illicit_pr_auc"]),
                "validation_roc_auc": float(validation["roc_auc"]),
                "validation_illicit_f1": float(validation["illicit_f1"]),
                "validation_predicted_positives": int(validation["positive_prediction_count"]),
                "validation_probability_diagnostics": _probability_diagnostics(
                    data.validation.temporal.labels.cpu().numpy().astype(np.int64),
                    validation_logits,
                ),
            }
        )
        current_pr_auc = float(validation["illicit_pr_auc"])
        current_f1 = float(validation["illicit_f1"])
        if current_pr_auc > best_pr_auc + 1e-12 or (
            abs(current_pr_auc - best_pr_auc) <= 1e-12 and current_f1 > best_f1
        ):
            best_pr_auc = current_pr_auc
            best_f1 = current_f1
            best_epoch = epoch
            best_state = copy.deepcopy(model.state_dict())
    if best_state is None:
        raise RuntimeError("Phase 8 sampling head produced no validation checkpoint")
    model.load_state_dict(best_state)
    sampling_diagnostics = _sampling_training_diagnostics(
        model,
        generated,
        batch_size=batch_size,
        device=device,
    )
    _save_checkpoint(
        checkpoint_path,
        model,
        configuration,
        data,
        subgraphs,
        best_epoch=best_epoch,
        stopped_epoch=maximum_epochs,
        seed=seed,
    )
    audit = {
        **generated.audit,
        **sampling_diagnostics,
        "provenance_path": str(provenance_path.relative_to(root)).replace("\\", "/"),
        "provenance_sha256": sha256_file(provenance_path),
        "encoder_frozen_before_oversampling": True,
        "head_only_trained": True,
    }
    return Phase8TrainingResult(
        model,
        best_epoch,
        maximum_epochs,
        history,
        time.perf_counter() - training_started,
        preprocessing_seconds,
        augmentation_seconds,
        checkpoint_path,
        device,
        audit,
        [],
    )


def train_phase8(
    data: Phase7Data,
    subgraphs: Phase7SubgraphData,
    configuration: dict[str, Any],
    *,
    seed: int,
    checkpoint_path: Path,
    root: Path,
) -> Phase8TrainingResult:
    """Fine-tune only the registered imbalance mechanism from a split-matched frozen backbone."""
    if str(configuration["method_name"]) in SAMPLING_METHODS:
        return _train_sampling_method(
            data,
            subgraphs,
            configuration,
            seed=seed,
            checkpoint_path=checkpoint_path,
            root=root,
        )
    return _train_fine_tuned_method(
        data,
        subgraphs,
        configuration,
        seed=seed,
        checkpoint_path=checkpoint_path,
        root=root,
    )


def _git_revision(root: Path) -> str:
    completed = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )
    return completed.stdout.strip() if completed.returncode == 0 else "UNAVAILABLE"


def _failure_cases(
    identifiers: NDArray[np.int64], labels: NDArray[np.int64], scores: Float64Array
) -> dict[str, list[int]]:
    negative = np.flatnonzero(labels == 0)
    positive = np.flatnonzero(labels == 1)
    return {
        "highest_scoring_negative_ids": [
            int(identifiers[index]) for index in negative[np.argsort(scores[negative])[-10:][::-1]]
        ],
        "lowest_scoring_positive_ids": [
            int(identifiers[index]) for index in positive[np.argsort(scores[positive])[:10]]
        ],
        "highest_ranked_positive_ids": [
            int(identifiers[index]) for index in positive[np.argsort(scores[positive])[-10:][::-1]]
        ],
    }


def _frozen_method_config(root: Path, method_name: str) -> tuple[dict[str, Any], str]:
    path = root / "configs" / "models" / "phase8" / "frozen_methods.yaml"
    if not path.is_file():
        raise PermissionError("canonical Phase 8 test requires frozen TEST_READY methods")
    registry = yaml.safe_load(path.read_text(encoding="utf-8"))
    if registry.get("status") not in {"TEST_READY", "CANONICAL_TEST_EXECUTED"}:
        raise PermissionError("Phase 8 methods are not frozen for canonical test")
    matches = [item for item in registry["methods"] if item["method_name"] == method_name]
    if len(matches) != 1:
        raise PermissionError(f"frozen Phase 8 method is unavailable: {method_name}")
    item = matches[0]
    configuration = cast(dict[str, Any], item["model_configuration"])
    fingerprint = stable_sha256(cast(Any, configuration))
    if fingerprint != str(item["model_configuration_fingerprint"]):
        raise PermissionError("frozen Phase 8 method fingerprint mismatch")
    return configuration, str(item["frozen_config_id"])


def _assert_test_available(root: Path, method_name: str, split_id: str) -> None:
    firewall = yaml.safe_load(
        (root / "evaluation_registry" / "phase8_test_firewall.yaml").read_text(encoding="utf-8")
    )
    if any(
        item["method_name"] == method_name and item["split_id"] == split_id
        for item in firewall["canonical_test_evaluations"]
    ):
        raise PermissionError(
            f"canonical Phase 8 test already reserved for {method_name}/{split_id}"
        )


def _reserve_test_access(root: Path, method_name: str, split_id: str, experiment_id: str) -> None:
    path = root / "evaluation_registry" / "phase8_test_firewall.yaml"
    firewall = yaml.safe_load(path.read_text(encoding="utf-8"))
    _assert_test_available(root, method_name, split_id)
    firewall["canonical_test_evaluations"].append(
        {
            "experiment_id": experiment_id,
            "method_name": method_name,
            "split_id": split_id,
            "status": "RESERVED_BEFORE_TEST_READ",
            "reserved_at": datetime.now(UTC).isoformat(),
        }
    )
    firewall["status"] = "CANONICAL_TEST_IN_PROGRESS"
    atomic_write_text(path, yaml.safe_dump(firewall, sort_keys=False))


def _complete_test_access(root: Path, experiment_id: str) -> None:
    path = root / "evaluation_registry" / "phase8_test_firewall.yaml"
    firewall = yaml.safe_load(path.read_text(encoding="utf-8"))
    matches = [
        item
        for item in firewall["canonical_test_evaluations"]
        if item["experiment_id"] == experiment_id
    ]
    if len(matches) != 1 or matches[0]["status"] != "RESERVED_BEFORE_TEST_READ":
        raise RuntimeError("canonical test reservation is missing or invalid")
    matches[0]["status"] = "EXECUTED_ONCE"
    matches[0]["completed_at"] = datetime.now(UTC).isoformat()
    firewall["status"] = "CANONICAL_TEST_EXECUTED"
    atomic_write_text(path, yaml.safe_dump(firewall, sort_keys=False))
    frozen_path = root / "configs" / "models" / "phase8" / "frozen_methods.yaml"
    frozen = yaml.safe_load(frozen_path.read_text(encoding="utf-8"))
    frozen["status"] = "CANONICAL_TEST_EXECUTED"
    for method in frozen["methods"]:
        method["canonical_test_evaluation_count"] = sum(
            item["method_name"] == method["method_name"] and item["status"] == "EXECUTED_ONCE"
            for item in firewall["canonical_test_evaluations"]
        )
    atomic_write_text(frozen_path, yaml.safe_dump(frozen, sort_keys=False))


def _register_development_trial(root: Path, record: Mapping[str, Any]) -> None:
    path = root / "evaluation_registry" / "phase8_development_trials.yaml"
    registry = yaml.safe_load(path.read_text(encoding="utf-8"))
    trials = cast(list[dict[str, Any]], registry["trials"])
    compact = {
        "experiment_id": record["experiment_id"],
        "method_name": record["method_name"],
        "variant": record["variant"],
        "profile": record["profile"],
        "split_id": record["split_id"],
        "seed": record["seed"],
        "configuration_checksum": record["configuration_checksum"],
        "configuration": record["configuration"],
        "validation_metrics": record["metrics"]["validation"],
        "probability_diagnostics": record["probability_diagnostics"]["validation"],
        "sampling_audit": record["sampling_audit"],
        "status": record["status"],
        "test_accessed": False,
    }
    meaningful = [item for item in trials if item.get("profile") == "development"]
    replacing = any(item["experiment_id"] == compact["experiment_id"] for item in meaningful)
    if len(meaningful) >= int(registry["maximum_meaningful_trials"]) and not replacing:
        raise RuntimeError("Phase 8 development trial budget is exhausted")
    trials[:] = [trial for trial in trials if trial["experiment_id"] != compact["experiment_id"]]
    trials.append(compact)
    atomic_write_text(path, yaml.safe_dump(registry, sort_keys=False))


def _load_phase8_data(
    root: Path,
    split_id: str,
    profile: Mapping[str, Any],
    configuration: Mapping[str, Any],
    *,
    seed: int,
) -> tuple[Phase7Data, Phase7SubgraphData]:
    limits = {
        name: None if value is None else int(value)
        for name, value in cast(dict[str, int | None], profile["row_limits"]).items()
    }
    write_phase7_subgraph_artifacts(root, seed=seed)
    records, _ = build_phase7_subgraph_records(root, seed=seed)
    data = load_amlsim_phase7(
        split_id=split_id,
        row_limits=limits,
        history_size=int(configuration["history_size"]),
        seed=seed,
        root=root,
    )
    subgraphs = load_amlsim_phase7_subgraphs(
        records, history_size=int(configuration["history_size"]), root=root
    )
    return data, subgraphs


def run_phase8_experiment(
    request: Phase8RunRequest,
    root: Path | None = None,
    *,
    prepared: tuple[Phase7Data, Phase7SubgraphData] | None = None,
) -> dict[str, Any]:
    """Run one Phase 8 trial while enforcing validation selection and one-time test access."""
    if request.method_name not in PHASE8_METHODS:
        raise ValueError("unregistered Phase 8 method")
    if request.mode == "development" and request.profile == "canonical":
        raise ValueError("development trials must use a bounded profile")
    if request.mode == "canonical" and request.profile != "canonical":
        raise ValueError("canonical Phase 8 test requires the canonical full-data profile")
    base = root or project_root()
    if request.mode == "canonical":
        _assert_test_available(base, request.method_name, request.split_id)
        configuration, frozen_config_id = _frozen_method_config(base, request.method_name)
        profile = yaml.safe_load(
            (base / "configs" / "models" / "phase8" / "canonical.yaml").read_text(encoding="utf-8")
        )
    else:
        configuration, profile = load_phase8_config(
            request.method_name,
            request.profile,
            base,
            overrides=request.overrides,
        )
        frozen_config_id = None
    data, subgraphs = prepared or _load_phase8_data(
        base, request.split_id, profile, configuration, seed=request.seed
    )
    request_fingerprint = stable_sha256(
        cast(
            Any,
            {
                "method_name": request.method_name,
                "split_id": request.split_id,
                "profile": request.profile,
                "seed": request.seed,
                "mode": request.mode,
                "variant": request.variant,
                "configuration_checksum": stable_sha256(cast(Any, configuration)),
            },
        )
    )
    experiment_id = (
        f"phase8-{request.mode}-{request.profile}-{request.method_name}-{request.split_id}-"
        f"s{request.seed}-{request_fingerprint[:10]}"
    )
    artifact_root = base / "artifacts" / "phase8" / experiment_id
    tracemalloc.start()
    wall_started = time.perf_counter()
    trained = train_phase8(
        data,
        subgraphs,
        configuration,
        seed=request.seed,
        checkpoint_path=artifact_root / "checkpoint.pt",
        root=base,
    )
    model = trained.model
    model.eval()
    node_features = data.temporal.node_features.to(trained.device)
    batch_size = int(configuration["event_batch_size"])
    with torch.no_grad():
        validation_logits, _, _, validation_seconds = _partition_outputs(
            model,
            node_features,
            data.validation,
            device=trained.device,
            batch_size=batch_size,
        )
    validation_labels = data.validation.temporal.labels.cpu().numpy().astype(np.int64)
    validation_scores = 1.0 / (1.0 + np.exp(-np.clip(validation_logits, -60.0, 60.0)))
    metrics: dict[str, Any] = {
        "validation": evaluate_binary(
            validation_labels,
            validation_scores.astype(np.float64),
            threshold=0.5,
            score_kind="illicit_probability",
            inference_seconds=validation_seconds,
        ),
        "test": None,
    }
    probability_diagnostics: dict[str, Any] = {
        "validation": _probability_diagnostics(validation_labels, validation_logits),
        "test": None,
    }
    failure_cases: dict[str, list[int]] | None = None
    test_seconds: float | None = None
    test_embeddings_artifact: dict[str, Any] | None = None
    if request.mode == "canonical":
        _reserve_test_access(base, request.method_name, request.split_id, experiment_id)
        with torch.no_grad():
            test_logits, test_embeddings, _, test_seconds_value = _partition_outputs(
                model,
                node_features,
                data.test,
                device=trained.device,
                batch_size=batch_size,
            )
        test_seconds = test_seconds_value
        test_labels = data.test.temporal.labels.cpu().numpy().astype(np.int64)
        test_scores = 1.0 / (1.0 + np.exp(-np.clip(test_logits, -60.0, 60.0)))
        metrics["test"] = evaluate_binary(
            test_labels,
            test_scores.astype(np.float64),
            threshold=0.5,
            score_kind="illicit_probability",
            inference_seconds=test_seconds,
        )
        probability_diagnostics["test"] = _probability_diagnostics(test_labels, test_logits)
        failure_cases = _failure_cases(
            data.test.temporal.identifiers.cpu().numpy().astype(np.int64),
            test_labels,
            test_scores.astype(np.float64),
        )
        artifact_root.mkdir(parents=True, exist_ok=True)
        embedding_path = artifact_root / "test_embeddings.npz"
        export_count = min(
            len(test_embeddings), int(configuration.get("embedding_export_limit", 10_000))
        )
        np.savez_compressed(
            embedding_path,
            transaction_id=data.test.temporal.identifiers[:export_count].cpu().numpy(),
            embedding=test_embeddings[:export_count].astype(np.float32),
        )
        test_embeddings_artifact = {
            "path": str(embedding_path.relative_to(base)).replace("\\", "/"),
            "sha256": sha256_file(embedding_path),
            "embedding_dimension": int(test_embeddings.shape[1]),
            "exported_transaction_count": export_count,
            "retrieval_index_created": False,
        }
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    record: dict[str, Any] = {
        "schema_version": "1.0.0",
        "experiment_id": experiment_id,
        "phase": 8,
        "task_ids": [f"P{number:03d}" for number in range(34, 43)],
        "dataset_id": "amlsim",
        "backbone_model": "cetra_motif",
        "method_name": request.method_name,
        "variant": request.variant,
        "loss_strategy": configuration["loss_strategy"],
        "sampling_strategy": configuration["sampling_strategy"],
        "split_id": data.temporal.split_id,
        "profile": request.profile,
        "mode": request.mode,
        "full_data_result": request.profile == "canonical",
        "seed": request.seed,
        "status": "SUCCEEDED",
        "commit": _git_revision(base),
        "created_at": datetime.now(UTC).isoformat(),
        "configuration": configuration,
        "configuration_checksum": stable_sha256(cast(Any, configuration)),
        "frozen_config_id": frozen_config_id,
        "test_accessed": request.mode == "canonical",
        "test_accessed_during_selection": False,
        "threshold": 0.5,
        "selection_rule": configuration["validation_selection_rule"],
        "best_epoch": trained.best_epoch,
        "stopped_epoch": trained.stopped_epoch,
        "learning_curve": trained.history,
        "metrics": metrics,
        "probability_diagnostics": probability_diagnostics,
        "sampling_audit": trained.sampling_audit,
        "hard_negative_audit": trained.hard_negative_audit,
        "failure_cases": failure_cases,
        "model_metadata": phase7_metadata_dict(model, configuration),
        "lineage": {
            "dataset_checksum": data.temporal.dataset_checksum,
            "prepared_checksum": data.temporal.prepared_checksum,
            "graph_checksum": data.temporal.graph_checksum,
            "split_fingerprint": data.temporal.split_fingerprint,
            "feature_fingerprint": data.context_fingerprint,
            "subgraph_fingerprint": subgraphs.records_fingerprint,
            "phase7_backbone_fingerprint": configuration["phase7_backbone_fingerprint"],
            "checkpoint_path": str(trained.checkpoint_path.relative_to(base)).replace("\\", "/"),
            "checkpoint_sha256": sha256_file(trained.checkpoint_path),
            "test_embedding_artifact": test_embeddings_artifact,
        },
        "compute": {
            "device": str(trained.device),
            "python": platform.python_version(),
            "torch": torch.__version__,
            "cuda_available": torch.cuda.is_available(),
            "training_seconds": trained.training_seconds,
            "preprocessing_seconds": trained.preprocessing_seconds,
            "augmentation_synthesis_seconds": trained.augmentation_seconds,
            "history_build_seconds": data.temporal.history_build_seconds,
            "context_build_seconds": data.context_build_seconds,
            "validation_inference_seconds": validation_seconds,
            "test_inference_seconds": test_seconds,
            "elapsed_seconds": time.perf_counter() - wall_started,
            "python_peak_memory_megabytes": peak / (1024 * 1024),
            "memory_scope": "python_tracemalloc_excludes_native_tensor_allocations",
            "synthetic_sample_count": (
                int(trained.sampling_audit.get("synthetic_positive_count", 0))
                if trained.sampling_audit
                else 0
            ),
            "additional_parameters": 0,
        },
        "claim_limit": "single_seed_amlsim_candidate_evidence_not_significance_or_global_novelty",
    }
    validate_record(record, "phase8_experiment")
    registry_path = base / "experiments" / "registry" / f"{experiment_id}.json"
    atomic_write_text(registry_path, json.dumps(record, indent=2, sort_keys=True) + "\n")
    if request.mode == "development":
        _register_development_trial(base, record)
    else:
        _complete_test_access(base, experiment_id)
    return record


def phase8_development_requests(profile: str = "development") -> list[Phase8RunRequest]:
    """Return the predeclared 29-trial validation-only Phase 8 development budget."""
    split = "amlsim_temporal_v1"
    requests: list[Phase8RunRequest] = []
    for value in (4.0, 16.0, 32.0, 64.0):
        requests.append(
            Phase8RunRequest(
                "weighted_bce",
                split,
                profile,
                variant=f"positive_multiplier_{value:g}",
                overrides={"positive_multiplier": value},
            )
        )
    requests.append(
        Phase8RunRequest(
            "inverse_frequency_bce", split, profile, variant="training_inverse_frequency"
        )
    )
    for value in (0.999, 0.9999, 0.99999):
        requests.append(
            Phase8RunRequest(
                "effective_number_bce",
                split,
                profile,
                variant=f"beta_{value}",
                overrides={"effective_number_beta": value},
            )
        )
    for alpha, gamma in ((0.75, 1.0), (0.75, 2.0), (0.9, 1.0), (0.9, 2.0)):
        requests.append(
            Phase8RunRequest(
                "focal",
                split,
                profile,
                variant=f"alpha_{alpha}_gamma_{gamma}",
                overrides={"focal_alpha": alpha, "focal_gamma": gamma},
            )
        )
    for values in ((0.8, 0.2, 1.0, 2.0), (0.9, 0.1, 1.0, 4.0)):
        requests.append(
            Phase8RunRequest(
                "asymmetric_focal",
                split,
                profile,
                variant=f"asymmetric_{values[0]}_{values[3]}",
                overrides={
                    "alpha_positive": values[0],
                    "alpha_negative": values[1],
                    "gamma_positive": values[2],
                    "gamma_negative": values[3],
                },
            )
        )
    for ratio in (0.5, 1.0):
        requests.append(
            Phase8RunRequest(
                "smote",
                split,
                profile,
                variant=f"ratio_{ratio}",
                overrides={"synthetic_ratio": ratio},
            )
        )
    requests.append(Phase8RunRequest("smote_tomek", split, profile, variant="ratio_1.0"))
    for ratio in (0.5, 1.0):
        requests.append(
            Phase8RunRequest(
                "graph_transmote_adapted",
                split,
                profile,
                variant=f"ratio_{ratio}",
                overrides={"synthetic_ratio": ratio},
            )
        )
    for augmentation in ("historical_edge_dropout", "relation_masking", "motif_role_masking"):
        requests.append(
            Phase8RunRequest(
                "causal_augmentation",
                split,
                profile,
                variant=augmentation,
                overrides={"augmentation": augmentation, "augmentation_probability": 0.15},
            )
        )
    for component in (
        "rarity_only",
        "focal_only",
        "ranking_only",
        "rarity_focal",
        "rarity_ranking",
        "focal_ranking",
        "full",
    ):
        requests.append(
            Phase8RunRequest(
                "cetra_rare",
                split,
                profile,
                variant=component,
                overrides={"rare_component": component},
            )
        )
    for variant, overrides in (
        (
            "full_candidate_strong_rarity",
            {"effective_number_beta": 0.999999, "lambda_ranking": 1.0, "maximum_epochs": 3},
        ),
        (
            "full_candidate_strong_ranking",
            {"effective_number_beta": 0.999999, "lambda_ranking": 2.0, "maximum_epochs": 3},
        ),
        (
            "full_candidate_margin",
            {
                "effective_number_beta": 0.999999,
                "lambda_ranking": 1.0,
                "logit_separation_margin": 2.0,
                "lambda_separation_margin": 0.25,
                "maximum_epochs": 3,
            },
        ),
    ):
        requests.append(
            Phase8RunRequest(
                "cetra_rare",
                split,
                profile,
                variant=variant,
                overrides={**overrides, "rare_component": "full"},
            )
        )
    if len(requests) != 32:
        raise RuntimeError("Phase 8 development budget construction changed")
    return requests


_TUNABLE_FIELDS = frozenset(
    {
        "positive_multiplier",
        "effective_number_beta",
        "focal_alpha",
        "focal_gamma",
        "alpha_positive",
        "alpha_negative",
        "gamma_positive",
        "gamma_negative",
        "synthetic_ratio",
        "augmentation",
        "augmentation_probability",
        "rare_component",
        "lambda_ranking",
        "ranking_temperature",
        "hard_negative_fraction",
        "logit_separation_margin",
        "lambda_separation_margin",
    }
)


def _select_trial(trials: Sequence[dict[str, Any]], method_name: str) -> dict[str, Any]:
    candidates = [trial for trial in trials if trial["method_name"] == method_name]
    if method_name == "cetra_rare":
        candidates = [
            trial
            for trial in candidates
            if trial["variant"] == "full" or str(trial["variant"]).startswith("full_candidate_")
        ]
    if not candidates:
        raise ValueError(f"no eligible Phase 8 development trial exists for {method_name}")
    family_best_pr_auc = max(
        float(item["validation_metrics"]["illicit_pr_auc"]) for item in candidates
    )
    eligible = [
        item
        for item in candidates
        if float(item["validation_metrics"]["illicit_pr_auc"]) >= 0.9 * family_best_pr_auc
    ]
    return max(
        eligible,
        key=lambda item: (
            float(item["validation_metrics"]["illicit_f1"]),
            float(item["validation_metrics"]["illicit_pr_auc"]),
            -int(item["validation_metrics"]["positive_prediction_count"]),
        ),
    )


def freeze_phase8_configurations(root: Path | None = None) -> dict[str, Any]:
    """Freeze every method from test-free validation records before canonical access."""
    base = root or project_root()
    registry = yaml.safe_load(
        (base / "evaluation_registry" / "phase8_development_trials.yaml").read_text(
            encoding="utf-8"
        )
    )
    trials = [
        item
        for item in cast(list[dict[str, Any]], registry["trials"])
        if item.get("profile") == "development"
    ]
    if len(trials) != 32 or any(item["test_accessed"] is not False for item in trials):
        raise ValueError("Phase 8 development budget or test firewall is incomplete")
    frozen_methods: list[dict[str, Any]] = []
    for method_name in PHASE8_METHODS:
        selected = _select_trial(trials, method_name)
        canonical, _ = load_phase8_config(method_name, "canonical", base)
        for key in _TUNABLE_FIELDS:
            if key in selected["configuration"]:
                canonical[key] = selected["configuration"][key]
        fingerprint = stable_sha256(cast(Any, canonical))
        frozen_methods.append(
            {
                "method_name": method_name,
                "frozen_config_id": f"phase8-{method_name}-{fingerprint[:12]}",
                "status": "TEST_READY",
                "selection_rule": registry["selection_rule"],
                "selected_development_trial_id": selected["experiment_id"],
                "selected_validation_pr_auc": selected["validation_metrics"]["illicit_pr_auc"],
                "selected_validation_illicit_f1": selected["validation_metrics"]["illicit_f1"],
                "model_configuration": canonical,
                "model_configuration_fingerprint": fingerprint,
                "test_accessed_before_freeze": False,
                "canonical_test_evaluation_count": 0,
            }
        )
    frozen: dict[str, Any] = {
        "schema_version": "1.0.0",
        "phase": 8,
        "status": "TEST_READY",
        "frozen_at": datetime.now(UTC).isoformat(),
        "test_accessed_before_freeze": False,
        "primary_setting": "amlsim_temporal_v1",
        "co_primary_dimensions": ["illicit_pr_auc", "illicit_f1_at_0_5"],
        "methods": frozen_methods,
    }
    output = base / "configs" / "models" / "phase8" / "frozen_methods.yaml"
    atomic_write_text(output, yaml.safe_dump(frozen, sort_keys=False))
    firewall = {
        "schema_version": "1.0.0",
        "phase": 8,
        "status": "TEST_READY",
        "primary_setting": "amlsim_temporal_v1",
        "co_primary_dimensions": ["illicit_pr_auc", "illicit_f1_at_0_5"],
        "test_accessed_before_freeze": False,
        "allowed_canonical_splits": [
            "amlsim_stratified_random_v1",
            "amlsim_temporal_v1",
        ],
        "frozen_methods": [
            {
                "method_name": item["method_name"],
                "frozen_config_id": item["frozen_config_id"],
                "model_configuration_fingerprint": item["model_configuration_fingerprint"],
            }
            for item in frozen_methods
        ],
        "canonical_test_evaluations": [],
        "invalidated_tests": [],
    }
    atomic_write_text(
        base / "evaluation_registry" / "phase8_test_firewall.yaml",
        yaml.safe_dump(firewall, sort_keys=False),
    )
    return frozen


def phase8_canonical_requests() -> list[Phase8RunRequest]:
    """Return one test access per frozen method and immutable transaction split."""
    return [
        Phase8RunRequest(method, split, "canonical", 42, "canonical", "frozen")
        for split in ("amlsim_stratified_random_v1", "amlsim_temporal_v1")
        for method in PHASE8_METHODS
    ]


def run_phase8_suite(
    requests: Sequence[Phase8RunRequest], root: Path | None = None
) -> list[dict[str, Any]]:
    """Run a comparable suite while caching deterministic split tensors within the process."""
    base = root or project_root()
    cache: dict[tuple[str, str, int], tuple[Phase7Data, Phase7SubgraphData]] = {}
    results: list[dict[str, Any]] = []
    for request in requests:
        if request.mode == "canonical":
            configuration, _ = _frozen_method_config(base, request.method_name)
            profile = yaml.safe_load(
                (base / "configs" / "models" / "phase8" / "canonical.yaml").read_text(
                    encoding="utf-8"
                )
            )
        else:
            configuration, profile = load_phase8_config(
                request.method_name,
                request.profile,
                base,
                overrides=request.overrides,
            )
        key = (request.split_id, request.profile, request.seed)
        if key not in cache:
            cache[key] = _load_phase8_data(
                base, request.split_id, profile, configuration, seed=request.seed
            )
        results.append(run_phase8_experiment(request, base, prepared=cache[key]))
    return results
