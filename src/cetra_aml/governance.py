"""CPU-only Phase 11 recovery and post-hoc governance of frozen predictions."""

from __future__ import annotations

import argparse
import hashlib
import json
import pickle
import platform
import subprocess
import time
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast
from unittest.mock import patch

import numpy as np
import numpy.typing as npt
import sklearn
import yaml
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import sha256_file
from cetra_aml.evaluation.metrics import evaluate_binary

Array = npt.NDArray[Any]
ROOT = Path(__file__).resolve().parents[2]
RECOVERY = "evaluation_registry/ethereum_validation_prediction_recovery.yaml"
AUDIT = "evaluation_registry/phase11_artifact_audit.yaml"
FIREWALL = "evaluation_registry/phase11_calibration_firewall.yaml"
METHODS = ("identity", "platt", "isotonic")
BUDGETS = (0.005, 0.01, 0.02, 0.05, 0.1, 0.2)
COVERAGES = (1.0, 0.95, 0.9, 0.8, 0.7, 0.5)
SCENARIOS = {"LOW_CAPACITY": 0.01, "MEDIUM_CAPACITY": 0.05, "HIGH_CAPACITY": 0.1}
LIMITATIONS = [
    "CROSS_FITTED_CALIBRATION_ON_REUSED_VALIDATION_PARTITION",
    "NO_ORIGINAL_OOF_BASE_MODEL_PREDICTIONS",
    "TASK_SPECIFIC_PROBABILITIES_NOT_INTERCHANGEABLE",
    "MDA_F_SINGLE_SEED_MODEL_PROTOCOL_HELD_OUT_CONFIRMATION",
    "ELLIPTIC2_SEMANTIC_PROVENANCE_UNRESOLVED",
    "P066_LLM_EXECUTION_DEFERRED_TO_PHASES_17_19",
    "PREDICTIVE_CONFIDENCE_NOT_EPISTEMIC_UNCERTAINTY",
    "NO_PROSPECTIVE_PRODUCTION_POPULATION",
    "PREVALENCE_SHIFT_MAY_DEGRADE_CALIBRATION",
    "FINAL_PERFORMANCE_BOOTSTRAP_CONFIDENCE_INTERVALS_REMAIN_PHASE_21",
    "EXPERIMENTAL_SCENARIOS_NOT_INSTITUTIONAL_STAFFING_POLICY",
]


def read(path: str, root: Path = ROOT) -> Any:
    """Read a structured local record."""
    text = (root / path).read_text(encoding="utf-8")
    return json.loads(text) if text.lstrip().startswith(("{", "[")) else yaml.safe_load(text)


def write(path: str, value: Any, root: Path = ROOT) -> None:
    """Write finite, canonical JSON (also valid YAML)."""
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8"
    )


def require(condition: bool, message: str) -> None:
    """Fail closed, including under optimized Python execution."""
    if not condition:
        raise ValueError(message)


def checked(path: str, checksum: str, root: Path = ROOT) -> Path:
    """Resolve an existing artifact only after exact checksum verification."""
    target = root / path
    require(target.is_file(), f"MISSING_ARTIFACT: {path}")
    require(sha256_file(target) == checksum, f"LINEAGE_MISMATCH: {path}")
    return target


def selected_rows(path: Path, key: str, indices: Array) -> Array:
    """Decode only requested NPY rows from a prepared NPZ, preserving row order.

    Compressed bytes may be traversed by ZIP seeking; nonselected feature rows
    are never materialized as arrays or used in statistics.
    """
    with zipfile.ZipFile(path) as archive, archive.open(key + ".npy") as stream:
        version = np.lib.format.read_magic(stream)  # type: ignore[no-untyped-call]
        require(version == (1, 0), "unsupported NPY header")
        shape, fortran, dtype = np.lib.format.read_array_header_1_0(stream)  # type: ignore[no-untyped-call]
        require(not fortran and not dtype.hasobject, "unsafe array layout")
        offset = stream.tell()
        width = int(np.prod(shape[1:])) * dtype.itemsize
        result = np.empty((len(indices), *shape[1:]), dtype=dtype)
        for position in np.argsort(indices):
            row = int(indices[position])
            require(0 <= row < shape[0], "row outside source")
            stream.seek(offset + row * width)
            result[position] = np.frombuffer(stream.read(width), dtype=dtype).reshape(shape[1:])
    return result


def reconstruct(train: Array, historical: dict[str, Any]) -> tuple[Array, Array, Array]:
    """Reconstruct the historical float64 state; exact historical hashes decide."""
    values = train.astype(np.float64, copy=False)
    finite = np.isfinite(values)
    counts = finite.sum(0)
    mean = np.divide(
        np.where(finite, values, 0.0).sum(0),
        counts,
        out=np.zeros(values.shape[1], dtype=np.float64),
        where=counts > 0,
    )
    centered = np.where(finite, values - mean, 0.0)
    variance = np.divide(
        (centered * centered).sum(0),
        counts,
        out=np.zeros(values.shape[1], dtype=np.float64),
        where=counts > 0,
    )
    scale = np.sqrt(variance)
    mask = np.asarray(historical["available_feature_mask"], dtype=bool)
    require(
        np.array_equal(mask, (counts > 0) & (scale > 0)),
        "ETHEREUM_PREPROCESSING_FEATURE_ORDER_MISMATCH",
    )
    verify_state(mean, scale, historical)
    return mean, scale, mask


def verify_state(mean: Array, scale: Array, historical: dict[str, Any]) -> None:
    """Reject rounded float32 or otherwise nonidentical preprocessing arrays."""
    require(mean.dtype == np.float64 and scale.dtype == np.float64, "preprocessing dtype mismatch")
    for key, values in (("mean", mean), ("scale", scale)):
        actual = stable_sha256(values.tolist())
        require(
            actual == historical[key + "_checksum"],
            f"ETHEREUM_PREPROCESSING_RECONSTRUCTION_CHECKSUM_MISMATCH: {key} expected={historical[key + '_checksum']} actual={actual}",
        )


def recover(root: Path = ROOT) -> dict[str, Any]:
    """Recover validation scores after train-state checksum parity, never fit HGB."""
    started = time.perf_counter()
    if (root / RECOVERY).exists():
        previous = read(RECOVERY, root)
        for artifact in previous["artifacts"].values():
            checked(artifact["path"], artifact["sha256"], root)
        require(previous["status"] == "PASSED", "incomplete recovery")
        return cast(dict[str, Any], previous)
    config = read("configs/models/phase9a/canonical.yaml", root)
    trial = next(
        t
        for t in read("evaluation_registry/mda_d_development_trials.yaml", root)["trials"]
        if t["configuration_fingerprint"] == config["configuration_fingerprint"]
    )
    model_path = checked(trial["checkpoint_artifact"], trial["checkpoint_checksum"], root)
    require(config["model_sha256"] == trial["checkpoint_checksum"], "model config mismatch")
    manifest = read("data/prepared/ethereum_fraud/manifest.json", root)
    require(manifest["fingerprint"] == trial["dataset_fingerprint"], "dataset mismatch")
    data_path = checked(manifest["artifact"], trial["prepared_checksum"], root)
    split = read(f"data_registry/split_indices/ethereum_fraud/{trial['split_id']}.json", root)
    require(
        split["immutable"] and split["fingerprint"] == trial["split_fingerprint"], "split mismatch"
    )
    split_path = checked(split["indices_artifact"], split["indices_sha256"], root)
    provenance = read("evaluation_registry/ethereum_feature_provenance.yaml", root)
    names = [f["original_source_name"] for f in provenance["features"] if f["used_by_hgb"]]
    require(
        len(names) == 34 and stable_sha256(names) == provenance["feature_order_fingerprint"],
        "ETHEREUM_PREPROCESSING_FEATURE_ORDER_MISMATCH",
    )
    historical = trial["preprocessing"]
    require(
        historical["fingerprint"] == config["preprocessing_fingerprint"],
        "preprocessing lineage mismatch",
    )
    require(
        stable_sha256({k: v for k, v in historical.items() if k != "fingerprint"})
        == historical["fingerprint"],
        "preprocessing record mismatch",
    )
    with np.load(split_path, allow_pickle=False) as partition:
        train = partition["train"].copy()
    require(len(train) == split["counts"]["train"]["rows"], "train count mismatch")
    mean, scale, mask = reconstruct(selected_rows(data_path, "numeric_features", train), historical)
    output = root / "artifacts/phase11"
    output.mkdir(parents=True, exist_ok=True)
    state_path = output / "ethereum-historical-preprocessing.npz"
    np.savez_compressed(state_path, mean=mean, scale=scale, feature_selected=mask)
    # No validation features, labels, or probabilities are touched above this gate.
    with np.load(split_path, allow_pickle=False) as partition:
        validation = partition["validation"].copy()
    require(not np.intersect1d(train, validation).size, "train validation overlap")
    values = selected_rows(data_path, "numeric_features", validation)
    labels = selected_rows(data_path, "label", validation).astype(np.int64)
    ids = selected_rows(data_path, "address", validation)
    safe_ids = np.asarray(
        [hashlib.sha256(b"CETRA_P9A_PUBLIC_V1:" + bytes(i).lower()).hexdigest()[:24] for i in ids]
    )
    require(
        len(validation) == 699 and len(set(safe_ids.tolist())) == 699,
        "validation ID count mismatch",
    )
    require(set(labels.tolist()) == {0, 1}, "unknown validation labels")
    transformed = (
        (np.where(np.isfinite(values), values, mean)[:, mask] - mean[mask]) / scale[mask]
    ).astype(np.float32)
    with patch.object(
        HistGradientBoostingClassifier, "fit", side_effect=AssertionError("model fitting forbidden")
    ):
        model = pickle.loads(model_path.read_bytes())
        require(
            type(model) is HistGradientBoostingClassifier and model.n_features_in_ == len(names),
            "model class/order mismatch",
        )
        require(
            all(model.get_params()[k] == v for k, v in trial["candidate_configuration"].items()),
            "configuration mismatch",
        )
        probabilities = np.asarray(model.predict_proba(transformed)[:, 1], dtype=np.float64)
    require(
        bool(
            np.isfinite(probabilities).all() and ((probabilities >= 0) & (probabilities <= 1)).all()
        ),
        "invalid predictions",
    )
    metrics = evaluate_binary(
        labels,
        probabilities,
        threshold=0.5,
        score_kind="illicit_probability_uncalibrated",
        inference_seconds=0.0,
    )
    keys = (
        "illicit_pr_auc",
        "roc_auc",
        "precision",
        "recall",
        "illicit_f1",
        "mcc",
        "balanced_accuracy",
    )
    original = trial["validation_metrics"]
    delta = max(abs(metrics[k] - original[k]) for k in keys)
    require(
        delta <= 1e-12
        and metrics["confusion_matrix"] == original["confusion_matrix"]
        and metrics["positive_prediction_count"] == original["positive_prediction_count"],
        "ETHEREUM_VALIDATION_RECONSTRUCTION_METRIC_MISMATCH",
    )
    prediction_path = output / "ethereum-validation.npz"
    np.savez_compressed(
        prediction_path,
        case_id_hash=safe_ids,
        label=labels,
        probability=probabilities,
        prediction=probabilities >= 0.5,
    )
    evidence = {
        "schema_version": "1.0.0",
        "status": "PASSED",
        "model_id": config["model_id"],
        "model_fingerprint": trial["checkpoint_checksum"],
        "configuration_fingerprint": config["configuration_fingerprint"],
        "dataset_fingerprint": trial["dataset_fingerprint"],
        "split_fingerprint": trial["split_fingerprint"],
        "feature_order_fingerprint": provenance["feature_order_fingerprint"],
        "feature_order": names,
        "preprocessing_fingerprint": historical["fingerprint"],
        "dtype": "float64",
        "expected_mean_checksum": historical["mean_checksum"],
        "mean_checksum": stable_sha256(mean.tolist()),
        "expected_scale_checksum": historical["scale_checksum"],
        "scale_checksum": stable_sha256(scale.tolist()),
        "checksum_parity": True,
        "historical_metrics": {
            k: original[k] for k in (*keys, "confusion_matrix", "positive_prediction_count")
        },
        "recovered_metrics": {
            k: metrics[k] for k in (*keys, "confusion_matrix", "positive_prediction_count")
        },
        "maximum_metric_delta": delta,
        "id_checksum": stable_sha256(safe_ids.tolist()),
        "label_checksum": stable_sha256(labels.tolist()),
        "score_checksum": stable_sha256(probabilities.tolist()),
        "train_id_checksum": stable_sha256(
            [
                hashlib.sha256(bytes(i)).hexdigest()
                for i in selected_rows(data_path, "address", train)
            ]
        ),
        "recovery_type": "CHECKSUM_GATED_HISTORICAL_ARTIFACT_RECONSTRUCTION",
        "recovery_occurred_after_mda_d": True,
        "model_reselected": False,
        "test_data_used_for_recovery": False,
        "preprocessor_refitted_from_new_policy": False,
        "prediction_recovery_type": "RECOVERED_FROM_FROZEN_MODEL_AND_CHECKSUM_MATCHED_PREPROCESSING",
        "nonauthoritative_preprocessing": {
            "path": manifest["preprocessing"]["artifact"],
            "status": "CHECKSUM_MISMATCH_NOT_USED_FOR_MDA_D",
        },
        "validation_statistics_used": False,
        "test_statistics_used": False,
        "model_fit_calls": 0,
        "preprocessor_fit_calls": 0,
        "test_inference_calls": 0,
        "historical_preprocessing_state_reconstructed": True,
        "model_retrained": False,
        "device": "cpu",
        "device_reason": "CLASSICAL_FROZEN_INFERENCE",
        "recovery_timestamp": datetime.now(UTC).isoformat(),
        "elapsed_seconds": time.perf_counter() - started,
        "artifacts": {
            "preprocessing": {
                "path": state_path.relative_to(root).as_posix(),
                "sha256": sha256_file(state_path),
            },
            "predictions": {
                "path": prediction_path.relative_to(root).as_posix(),
                "sha256": sha256_file(prediction_path),
            },
        },
    }
    write(RECOVERY, evidence, root)
    return evidence


def scores(artifact: dict[str, Any], root: Path = ROOT) -> tuple[Array, Array, Array]:
    """Read aligned, checksum-verified scores; reject unknown labels and unsafe IDs."""
    path = checked(artifact["path"], artifact["sha256"], root)
    with np.load(path, allow_pickle=False) as values:
        key = next(
            k for k in ("case_id_hash", "component_hash", "identifier_hash") if k in values.files
        )
        ids = values[key].astype(str)
        labels = values["label"].copy()
        probability = values["probability"].astype(np.float64)
    require(
        labels.ndim == probability.ndim == ids.ndim == 1
        and len(labels) == len(ids) == len(probability),
        "score alignment mismatch",
    )
    require(len(labels) > 0 and set(labels.tolist()) == {0, 1}, "unknown/single-class labels")
    require(
        bool(np.isfinite(probability).all() and ((probability >= 0) & (probability <= 1)).all()),
        "invalid probability",
    )
    require(len(set(ids.tolist())) == len(ids), "duplicate IDs")
    require(
        all(len(i) in (16, 24, 64) and all(c in "0123456789abcdef" for c in i) for i in ids),
        "unsafe IDs",
    )
    return ids, labels.astype(np.int64), probability


def audit(root: Path = ROOT) -> dict[str, Any]:
    """Audit score lineage without calibration or new predictive inference."""
    recovery = recover(root)
    eligibility = read("evaluation_registry/phase11_model_eligibility.yaml", root)["models"]
    f = read("evaluation_registry/mda_f_frozen_configs.yaml", root)
    ethereum = next(
        r
        for r in read("evaluation_registry/mda_d_evidence.json", root)["results"]
        if "90983d5261aa" in r["configuration_fingerprint"]
    )
    models = [
        {
            "key": "ethereum_hgb",
            "dataset": "ethereum_fraud",
            "target_unit": "account_address",
            "model_id": recovery["model_id"],
            "model_fingerprint": recovery["model_fingerprint"],
            "split_fingerprint": recovery["split_fingerprint"],
            "validation": recovery["artifacts"]["predictions"],
            "test": {
                "path": ethereum["artifacts"]["predictions"],
                "sha256": ethereum["artifacts"]["prediction_checksum"],
            },
        }
    ]
    for candidate, key in zip(
        f["candidates"],
        ("elliptic2_feature_hgb", "elliptic2_topology_free_native_context"),
        strict=True,
    ):
        cid = candidate["candidate_id"]
        val = next(v for v in f["validation_prediction_artifacts"] if v["candidate_id"] == cid)
        test = read(f"evaluation_registry/mda_f_{cid.lower()}_canonical_result.json", root)
        require(
            val["model_fingerprint"]
            == candidate["artifact"]["sha256"]
            == test["model_fingerprint"],
            "base model fingerprint mismatch",
        )
        require(
            val["partition"] == "validation"
            and val["appropriate_for_calibration_fitting"]
            and not val["in_sample"],
            "calibration fit lineage mismatch",
        )
        require(val["split_fingerprint"] == test["split_fingerprint"], "split lineage mismatch")
        checked(candidate["artifact"]["path"], candidate["artifact"]["sha256"], root)
        models.append(
            {
                "key": key,
                "dataset": "elliptic2",
                "target_unit": "connected_component_subgraph",
                "model_id": candidate["configuration_id"],
                "model_fingerprint": test["model_fingerprint"],
                "split_fingerprint": test["split_fingerprint"],
                "validation": val,
                "test": test["prediction_artifact"],
            }
        )
    for model in models:
        require(eligibility[model["key"]]["status"] == "ELIGIBLE", "ineligible model")
        groups = []
        for partition in ("validation", "test"):
            ids, labels, _ = scores(model[partition], root)
            groups.append(set(ids.tolist()))
            model[partition] = {
                **model[partition],
                "partition": partition,
                "rows": len(ids),
                "id_checksum": stable_sha256(ids.tolist()),
                "label_checksum": stable_sha256(labels.tolist()),
            }
        require(not groups[0].intersection(groups[1]), "validation test overlap")
    for partition in ("validation", "test"):
        a, b = (scores(m[partition], root) for m in models[1:])
        require(
            np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]),
            "Elliptic2 comparator alignment mismatch",
        )
    # Verify Ethereum ID lineage across the two historical hashing conventions.
    split = read(
        "data_registry/split_indices/ethereum_fraud/ethereum_fraud_stratified_address_v1.json", root
    )
    prepared = read("data/prepared/ethereum_fraud/manifest.json", root)
    source = checked(prepared["artifact"], prepared["artifact_sha256"], root)
    with np.load(
        checked(split["indices_artifact"], split["indices_sha256"], root), allow_pickle=False
    ) as indices:
        val_indices, test_indices = indices["validation"], indices["test"]
    require(not np.intersect1d(val_indices, test_indices).size, "Ethereum partition overlap")
    raw_ids = selected_rows(source, "address", test_indices)
    legacy_ids = np.asarray([hashlib.sha256(str(i).encode()).hexdigest()[:16] for i in raw_ids])
    require(
        np.array_equal(legacy_ids, scores(models[0]["test"], root)[0]),
        "Ethereum canonical ID alignment mismatch",
    )
    explanation_ids = [
        hashlib.sha256(b"CETRA_P9A_PUBLIC_V1:" + bytes(i).lower()).hexdigest()[:24] for i in raw_ids
    ]
    models[0]["test"]["phase9a_id_crosswalk"] = dict(
        zip(legacy_ids.tolist(), explanation_ids, strict=True)
    )
    result = {
        "schema_version": "1.0.0",
        "status": "ARTIFACT_AUDIT_PASSED",
        "models": models,
        "exclusions": {
            "elliptic_feature_hgb": "HISTORICAL_EVIDENCE_PROTOCOL_REVIEW_REQUIRED_NOT_CANONICAL",
            "amlsim_models": "SYNTHETIC_ONLY_NOT_CANONICAL",
        },
        "recovery_evidence": RECOVERY,
        "fit_partition": "validation",
        "test_role": "SAVED_SCORE_ASSESSMENT_ONLY",
    }
    if (root / AUDIT).exists():
        require(read(AUDIT, root) == result, "artifact audit changed")
    else:
        write(AUDIT, result, root)
    return result


def logit(probability: Array) -> Array:
    """Use clipped probability logits consistently; epsilon is preregistered."""
    p = np.clip(probability, 1e-12, 1 - 1e-12)
    return np.asarray(np.log(p / (1 - p)), dtype=np.float64)


def fit_map(method: str, probability: Array, labels: Array, *, partition: str) -> dict[str, Any]:
    """Fit a standard calibrator only on explicitly tagged validation observations."""
    require(partition == "validation", "calibrator fitting requires validation")
    require(method in METHODS and set(labels.tolist()) == {0, 1}, "invalid calibration fit")
    result: dict[str, Any] = {
        "method": method,
        "fit_partition": partition,
        "fit_rows": len(labels),
        "positive_count": int(labels.sum()),
        "unique_scores": len(np.unique(probability)),
        "input_space": "logit(clip(probability,1e-12,1-1e-12))"
        if method == "platt"
        else "probability",
        "provenance": "IDENTITY_BASELINE" if method == "identity" else "STANDARD_CALIBRATION",
    }
    if method == "platt":
        model = LogisticRegression(C=1e6, solver="lbfgs", max_iter=1000, tol=1e-10)
        model.fit(logit(probability).reshape(-1, 1), labels)
        result.update(coefficient=float(model.coef_[0, 0]), intercept=float(model.intercept_[0]))
        result["diagnostic_warning"] = (
            "UNEXPECTED_SIGN_OR_EXTREME_COEFFICIENT"
            if result["coefficient"] <= 0 or abs(result["coefficient"]) > 100
            else None
        )
        require(result["coefficient"] > 0, "nonmonotone Platt mapping requires protocol review")
    elif method == "isotonic":
        iso = IsotonicRegression(y_min=0, y_max=1, out_of_bounds="clip").fit(probability, labels)
        result.update(
            x=iso.X_thresholds_.tolist(), y=iso.y_thresholds_.tolist(), steps=len(iso.X_thresholds_)
        )
    return result


def apply_map(mapping: dict[str, Any], probability: Array) -> Array:
    """Transform frozen scores without invoking any base model."""
    if mapping["method"] == "platt":
        z = mapping["coefficient"] * logit(probability) + mapping["intercept"]
        return np.asarray(1 / (1 + np.exp(-np.clip(z, -700, 700))), dtype=np.float64)
    if mapping["method"] == "isotonic":
        return np.asarray(np.interp(probability, mapping["x"], mapping["y"]), dtype=np.float64)
    return probability.copy()


def reliability(labels: Array, probability: Array, bins: int, kind: str) -> list[dict[str, Any]]:
    """Summarize fixed-width or quantile bins with descriptive 95% Wilson intervals."""
    edges = (
        np.linspace(0, 1, bins + 1)
        if kind == "equal_width"
        else np.unique(np.quantile(probability, np.linspace(0, 1, bins + 1)))
    )
    assignment = np.searchsorted(edges[1:-1], probability, side="right")
    records = []
    for index in range(max(1, len(edges) - 1)):
        selected = assignment == index
        n = int(selected.sum())
        row: dict[str, Any] = {
            "bin": index,
            "count": n,
            "mean_probability": None,
            "observed_fraction": None,
            "wilson95": None,
            "absolute_gap": None,
        }
        if n:
            fraction = float(labels[selected].mean())
            mean = float(probability[selected].mean())
            z = 1.959963984540054
            center = (fraction + z * z / (2 * n)) / (1 + z * z / n)
            radius = (
                z * np.sqrt(fraction * (1 - fraction) / n + z * z / (4 * n * n)) / (1 + z * z / n)
            )
            row.update(
                mean_probability=mean,
                observed_fraction=fraction,
                wilson95=[max(0.0, float(center - radius)), min(1.0, float(center + radius))],
                absolute_gap=abs(mean - fraction),
            )
        records.append(row)
    return records


def metrics(labels: Array, probability: Array) -> dict[str, Any]:
    """Compute descriptive probability quality and ranking, with fixed binning."""
    curves = {k: reliability(labels, probability, 10, k) for k in ("equal_width", "equal_mass")}
    quality = {
        k: sum(r["count"] * (r["absolute_gap"] or 0) for r in rows) / len(labels)
        for k, rows in curves.items()
    }
    diagnostic = LogisticRegression(C=1e6, max_iter=1000, tol=1e-10).fit(
        logit(probability).reshape(-1, 1), labels
    )
    return {
        "brier": float(brier_score_loss(labels, probability)),
        "log_loss": float(log_loss(labels, np.clip(probability, 1e-12, 1 - 1e-12), labels=[0, 1])),
        "ece": quality["equal_width"],
        "adaptive_ece": quality["equal_mass"],
        "mce": max(r["absolute_gap"] or 0 for r in curves["equal_width"]),
        "slope": float(diagnostic.coef_[0, 0]),
        "intercept": float(diagnostic.intercept_[0]),
        "pr_auc": float(average_precision_score(labels, probability)),
        "roc_auc": float(roc_auc_score(labels, probability)),
    }


def crossfit(probability: Array, labels: Array) -> tuple[dict[str, Any], dict[str, Array]]:
    """Generate out-of-calibrator-fit probabilities and validation-only selection."""
    require(min(np.bincount(labels)) >= 5, "insufficient support for five folds")
    output = {method: np.zeros(len(labels), dtype=np.float64) for method in METHODS}
    folds = []
    fold_brier: dict[str, list[float]] = {method: [] for method in METHODS}
    for train, held in StratifiedKFold(n_splits=5, shuffle=True, random_state=42).split(
        probability, labels
    ):
        folds.append({"fit_indices": train.tolist(), "held_indices": held.tolist()})
        for method in METHODS:
            mapping = fit_map(method, probability[train], labels[train], partition="validation")
            output[method][held] = apply_map(mapping, probability[held])
            fold_brier[method].append(float(brier_score_loss(labels[held], output[method][held])))
    results = {
        method: {
            **metrics(labels, output[method]),
            "mean_fold_brier": float(np.mean(fold_brier[method])),
            "fold_brier": fold_brier[method],
        }
        for method in METHODS
    }
    selected = min(
        METHODS,
        key=lambda m: (
            results[m]["mean_fold_brier"],
            results[m]["log_loss"],
            results[m]["ece"],
            abs(results[m]["slope"] - 1) + abs(results[m]["intercept"]),
            METHODS.index(m),
        ),
    )
    return {"methods": results, "selected": selected, "folds": folds}, output


def confidence(probability: Array) -> Array:
    """Predictive confidence, not Bayesian epistemic uncertainty."""
    return np.maximum(probability, 1 - probability)


def thresholds(probability: Array) -> dict[str, Any]:
    """Derive coverage and inclusive capacity thresholds from validation only."""
    return {
        "confidence": {
            str(c): float(np.quantile(confidence(probability), 1 - c, method="lower"))
            for c in COVERAGES
        },
        "capacity": {
            str(b): float(np.sort(probability)[-max(1, int(np.ceil(b * len(probability))))])
            for b in BUDGETS
        },
    }


def calibrate(root: Path = ROOT) -> dict[str, Any]:
    """Crossfit, select, and freeze all preregistered mappings before assessment."""
    audited = audit(root)
    if (root / FIREWALL).exists():
        frozen = read(FIREWALL, root)
        require(frozen["audit_fingerprint"] == stable_sha256(audited), "frozen audit mismatch")
        return cast(dict[str, Any], frozen)
    protocol = {
        "schema_version": "1.0.0",
        "methods": list(METHODS),
        "folds": 5,
        "seed": 42,
        "selection": [
            "mean_fold_brier",
            "log_loss",
            "ece",
            "slope_intercept_quality",
            "simplicity",
        ],
        "epsilon": 1e-12,
        "platt_C": 1e6,
        "coverage_grid": list(COVERAGES),
        "budgets": list(BUDGETS),
        "scenarios": SCENARIOS,
        "bin_counts": [5, 10, 15],
        "interval": "WILSON_95_DESCRIPTIVE",
        "test_comparators_preregistered": list(METHODS),
        "materiality_floor": "NONE",
        "policy_threshold_source": "SELECTED_CROSS_FITTED_VALIDATION_PROBABILITIES",
        "capacity_ties": "INCLUDE_ALL_AT_THRESHOLD_REPORT_OVERRUN",
        "ranking_ties": "LEXICOGRAPHIC_HASH",
        "limitations": LIMITATIONS,
    }
    protocol_path = "evaluation_registry/phase11_protocol.yaml"
    if (root / protocol_path).exists():
        require(read(protocol_path, root) == protocol, "preregistered protocol changed")
    else:
        write(protocol_path, protocol, root)
    started = time.perf_counter()
    frozen = {
        "schema_version": "1.0.0",
        "status": "CALIBRATION_TEST_READY",
        "audit_fingerprint": stable_sha256(audited),
        "protocol_fingerprint": stable_sha256(protocol),
        "models": {},
        "test_score_transformed_before_freeze": False,
        "test_calibration_assessment_count": 0,
        "invalidations": [],
        "models_retrained": 0,
    }
    for model in audited["models"]:
        _ids, labels, probability = scores(model["validation"], root)
        cv, outputs = crossfit(probability, labels)
        fold_path = f"artifacts/phase11/{model['key']}-crossfit.json"
        write(fold_path, cv.pop("folds"), root)
        maps = {
            method: fit_map(method, probability, labels, partition="validation")
            for method in METHODS
        }
        for mapping in maps.values():
            mapping.update(
                base_model_fingerprint=model["model_fingerprint"],
                validation_checksum=model["validation"]["sha256"],
                software_version=sklearn.__version__,
            )
        frozen["models"][model["key"]] = {
            "model_fingerprint": model["model_fingerprint"],
            "validation_checksum": model["validation"]["sha256"],
            "test_checksum": model["test"]["sha256"],
            "selected": cv["selected"],
            "validation_crossfit": cv,
            "folds_artifact": {"path": fold_path, "sha256": sha256_file(root / fold_path)},
            "mappings": maps,
            "thresholds": thresholds(outputs[cv["selected"]]),
            "calibrator_fingerprint": stable_sha256(maps[cv["selected"]]),
            "freeze_timestamp": datetime.now(UTC).isoformat(),
            "fit_partition": "validation",
            "test_assessment_count": 0,
        }
    frozen["elapsed_seconds"] = time.perf_counter() - started
    frozen["freeze_timestamp"] = datetime.now(UTC).isoformat()
    frozen["frozen_payload_fingerprint"] = stable_sha256(frozen["models"])
    write(FIREWALL, frozen, root)
    return cast(dict[str, Any], frozen)


def capacity(labels: Array, selected: Array, budget: float) -> dict[str, Any]:
    """Count review burden and capture; null denotes undefined efficiency."""
    n = len(labels)
    alerts = int(selected.sum())
    positives = int(labels.sum())
    tp = int(labels[selected].sum())
    recall = tp / positives if positives else 0.0
    precision = tp / alerts if alerts else 0.0
    return {
        "total_candidates": n,
        "review_capacity": int(np.ceil(budget * n)),
        "budget": budget,
        "alerts": alerts,
        "alert_fraction": alerts / n,
        "tp": tp,
        "fp": alerts - tp,
        "positives_missed": positives - tp,
        "precision": precision,
        "recall": recall,
        "positive_capture": recall,
        "f1": 2 * tp / (alerts + positives) if alerts + positives else 0.0,
        "reviews_per_tp": alerts / tp if tp else None,
        "recall_per_100_alerts": 100 * recall / alerts if alerts else None,
        "random_expected_tp_at_budget": budget * positives,
        "capture_lift_at_budget": recall / budget,
        "random_expected_tp_at_actual_alerts": alerts / n * positives,
        "lift_at_actual_alerts": recall / (alerts / n) if alerts else None,
        "capacity_overrun": max(0, alerts - int(np.ceil(budget * n))),
        "review_efficiency": precision,
    }


def abstention(labels: Array, probability: Array, threshold: float) -> dict[str, Any]:
    """Retain every case in accounting, including suspicious abstentions."""
    keep = confidence(probability) >= threshold
    y, p = labels[keep], probability[keep]
    tp = int(((p >= 0.5) & (y == 1)).sum())
    predicted = int((p >= 0.5).sum())
    positives = int(y.sum())
    return {
        "confidence_threshold": threshold,
        "coverage": float(keep.mean()),
        "retained_count": int(keep.sum()),
        "abstained_count": int((~keep).sum()),
        "abstained_positives": int(labels[~keep].sum()),
        "abstained_negatives": int(((labels == 0) & ~keep).sum()),
        "positive_retention": positives / int(labels.sum()),
        "negative_retention": int((y == 0).sum()) / int((labels == 0).sum()),
        "positive_abstention_rate": int(labels[~keep].sum()) / int(labels.sum()),
        "overall_positive_capture": tp / int(labels.sum()),
        "retained_brier": float(np.mean((p - y) ** 2)) if len(y) else None,
        "precision": tp / predicted if predicted else 0.0,
        "recall": tp / positives if positives else 0.0,
        "f1": 2 * tp / (predicted + positives) if predicted + positives else 0.0,
        "error_rate": float(np.mean((p >= 0.5) != y)) if len(y) else None,
        "review_burden": int((~keep).sum()),
        "abstention_route": "MANUAL_REVIEW",
    }


def rank_order(ids: Array, probability: Array) -> Array:
    """Rank descending with deterministic hashed-ID tie breaking."""
    return cast(Array, np.lexsort((ids, -probability)))


def govern(
    case_id: str,
    base: float,
    probability: float,
    policy: dict[str, Any],
    rank: int,
    explanation: str | None = None,
) -> dict[str, Any]:
    """Return a deterministic case package; no external service is invoked."""
    conf = max(probability, 1 - probability)
    abstain = conf < policy["confidence_threshold"]
    alert = probability >= policy["threshold"]
    tier = (
        "TIER_B_REVIEW"
        if alert and abstain
        else "TIER_A_PRIORITY_REVIEW"
        if alert
        else "TIER_C_LOW_CONFIDENCE_REVIEW"
        if abstain
        else "TIER_D_DEPRIORITIZED"
    )
    reasons = (["HIGH_RISK"] if alert else []) + (
        ["LOW_CONFIDENCE", "ABSTENTION"] if abstain else []
    )
    p = min(1 - 1e-12, max(1e-12, probability))
    return {
        "schema_version": "1.0.0",
        "case_id_hash": case_id,
        "dataset": policy["dataset"],
        "target_unit": policy["target_unit"],
        "model_id": policy["model_id"],
        "model_fingerprint": policy["model_fingerprint"],
        "base_score": base,
        "calibrated_probability": probability,
        "confidence": conf,
        "normalized_entropy": float(-(p * np.log(p) + (1 - p) * np.log(1 - p)) / np.log(2)),
        "abstain": abstain,
        "alert": alert,
        "alert_tier": tier,
        "capacity_rank": rank,
        "alert_budget_status": "FLAGGED_FOR_REVIEW" if alert else "BELOW_FROZEN_THRESHOLD",
        "escalation_required": bool(reasons),
        "reasons": reasons,
        "future_route": "INVESTIGATOR_OR_GROUNDED_LLM",
        "llm_executed": False,
        "explanation_reference": explanation,
        "explanation_status": "AVAILABLE" if explanation else "UNAVAILABLE_SEMANTICS_LIMITED",
        "policy_fingerprint": policy["config_checksum"],
        "legal_conclusion": False,
    }


def assess(root: Path = ROOT) -> dict[str, Any]:
    """Assess preregistered frozen mappings on saved scores exactly once."""
    require((root / FIREWALL).exists(), "test transformation rejected before freeze")
    frozen = read(FIREWALL, root)
    if frozen["status"] == "ASSESSED":
        evidence = read("evaluation_registry/phase11_evidence.json", root)
        for artifact in evidence["artifacts"]:
            checked(artifact["path"], artifact["sha256"], root)
        return cast(dict[str, Any], evidence)
    require(
        frozen["status"] == "CALIBRATION_TEST_READY",
        "assessment reservation already used or interrupted",
    )
    require(
        stable_sha256(frozen["models"]) == frozen["frozen_payload_fingerprint"],
        "frozen payload altered",
    )
    audited = audit(root)
    require(stable_sha256(audited) == frozen["audit_fingerprint"], "assessment audit mismatch")
    require(
        stable_sha256(read("evaluation_registry/phase11_protocol.yaml", root))
        == frozen["protocol_fingerprint"],
        "protocol changed",
    )
    frozen["status"] = "ASSESSMENT_RESERVED"
    write(FIREWALL, frozen, root)
    started = time.perf_counter()
    tables: dict[str, Any] = {
        name: {"schema_version": "1.0.0", "models": {}}
        for name in (
            "calibration_results",
            "reliability",
            "abstention",
            "alert_capacity",
            "governance_policies",
        )
    }
    local_artifacts = []
    for model in audited["models"]:
        key = model["key"]
        state = frozen["models"][key]
        ids, labels, probability = scores(model["test"], root)
        selected = state["selected"]
        mapped = {m: apply_map(state["mappings"][m], probability) for m in METHODS}
        calibrated = mapped[selected]
        tables["calibration_results"]["models"][key] = {
            "selected": selected,
            "test_prevalence": float(labels.mean()),
            "validation": state["validation_crossfit"]["methods"],
            "test": {m: metrics(labels, mapped[m]) for m in METHODS},
        }
        tables["reliability"]["models"][key] = {
            m: {
                f"{kind}_{bins}": reliability(labels, mapped[m], bins, kind)
                for kind in ("equal_width", "equal_mass")
                for bins in (5, 10, 15)
            }
            for m in METHODS
        }
        tables["reliability"]["models"][key]["histograms"] = {
            m: {
                str(label): np.histogram(mapped[m][labels == label], bins=np.linspace(0, 1, 11))[
                    0
                ].tolist()
                for label in (0, 1)
            }
            for m in METHODS
        }
        tables["abstention"]["models"][key] = {
            str(c): {
                "coverage_target": c,
                **abstention(labels, calibrated, state["thresholds"]["confidence"][str(c)]),
            }
            for c in COVERAGES
        }
        by_threshold = [
            {
                "threshold": state["thresholds"]["capacity"][str(b)],
                **capacity(labels, calibrated >= state["thresholds"]["capacity"][str(b)], b),
            }
            for b in BUDGETS
        ]
        order = rank_order(ids, calibrated)
        ranks = np.empty(len(ids), dtype=np.int64)
        ranks[order] = np.arange(1, len(ids) + 1)
        by_rank = []
        for b in BUDGETS:
            mask = np.zeros(len(ids), dtype=bool)
            k = max(1, int(np.ceil(b * len(ids))))
            mask[order[:k]] = True
            by_rank.append({"k": k, **capacity(labels, mask, b)})
        policies = []
        packages = []
        combined = []
        for scenario, b in SCENARIOS.items():
            policy = {
                "schema_version": "1.0.0",
                "version": "phase11-v1",
                "dataset": model["dataset"],
                "target_unit": model["target_unit"],
                "model_id": model["model_id"],
                "model_fingerprint": model["model_fingerprint"],
                "calibrator_fingerprint": state["calibrator_fingerprint"],
                "scenario": scenario,
                "budget": b,
                "threshold": state["thresholds"]["capacity"][str(b)],
                "confidence_rule": "max(p,1-p) < c",
                "confidence_threshold": state["thresholds"]["confidence"]["0.9"],
                "selection_partition": "validation",
                "experimental_not_staffing_recommendation": True,
            }
            policy["config_checksum"] = stable_sha256(policy)
            policies.append(policy)
            crosswalk = model["test"].get("phase9a_id_crosswalk", {})
            explanation_ids = (
                {
                    e["target_hash"]: e["explanation_id"]
                    for e in read("evaluation_registry/phase9a_local_explanations.json", root)[
                        "explanations"
                    ]
                }
                if key == "ethereum_hgb"
                else {}
            )
            cases = [
                govern(
                    str(ids[i]),
                    float(probability[i]),
                    float(calibrated[i]),
                    policy,
                    int(ranks[i]),
                    explanation_ids.get(crosswalk.get(str(ids[i]))),
                )
                for i in range(len(ids))
            ]
            packages.extend(cases)
            review = np.asarray([case["alert"] or case["abstain"] for case in cases])
            combined.append(
                {
                    "scenario": scenario,
                    "logic": "ALERT_OR_ABSTAIN_UNION_NO_SILENT_DROPS",
                    **capacity(labels, review, b),
                    "tier_counts": {
                        tier: sum(c["alert_tier"] == tier for c in cases)
                        for tier in sorted({c["alert_tier"] for c in cases})
                    },
                }
            )
        tables["alert_capacity"]["models"][key] = {
            "capacity_by_calibrated_threshold": by_threshold,
            "capacity_by_rank": by_rank,
            "combined_governance": combined,
        }
        tables["governance_policies"]["models"][key] = policies
        path = f"artifacts/phase11/{key}-cases.json"
        write(path, packages, root)
        local_artifacts.append({"path": path, "sha256": sha256_file(root / path)})
    for name, table in tables.items():
        write(
            f"evaluation_registry/phase11_{name}.{'yaml' if name == 'governance_policies' else 'json'}",
            table,
            root,
        )
    evidence = {
        "schema_version": "1.0.0",
        "status": "ASSESSMENT_COMPLETE_PENDING_VERIFICATION",
        "decision": "PENDING_EVIDENCE_REVIEW",
        "models": [m["key"] for m in audited["models"]],
        "limitations": LIMITATIONS,
        "base_models_retrained": 0,
        "new_test_inference": 0,
        "cuda_runs": 0,
        "large_data_rebuilds": 0,
        "calibration_seconds": frozen["elapsed_seconds"],
        "assessment_seconds": time.perf_counter() - started,
        "device": "cpu",
        "python": platform.python_version(),
        "sklearn": sklearn.__version__,
        "git_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True
        ).strip(),
        "peak_ram": "UNKNOWN_NOT_MEASURED",
        "peak_vram": 0,
        "failure_state": None,
        "artifacts": local_artifacts
        + [
            {
                "path": f"evaluation_registry/phase11_{name}.{'yaml' if name == 'governance_policies' else 'json'}",
                "sha256": sha256_file(
                    root
                    / f"evaluation_registry/phase11_{name}.{'yaml' if name == 'governance_policies' else 'json'}"
                ),
            }
            for name in tables
        ],
    }
    write("evaluation_registry/phase11_evidence.json", evidence, root)
    frozen["status"] = "ASSESSED"
    frozen["test_calibration_assessment_count"] = 1
    frozen["per_model_assessment_counts"] = dict.fromkeys(frozen["models"], 1)
    frozen["assessment_timestamp"] = datetime.now(UTC).isoformat()
    write(FIREWALL, frozen, root)
    return cast(dict[str, Any], evidence)


def main() -> None:
    """Run a single idempotent Phase 11 stage."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["recover", "audit", "calibrate", "assess", "report"])
    args = parser.parse_args()
    if args.command == "report":
        from cetra_aml.governance_reporting import report

        print(json.dumps({"status": report()["status"]}))
        return
    result = {"recover": recover, "audit": audit, "calibrate": calibrate, "assess": assess}[
        args.command
    ]()
    print(json.dumps({"status": result["status"]}))


if __name__ == "__main__":
    main()
