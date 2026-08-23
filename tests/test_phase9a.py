"""Fixture and tracked-evidence tests for Phase 9A feature explainability."""

from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

import jsonschema
import numpy as np
import pytest
import yaml
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from cetra_aml.explain.phase9a import (
    deterministic_background,
    extract_tree_estimator,
    format_investigator_summary,
    protocol_fingerprint,
    require_test_ready,
    training_percentile,
    validate_feature_names,
)

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(
    importlib.util.find_spec("shap") is None, reason="SHAP is an optional dependency"
)
def test_treeexplainer_hgb_probability_shape_finiteness_and_additivity() -> None:
    import shap

    generator = np.random.default_rng(7)
    features = generator.normal(size=(80, 4))
    labels = (features[:, 0] - 0.5 * features[:, 1] > 0).astype(np.int64)
    model = HistGradientBoostingClassifier(max_iter=30, random_state=7).fit(
        features[:60], labels[:60]
    )
    explainer = shap.TreeExplainer(
        model,
        data=features[:32],
        feature_perturbation="interventional",
        model_output="probability",
    )
    result = explainer(features[60:70], check_additivity=False)
    values = np.asarray(result.values, dtype=np.float64)
    base = np.asarray(result.base_values, dtype=np.float64).reshape(-1)
    assert values.shape == (10, 4)
    assert base.shape == (10,)
    assert np.isfinite(values).all() and np.isfinite(base).all()
    probability = model.predict_proba(features[60:70])[:, 1]
    np.testing.assert_allclose(base + values.sum(axis=1), probability, atol=0.01, rtol=0)


def test_pipeline_estimator_extraction_and_feature_order_fail_closed() -> None:
    features = np.asarray([[0.0, 1.0], [1.0, 0.0], [2.0, 1.0], [3.0, 0.0]])
    labels = np.asarray([0, 0, 1, 1])
    pipeline = Pipeline(
        [("scale", StandardScaler()), ("hgb", HistGradientBoostingClassifier(random_state=2))]
    ).fit(features, labels)
    assert isinstance(extract_tree_estimator(pipeline), HistGradientBoostingClassifier)
    validate_feature_names(["amount", "transaction_count"])
    for name in ("FLAG", "Address", "training_split", "fraud_category"):
        with pytest.raises(ValueError, match="POTENTIAL_TARGET_LEAKAGE"):
            validate_feature_names(["amount", name])


def test_background_sampling_is_train_only_deterministic_and_fingerprinted() -> None:
    train = np.arange(100, dtype=np.int64)
    first = deterministic_background(train, 32, seed=42)
    second = deterministic_background(train, 32, seed=42)
    np.testing.assert_array_equal(first, second)
    assert len(set(first.tolist())) == 32
    assert set(first.tolist()) <= set(train.tolist())
    config = {
        "model_id": "m",
        "model_sha256": "a",
        "preprocessing_fingerprint": "b",
        "explainer": {"size": 32},
    }
    assert protocol_fingerprint(config, "one") != protocol_fingerprint(config, "two")


def test_explanation_firewall_rejects_test_before_freeze() -> None:
    with pytest.raises(PermissionError, match="TEST_EXPLANATION_READY"):
        require_test_ready({"status": "DEVELOPMENT_COMPLETE"})
    require_test_ready({"status": "TEST_EXPLANATION_READY"})
    require_test_ready({"status": "CANONICAL_TEST_EXPLAINED"})


def test_training_percentiles_handle_bounds_ties_missing_and_out_of_range() -> None:
    training = np.asarray([0.0, 1.0, 1.0, 3.0, np.nan])
    assert training_percentile(0.0, training) == {
        "percentile": 12.5,
        "range_status": "WITHIN_TRAIN_RANGE",
    }
    assert training_percentile(1.0, training) == {
        "percentile": 50.0,
        "range_status": "WITHIN_TRAIN_RANGE",
    }
    assert training_percentile(3.0, training) == {
        "percentile": 87.5,
        "range_status": "WITHIN_TRAIN_RANGE",
    }
    assert training_percentile(5.0, training)["range_status"] == "OUTSIDE_TRAIN_RANGE"
    assert training_percentile(float("nan"), training) == {
        "percentile": None,
        "range_status": "MISSING",
    }


def test_tracked_local_explanations_validate_and_are_privacy_safe() -> None:
    local = json.loads(
        (ROOT / "evaluation_registry/phase9a_local_explanations.json").read_text(encoding="utf-8")
    )
    schema = json.loads(
        (ROOT / "src/cetra_aml/schemas/phase9a_local_explanation.schema.json").read_text(
            encoding="utf-8"
        )
    )
    cohorts = {name: 0 for name in ("TP", "TN", "FP", "FN")}
    for explanation in local["explanations"]:
        jsonschema.Draft202012Validator(schema).validate(explanation)
        cohorts[explanation["outcome_cohort"]] += 1
        assert len({feature["source_name"] for feature in explanation["features"]}) == 34
        assert "not proof of illicit activity" in format_investigator_summary(explanation)
    assert cohorts["FP"] == 5 and cohorts["FN"] == 6
    text = (ROOT / "evaluation_registry/phase9a_local_explanations.json").read_text(
        encoding="utf-8"
    )
    assert re.search(r"0x[0-9a-fA-F]{40}", text) is None


def test_phase9a_firewall_and_task_honesty() -> None:
    firewall = yaml.safe_load(
        (ROOT / "evaluation_registry/phase9a_explanation_firewall.yaml").read_text(encoding="utf-8")
    )
    evidence = json.loads(
        (ROOT / "evaluation_registry/phase9a_evidence.json").read_text(encoding="utf-8")
    )
    assert firewall["status"] == "CANONICAL_TEST_EXPLAINED"
    assert firewall["test_explanations_generated_before_freeze"] is False
    assert firewall["background_membership_partition"] == "train_only"
    assert firewall["canonical_explanation_count"] == 703
    assert evidence["tasks"] == {
        "P046": "complete",
        "P050": "complete",
        "other_P043_P051": "planned_evidence_gated",
        "phase9_overall": "partial",
    }
