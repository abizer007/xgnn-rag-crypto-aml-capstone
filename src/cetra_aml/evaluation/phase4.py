"""Reproducible Phase 4 experiment orchestration over registered prepared views."""

from __future__ import annotations

import importlib.metadata
import json
import platform
import subprocess
import time
import tracemalloc
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import joblib
import numpy as np
import sklearn
import yaml
from sklearn.base import ClassifierMixin
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score

from cetra_aml.data.integrity import sha256_file, stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root
from cetra_aml.evaluation.classical import build_classical_model, model_scores
from cetra_aml.evaluation.features import AMLSimFeatureLoader, PreparedFeatureSet
from cetra_aml.evaluation.metrics import evaluate_binary
from cetra_aml.evaluation.preprocessing import TrainOnlyPreprocessor
from cetra_aml.schema_validation import validate_record


@dataclass(frozen=True, slots=True)
class RunRequest:
    """One bounded Phase 4 model/view/split request."""

    model_id: str
    feature_view_id: str
    split_id: str
    profile: str
    seed: int = 42


def load_profile(name: str, root: Path | None = None) -> dict[str, Any]:
    """Load an immutable smoke, development or full Phase 4 profile."""
    base = root or project_root()
    path = base / "configs" / "models" / "phase4" / f"{name}.yaml"
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("profile") != name:
        raise ValueError(f"invalid Phase 4 profile: {path}")
    models_path = path.parent / "models.yaml"
    model_document = yaml.safe_load(models_path.read_text(encoding="utf-8"))
    if not isinstance(model_document, dict) or "models" not in model_document:
        raise ValueError(f"invalid Phase 4 model registry: {models_path}")
    value["models"] = model_document["models"]
    return cast(dict[str, Any], value)


def _git_revision(root: Path) -> str:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
        return result.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "UNAVAILABLE_NO_GIT_REVISION"


def _environment() -> str:
    try:
        torch_version = importlib.metadata.version("torch")
    except importlib.metadata.PackageNotFoundError:
        torch_version = "NOT_INSTALLED"
    return (
        f"python={platform.python_version()};numpy={np.__version__};"
        f"scikit-learn={sklearn.__version__};torch={torch_version};platform={platform.platform()}"
    )


def _write_json(path: Path, value: object) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _fit_classical(
    request: RunRequest,
    profile: dict[str, Any],
    data: PreparedFeatureSet,
    train_features: np.ndarray[Any, Any],
    validation_features: np.ndarray[Any, Any],
    artifact_root: Path,
) -> tuple[ClassifierMixin, dict[str, Any], list[dict[str, Any]], str, float]:
    model_config = cast(dict[str, Any], profile["models"])[request.model_id]
    implementation = str(model_config.get("implementation", request.model_id))
    candidates = cast(list[dict[str, Any]], model_config["candidates"])
    trials: list[dict[str, Any]] = []
    best_model: ClassifierMixin | None = None
    best_parameters: dict[str, Any] = {}
    best_value = -float("inf")
    best_kind = ""
    best_threshold = 0.5
    for index, parameters in enumerate(candidates):
        started = time.perf_counter()
        try:
            model = build_classical_model(
                implementation,
                parameters,
                seed=request.seed,
                n_jobs=int(profile["resources"]["n_jobs"]),
            )
            model.fit(train_features, data.train.labels)
            scores, kind, threshold = model_scores(model, validation_features)
            value = float(average_precision_score(data.validation.labels, scores))
            trials.append(
                {
                    "trial": index,
                    "parameters": parameters,
                    "validation_illicit_pr_auc": value,
                    "elapsed_seconds": time.perf_counter() - started,
                    "status": "SUCCEEDED",
                }
            )
            if value > best_value:
                best_model = model
                best_parameters = parameters
                best_value = value
                best_kind = kind
                best_threshold = threshold
        except (TypeError, ValueError, RuntimeError) as exc:
            trials.append(
                {
                    "trial": index,
                    "parameters": parameters,
                    "elapsed_seconds": time.perf_counter() - started,
                    "status": "FAILED",
                    "error": str(exc),
                }
            )
    if best_model is None:
        raise RuntimeError(f"all candidate trials failed for {request.model_id}")
    model_path = artifact_root / "model.joblib"
    joblib.dump(best_model, model_path)
    return best_model, best_parameters, trials, best_kind, best_threshold


def _fit_mlp(
    request: RunRequest,
    profile: dict[str, Any],
    data: PreparedFeatureSet,
    train_features: np.ndarray[Any, Any],
    validation_features: np.ndarray[Any, Any],
    artifact_root: Path,
) -> tuple[Any, dict[str, Any], list[dict[str, Any]]]:
    from cetra_aml.evaluation.neural import mlp_probabilities, train_mlp

    model_config = cast(dict[str, Any], profile["models"])[request.model_id]
    candidates = cast(list[dict[str, Any]], model_config["candidates"])
    trials: list[dict[str, Any]] = []
    best: Any | None = None
    best_parameters: dict[str, Any] = {}
    best_value = -float("inf")
    for index, parameters in enumerate(candidates):
        started = time.perf_counter()
        try:
            result = train_mlp(
                train_features,
                data.train.labels,
                validation_features,
                data.validation.labels,
                parameters,
                seed=request.seed,
                checkpoint_path=artifact_root / f"candidate_{index}_best.pt",
            )
            scores = mlp_probabilities(
                result.model,
                validation_features,
                device=result.device,
                batch_size=int(parameters.get("batch_size", 256)),
            )
            value = float(average_precision_score(data.validation.labels, scores))
            trials.append(
                {
                    "trial": index,
                    "parameters": parameters,
                    "validation_illicit_pr_auc": value,
                    "best_validation_epoch": result.best_epoch,
                    "stopped_epoch": result.stopped_epoch,
                    "training_history": result.training_history,
                    "validation_history": result.validation_history,
                    "elapsed_seconds": time.perf_counter() - started,
                    "status": "SUCCEEDED",
                }
            )
            if value > best_value:
                best = result
                best_parameters = parameters
                best_value = value
        except (TypeError, ValueError, RuntimeError) as exc:
            trials.append(
                {
                    "trial": index,
                    "parameters": parameters,
                    "elapsed_seconds": time.perf_counter() - started,
                    "status": "FAILED",
                    "error": str(exc),
                }
            )
    if best is None:
        raise RuntimeError(f"all candidate trials failed for {request.model_id}")
    return best, best_parameters, trials


def run_experiment(request: RunRequest, root: Path | None = None) -> dict[str, Any]:
    """Select on validation, evaluate once on test, and persist checksummed artifacts."""
    base = root or project_root()
    profile = load_profile(request.profile, base)
    expected_view = cast(dict[str, Any], profile["models"])[request.model_id]["feature_view"]
    if expected_view != request.feature_view_id:
        raise ValueError(
            f"model {request.model_id} requires feature view {expected_view}, not {request.feature_view_id}"
        )
    limits = {
        key: None if value is None else int(value)
        for key, value in cast(dict[str, int | None], profile["row_limits"]).items()
    }
    data = AMLSimFeatureLoader(base).load(
        feature_view_id=request.feature_view_id,
        split_id=request.split_id,
        row_limits=limits,
        seed=request.seed,
    )
    preprocessor = TrainOnlyPreprocessor().fit(
        data.train.features,
        data.train.labels,
        data.train.feature_names,
        fitted_on="train",
    )
    train_features = preprocessor.transform(data.train.features)
    validation_features = preprocessor.transform(data.validation.features)
    test_features = preprocessor.transform(data.test.features)
    request_payload = asdict(request)
    experiment_id = (
        f"phase4-{request.profile}-{request.model_id}-{request.feature_view_id.lower()}-"
        f"{request.split_id}-s{request.seed}-{stable_sha256(request_payload)[:10]}"
    )
    artifact_root = base / "artifacts" / "phase4" / experiment_id
    artifact_root.mkdir(parents=True, exist_ok=True)
    registry_root = base / "experiments" / "registry"
    registry_root.mkdir(parents=True, exist_ok=True)
    started_at = datetime.now(tz=UTC)
    started = time.perf_counter()
    tracemalloc.start()
    joblib.dump(preprocessor, artifact_root / "preprocessor.joblib")
    preprocessor_manifest = preprocessor.manifest()
    _write_json(artifact_root / "preprocessor_manifest.json", preprocessor_manifest)
    neural = request.model_id.startswith("mlp_")
    two_stage = request.model_id == "mlp_two_stage_logistic"
    training_started = time.perf_counter()
    if neural:
        from cetra_aml.evaluation.neural import mlp_embeddings, mlp_probabilities

        trained, selected_parameters, trials = _fit_mlp(
            request,
            profile,
            data,
            train_features,
            validation_features,
            artifact_root,
        )
        batch_size = int(selected_parameters.get("batch_size", 256))
        if two_stage:
            train_embeddings = mlp_embeddings(
                trained.model, train_features, device=trained.device, batch_size=batch_size
            )
            validation_embeddings = mlp_embeddings(
                trained.model, validation_features, device=trained.device, batch_size=batch_size
            )
            test_embeddings = mlp_embeddings(
                trained.model, test_features, device=trained.device, batch_size=batch_size
            )
            second_stage = LogisticRegression(
                solver="liblinear", random_state=request.seed, class_weight="balanced", max_iter=300
            )
            second_stage.fit(train_embeddings, data.train.labels)
            validation_scores = second_stage.predict_proba(validation_embeddings)[:, 1]
            test_scores = second_stage.predict_proba(test_embeddings)[:, 1]
            joblib.dump(second_stage, artifact_root / "second_stage_model.joblib")
            score_kind, threshold = "probability_uncalibrated", 0.5
            selected_parameters = {
                **selected_parameters,
                "embedding_dimension": int(train_embeddings.shape[1]),
                "second_stage": "logistic_regression_balanced_train_embeddings_only",
            }
        else:
            validation_scores = mlp_probabilities(
                trained.model,
                validation_features,
                device=trained.device,
                batch_size=batch_size,
            )
            test_scores = mlp_probabilities(
                trained.model,
                test_features,
                device=trained.device,
                batch_size=batch_size,
            )
            score_kind, threshold = "probability_uncalibrated", 0.5
        checkpoint_path = trained.checkpoint_path
        loss_name = (
            "weighted_BCEWithLogitsLoss"
            if selected_parameters.get("weighted_loss")
            else "BCEWithLogitsLoss"
        )
        early_stopping = {
            "best_epoch": trained.best_epoch,
            "stopped_epoch": trained.stopped_epoch,
            "controlled_by": "validation_loss",
        }
    else:
        model, selected_parameters, trials, score_kind, threshold = _fit_classical(
            request,
            profile,
            data,
            train_features,
            validation_features,
            artifact_root,
        )
        validation_scores, _, _ = model_scores(model, validation_features)
        test_scores, _, _ = model_scores(model, test_features)
        checkpoint_path = artifact_root / "model.joblib"
        loss_name = "model_native_objective"
        early_stopping = {"status": "NOT_APPLICABLE_CLASSICAL"}
    training_seconds = time.perf_counter() - training_started
    inference_started = time.perf_counter()
    validation_metrics = evaluate_binary(
        data.validation.labels,
        np.asarray(validation_scores, dtype=np.float64),
        threshold=threshold,
        score_kind=score_kind,
        inference_seconds=0.0,
    )
    test_metrics = evaluate_binary(
        data.test.labels,
        np.asarray(test_scores, dtype=np.float64),
        threshold=threshold,
        score_kind=score_kind,
        inference_seconds=time.perf_counter() - inference_started,
    )
    prediction_path = artifact_root / "predictions.npz"
    np.savez(
        prediction_path,
        validation_id=data.validation.identifiers,
        validation_score=validation_scores,
        validation_label=data.validation.labels,
        test_id=data.test.identifiers,
        test_score=test_scores,
        test_label=data.test.labels,
    )
    _current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    ended_at = datetime.now(tz=UTC)
    configuration_hash = stable_sha256(
        {"profile": profile, "request": request_payload, "selected_parameters": selected_parameters}
    )
    artifacts = {
        "checkpoint": checkpoint_path.relative_to(base).as_posix(),
        "checkpoint_checksum": sha256_file(checkpoint_path),
        "preprocessor": (artifact_root / "preprocessor.joblib").relative_to(base).as_posix(),
        "preprocessor_checksum": sha256_file(artifact_root / "preprocessor.joblib"),
        "predictions": prediction_path.relative_to(base).as_posix(),
        "predictions_checksum": sha256_file(prediction_path),
    }
    result: dict[str, Any] = {
        "schema_version": "2.0.0",
        "experiment_id": experiment_id,
        "hypothesis": "Registered non-GNN baseline provides a reproducible leakage-safe comparator.",
        "changed_variable": f"model={request.model_id};feature_view={request.feature_view_id}",
        "expected_observation": "Average precision exceeds or contextualizes the registered sanity floor.",
        "stopping_rule": "bounded profile candidates; validation-only selection; one final test evaluation",
        "git_commit": _git_revision(base),
        "configuration_checksum": configuration_hash,
        "dataset_checksum": data.dataset_checksum,
        "prepared_artifact_checksum": data.prepared_artifact_checksum,
        "split_identifier": f"amlsim:{request.split_id}:{data.split_checksum}",
        "split_checksum": data.split_checksum,
        "feature_manifest_identifier": f"amlsim:{request.feature_view_id}:{data.feature_view_checksum}",
        "feature_view_checksum": data.feature_view_checksum,
        "preprocessing_hash": str(preprocessor_manifest["preprocessing_hash"]),
        "model_configuration_hash": stable_sha256(selected_parameters),
        "seed": request.seed,
        "model": request.model_id,
        "model_family": "feed_forward_non_gnn" if neural else "classical_tabular",
        "loss": loss_name,
        "imbalance_strategy": "training_only_weight"
        if selected_parameters.get("class_weight") == "balanced"
        or selected_parameters.get("weighted_loss")
        else "unweighted",
        "calibration_method": "NONE_PHASE_4_UNCALIBRATED",
        "hardware": f"device={'cuda' if neural and trained.device == 'cuda' else 'cpu'};processor={platform.processor() or 'UNKNOWN'}",
        "software_environment": _environment(),
        "start_time": started_at.isoformat(),
        "end_time": ended_at.isoformat(),
        "elapsed_time": time.perf_counter() - started,
        "training_runtime_seconds": training_seconds,
        "peak_ram": peak / (1024 * 1024),
        "peak_ram_scope": "python_tracemalloc_megabytes",
        "peak_vram": 0.0,
        "checkpoint_path": artifacts["checkpoint"],
        "predictions_path": artifacts["predictions"],
        "explanations_path": "NOT_APPLICABLE_PHASE_BOUNDARY",
        "retrieval_outputs_path": "NOT_APPLICABLE_PHASE_BOUNDARY",
        "metrics": {"validation": validation_metrics, "test": test_metrics},
        "failure_status": "SUCCEEDED",
        "profile": request.profile,
        "full_data_result": not any(
            (data.train.sampled, data.validation.sampled, data.test.sampled)
        ),
        "partition_metadata": {
            name: {
                "used_rows": len(part.identifiers),
                "original_rows": part.original_count,
                "sampled": part.sampled,
                "class_distribution": part.class_distribution,
            }
            for name, part in (
                ("train", data.train),
                ("validation", data.validation),
                ("test", data.test),
            )
        },
        "unknown_labels": {
            "total": data.unknown_total,
            "excluded": data.unknown_excluded,
            "retained_context": data.unknown_retained_context,
            "final_supervised_samples": len(data.train.labels)
            + len(data.validation.labels)
            + len(data.test.labels),
        },
        "candidate_trials": trials,
        "selected_parameters": selected_parameters,
        "early_stopping": early_stopping,
        "artifacts": artifacts,
        "phase_boundary": "NO_GRAPH_MESSAGE_PASSING_NO_CALIBRATION_NO_EXPLAINERS",
    }
    validate_record(result, "experiment_result")
    _write_json(registry_root / f"{experiment_id}.json", result)
    return result


def suite_requests(profile: str) -> list[RunRequest]:
    """Return the registered minimum Phase 4 smoke/development/full suite."""
    config = load_profile(profile)
    return [
        RunRequest(
            model_id=str(item["model"]),
            feature_view_id=str(item["feature_view"]),
            split_id=str(item["split"]),
            profile=profile,
            seed=int(config["seed"]),
        )
        for item in cast(list[dict[str, object]], config["suite"])
    ]
