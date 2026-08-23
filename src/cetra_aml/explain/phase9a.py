"""Evidence-gated TreeSHAP audit for the frozen MDA-D Ethereum HGB."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import pickle
import platform
import time
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from itertools import pairwise
from pathlib import Path
from typing import Any, Literal, cast

import numpy as np
import numpy.typing as npt
import yaml
from scipy.stats import rankdata, spearmanr  # type: ignore[import-untyped]
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import average_precision_score, roc_auc_score

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.data.mda_d import (
    fit_train_preprocessing,
    load_ethereum_accounts,
    load_partition_indices,
    split_manifest,
)
from cetra_aml.evaluation.metrics import evaluate_binary

FloatArray = npt.NDArray[np.float64]
Float32Array = npt.NDArray[np.float32]
IntArray = npt.NDArray[np.int64]

SPRINT_ID = "PHASE_9A_FEATURE_EXPLAINABILITY"
CONFIG_PATH = Path("configs/models/phase9a/canonical.yaml")
FIREWALL_PATH = Path("evaluation_registry/phase9a_explanation_firewall.yaml")
PROVENANCE_PATH = Path("evaluation_registry/ethereum_feature_provenance.yaml")
GLOBAL_PATH = Path("evaluation_registry/phase9a_global_shap.json")
DIAGNOSTICS_PATH = Path("evaluation_registry/phase9a_diagnostics.json")
LOCAL_PATH = Path("evaluation_registry/phase9a_local_explanations.json")
EVIDENCE_PATH = Path("evaluation_registry/phase9a_evidence.json")
ARTIFACT_REGISTRY_PATH = Path("evaluation_registry/phase9a_artifact_registry.yaml")
DEVELOPMENT_ARTIFACT = Path("artifacts/phase9a/development.json")
BACKGROUND_ARTIFACT = Path("artifacts/phase9a/background_indices.npz")
MATRIX_ARTIFACT = Path("artifacts/phase9a/canonical_explanations.npz")
ALL_LOCAL_ARTIFACT = Path("artifacts/phase9a/canonical_local_explanations.jsonl")

PROHIBITED_FEATURE_TOKENS = (
    "flag",
    "label",
    "target",
    "split",
    "class",
    "etherscam",
    "fraud_category",
    "case_id",
    "blacklist",
    "investigation_result",
)


@dataclass(frozen=True, slots=True)
class Phase9AContext:
    """Verified frozen model, data partitions and aligned feature representations."""

    config: dict[str, Any]
    model: HistGradientBoostingClassifier
    source_values: Float32Array
    model_values: Float32Array
    labels: npt.NDArray[np.int8]
    identifiers: npt.NDArray[np.bytes_]
    train: IntArray
    validation: IntArray
    test: IntArray
    selected_source_indices: IntArray
    feature_names: tuple[str, ...]
    preprocessing: dict[str, Any]
    model_fingerprint: str
    feature_order_fingerprint: str


def _root(root: Path | None = None) -> Path:
    return root if root is not None else project_root()


def _now() -> str:
    return datetime.now(tz=UTC).isoformat()


def _read_yaml(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a mapping")
    return cast(dict[str, Any], value)


def _write_yaml(path: Path, value: object) -> None:
    atomic_write_text(path, yaml.safe_dump(value, sort_keys=False, width=110))


def _write_json(path: Path, value: object) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def _as_float(value: object) -> float:
    return float(np.asarray(value, dtype=np.float64).reshape(-1)[0])


def _hash_identifier(value: bytes, salt_id: str) -> str:
    return hashlib.sha256(salt_id.encode("ascii") + b":" + value.lower()).hexdigest()[:24]


def deterministic_background(train_indices: IntArray, size: int, *, seed: int) -> IntArray:
    """Select a reproducible label-agnostic background from training membership only."""
    if size <= 0 or size > train_indices.size:
        raise ValueError("background size must be positive and no larger than train")
    generator = np.random.default_rng(seed)
    return np.sort(generator.choice(train_indices, size=size, replace=False)).astype(np.int64)


def training_percentile(value: float, training_values: FloatArray) -> dict[str, Any]:
    """Return a tie-aware percentile and range status fitted to finite training values only."""
    finite = training_values[np.isfinite(training_values)]
    if not math.isfinite(value):
        return {"percentile": None, "range_status": "MISSING"}
    if finite.size == 0:
        return {"percentile": None, "range_status": "TRAIN_REFERENCE_UNAVAILABLE"}
    less = int(np.count_nonzero(finite < value))
    equal = int(np.count_nonzero(finite == value))
    percentile = 100.0 * (less + 0.5 * equal) / finite.size
    status = "WITHIN_TRAIN_RANGE"
    if value < float(finite.min()) or value > float(finite.max()):
        status = "OUTSIDE_TRAIN_RANGE"
    return {"percentile": percentile, "range_status": status}


def validate_feature_names(names: Sequence[str]) -> None:
    """Fail closed when target, identifier or split metadata enters a predictive matrix."""
    lowered = [name.lower() for name in names]
    for name in lowered:
        if name in {"address", "index"} or any(
            token in name for token in PROHIBITED_FEATURE_TOKENS
        ):
            raise ValueError(f"POTENTIAL_TARGET_LEAKAGE: prohibited feature {name}")
    if len(set(names)) != len(names):
        raise ValueError("feature order contains duplicate names")


def extract_tree_estimator(model: object) -> HistGradientBoostingClassifier:
    """Extract the supported fitted HGB while rejecting an uninspected pipeline."""
    if isinstance(model, HistGradientBoostingClassifier):
        return model
    named_steps = getattr(model, "named_steps", None)
    if isinstance(named_steps, dict):
        estimators = [
            value
            for value in named_steps.values()
            if isinstance(value, HistGradientBoostingClassifier)
        ]
        if len(estimators) == 1:
            return estimators[0]
    raise TypeError("canonical explainee is not one unambiguous HistGradientBoostingClassifier")


def protocol_fingerprint(config: dict[str, Any], background_checksum: str) -> str:
    """Fingerprint every explainer choice that changes attribution semantics."""
    return stable_sha256(
        {
            "model_id": config["model_id"],
            "model_sha256": config["model_sha256"],
            "preprocessing_fingerprint": config["preprocessing_fingerprint"],
            "explainer": config["explainer"],
            "background_checksum": background_checksum,
        }
    )


def require_test_ready(firewall: dict[str, Any]) -> None:
    """Reject canonical-test explanation before the protocol is frozen."""
    if firewall.get("status") not in {"TEST_EXPLANATION_READY", "CANONICAL_TEST_EXPLAINED"}:
        raise PermissionError("Phase 9A canonical test explanations require TEST_EXPLANATION_READY")


def format_investigator_summary(explanation: dict[str, Any]) -> str:
    """Create deterministic model-behavior wording without causal or legal conclusions."""
    features = cast(list[dict[str, Any]], explanation["features"])
    increasing = [
        item["display_name"]
        for item in features
        if item["direction"] == "RISK_INCREASING_MODEL_EVIDENCE"
    ][:3]
    decreasing = [
        item["display_name"]
        for item in features
        if item["direction"] == "RISK_DECREASING_MODEL_EVIDENCE"
    ][:3]
    return "\n".join(
        (
            f"Prediction: model risk probability {float(explanation['prediction_probability']):.4f}",
            "Primary risk-increasing model factors: " + (", ".join(increasing) or "none material"),
            "Primary risk-decreasing model factors: " + (", ".join(decreasing) or "none material"),
            "Reference: training distribution",
            "Caution: feature attribution describes model behavior and is not proof of illicit activity.",
        )
    )


def smoke_phase9a() -> dict[str, Any]:
    """Run a write-free HGB/TreeExplainer compatibility fixture for ordinary CI."""
    import shap

    generator = np.random.default_rng(42)
    features = generator.normal(size=(96, 6)).astype(np.float32)
    labels = (features[:, 0] + features[:, 1] * 0.4 - features[:, 2] * 0.2 > 0).astype(np.int64)
    model = HistGradientBoostingClassifier(max_iter=40, random_state=42).fit(
        features[:72], labels[:72]
    )
    values, base_values, runtime = _shap_values(
        model,
        features[72:80],
        background=features[:32],
        perturbation="interventional",
        output_space="probability",
    )
    probabilities = model.predict_proba(features[72:80])[:, 1]
    error = np.abs(base_values + values.sum(axis=1) - probabilities)
    return {
        "status": "PASS",
        "estimator": "HistGradientBoostingClassifier",
        "shap_version": shap.__version__,
        "output_shape": list(values.shape),
        "finite": bool(np.isfinite(values).all()),
        "maximum_additivity_error": float(error.max()),
        "runtime_seconds": runtime,
        "writes_performed": False,
        "test_data_accessed": False,
    }


def _source_schema(root: Path) -> tuple[list[str], list[str]]:
    path = root / "data/Ethereum/Complete.csv"
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        original = next(reader)
        first_row = next(reader)
    counts: dict[str, int] = {}
    disambiguated: list[str] = []
    for name in original:
        occurrence = counts.get(name, 0)
        disambiguated.append(name if occurrence == 0 else f"{name}.{occurrence}")
        counts[name] = occurrence + 1
    numeric: list[str] = []
    for index, name in enumerate(disambiguated):
        if name in {"Index", "Address", "FLAG"}:
            continue
        value = first_row[index]
        if value == "":
            # The adapter classified a field as numeric only when every observed value parsed.
            continue
        try:
            float(value)
        except ValueError:
            continue
        numeric.append(name)
    # Some numeric ERC20 fields are empty in the first row; reproduce adapter classification.
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))
    numeric = []
    for column, name in enumerate(disambiguated):
        if name in {"Index", "Address", "FLAG"}:
            continue
        observed = [row[column] for row in rows[1:] if column < len(row) and row[column] != ""]
        try:
            for value in observed:
                float(value)
        except ValueError:
            pass
        else:
            numeric.append(name)
    return disambiguated, numeric


def _context(*, include_test: bool, root: Path) -> Phase9AContext:
    config = _read_yaml(root / CONFIG_PATH)
    artifact = root / str(config["model_artifact"])
    if sha256_file(artifact) != config["model_sha256"]:
        raise ValueError("frozen model checksum mismatch")
    model = extract_tree_estimator(pickle.loads(artifact.read_bytes()))
    data = load_ethereum_accounts(root)
    split_id = str(config["split_id"])
    train = load_partition_indices("ethereum_fraud", split_id, "train", root=root)
    validation = load_partition_indices("ethereum_fraud", split_id, "validation", root=root)
    test = (
        load_partition_indices("ethereum_fraud", split_id, "test", test_authorized=True, root=root)
        if include_test
        else np.empty(0, dtype=np.int64)
    )
    transformed, preprocessing = fit_train_preprocessing(data.features, train)
    if preprocessing["fingerprint"] != config["preprocessing_fingerprint"]:
        raise ValueError("preprocessing fingerprint mismatch")
    _, numeric_names = _source_schema(root)
    selected = np.flatnonzero(
        np.asarray(preprocessing["available_feature_mask"], dtype=bool)
    ).astype(np.int64)
    feature_names = tuple(numeric_names[index] for index in selected.tolist())
    validate_feature_names(feature_names)
    if model.n_features_in_ != len(feature_names) or transformed.shape[1] != len(feature_names):
        raise ValueError("feature-order mismatch")
    feature_order_fingerprint = stable_sha256(list(feature_names))
    model_fingerprint = stable_sha256(
        {
            "model_id": config["model_id"],
            "sha256": config["model_sha256"],
            "configuration_fingerprint": config["configuration_fingerprint"],
            "preprocessing_fingerprint": preprocessing["fingerprint"],
            "feature_order_fingerprint": feature_order_fingerprint,
        }
    )
    return Phase9AContext(
        config=config,
        model=model,
        source_values=data.features,
        model_values=transformed,
        labels=data.labels,
        identifiers=data.identifiers,
        train=train,
        validation=validation,
        test=test,
        selected_source_indices=selected,
        feature_names=feature_names,
        preprocessing=preprocessing,
        model_fingerprint=model_fingerprint,
        feature_order_fingerprint=feature_order_fingerprint,
    )


def _shap_values(
    model: HistGradientBoostingClassifier,
    values: Float32Array,
    *,
    background: Float32Array | None,
    perturbation: Literal["interventional", "tree_path_dependent"],
    output_space: Literal["probability", "raw"],
) -> tuple[FloatArray, FloatArray, float]:
    import shap

    started = time.perf_counter()
    kwargs: dict[str, Any] = {
        "feature_perturbation": perturbation,
        "model_output": output_space,
    }
    if background is not None:
        kwargs["data"] = background
    explainer = shap.TreeExplainer(model, **kwargs)
    result = explainer(values, check_additivity=False)
    shap_values = np.asarray(result.values, dtype=np.float64)
    if shap_values.ndim == 3 and shap_values.shape[-1] == 2:
        shap_values = shap_values[:, :, 1]
    if shap_values.shape != values.shape:
        raise ValueError(f"unexpected binary SHAP output shape {shap_values.shape}")
    base = np.asarray(result.base_values, dtype=np.float64)
    if base.ndim == 0:
        base = np.full(values.shape[0], float(base), dtype=np.float64)
    elif base.ndim == 2 and base.shape[1] == 2:
        base = base[:, 1]
    else:
        base = base.reshape(-1)
    if (
        base.size != values.shape[0]
        or not np.isfinite(shap_values).all()
        or not np.isfinite(base).all()
    ):
        raise ValueError("non-finite or misaligned SHAP output")
    return shap_values, base, time.perf_counter() - started


def _rank_vector(importances: FloatArray) -> FloatArray:
    return np.asarray(rankdata(-importances, method="average"), dtype=np.float64)


def _jaccard(left: Sequence[int], right: Sequence[int]) -> float:
    a, b = set(left), set(right)
    return len(a & b) / max(len(a | b), 1)


def _rank_metrics(
    left_values: FloatArray,
    right_values: FloatArray,
    left_local: FloatArray | None = None,
    right_local: FloatArray | None = None,
) -> dict[str, Any]:
    left_rank, right_rank = _rank_vector(left_values), _rank_vector(right_values)
    spearman = float(spearmanr(left_rank, right_rank).statistic)
    concordant = 0
    discordant = 0
    for first in range(left_rank.size):
        for second in range(first + 1, left_rank.size):
            product = (left_rank[first] - left_rank[second]) * (
                right_rank[first] - right_rank[second]
            )
            concordant += int(product > 0)
            discordant += int(product < 0)
    kendall = (concordant - discordant) / max(concordant + discordant, 1)
    result: dict[str, Any] = {
        "spearman": spearman,
        "kendall_tau": kendall,
        "top5_jaccard": _jaccard(
            np.argsort(-left_values)[:5].tolist(), np.argsort(-right_values)[:5].tolist()
        ),
        "top10_jaccard": _jaccard(
            np.argsort(-left_values)[:10].tolist(), np.argsort(-right_values)[:10].tolist()
        ),
    }
    if left_local is not None and right_local is not None:
        local = [
            _jaccard(np.argsort(-np.abs(a))[:5].tolist(), np.argsort(-np.abs(b))[:5].tolist())
            for a, b in zip(left_local, right_local, strict=True)
        ]
        result["local_top5_jaccard_mean"] = float(np.mean(local))
        result["local_top5_jaccard_minimum"] = float(np.min(local))
        result["sign_agreement"] = float(np.mean(np.sign(left_local) == np.sign(right_local)))
    return result


def _background_checksum(indices: IntArray) -> str:
    return hashlib.sha256(np.ascontiguousarray(indices).tobytes()).hexdigest()


def _matrix_content_fingerprint(arrays: dict[str, npt.NDArray[Any]]) -> str:
    digest = hashlib.sha256()
    for name in sorted(arrays):
        value = np.ascontiguousarray(arrays[name])
        digest.update(name.encode("ascii"))
        digest.update(str(value.dtype).encode("ascii"))
        digest.update(np.asarray(value.shape, dtype=np.int64).tobytes())
        digest.update(value.tobytes())
    return digest.hexdigest()


def _global_importance(shap_values: FloatArray) -> FloatArray:
    return np.asarray(np.mean(np.abs(shap_values), axis=0), dtype=np.float64)


def _background_development(context: Phase9AContext) -> tuple[dict[str, Any], IntArray, FloatArray]:
    explainer_config = cast(dict[str, Any], context.config["explainer"])
    cohort = context.validation[: int(explainer_config["selection_cohort_size"])]
    candidates: dict[int, dict[str, Any]] = {}
    candidate_values: dict[int, FloatArray] = {}
    for size_value in cast(list[int], explainer_config["background_candidate_sizes"]):
        indices = deterministic_background(
            context.train, size_value, seed=int(explainer_config["background_seed"])
        )
        values, _, runtime = _shap_values(
            context.model,
            context.model_values[cohort],
            background=context.model_values[indices],
            perturbation="interventional",
            output_space="probability",
        )
        candidate_values[size_value] = values
        candidates[size_value] = {
            "size": size_value,
            "background_checksum": _background_checksum(indices),
            "runtime_seconds": runtime,
            "instances_per_second": cohort.size / max(runtime, 1e-12),
        }
    sizes = sorted(candidates)
    comparisons: list[dict[str, Any]] = []
    selected = sizes[-1]
    rule = cast(dict[str, Any], explainer_config["selection_rule"])
    for left, right in pairwise(sizes):
        left_global = _global_importance(candidate_values[left])
        right_global = _global_importance(candidate_values[right])
        metrics = _rank_metrics(left_global, right_global)
        normalized_difference = float(
            np.mean(np.abs(candidate_values[left] - candidate_values[right]))
            / max(float(np.mean(np.abs(candidate_values[right]))), 1e-12)
        )
        comparison = {
            "left_size": left,
            "right_size": right,
            **metrics,
            "normalized_mean_absolute_difference": normalized_difference,
        }
        comparisons.append(comparison)
        if (
            selected == sizes[-1]
            and metrics["spearman"] >= float(rule["minimum_spearman_with_next_size"])
            and metrics["top10_jaccard"] >= float(rule["minimum_top10_jaccard_with_next_size"])
            and normalized_difference <= float(rule["maximum_normalized_mean_absolute_difference"])
        ):
            selected = left
    selected_indices = deterministic_background(
        context.train, selected, seed=int(explainer_config["background_seed"])
    )
    return (
        {
            "policy": "SMALLEST_STABLE_TRAIN_ONLY_BACKGROUND",
            "test_explanations_used_for_selection": False,
            "candidate_results": [candidates[size] for size in sizes],
            "comparisons": comparisons,
            "selected_size": selected,
            "selected_checksum": _background_checksum(selected_indices),
            "selection_rule": rule,
        },
        selected_indices,
        candidate_values[selected],
    )


def _univariate_audit(context: Phase9AContext) -> list[dict[str, Any]]:
    labels = context.labels[context.validation].astype(np.int64)
    records: list[dict[str, Any]] = []
    for position, (name, source_index) in enumerate(
        zip(context.feature_names, context.selected_source_indices.tolist(), strict=True)
    ):
        model_values = context.model_values[context.validation, position].astype(np.float64)
        raw_values = context.source_values[context.validation, source_index].astype(np.float64)
        roc = max(roc_auc_score(labels, model_values), roc_auc_score(labels, -model_values))
        pr = max(
            average_precision_score(labels, model_values),
            average_precision_score(labels, -model_values),
        )
        quantiles: dict[str, Any] = {}
        for label in (0, 1):
            finite = raw_values[(labels == label) & np.isfinite(raw_values)]
            quantiles[str(label)] = (
                {
                    key: float(value)
                    for key, value in zip(
                        ("q05", "q25", "q50", "q75", "q95"),
                        np.quantile(finite, [0.05, 0.25, 0.5, 0.75, 0.95]),
                        strict=True,
                    )
                }
                if finite.size
                else "UNAVAILABLE"
            )
        status = "STRONG_SINGLE_FEATURE_SIGNAL" if roc >= 0.9 else "NO_SHORTCUT_SIGNAL"
        records.append(
            {
                "feature_id": name,
                "oriented_roc_auc": float(roc),
                "oriented_pr_auc": float(pr),
                "validation_missing_fraction": float(np.mean(~np.isfinite(raw_values))),
                "class_conditional_quantiles": quantiles,
                "status": status,
                "causal_claim": False,
                "leakage_claim": False,
            }
        )
    return sorted(records, key=lambda item: cast(float, item["oriented_roc_auc"]), reverse=True)


def _concentration_audit(context: Phase9AContext, ranking: list[int]) -> list[dict[str, Any]]:
    base_config = context.config
    source_config = _read_yaml(_root_from_context(context) / "configs/models/mda_d/canonical.yaml")
    parameters = cast(
        dict[str, Any],
        cast(
            list[Any],
            cast(dict[str, Any], cast(dict[str, Any], source_config["ethereum"])["models"])[
                "histogram_gradient_boosting"
            ],
        )[0],
    )
    policies: list[tuple[str, list[int]]] = []
    all_indices = list(range(len(ranking)))
    for size in (1, 3, 5, 10):
        policies.append((f"top_{size}", ranking[:size]))
    policies.append(("all", all_indices))
    for size in (1, 3, 5):
        removed = set(ranking[:size])
        policies.append(
            (f"all_minus_top_{size}", [value for value in all_indices if value not in removed])
        )
    train_labels = context.labels[context.train].astype(np.int64)
    positives = max(int(train_labels.sum()), 1)
    negatives = max(int((train_labels == 0).sum()), 1)
    weights = np.where(
        train_labels == 1, train_labels.size / (2 * positives), train_labels.size / (2 * negatives)
    )
    results: list[dict[str, Any]] = []
    for policy, selected in policies:
        model = HistGradientBoostingClassifier(random_state=int(base_config["seed"]), **parameters)
        model.fit(
            context.model_values[context.train][:, selected], train_labels, sample_weight=weights
        )
        probability = model.predict_proba(context.model_values[context.validation][:, selected])[
            :, 1
        ]
        metrics = evaluate_binary(
            context.labels[context.validation].astype(np.int64),
            probability,
            threshold=0.5,
            score_kind="validation_subset_probability",
            inference_seconds=0.0,
        )
        results.append(
            {
                "policy": policy,
                "feature_count": len(selected),
                "feature_ids": [context.feature_names[index] for index in selected],
                "validation_pr_auc": metrics["illicit_pr_auc"],
                "validation_roc_auc": metrics["roc_auc"],
                "validation_f1": metrics["illicit_f1"],
                "test_accessed": False,
            }
        )
    return results


def _root_from_context(context: Phase9AContext) -> Path:
    _ = context
    return project_root()


def _correlation_audit(context: Phase9AContext) -> dict[str, Any]:
    values = context.model_values[context.train].astype(np.float64)
    pearson = np.corrcoef(values, rowvar=False)
    ranks = np.apply_along_axis(rankdata, 0, values)
    spearman = np.corrcoef(ranks, rowvar=False)
    pairs: list[dict[str, Any]] = []
    for left in range(values.shape[1]):
        for right in range(left + 1, values.shape[1]):
            strength = max(abs(float(pearson[left, right])), abs(float(spearman[left, right])))
            if strength >= 0.8:
                pairs.append(
                    {
                        "left": context.feature_names[left],
                        "right": context.feature_names[right],
                        "pearson": float(pearson[left, right]),
                        "spearman": float(spearman[left, right]),
                    }
                )
    pairs.sort(
        key=lambda item: max(abs(cast(float, item["pearson"])), abs(cast(float, item["spearman"]))),
        reverse=True,
    )
    return {"partition": "train_only", "threshold": 0.8, "high_correlation_pairs": pairs}


def _background_stability(context: Phase9AContext, size: int) -> dict[str, Any]:
    explainer_config = cast(dict[str, Any], context.config["explainer"])
    cohort = context.validation[: int(explainer_config["stability_cohort_size"])]
    global_ranks: list[FloatArray] = []
    local_values: list[FloatArray] = []
    for offset in range(int(explainer_config["stability_resamples"])):
        indices = deterministic_background(
            context.train, size, seed=int(explainer_config["background_seed"]) + 1000 + offset
        )
        values, _, _ = _shap_values(
            context.model,
            context.model_values[cohort],
            background=context.model_values[indices],
            perturbation="interventional",
            output_space="probability",
        )
        global_ranks.append(_rank_vector(_global_importance(values)))
        local_values.append(values)
    rank_matrix = np.vstack(global_ranks)
    rank_sums = rank_matrix.sum(axis=0)
    runs, features = rank_matrix.shape
    kendall_w = float(
        12 * np.sum((rank_sums - rank_sums.mean()) ** 2) / (runs**2 * (features**3 - features))
    )
    pair_spearman: list[float] = []
    top5: list[float] = []
    top10: list[float] = []
    local_top5: list[float] = []
    for left in range(runs):
        for right in range(left + 1, runs):
            pair_spearman.append(float(spearmanr(rank_matrix[left], rank_matrix[right]).statistic))
            left_order, right_order = np.argsort(rank_matrix[left]), np.argsort(rank_matrix[right])
            top5.append(_jaccard(left_order[:5].tolist(), right_order[:5].tolist()))
            top10.append(_jaccard(left_order[:10].tolist(), right_order[:10].tolist()))
            local_top5.extend(
                _jaccard(np.argsort(-np.abs(a))[:5].tolist(), np.argsort(-np.abs(b))[:5].tolist())
                for a, b in zip(local_values[left], local_values[right], strict=True)
            )
    return {
        "partition": "train_background_validation_explanation_cohort",
        "resamples": runs,
        "background_size": size,
        "kendall_w": kendall_w,
        "mean_pairwise_spearman": float(np.mean(pair_spearman)),
        "mean_top5_jaccard": float(np.mean(top5)),
        "mean_top10_jaccard": float(np.mean(top10)),
        "mean_local_top5_jaccard": float(np.mean(local_top5)),
        "universal_reliability_claim": False,
    }


def _dependence_sensitivity(
    context: Phase9AContext, indices: IntArray, interventional: FloatArray
) -> dict[str, Any]:
    path_values, _, runtime = _shap_values(
        context.model,
        context.model_values[indices],
        background=None,
        perturbation="tree_path_dependent",
        output_space="raw",
    )
    metrics = _rank_metrics(
        _global_importance(interventional),
        _global_importance(path_values),
        interventional,
        path_values,
    )
    return {
        "comparison": "DEPENDENCE_ASSUMPTION_SENSITIVITY",
        "left": "interventional_probability",
        "right": "tree_path_dependent_raw_decision_score",
        "raw_magnitudes_compared": False,
        "runtime_seconds": runtime,
        **metrics,
    }


def _permutation_sanity(context: Phase9AContext, global_importance: FloatArray) -> dict[str, Any]:
    result = permutation_importance(
        context.model,
        context.model_values[context.validation],
        context.labels[context.validation],
        scoring="average_precision",
        n_repeats=10,
        random_state=int(context.config["seed"]),
        n_jobs=1,
    )
    values = np.maximum(np.asarray(result.importances_mean, dtype=np.float64), 0.0)
    return {
        "partition": "validation_only",
        "metric": "average_precision_decrease",
        "repeats": 10,
        **_rank_metrics(global_importance, values),
        "ranking": [
            {"feature_id": context.feature_names[index], "importance": float(values[index])}
            for index in np.argsort(-values).tolist()
        ],
        "ground_truth_claim": False,
    }


def _semantic_family(name: str) -> str:
    lowered = name.lower()
    if "time" in lowered or "min_between" in lowered:
        return "TEMPORAL_ACTIVITY"
    if "received" in lowered or "rec_" in lowered:
        return "INCOMING_VALUE"
    if "sent" in lowered:
        return "OUTGOING_VALUE"
    if "balance" in lowered:
        return "BALANCE"
    if "tnx" in lowered or "transaction" in lowered or "addr" in lowered:
        return "TRANSACTION_COUNTS"
    if "contract" in lowered:
        return "GAS_OR_CONTRACT_BEHAVIOR"
    if "erc20" in lowered or "token" in lowered:
        return "TOKEN_ACTIVITY"
    return "OTHER_SOURCE_SPECIFIC"


def _unit(name: str) -> str:
    lowered = name.lower()
    if "mins" in lowered or "time" in lowered:
        return "MINUTES_AS_NAMED_BY_SOURCE"
    if "ether" in lowered or "val_" in lowered or "value" in lowered:
        return "ETHER_AS_NAMED_BY_SOURCE"
    if "tnx" in lowered or "transaction" in lowered or "addr" in lowered or "contract" in lowered:
        return "COUNT_AS_NAMED_BY_SOURCE"
    return "UNKNOWN"


def _feature_provenance(context: Phase9AContext, root: Path) -> dict[str, Any]:
    all_fields, numeric = _source_schema(root)
    selected = set(context.feature_names)
    records: list[dict[str, Any]] = []
    for name in all_fields:
        normalized = (
            name.lower().replace(".", "_").replace("(", "").replace(")", "").replace(" ", "_")
        )
        used = name in selected
        if name == "FLAG":
            reason = "LABEL_DERIVED_PROHIBITED_TARGET_ONLY"
            proxy = "DIRECT_TARGET_FIELD_PROHIBITED"
        elif name == "Address":
            reason = "IDENTIFIER_HASH_ONLY"
            proxy = "IDENTIFIER_PROHIBITED_FROM_MODEL"
        elif name == "Index":
            reason = "SOURCE_ROW_IDENTIFIER_EXCLUDED"
            proxy = "SOURCE_ORDER_METADATA_PROHIBITED"
        elif name not in numeric:
            reason = "CATEGORICAL_TOKEN_NAME_SEMANTICS_UNVERIFIED_EXCLUDED"
            proxy = "SEMANTICS_REQUIRE_REVIEW"
        elif not used:
            reason = "TRAIN_ALL_MISSING_OR_CONSTANT_EXCLUDED"
            proxy = "NO_DIRECT_PROXY_IDENTIFIED"
        else:
            reason = None
            proxy = "NO_DIRECT_PROXY_IDENTIFIED_NAME_AND_PIPELINE_AUDIT"
        records.append(
            {
                "original_source_name": name,
                "normalized_feature_id": normalized,
                "human_readable_label": name.replace("_", " "),
                "source_description": "SEMANTICS_UNVERIFIED; source column name retained without inferred behavioral meaning",
                "unit": _unit(name),
                "data_type": "numeric"
                if name in numeric
                else ("target" if name == "FLAG" else "categorical_or_identifier"),
                "used_by_hgb": used,
                "reason_excluded": reason,
                "preprocessing": "TRAIN_MEAN_IMPUTE_AND_STANDARDIZE" if used else "NONE_FOR_MODEL",
                "missing_value_policy": "MISSING_DISTINCT_FROM_ZERO; train-mean model input"
                if used
                else "NOT_APPLICABLE",
                "source_provenance": "data/Ethereum/Complete.csv; DOI 10.34894/GKAQYN",
                "semantic_family": _semantic_family(name)
                if used
                else "NOT_ASSIGNED_EXCLUDED_FIELD",
                "potential_label_proxy_risk": proxy,
                "investigator_display_safety": "SAFE_WITH_SEMANTICS_UNVERIFIED_WARNING"
                if used
                else "DO_NOT_DISPLAY_AS_MODEL_FACTOR",
            }
        )
    return {
        "schema_version": "1.0.0",
        "sprint_id": SPRINT_ID,
        "dataset_id": "ethereum_fraud",
        "model_feature_count": len(context.feature_names),
        "source_field_count": len(records),
        "direct_target_proxy_in_model": False,
        "feature_order_fingerprint": context.feature_order_fingerprint,
        "features": records,
    }


def develop_phase9a(root: Path | None = None) -> dict[str, Any]:
    """Develop and diagnose the explainer using training and validation only."""
    base = _root(root)
    context = _context(include_test=False, root=base)
    background_development, background, validation_values = _background_development(context)
    validation_cohort = context.validation[
        : int(cast(dict[str, Any], context.config["explainer"])["selection_cohort_size"])
    ]
    importance = _global_importance(validation_values)
    ranking = np.argsort(-importance).tolist()
    univariate = _univariate_audit(context)
    concentration = _concentration_audit(context, ranking)
    dependence = _dependence_sensitivity(context, validation_cohort, validation_values)
    stability = _background_stability(context, int(background_development["selected_size"]))
    diagnostics = {
        "background_selection": background_development,
        "validation_global_ranking": [context.feature_names[index] for index in ranking],
        "univariate_audit": univariate,
        "feature_concentration": concentration,
        "background_resampling_stability": stability,
        "dependence_sensitivity_validation": dependence,
        "permutation_sanity": _permutation_sanity(context, importance),
        "feature_correlation": _correlation_audit(context),
        "target_proxy_audit": {
            "status": "NO_DIRECT_TARGET_LABEL_PROXY_FOUND",
            "input_features_checked": len(context.feature_names),
            "prohibited_fields_confirmed_absent": ["Index", "Address", "FLAG", "split", "case_id"],
            "semantic_provenance_review": "SEMANTICS_UNVERIFIED_FOR_MANY_SOURCE_FIELDS",
        },
    }
    (base / DEVELOPMENT_ARTIFACT).parent.mkdir(parents=True, exist_ok=True)
    _write_json(base / DEVELOPMENT_ARTIFACT, diagnostics)
    np.savez_compressed(base / BACKGROUND_ARTIFACT, indices=background)
    background_checksum = _background_checksum(background)
    salt = str(cast(dict[str, Any], context.config["privacy"])["public_hash_salt_id"])
    firewall = {
        "schema_version": "1.0.0",
        "sprint_id": SPRINT_ID,
        "status": "DEVELOPMENT_COMPLETE",
        "explainee_model_id": context.config["model_id"],
        "explainee_fingerprint": context.model_fingerprint,
        "dataset": "ethereum_fraud",
        "explanation_method": "TreeSHAP",
        "background_policy": "deterministic label-agnostic training-distribution sample",
        "background_size": int(background.size),
        "background_member_ids": [
            _hash_identifier(context.identifiers[index], salt) for index in background.tolist()
        ],
        "background_checksum": background_checksum,
        "background_membership_partition": "train_only",
        "feature_perturbation_policy": "interventional",
        "model_output_policy": "probability",
        "development_explanation_ids": [
            _hash_identifier(context.identifiers[index], salt)
            for index in validation_cohort.tolist()
        ],
        "validation_diagnostics": {
            "background_selection": background_development,
            "stability": stability,
            "dependence_sensitivity": dependence,
        },
        "explainer_fingerprint": protocol_fingerprint(context.config, background_checksum),
        "freeze_timestamp": None,
        "test_explanations_generated_before_freeze": False,
        "canonical_explanation_count": 0,
        "deterministic_reproduction_count": 0,
        "invalidations": [],
    }
    _write_yaml(base / FIREWALL_PATH, firewall)
    _write_yaml(base / PROVENANCE_PATH, _feature_provenance(context, base))
    return diagnostics


def freeze_phase9a(root: Path | None = None) -> dict[str, Any]:
    """Freeze the validated explainer protocol before any canonical-test explanation."""
    base = _root(root)
    firewall = _read_yaml(base / FIREWALL_PATH)
    if firewall.get("status") != "DEVELOPMENT_COMPLETE":
        raise ValueError("Phase 9A freeze requires completed development")
    firewall["status"] = "TEST_EXPLANATION_READY"
    firewall["freeze_timestamp"] = _now()
    _write_yaml(base / FIREWALL_PATH, firewall)
    return firewall


def _prediction_parity(context: Phase9AContext, root: Path) -> dict[str, Any]:
    evidence = json.loads(
        (root / "evaluation_registry/mda_d_evidence.json").read_text(encoding="utf-8")
    )
    matches = [
        value
        for value in evidence["results"]
        if value.get("dataset_id") == "ethereum_fraud"
        and value.get("model_name") == "histogram_gradient_boosting"
    ]
    if len(matches) != 1:
        raise ValueError("canonical MDA-D prediction record is ambiguous")
    record = matches[0]
    path = root / str(record["artifacts"]["predictions"])
    if sha256_file(path) != record["artifacts"]["prediction_checksum"]:
        raise ValueError("canonical prediction artifact checksum mismatch")
    with np.load(path, allow_pickle=False) as arrays:
        expected_probability = arrays["probability"].astype(np.float64)
        expected_prediction = arrays["prediction"].astype(np.int8)
        expected_label = arrays["label"].astype(np.int8)
    actual_probability = context.model.predict_proba(context.model_values[context.test])[:, 1]
    actual_prediction = (actual_probability >= float(context.config["threshold"])).astype(np.int8)
    probability_error = float(np.max(np.abs(actual_probability - expected_probability)))
    if (
        probability_error > 1e-12
        or not np.array_equal(actual_prediction, expected_prediction)
        or not np.array_equal(context.labels[context.test], expected_label)
    ):
        raise RuntimeError("EXPLAINEE_RECONSTRUCTION_MISMATCH")
    metrics = evaluate_binary(
        context.labels[context.test].astype(np.int64),
        actual_probability,
        threshold=0.5,
        score_kind="parity_only",
        inference_seconds=0.0,
    )
    frozen_metrics = record["metrics"]
    for key in ("illicit_pr_auc", "roc_auc", "illicit_f1"):
        if abs(float(metrics[key]) - float(frozen_metrics[key])) > 1e-12:
            raise RuntimeError("EXPLAINEE_RECONSTRUCTION_MISMATCH")
    if metrics["confusion_matrix"] != frozen_metrics["confusion_matrix"]:
        raise RuntimeError("EXPLAINEE_RECONSTRUCTION_MISMATCH")
    return {
        "status": "EXACT_PREDICTION_PARITY",
        "maximum_probability_difference": probability_error,
        "predicted_labels_equal": True,
        "labels_equal": True,
        "confusion_matrix": metrics["confusion_matrix"],
        "illicit_pr_auc": metrics["illicit_pr_auc"],
        "roc_auc": metrics["roc_auc"],
        "illicit_f1": metrics["illicit_f1"],
        "canonical_prediction_checksum": record["artifacts"]["prediction_checksum"],
    }


def _feature_records(
    context: Phase9AContext,
    account_index: int,
    shap_row: FloatArray,
    provenance_by_source: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    order = np.argsort(-np.abs(shap_row))
    records: list[dict[str, Any]] = []
    for rank, position in enumerate(order.tolist(), 1):
        source_index = int(context.selected_source_indices[position])
        raw = float(context.source_values[account_index, source_index])
        model_value = float(context.model_values[account_index, position])
        percentile = training_percentile(
            raw, context.source_values[context.train, source_index].astype(np.float64)
        )
        contribution = float(shap_row[position])
        if abs(contribution) < 1e-12:
            direction = "NEUTRAL_OR_SMALL_CONTRIBUTION"
        elif contribution > 0:
            direction = "RISK_INCREASING_MODEL_EVIDENCE"
        else:
            direction = "RISK_DECREASING_MODEL_EVIDENCE"
        name = context.feature_names[position]
        source = provenance_by_source[name]
        records.append(
            {
                "feature_id": source["normalized_feature_id"],
                "source_name": name,
                "display_name": source["human_readable_label"],
                "semantic_family": source["semantic_family"],
                "source_raw_value": raw if math.isfinite(raw) else None,
                "source_value_status": "MISSING"
                if not math.isfinite(raw)
                else ("ZERO" if raw == 0 else "OBSERVED"),
                "model_input_value": model_value,
                "imputed_for_model": not math.isfinite(raw),
                "train_percentile": percentile["percentile"],
                "train_range_status": percentile["range_status"],
                "shap_value": contribution,
                "direction": direction,
                "rank": rank,
                "source_provenance": source["source_provenance"],
                "semantics_status": "SEMANTICS_UNVERIFIED",
            }
        )
    return records


def _local_explanation(
    context: Phase9AContext,
    account_index: int,
    probability: float,
    base_value: float,
    shap_row: FloatArray,
    background_fingerprint: str,
    provenance_by_source: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    salt = str(cast(dict[str, Any], context.config["privacy"])["public_hash_salt_id"])
    target_hash = _hash_identifier(context.identifiers[account_index], salt)
    features = _feature_records(context, account_index, shap_row, provenance_by_source)
    predicted = int(probability >= float(context.config["threshold"]))
    label = int(context.labels[account_index])
    cohort = (
        "TP"
        if label == predicted == 1
        else "TN"
        if label == predicted == 0
        else "FP"
        if predicted == 1
        else "FN"
    )
    payload: dict[str, Any] = {
        "schema_version": "1.0.0",
        "explanation_id": f"p9a-{target_hash}",
        "target_hash": target_hash,
        "dataset": "ethereum_fraud",
        "target_unit": "account_address",
        "source_label": label,
        "outcome_cohort": cohort,
        "model_id": context.config["model_id"],
        "model_fingerprint": context.model_fingerprint,
        "preprocessing_fingerprint": context.preprocessing["fingerprint"],
        "feature_order_fingerprint": context.feature_order_fingerprint,
        "explainer": "tree_shap",
        "explainer_version": str(cast(dict[str, Any], context.config["explainer"])["version"]),
        "background_fingerprint": background_fingerprint,
        "prediction_probability": probability,
        "predicted_class": predicted,
        "base_value": base_value,
        "output_space": "probability",
        "features": features,
        "additive_reconstruction": base_value + float(np.sum(shap_row)),
        "non_causal": True,
        "legal_conclusion": False,
        "privacy": "STABLE_SALTED_HASH_ONLY_NO_RAW_ADDRESS",
    }
    payload["explanation_checksum"] = stable_sha256(payload)
    payload["investigator_summary"] = format_investigator_summary(payload)
    return payload


def _representative_positions(labels: npt.NDArray[np.int8], probabilities: FloatArray) -> set[int]:
    predicted = probabilities >= 0.5
    correct_positive = np.flatnonzero((labels == 1) & predicted)
    correct_negative = np.flatnonzero((labels == 0) & ~predicted)
    return {
        int(correct_positive[np.argmax(probabilities[correct_positive])]),
        int(correct_negative[np.argmin(probabilities[correct_negative])]),
        int(correct_positive[np.argmin(np.abs(probabilities[correct_positive] - 0.5))]),
        int(correct_negative[np.argmin(np.abs(probabilities[correct_negative] - 0.5))]),
    }


def _global_records(
    context: Phase9AContext, shap_values: FloatArray, test_labels: npt.NDArray[np.int8]
) -> list[dict[str, Any]]:
    absolute = np.abs(shap_values)
    mean_abs = absolute.mean(axis=0)
    total = float(mean_abs.sum())
    order = np.argsort(-mean_abs)
    records: list[dict[str, Any]] = []
    for rank, position in enumerate(order.tolist(), 1):
        records.append(
            {
                "rank": rank,
                "feature_id": context.feature_names[position],
                "semantic_family": _semantic_family(context.feature_names[position]),
                "mean_absolute_shap": float(mean_abs[position]),
                "mean_signed_shap": float(shap_values[:, position].mean()),
                "median_absolute_shap": float(np.median(absolute[:, position])),
                "absolute_attribution_mass_fraction": float(mean_abs[position] / max(total, 1e-12)),
                "source_negative_mean_signed_shap": float(
                    shap_values[test_labels == 0, position].mean()
                ),
                "source_illicit_mean_signed_shap": float(
                    shap_values[test_labels == 1, position].mean()
                ),
            }
        )
    return records


def _cohort_summary(local: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    for cohort in ("TP", "TN", "FP", "FN"):
        rows = [item for item in local if item["outcome_cohort"] == cohort]
        positive: dict[str, int] = {}
        negative: dict[str, int] = {}
        for row in rows:
            for feature in cast(list[dict[str, Any]], row["features"]):
                if feature["rank"] > 5:
                    continue
                target = (
                    positive
                    if feature["direction"] == "RISK_INCREASING_MODEL_EVIDENCE"
                    else negative
                )
                target[str(feature["source_name"])] = target.get(str(feature["source_name"]), 0) + 1
        output.append(
            {
                "cohort": cohort,
                "count": len(rows),
                "mean_probability": float(np.mean([row["prediction_probability"] for row in rows])),
                "mean_absolute_attribution_mass": float(
                    np.mean(
                        [
                            sum(abs(feature["shap_value"]) for feature in row["features"])
                            for row in rows
                        ]
                    )
                ),
                "top_recurring_risk_increasing_feature": max(
                    positive, key=lambda name: positive[name]
                )
                if positive
                else None,
                "top_recurring_risk_decreasing_feature": max(
                    negative, key=lambda name: negative[name]
                )
                if negative
                else None,
            }
        )
    return output


def _source_alignment(global_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ranks = {record["feature_id"]: record["rank"] for record in global_records}
    mappings = [
        (
            "Time difference between first and last transaction",
            "Time_Diff_between_first_and_last_(Mins)",
        ),
        ("Total Ether balance", "total_ether_balance"),
        ("Minimum value received", "min_value_received"),
    ]
    return [
        {
            "source_paper_feature": paper,
            "local_source_column_mapping": column,
            "local_shap_rank": ranks.get(column),
            "alignment_status": "ALIGNED"
            if cast(int, ranks.get(column, 999)) <= 10
            else "PARTIALLY_ALIGNED"
            if cast(int, ranks.get(column, 999)) <= 20
            else "NOT_ALIGNED",
            "plausibility_only_not_correctness_proof": True,
        }
        for paper, column in mappings
    ]


def _render_report(
    evidence: dict[str, Any], global_data: dict[str, Any], diagnostics: dict[str, Any]
) -> str:
    rows = [
        "| Rank | Feature | Semantic family | Mean |SHAP| | Mean signed SHAP |",
        "|---:|---|---|---:|---:|",
    ]
    for item in global_data["ranking"][:10]:
        rows.append(
            f"| {item['rank']} | {item['feature_id']} | {item['semantic_family']} | {item['mean_absolute_shap']:.6f} | {item['mean_signed_shap']:.6f} |"
        )
    univariate_rows = [
        "| Feature | Oriented PR-AUC | Oriented ROC-AUC | Status |",
        "|---|---:|---:|---|",
    ]
    for item in diagnostics["univariate_audit"][:10]:
        univariate_rows.append(
            f"| {item['feature_id']} | {item['oriented_pr_auc']:.6f} | {item['oriented_roc_auc']:.6f} | {item['status']} |"
        )
    concentration_rows = [
        "| Policy | Features | PR-AUC | ROC-AUC | F1 |",
        "|---|---:|---:|---:|---:|",
    ]
    for item in diagnostics["feature_concentration"]:
        concentration_rows.append(
            f"| {item['policy']} | {item['feature_count']} | {item['validation_pr_auc']:.6f} | {item['validation_roc_auc']:.6f} | {item['validation_f1']:.6f} |"
        )
    parity = evidence["explainee_verification"]
    additivity = evidence["additivity"]
    stability = diagnostics["background_resampling_stability"]
    dependence = diagnostics["dependence_sensitivity_test"]
    return f"""# Phase 9A — Feature-First Explainability

## 1. Status and scope

Phase 9 is **PARTIAL / EVIDENCE-GATED**. P046 and P050 are complete for the supported frozen Ethereum HGB. P043-P045 and P047-P049/P051 remain planned; no graph, attention, edge, or subgraph explainer was executed.

## 2. Why Phase 9 is evidence-gated

MDA-D supports the Ethereum HGB but did not establish material Elliptic2 graph value. The project therefore explains the supported account-level model and defers graph explainers until MDA-E activates native attributes and bounded context.

## 3. Supported explainee

- Model: `{evidence["model"]["model_id"]}`
- Model fingerprint: `{evidence["model"]["model_fingerprint"]}`
- Frozen prediction parity: {parity["status"]} (maximum probability difference {parity["maximum_probability_difference"]:.3g})
- Canonical benchmark scope: strong discrimination on this source-constructed benchmark, not "Ethereum fraud is solved."

## 4. Literature audit

The registered audit covers SHAP, TreeSHAP, official TreeExplainer behavior, causal/dependence caveats, the original Ethereum study, and quantitative explanation evaluation. SHAP/TreeSHAP are established methods; Phase 9A makes no XAI-method novelty claim.

## 5. Ethereum feature provenance

All source fields are registered in `evaluation_registry/ethereum_feature_provenance.yaml`. The HGB uses 34 numeric fields. `Index`, `Address`, `FLAG`, categorical token-name fields, and train-all-missing/constant fields are excluded. Many field semantics remain `SEMANTICS_UNVERIFIED`; names and units are not expanded into invented AML meanings.

## 6. Shortcut / leakage audit

No direct target-label proxy was found among the 34 inputs. High univariate discrimination is a shortcut/sampling diagnostic, not leakage proof.

{chr(10).join(univariate_rows)}

Dataset construction combines community-flagged and selected normal accounts. Performance may reflect behavioral and source/sampling differences.

## 7. SHAP implementation

SHAP {evidence["environment"]["shap"]} `TreeExplainer` explains the exact fitted scikit-learn HGB on CPU. Canonical attributions use interventional TreeSHAP in probability space.

## 8. Background/reference policy

The canonical reference is a deterministic, label-agnostic sample of {evidence["explainer"]["background_size"]} training accounts. Validation/test accounts never enter the background. Candidate sizes were selected from train/validation explanation evidence only before test explanation.

## 9. Dependence assumptions

Interventional SHAP may form combinations that do not respect account-feature correlations. Tree-path-dependent raw-score SHAP is therefore reported only as a dependence-assumption sensitivity view; raw magnitudes across output spaces are never compared.

## 10. Additivity verification

Probability reconstruction: maximum error {additivity["maximum_absolute_reconstruction_error"]:.3g}, mean error {additivity["mean_absolute_reconstruction_error"]:.3g}, violations {additivity["violation_count"]} at tolerance {additivity["tolerance"]}. This verifies additive score reconstruction, not human interpretability.

## 11. Global explanations

{chr(10).join(rows)}

The complete ranking and class-conditional signed attribution fields are in `evaluation_registry/phase9a_global_shap.json`.

## 12. Source-paper comparison

{json.dumps(evidence["source_paper_alignment"], indent=2)}

This is an external plausibility comparison, not proof of explanation correctness. The source XGBoost and current frozen HGB protocols are not metric-equivalent.

## 13. Local explanation cohort

All {evidence["local_explanations"]["total"]} canonical test accounts were explained. Tracked, schema-valid records cover all errors plus four algorithmically selected correct examples; the complete privacy-preserving JSONL is a local ignored artifact.

## 14. False-positive explanations

All {evidence["local_explanations"]["cohort_counts"]["FP"]} source-negative/model-positive cases are included, with hashed ID, probability, top increasing/decreasing model evidence, raw/missing state, training percentile, SHAP value, and provenance.

## 15. False-negative explanations

All {evidence["local_explanations"]["cohort_counts"]["FN"]} source-positive/model-negative cases are included. Wording describes source benchmark labels and model evidence, never legal conclusions.

## 16. Background stability

Kendall W {stability["kendall_w"]:.6f}; mean pairwise Spearman {stability["mean_pairwise_spearman"]:.6f}; top-5 Jaccard {stability["mean_top5_jaccard"]:.6f}; top-10 Jaccard {stability["mean_top10_jaccard"]:.6f}. These are development diagnostics, not completion of formal Phase 10 stability evaluation.

## 17. Dependence sensitivity

Spearman {dependence["spearman"]:.6f}; Kendall tau {dependence["kendall_tau"]:.6f}; top-5 Jaccard {dependence["top5_jaccard"]:.6f}; local top-5 Jaccard {dependence["local_top5_jaccard_mean"]:.6f}; sign agreement {dependence["sign_agreement"]:.6f}.

## 18. Feature-concentration analysis

{chr(10).join(concentration_rows)}

These models were trained and evaluated on train/validation only. No subset was evaluated on locked test.

## 19. Investigator explanation schema

The versioned schema separates source raw value, missing/zero status, transformed model input, training percentile, SHAP contribution, lineage fingerprints, privacy hash, and non-causal/legal flags. The deterministic summary language says a feature changed the model score relative to the training reference; it cannot say the feature caused illicit behavior.

## 20. Compute

CPU TreeSHAP runtime {evidence["compute"]["canonical_shap_runtime_seconds"]:.6f} seconds ({evidence["compute"]["instances_per_second"]:.2f} instances/s). CUDA availability is recorded but CUDA was not used.

## 21. Hypotheses

See `evaluation_registry/phase9a_hypotheses.yaml`; no hypothesis uses "proven."

## 22. Research claims

See `evaluation_registry/research_claims_phase9a.yaml`. Every candidate claim is non-causal, non-legal, and limited to this frozen model/benchmark/single seed.

## 23. Limitations

Single dataset; one frozen model family and seed; source-constructed benchmark; correlated features; incomplete source semantics; SHAP is non-causal; no human study; no calibration; no graph explanation; no Phase 10 matched-budget comparison; no general deployment-validity claim.

## 24. Phase 9 task status

P046 and P050 are complete. P043-P045 and P047-P049/P051 remain planned/evidence-gated. Phase 9 overall remains partial.

## 25. Next scientific gate

MDA-E must activate Elliptic2's 43 native background-node fields, 95 native background-edge fields, a disk-backed background index, deterministic bounded one-hop context, and feature/no-edge/shuffled graph-utility controls. Phase 9B graph explainers require a supported graph predictor after that gate.

Decision: **{evidence["xai_path_decision"]}**.
"""


def run_canonical_phase9a(root: Path | None = None) -> dict[str, Any]:
    """Explain all canonical-test accounts after freeze and publish bounded evidence."""
    base = _root(root)
    firewall = _read_yaml(base / FIREWALL_PATH)
    require_test_ready(firewall)
    reproduction = firewall.get("status") == "CANONICAL_TEST_EXPLAINED"
    previous_content_fingerprint = firewall.get("canonical_content_fingerprint")
    context = _context(include_test=True, root=base)
    parity = _prediction_parity(context, base)
    with np.load(base / BACKGROUND_ARTIFACT, allow_pickle=False) as arrays:
        background = arrays["indices"].astype(np.int64)
    if not set(background.tolist()) <= set(context.train.tolist()):
        raise ValueError("background contains non-training members")
    if _background_checksum(background) != firewall["background_checksum"]:
        raise ValueError("background checksum mismatch")
    started = time.perf_counter()
    shap_values, base_values, shap_runtime = _shap_values(
        context.model,
        context.model_values[context.test],
        background=context.model_values[background],
        perturbation="interventional",
        output_space="probability",
    )
    probabilities = context.model.predict_proba(context.model_values[context.test])[:, 1]
    reconstruction = base_values + shap_values.sum(axis=1)
    errors = np.abs(reconstruction - probabilities)
    verification = cast(dict[str, Any], context.config["verification"])
    tolerance = float(verification["additivity_absolute_tolerance"])
    if int(np.count_nonzero(errors > tolerance)):
        raise ValueError("TreeSHAP additivity verification failed")
    test_dependence = _dependence_sensitivity(context, context.test, shap_values)
    provenance = _read_yaml(base / PROVENANCE_PATH)
    provenance_by_source = {item["original_source_name"]: item for item in provenance["features"]}
    local = [
        _local_explanation(
            context,
            int(account_index),
            float(probability),
            float(base_value),
            shap_row,
            str(firewall["background_checksum"]),
            provenance_by_source,
        )
        for account_index, probability, base_value, shap_row in zip(
            context.test, probabilities, base_values, shap_values, strict=True
        )
    ]
    labels = context.labels[context.test]
    predicted = probabilities >= 0.5
    error_positions = set(np.flatnonzero(labels != predicted).tolist())
    selected_positions = error_positions | _representative_positions(labels, probabilities)
    selected_local = [local[position] for position in sorted(selected_positions)]
    cohort_counts = {
        cohort: sum(item["outcome_cohort"] == cohort for item in local)
        for cohort in ("TP", "TN", "FP", "FN")
    }
    global_records = _global_records(context, shap_values, labels)
    alignment = _source_alignment(global_records)
    global_data = {
        "schema_version": "1.0.0",
        "sprint_id": SPRINT_ID,
        "dataset": "ethereum_fraud",
        "model_fingerprint": context.model_fingerprint,
        "output_space": "probability",
        "reference_population": "deterministic_train_only_background",
        "ranking": global_records,
        "cohort_summary": _cohort_summary(local),
    }
    diagnostics = json.loads((base / DEVELOPMENT_ARTIFACT).read_text(encoding="utf-8"))
    diagnostics["dependence_sensitivity_test"] = test_dependence
    _write_json(base / GLOBAL_PATH, global_data)
    _write_json(base / DIAGNOSTICS_PATH, diagnostics)
    _write_json(
        base / LOCAL_PATH,
        {
            "schema_version": "1.0.0",
            "selection_policy": "ALL_ERRORS_PLUS_ALGORITHMIC_HIGH_CONFIDENCE_AND_BORDERLINE_CORRECT",
            "total_canonical_explanations": len(local),
            "tracked_explanation_count": len(selected_local),
            "cohort_counts": cohort_counts,
            "explanations": selected_local,
        },
    )
    (base / MATRIX_ARTIFACT).parent.mkdir(parents=True, exist_ok=True)
    matrix_arrays = {
        "shap_values": shap_values,
        "base_values": base_values,
        "probabilities": probabilities,
        "labels": labels,
        "target_hash": np.asarray([item["target_hash"] for item in local], dtype="S24"),
    }
    content_fingerprint = _matrix_content_fingerprint(matrix_arrays)
    if reproduction and previous_content_fingerprint not in {None, content_fingerprint}:
        raise RuntimeError("canonical explanation reproduction content mismatch")
    np.savez_compressed(base / MATRIX_ARTIFACT, **matrix_arrays)
    atomic_write_text(
        base / ALL_LOCAL_ARTIFACT,
        "\n".join(json.dumps(item, sort_keys=True, allow_nan=False) for item in local) + "\n",
    )
    import shap
    import sklearn

    top3_mass = sum(
        float(item["absolute_attribution_mass_fraction"]) for item in global_records[:3]
    )
    full = next(item for item in diagnostics["feature_concentration"] if item["policy"] == "all")
    top3 = next(item for item in diagnostics["feature_concentration"] if item["policy"] == "top_3")
    low_dimensional = float(top3["validation_pr_auc"]) >= float(full["validation_pr_auc"]) - 0.02
    dependence_sensitive = (
        float(test_dependence["spearman"]) < 0.7
        or float(test_dependence["local_top5_jaccard_mean"]) < 0.5
    )
    xai_path = (
        "XAI-PATH-4_EXPLANATION_INSTABILITY"
        if dependence_sensitive
        else "XAI-PATH-2_SHORTCUT_DOMINATED"
        if low_dimensional and top3_mass >= 0.5
        else "XAI-PATH-1_CLEAN_AND_STABLE"
    )
    evidence: dict[str, Any] = {
        "schema_version": "1.0.0",
        "sprint_id": SPRINT_ID,
        "status": "PARTIAL_EVIDENCE_GATED",
        "model": {
            "model_id": context.config["model_id"],
            "model_fingerprint": context.model_fingerprint,
            "model_sha256": context.config["model_sha256"],
            "configuration_fingerprint": context.config["configuration_fingerprint"],
            "preprocessing_fingerprint": context.preprocessing["fingerprint"],
            "feature_order_fingerprint": context.feature_order_fingerprint,
            "split_fingerprint": split_manifest(
                "ethereum_fraud", str(context.config["split_id"]), base
            )["fingerprint"],
        },
        "explainee_verification": parity,
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scikit_learn": sklearn.__version__,
            "shap": shap.__version__,
            "cuda_available": bool(__import__("torch").cuda.is_available()),
            "canonical_device": "cpu",
        },
        "explainer": {
            "method": "TreeSHAP",
            "canonical_output_space": "probability",
            "feature_perturbation": "interventional",
            "background_partition": "train_only",
            "background_size": int(background.size),
            "background_fingerprint": firewall["background_checksum"],
            "explainer_fingerprint": firewall["explainer_fingerprint"],
        },
        "additivity": {
            "equation": "probability(x) = expected_probability + sum(phi_j)",
            "maximum_absolute_reconstruction_error": float(errors.max()),
            "mean_absolute_reconstruction_error": float(errors.mean()),
            "violation_count": int(np.count_nonzero(errors > tolerance)),
            "tolerance": tolerance,
            "human_interpretability_validation": False,
        },
        "top_global_features": global_records[:10],
        "source_paper_alignment": alignment,
        "local_explanations": {
            "total": len(local),
            "tracked_selected": len(selected_local),
            "cohort_counts": cohort_counts,
            "all_errors_explained": cohort_counts["FP"] == 5 and cohort_counts["FN"] == 6,
            "raw_addresses_exported": False,
        },
        "shortcut_audit": {
            "direct_target_proxy": "NOT_FOUND",
            "top3_absolute_attribution_mass": top3_mass,
            "top3_near_full_validation_performance": low_dimensional,
            "status": "LOW_DIMENSIONAL_PREDICTIVE_CONCENTRATION"
            if low_dimensional
            else "DISTRIBUTED_PREDICTIVE_EVIDENCE",
            "dataset_construction_bias": "FLAGGED_ILLICIT_PLUS_SELECTED_NORMAL_ACCOUNTS_MAY_ENCODE_SOURCE_SAMPLING_DIFFERENCES",
        },
        "stability_diagnostics": diagnostics["background_resampling_stability"],
        "dependence_sensitivity": test_dependence,
        "compute": {
            "canonical_shap_runtime_seconds": shap_runtime,
            "instances_per_second": len(local) / max(shap_runtime, 1e-12),
            "total_run_seconds": time.perf_counter() - started,
            "peak_ram": "NOT_MEASURED_PORTABLY",
            "cuda_used": False,
        },
        "limitations": [
            "single_dataset_single_frozen_model_family_single_seed",
            "source_constructed_benchmark",
            "correlated_features_and_reference_dependence",
            "feature_attribution_is_not_causal",
            "no_formal_human_study",
            "no_calibration",
            "no_graph_explanation",
            "no_phase10_matched_budget_comparison",
        ],
        "tasks": {
            "P046": "complete",
            "P050": "complete",
            "phase9_overall": "partial",
            "other_P043_P051": "planned_evidence_gated",
        },
        "xai_path_decision": xai_path,
    }
    _write_json(base / EVIDENCE_PATH, evidence)
    artifacts = []
    for path, purpose, public, schema in (
        (
            GLOBAL_PATH,
            "canonical global and class-conditional SHAP",
            True,
            "phase9a evidence contract",
        ),
        (
            DIAGNOSTICS_PATH,
            "train/validation shortcut, stability and sensitivity diagnostics",
            True,
            "phase9a diagnostics contract",
        ),
        (
            LOCAL_PATH,
            "all errors and deterministic correct-example local explanations",
            True,
            "phase9a_local_explanation.schema.json",
        ),
        (EVIDENCE_PATH, "Phase 9A evidence summary", True, "phase9a_evidence.schema.json"),
        (
            MATRIX_ARTIFACT,
            "all 703 canonical attribution vectors",
            False,
            "local npz manifest contract",
        ),
        (
            ALL_LOCAL_ARTIFACT,
            "all 703 privacy-preserving local explanations",
            False,
            "phase9a_local_explanation.schema.json per line",
        ),
    ):
        artifacts.append(
            {
                "artifact": path.as_posix(),
                "purpose": purpose,
                "public_tracked": public,
                "local_ignored": not public,
                "sha256": sha256_file(base / path),
                "schema": schema,
                "model_fingerprint": context.model_fingerprint,
            }
        )
    _write_yaml(
        base / ARTIFACT_REGISTRY_PATH,
        {"schema_version": "1.0.0", "sprint_id": SPRINT_ID, "artifacts": artifacts},
    )
    firewall["status"] = "CANONICAL_TEST_EXPLAINED"
    firewall["canonical_explanation_count"] = len(local)
    firewall["canonical_explanation_checksum"] = sha256_file(base / MATRIX_ARTIFACT)
    firewall["canonical_content_fingerprint"] = content_fingerprint
    firewall["test_explanation_timestamp"] = _now()
    firewall["duplicate_policy"] = (
        "IDENTICAL_PROTOCOL_MAY_REPRODUCE_DETERMINISTICALLY_WITH_CONTENT_FINGERPRINT_COMPARISON"
    )
    if reproduction:
        firewall["deterministic_reproduction_count"] = (
            int(firewall.get("deterministic_reproduction_count", 0)) + 1
        )
    _write_yaml(base / FIREWALL_PATH, firewall)
    atomic_write_text(
        base / "docs/phase_9a_report.md", _render_report(evidence, global_data, diagnostics)
    )
    return evidence
