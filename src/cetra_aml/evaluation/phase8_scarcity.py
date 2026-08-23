"""Frozen-encoder label-retention benchmark with a dedicated one-time test firewall."""

from __future__ import annotations

import copy
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import numpy as np
import torch
import yaml
from numpy.typing import NDArray
from torch import nn

from cetra_aml.augmentation.rare_event import deterministic_scarcity_mask
from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root
from cetra_aml.evaluation.metrics import evaluate_binary
from cetra_aml.evaluation.phase8 import (
    _class_weights,
    _load_phase7_model,
    _load_phase8_data,
    _partition_outputs,
    _structure_features,
    _transaction_loss,
    load_phase8_config,
)
from cetra_aml.schema_validation import validate_record

SCARCITY_METHODS = ("unweighted_head", "strongest_standard_head", "cetra_rare_head")


def _strongest_standard_trial(root: Path) -> dict[str, Any]:
    registry = yaml.safe_load(
        (root / "evaluation_registry" / "phase8_development_trials.yaml").read_text(
            encoding="utf-8"
        )
    )
    standard = {
        "weighted_bce",
        "inverse_frequency_bce",
        "effective_number_bce",
        "focal",
        "asymmetric_focal",
    }
    candidates = [
        item
        for item in registry["trials"]
        if item["method_name"] in standard and item["profile"] == "development"
    ]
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


def freeze_phase8_scarcity_configurations(root: Path | None = None) -> dict[str, Any]:
    """Predeclare all retention configurations without reading any test metric."""
    base = root or project_root()
    scarcity = yaml.safe_load(
        (base / "configs" / "models" / "phase8" / "scarcity.yaml").read_text(encoding="utf-8")
    )
    standard = _strongest_standard_trial(base)
    frozen_main = yaml.safe_load(
        (base / "configs" / "models" / "phase8" / "frozen_methods.yaml").read_text(encoding="utf-8")
    )
    rare_item = next(item for item in frozen_main["methods"] if item["method_name"] == "cetra_rare")
    unweighted, _ = load_phase8_config("weighted_bce", "canonical", base)
    unweighted.update(
        {
            "method_name": "unweighted_head",
            "loss_strategy": "unweighted_bce",
            "sampling_strategy": "none",
            "head_epochs": int(scarcity["head_epochs"]),
        }
    )
    standard_configuration = copy.deepcopy(standard["configuration"])
    standard_configuration.update(
        {
            "method_name": "strongest_standard_head",
            "head_epochs": int(scarcity["head_epochs"]),
            "source_standard_method": standard["method_name"],
        }
    )
    rare_configuration = copy.deepcopy(rare_item["model_configuration"])
    rare_configuration.update(
        {
            "method_name": "cetra_rare_head",
            "head_epochs": int(scarcity["head_epochs"]),
            "rare_component": "full",
        }
    )
    base_configs = {
        "unweighted_head": unweighted,
        "strongest_standard_head": standard_configuration,
        "cetra_rare_head": rare_configuration,
    }
    entries: list[dict[str, Any]] = []
    for method_name in SCARCITY_METHODS:
        for retention in scarcity["retention_levels"]:
            configuration = {**base_configs[method_name], "label_retention": float(retention)}
            fingerprint = stable_sha256(cast(Any, configuration))
            entries.append(
                {
                    "method_name": method_name,
                    "retention": float(retention),
                    "frozen_config_id": f"phase8-scarcity-{method_name}-{retention}-{fingerprint[:10]}",
                    "configuration": configuration,
                    "configuration_fingerprint": fingerprint,
                    "test_accessed_before_freeze": False,
                    "canonical_test_evaluation_count": 0,
                }
            )
    frozen = {
        "schema_version": "1.0.0",
        "phase": 8,
        "status": "TEST_READY",
        "frozen_at": datetime.now(UTC).isoformat(),
        "test_accessed_before_freeze": False,
        "selected_strongest_standard_method": standard["method_name"],
        "selected_standard_development_trial": standard["experiment_id"],
        "entries": entries,
    }
    path = base / "configs" / "models" / "phase8" / "frozen_scarcity.yaml"
    atomic_write_text(path, yaml.safe_dump(frozen, sort_keys=False))
    firewall = {
        "schema_version": "1.0.0",
        "phase": 8,
        "status": "TEST_READY",
        "frozen_entry_count": len(entries),
        "test_accessed_before_freeze": False,
        "canonical_test_evaluations": [],
        "invalidated_tests": [],
    }
    atomic_write_text(
        base / "evaluation_registry" / "phase8_scarcity_firewall.yaml",
        yaml.safe_dump(firewall, sort_keys=False),
    )
    return frozen


def _head_outputs(
    head: nn.Module, embeddings: torch.Tensor, batch_size: int
) -> NDArray[np.float64]:
    values: list[NDArray[np.float64]] = []
    head.eval()
    with torch.no_grad():
        for start in range(0, len(embeddings), batch_size):
            values.append(
                head(embeddings[start : start + batch_size])
                .squeeze(1)
                .cpu()
                .numpy()
                .astype(np.float64)
            )
    return np.concatenate(values)


def _reserve(
    root: Path, method_name: str, retention: float, split_id: str, experiment_id: str
) -> None:
    path = root / "evaluation_registry" / "phase8_scarcity_firewall.yaml"
    firewall = yaml.safe_load(path.read_text(encoding="utf-8"))
    if any(
        item["method_name"] == method_name
        and float(item["retention"]) == retention
        and item["split_id"] == split_id
        for item in firewall["canonical_test_evaluations"]
    ):
        raise PermissionError("scarcity canonical test was already reserved")
    firewall["canonical_test_evaluations"].append(
        {
            "experiment_id": experiment_id,
            "method_name": method_name,
            "retention": retention,
            "split_id": split_id,
            "status": "RESERVED_BEFORE_TEST_READ",
        }
    )
    firewall["status"] = "CANONICAL_TEST_IN_PROGRESS"
    atomic_write_text(path, yaml.safe_dump(firewall, sort_keys=False))


def _complete(root: Path, experiment_id: str) -> None:
    path = root / "evaluation_registry" / "phase8_scarcity_firewall.yaml"
    firewall = yaml.safe_load(path.read_text(encoding="utf-8"))
    item = next(
        value
        for value in firewall["canonical_test_evaluations"]
        if value["experiment_id"] == experiment_id
    )
    item["status"] = "EXECUTED_ONCE"
    firewall["status"] = "CANONICAL_TEST_EXECUTED"
    atomic_write_text(path, yaml.safe_dump(firewall, sort_keys=False))


def run_phase8_scarcity(root: Path | None = None) -> dict[str, Any]:
    """Execute all frozen label-retention heads on both immutable AMLSim splits."""
    base = root or project_root()
    frozen_path = base / "configs" / "models" / "phase8" / "frozen_scarcity.yaml"
    if not frozen_path.is_file():
        raise PermissionError("scarcity configurations must be frozen before test access")
    frozen = yaml.safe_load(frozen_path.read_text(encoding="utf-8"))
    entries = frozen["entries"]
    results: list[dict[str, Any]] = []
    for split_id in ("amlsim_stratified_random_v1", "amlsim_temporal_v1"):
        first_configuration = cast(dict[str, Any], entries[0]["configuration"])
        profile = yaml.safe_load(
            (base / "configs" / "models" / "phase8" / "canonical.yaml").read_text(encoding="utf-8")
        )
        data, subgraphs = _load_phase8_data(base, split_id, profile, first_configuration, seed=42)
        del subgraphs
        model, _ = _load_phase7_model(base, split_id, first_configuration, torch.device("cpu"))
        model.eval()
        with torch.no_grad():
            _, train_embeddings_np, _, _ = _partition_outputs(
                model,
                data.temporal.node_features,
                data.train,
                device=torch.device("cpu"),
                batch_size=int(first_configuration["event_batch_size"]),
            )
            _, validation_embeddings_np, _, _ = _partition_outputs(
                model,
                data.temporal.node_features,
                data.validation,
                device=torch.device("cpu"),
                batch_size=int(first_configuration["event_batch_size"]),
            )
            _, test_embeddings_np, _, _ = _partition_outputs(
                model,
                data.temporal.node_features,
                data.test,
                device=torch.device("cpu"),
                batch_size=int(first_configuration["event_batch_size"]),
            )
        train_embeddings = torch.from_numpy(train_embeddings_np.astype(np.float32))
        validation_embeddings = torch.from_numpy(validation_embeddings_np.astype(np.float32))
        test_embeddings = torch.from_numpy(test_embeddings_np.astype(np.float32))
        all_structure = _structure_features(data.train, torch.device("cpu"))
        for entry in entries:
            configuration = cast(dict[str, Any], entry["configuration"])
            if stable_sha256(cast(Any, configuration)) != entry["configuration_fingerprint"]:
                raise PermissionError("scarcity configuration fingerprint mismatch")
            retention = float(entry["retention"])
            method_name = str(entry["method_name"])
            mask = deterministic_scarcity_mask(
                data.train.temporal.labels,
                retention=retention,
                seed=42,
                split="train",
            )
            selected_embeddings = train_embeddings[mask.mask]
            selected_labels = data.train.temporal.labels[mask.mask]
            selected_structure = all_structure[mask.mask]
            head = copy.deepcopy(model.transaction_head)
            optimizer = torch.optim.AdamW(
                head.parameters(),
                lr=float(configuration["head_learning_rate"]),
                weight_decay=float(configuration["weight_decay"]),
            )
            strategy = str(configuration["loss_strategy"])
            class_weights = (
                _class_weights(selected_labels, configuration, strategy)
                if strategy
                in {"weighted_bce", "inverse_frequency", "effective_number", "cetra_rare"}
                else None
            )
            best_pr_auc = -1.0
            best_state: dict[str, torch.Tensor] | None = None
            started = time.perf_counter()
            batch_size = int(configuration["head_batch_size"])
            for epoch in range(1, int(configuration["head_epochs"]) + 1):
                generator = torch.Generator(device="cpu")
                generator.manual_seed(42 + epoch * 101_111 + round(retention * 1000))
                order = torch.randperm(len(selected_labels), generator=generator)
                head.train()
                for start in range(0, len(order), batch_size):
                    indices = order[start : start + batch_size]
                    optimizer.zero_grad(set_to_none=True)
                    logits = head(selected_embeddings[indices]).squeeze(1)
                    loss, _ = _transaction_loss(
                        logits,
                        selected_labels[indices],
                        selected_structure[indices],
                        configuration,
                        class_weights,
                        seed=42 + epoch * 99991 + start,
                    )
                    torch.autograd.backward(loss)
                    nn.utils.clip_grad_norm_(
                        head.parameters(), float(configuration["gradient_clip"])
                    )
                    optimizer.step()
                validation_logits = _head_outputs(head, validation_embeddings, batch_size)
                validation_scores = 1.0 / (1.0 + np.exp(-np.clip(validation_logits, -60.0, 60.0)))
                validation_metrics = evaluate_binary(
                    data.validation.temporal.labels.numpy().astype(np.int64),
                    validation_scores,
                    threshold=0.5,
                    score_kind="illicit_probability",
                    inference_seconds=0.0,
                )
                if float(validation_metrics["illicit_pr_auc"]) > best_pr_auc:
                    best_pr_auc = float(validation_metrics["illicit_pr_auc"])
                    best_state = copy.deepcopy(head.state_dict())
            if best_state is None:
                raise RuntimeError("scarcity head produced no validation checkpoint")
            head.load_state_dict(best_state)
            experiment_id = (
                f"phase8-scarcity-{method_name}-{retention:g}-{split_id}-"
                f"{entry['configuration_fingerprint'][:10]}"
            )
            _reserve(base, method_name, retention, split_id, experiment_id)
            test_logits = _head_outputs(head, test_embeddings, batch_size)
            test_scores = 1.0 / (1.0 + np.exp(-np.clip(test_logits, -60.0, 60.0)))
            test_metrics = evaluate_binary(
                data.test.temporal.labels.numpy().astype(np.int64),
                test_scores,
                threshold=0.5,
                score_kind="illicit_probability",
                inference_seconds=0.0,
            )
            result = {
                "experiment_id": experiment_id,
                "method_name": method_name,
                "source_standard_method": configuration.get("source_standard_method"),
                "split_id": split_id,
                "retention": retention,
                "labelled_positive_count": mask.labelled_positive_count,
                "labelled_negative_count": mask.labelled_negative_count,
                "mask_fingerprint": mask.fingerprint,
                "validation_unchanged": True,
                "test_unchanged": True,
                "graph_context_retained": True,
                "validation_metrics": validation_metrics,
                "test_metrics": test_metrics,
                "training_seconds": time.perf_counter() - started,
                "test_accessed": True,
            }
            results.append(result)
            _complete(base, experiment_id)
    for method_name in SCARCITY_METHODS:
        for split_id in ("amlsim_stratified_random_v1", "amlsim_temporal_v1"):
            values = [
                item
                for item in results
                if item["method_name"] == method_name and item["split_id"] == split_id
            ]
            baseline = next(item for item in values if item["retention"] == 1.0)
            baseline_pr_auc = float(baseline["test_metrics"]["illicit_pr_auc"])
            for item in values:
                item["ranking_retention"] = (
                    float(item["test_metrics"]["illicit_pr_auc"]) / baseline_pr_auc
                    if baseline_pr_auc > 0
                    else None
                )
    evidence: dict[str, Any] = {
        "schema_version": "1.0.0",
        "phase": 8,
        "task_id": "P041",
        "dataset_id": "amlsim",
        "seed": 42,
        "selected_strongest_standard_method": frozen["selected_strongest_standard_method"],
        "retention_levels": [1.0, 0.5, 0.25, 0.1, 0.05],
        "methods": list(SCARCITY_METHODS),
        "results": results,
        "synthetic_augmentation_comparison": "UNAVAILABLE_REAL_LLM_PROVIDER_BLOCKED",
        "claim_limit": "label_retention_performance_not_robustness_or_statistical_significance",
    }
    validate_record(evidence, "phase8_scarcity_evidence")
    output = base / "evaluation_registry" / "phase8_scarcity_evidence.json"
    atomic_write_text(output, json.dumps(evidence, indent=2, sort_keys=True) + "\n")
    return evidence
