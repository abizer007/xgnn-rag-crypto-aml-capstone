"""Required deterministic classical Phase 4 baseline factory."""

from __future__ import annotations

from typing import Any

import numpy as np
from numpy.typing import NDArray
from sklearn.base import ClassifierMixin
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import (
    ExtraTreesClassifier,
    HistGradientBoostingClassifier,
    RandomForestClassifier,
)
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.tree import DecisionTreeClassifier

REQUIRED_CLASSICAL_MODELS = (
    "dummy_most_frequent",
    "dummy_stratified",
    "logistic_regression",
    "linear_sgd_margin",
    "decision_tree",
    "random_forest",
    "extra_trees",
    "histogram_gradient_boosting",
)


def build_classical_model(
    model_id: str, parameters: dict[str, Any], *, seed: int, n_jobs: int
) -> ClassifierMixin:
    """Construct one required core model without optional framework dependencies."""
    params = dict(parameters)
    if model_id == "dummy_most_frequent":
        return DummyClassifier(strategy="most_frequent", random_state=seed)
    if model_id == "dummy_stratified":
        return DummyClassifier(strategy="stratified", random_state=seed)
    if model_id == "logistic_regression":
        return LogisticRegression(
            solver="liblinear",
            random_state=seed,
            max_iter=int(params.pop("max_iter", 300)),
            **params,
        )
    if model_id == "linear_sgd_margin":
        return SGDClassifier(
            loss="modified_huber",
            random_state=seed,
            max_iter=int(params.pop("max_iter", 1000)),
            tol=float(params.pop("tol", 1e-3)),
            **params,
        )
    if model_id == "decision_tree":
        return DecisionTreeClassifier(random_state=seed, **params)
    if model_id == "random_forest":
        return RandomForestClassifier(random_state=seed, n_jobs=n_jobs, **params)
    if model_id == "extra_trees":
        return ExtraTreesClassifier(random_state=seed, n_jobs=n_jobs, **params)
    if model_id == "histogram_gradient_boosting":
        return HistGradientBoostingClassifier(random_state=seed, **params)
    raise KeyError(f"unknown classical model: {model_id}")


def model_scores(
    model: ClassifierMixin, features: NDArray[np.float64]
) -> tuple[NDArray[np.float64], str, float]:
    """Return positive-class probabilities or native signed decision scores."""
    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(features)
        return np.asarray(probabilities[:, 1], dtype=np.float64), "probability_uncalibrated", 0.5
    if hasattr(model, "decision_function"):
        scores = model.decision_function(features)
        return np.asarray(scores, dtype=np.float64), "signed_decision_score_uncalibrated", 0.0
    predictions = model.predict(features)
    return np.asarray(predictions, dtype=np.float64), "hard_prediction", 0.5
