from __future__ import annotations

import json
from pathlib import Path

import jsonschema
import numpy as np
import pytest
import yaml
from sklearn.metrics import average_precision_score

from cetra_aml.evaluation.classical import (
    REQUIRED_CLASSICAL_MODELS,
    build_classical_model,
    model_scores,
)
from cetra_aml.evaluation.features import AMLSimFeatureLoader, deterministic_stratified_sample
from cetra_aml.evaluation.metrics import evaluate_binary
from cetra_aml.evaluation.preprocessing import TrainOnlyPreprocessor
from cetra_aml.evaluation.readiness import (
    ModelReadinessRegistry,
    load_feature_views,
    load_prediction_task,
    require_view_for_split,
)

ROOT = Path(__file__).resolve().parents[1]


def _json(name: str) -> dict[str, object]:
    return json.loads((ROOT / "src" / "cetra_aml" / "schemas" / name).read_text(encoding="utf-8"))


def test_phase4_structured_registries_validate_and_cover_all_datasets() -> None:
    readiness = yaml.safe_load(
        (ROOT / "evaluation_registry/phase4_model_readiness.yaml").read_text(encoding="utf-8")
    )
    jsonschema.Draft202012Validator(_json("phase4_model_readiness.schema.json")).validate(readiness)
    assert len(readiness["datasets"]) == 11
    assert [
        row["dataset_identifier"] for row in readiness["datasets"] if row["phase4_eligible"]
    ] == ["amlsim"]
    task = yaml.safe_load(
        (
            ROOT
            / "evaluation_registry/prediction_tasks/amlsim_transaction_alert_membership_v1.yaml"
        ).read_text(encoding="utf-8")
    )
    jsonschema.Draft202012Validator(_json("prediction_task.schema.json")).validate(task)
    views = yaml.safe_load(
        (ROOT / "evaluation_registry/feature_views/amlsim.yaml").read_text(encoding="utf-8")
    )
    jsonschema.Draft202012Validator(_json("feature_view_registry.schema.json")).validate(views)


def test_readiness_and_temporal_causality_fail_closed() -> None:
    registry = ModelReadinessRegistry()
    assert registry.require_eligible("amlsim")["supervised_prediction_unit"] == "transaction edge"
    with pytest.raises(ValueError, match="not Phase 4 eligible"):
        registry.require_eligible("paysim")
    assert (
        load_prediction_task("amlsim_transaction_alert_membership_v1")["target_column"] == "fraud"
    )
    assert set(load_feature_views("amlsim")) == {f"F{index}" for index in range(8)}
    with pytest.raises(ValueError, match="not authorized"):
        require_view_for_split("amlsim", "F6", "temporal")
    with pytest.raises(ValueError, match="unavailable"):
        require_view_for_split("amlsim", "F7", "stratified_random")


def test_preprocessor_fits_train_only_and_rejects_leakage() -> None:
    features = np.asarray([[1.0, np.nan, 4.0], [2.0, 3.0, 4.0], [9.0, 5.0, 4.0]])
    labels = np.asarray([0, 0, 1], dtype=np.int64)
    preprocessor = TrainOnlyPreprocessor().fit(
        features, labels, ("amount", "previous_incoming", "constant"), fitted_on="train"
    )
    transformed = preprocessor.transform(np.asarray([[1000.0, np.nan, 4.0]]))
    assert transformed.shape == (1, 2)
    assert preprocessor.manifest()["audit"]["constant_features_removed"] == ["constant"]
    with pytest.raises(ValueError, match="train partition"):
        TrainOnlyPreprocessor().fit(features, labels, ("a", "b", "c"), fitted_on="test")
    with pytest.raises(ValueError, match="prohibited"):
        TrainOnlyPreprocessor().fit(
            features, labels, ("amount", "fraud", "other"), fitted_on="train"
        )
    copied = np.column_stack((features[:, 0], labels.astype(float)))
    with pytest.raises(ValueError, match="exact target"):
        TrainOnlyPreprocessor().fit(copied, labels, ("amount", "copied"), fitted_on="train")


def test_sampling_stays_within_partition_and_preserves_classes() -> None:
    labels = np.asarray([0] * 99 + [1], dtype=np.int64)
    indices = np.arange(100, dtype=np.int64)
    first = deterministic_stratified_sample(indices, labels, 20, 42)
    second = deterministic_stratified_sample(indices, labels, 20, 42)
    assert np.array_equal(first, second)
    assert set(labels[first].tolist()) == {0, 1}
    assert set(first.tolist()) <= set(indices.tolist())


def test_required_classical_models_share_score_contract() -> None:
    rng = np.random.default_rng(7)
    features = rng.normal(size=(120, 4))
    labels = np.asarray([0] * 90 + [1] * 30, dtype=np.int64)
    parameters = {
        "decision_tree": {"max_depth": 2},
        "random_forest": {"n_estimators": 5, "max_depth": 2},
        "extra_trees": {"n_estimators": 5, "max_depth": 2},
        "histogram_gradient_boosting": {"max_iter": 5},
    }
    for model_id in REQUIRED_CLASSICAL_MODELS:
        model = build_classical_model(model_id, parameters.get(model_id, {}), seed=7, n_jobs=1)
        model.fit(features, labels)
        scores, kind, threshold = model_scores(model, features)
        assert scores.shape == (120,)
        assert kind in {"probability_uncalibrated", "signed_decision_score_uncalibrated"}
        assert threshold in {0.0, 0.5}
        assert 0.0 <= average_precision_score(labels, scores) <= 1.0


def test_binary_metrics_fail_without_both_classes() -> None:
    labels = np.asarray([0, 1, 0, 1], dtype=np.int64)
    scores = np.asarray([0.1, 0.9, 0.2, 0.8])
    metrics = evaluate_binary(
        labels, scores, threshold=0.5, score_kind="probability_uncalibrated", inference_seconds=0.1
    )
    assert metrics["illicit_pr_auc"] == 1.0
    assert metrics["accuracy"] == 1.0
    with pytest.raises(ValueError, match="both classes"):
        evaluate_binary(
            np.zeros(4, dtype=np.int64),
            scores,
            threshold=0.5,
            score_kind="probability_uncalibrated",
            inference_seconds=0.1,
        )


def test_feed_forward_source_has_raw_logit_contract_and_no_message_passing() -> None:
    source = (ROOT / "src/cetra_aml/models/mlp.py").read_text(encoding="utf-8")
    assert "self.output(self.encode(features))" in source
    assert "nn.Sigmoid" not in source
    assert "torch.sigmoid" not in source
    assert all(token not in source for token in ("edge_index", "adjacency", "message_passing"))


@pytest.mark.data_integration
def test_real_amlsim_loader_uses_registered_prepared_views() -> None:
    if not (ROOT / "data/prepared/amlsim/transactions.npz").is_file():
        pytest.skip("AMLSim prepared artifact absent")
    loaded = AMLSimFeatureLoader().load(
        feature_view_id="F6",
        split_id="stratified_random",
        row_limits={"train": 100, "validation": 50, "test": 50},
        seed=42,
    )
    assert loaded.train.features.shape[0] == 100
    assert loaded.train.features.shape[1] == 37
    assert loaded.train.class_distribution["positive"] >= 1
