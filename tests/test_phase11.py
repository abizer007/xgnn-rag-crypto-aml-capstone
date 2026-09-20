"""Offline contract tests for historical recovery and frozen score governance."""

import pickle
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pytest

from cetra_aml import governance as g


def fixture():
    """Return explicit synthetic software-test data, never scientific evidence."""
    p = np.linspace(0.01, 0.99, 100)
    y = np.asarray([int(i % 5 == 0 or i > 60) for i in range(100)], dtype=np.int64)
    return p, y


def test_reconstruction_rejects_wrong_float32():
    values = np.asarray([[1, 2, np.nan], [3, 4, np.nan]], dtype=np.float32)
    mean = np.asarray([2, 3, 0], dtype=np.float64)
    scale = np.asarray([1, 1, 0], dtype=np.float64)
    h = {
        "available_feature_mask": [True, True, False],
        "mean_checksum": g.stable_sha256(mean.tolist()),
        "scale_checksum": g.stable_sha256(scale.tolist()),
    }
    actual = g.reconstruct(values, h)
    assert np.array_equal(actual[0], mean)
    with pytest.raises(ValueError, match="dtype"):
        g.verify_state(mean.astype(np.float32), scale.astype(np.float32), h)
    with pytest.raises(ValueError, match="CHECKSUM_MISMATCH"):
        g.verify_state(mean + 0.1, scale, h)


def test_selected_rows_never_materializes_other_rows(tmp_path):
    p = tmp_path / "rows.npz"
    np.savez_compressed(p, features=np.arange(24).reshape(8, 3))
    assert np.array_equal(
        g.selected_rows(p, "features", np.asarray([3, 0])), [[9, 10, 11], [0, 1, 2]]
    )


@pytest.mark.parametrize("method", g.METHODS)
def test_calibrators_bounded_monotone_and_fit_firewall(method):
    p, y = fixture()
    with pytest.raises(ValueError, match="requires validation"):
        g.fit_map(method, p, y, partition="test")
    mapping = g.fit_map(method, p, y, partition="validation")
    out = g.apply_map(mapping, np.linspace(0, 1, 100))
    assert np.isfinite(out).all() and (out >= 0).all() and (out <= 1).all()
    assert (np.diff(out) >= 0).all()


def test_crossfit_disjoint_and_validation_selection():
    p, y = fixture()
    evidence, output = g.crossfit(p, y)
    held = []
    for fold in evidence["folds"]:
        assert not set(fold["fit_indices"]) & set(fold["held_indices"])
        held.extend(fold["held_indices"])
    assert sorted(held) == list(range(len(y)))
    assert evidence["selected"] == min(
        g.METHODS, key=lambda m: evidence["methods"][m]["mean_fold_brier"]
    )
    assert all(np.isfinite(a).all() for a in output.values())


def test_test_assessment_requires_freeze(tmp_path):
    with pytest.raises(ValueError, match="before freeze"):
        g.assess(tmp_path)


def test_abstention_accounting_monotonic_and_no_disappearance():
    p, y = fixture()
    records = [g.abstention(y, p, c) for c in (0.5, 0.6, 0.8, 1.0)]
    assert [r["coverage"] for r in records] == sorted(
        (r["coverage"] for r in records), reverse=True
    )
    for r in records:
        assert r["abstained_count"] + r["retained_count"] == len(y)
        assert r["abstained_positives"] + r["abstained_negatives"] == r["abstained_count"]
    assert records[-1]["retained_brier"] is None


def test_threshold_and_rank_ties_are_explicit():
    p = np.full(100, 0.5)
    y = np.tile([0, 1], 50)
    t = g.thresholds(p)["capacity"]["0.01"]
    counts = g.capacity(y, p >= t, 0.01)
    assert counts["alerts"] == 100 and counts["capacity_overrun"] == 99
    ids = np.asarray([f"{i:024x}" for i in range(100)][::-1])
    order = g.rank_order(ids, p)
    assert ids[order[0]] == "0" * 24
    assert len(order[:5]) == 5
    assert t == 0.5


def test_wilson_bins_include_empty_and_degenerate_bins():
    rows = g.reliability(np.asarray([0, 1]), np.asarray([0.5, 0.5]), 10, "equal_mass")
    assert len(rows) == 1 and rows[0]["count"] == 2
    assert rows[0]["wilson95"][0] < 0.5 < rows[0]["wilson95"][1]
    assert (
        sum(
            r["count"]
            for r in g.reliability(np.asarray([0, 1]), np.asarray([0.0, 1.0]), 10, "equal_width")
        )
        == 2
    )


def test_governance_deterministic_and_no_llm():
    policy = {
        "dataset": "fixture",
        "target_unit": "account",
        "model_id": "fixture",
        "model_fingerprint": "a" * 64,
        "threshold": 0.5,
        "confidence_threshold": 0.9,
        "config_checksum": "b" * 64,
    }
    with patch("socket.socket", side_effect=AssertionError("network forbidden")):
        case = g.govern("c" * 24, 0.7, 0.6, policy, 1)
        assert case == g.govern("c" * 24, 0.7, 0.6, policy, 1)
    assert case["abstain"] and case["alert"] and case["escalation_required"]
    assert case["llm_executed"] is False and case["legal_conclusion"] is False


def test_score_loader_rejects_unknown_and_duplicate_ids(tmp_path):
    path = tmp_path / "scores.npz"
    for ids, labels in [(["a" * 24] * 2, [0, 1]), (["a" * 24, "b" * 24], [0, -1])]:
        np.savez_compressed(path, case_id_hash=ids, label=labels, probability=[0.2, 0.8])
        with pytest.raises(ValueError):
            g.scores({"path": "scores.npz", "sha256": g.sha256_file(path)}, tmp_path)


def test_real_recovery_evidence_parity_without_inference():
    recovery = g.read(g.RECOVERY)
    assert recovery["maximum_metric_delta"] == 0
    assert recovery["historical_metrics"] == recovery["recovered_metrics"]
    assert (
        recovery["model_fit_calls"]
        == recovery["preprocessor_fit_calls"]
        == recovery["test_inference_calls"]
        == 0
    )
    assert recovery["expected_mean_checksum"] == recovery["mean_checksum"]
    assert recovery["expected_scale_checksum"] == recovery["scale_checksum"]
    # Fixture mode verifies tracked evidence only, not private local score arrays.
    assert Path(g.ROOT / g.RECOVERY).is_file()


def test_recovery_loads_frozen_checkpoint_and_validation_only(tmp_path):
    """Execute recovery on a synthetic source fixture with every fit API guarded."""
    train = np.tile(np.arange(6, dtype=np.float32)[:, None], (1, 34))
    validation = np.tile(np.linspace(0, 5, 699, dtype=np.float32)[:, None], (1, 34))
    values = np.concatenate([train, validation, np.full((2, 34), 9999, dtype=np.float32)])
    labels = np.asarray([0] * 6 + [i % 2 for i in range(699)] + [-1, -1])
    probabilities = np.where(labels[6:705] == 1, 0.8, 0.2)
    ids = np.asarray([f"fixture-{i}".encode() for i in range(len(values))])
    source = tmp_path / "source.npz"
    np.savez_compressed(source, numeric_features=values, label=labels, address=ids)
    split_path = tmp_path / "split.npz"
    np.savez_compressed(
        split_path, train=np.arange(6), validation=np.arange(6, 705), test=np.asarray([705, 706])
    )
    mean = np.full(34, 2.5, dtype=np.float64)
    scale = np.full(34, np.sqrt(35 / 12), dtype=np.float64)
    preprocessing = {
        "available_feature_mask": [True] * 34,
        "mean_checksum": g.stable_sha256(mean.tolist()),
        "scale_checksum": g.stable_sha256(scale.tolist()),
    }
    preprocessing["fingerprint"] = g.stable_sha256(preprocessing)
    names = [f"fixture_{i}" for i in range(34)]
    model = g.HistGradientBoostingClassifier()
    model.n_features_in_ = 34
    checkpoint = tmp_path / "model.pkl"
    checkpoint.write_bytes(pickle.dumps(model))
    trial = {
        "configuration_fingerprint": "fixture",
        "checkpoint_artifact": "model.pkl",
        "checkpoint_checksum": g.sha256_file(checkpoint),
        "dataset_fingerprint": "fixture-dataset",
        "prepared_checksum": g.sha256_file(source),
        "split_id": "fixture",
        "split_fingerprint": "fixture-split",
        "preprocessing": preprocessing,
        "candidate_configuration": {"max_iter": 100},
        "validation_metrics": g.evaluate_binary(
            labels[6:705].astype(np.int64),
            probabilities,
            threshold=0.5,
            score_kind="fixture",
            inference_seconds=0,
        ),
    }
    records = {
        "configs/models/phase9a/canonical.yaml": {
            "model_id": "fixture",
            "configuration_fingerprint": "fixture",
            "model_sha256": trial["checkpoint_checksum"],
            "preprocessing_fingerprint": preprocessing["fingerprint"],
        },
        "evaluation_registry/mda_d_development_trials.yaml": {"trials": [trial]},
        "data/prepared/ethereum_fraud/manifest.json": {
            "fingerprint": "fixture-dataset",
            "artifact": "source.npz",
            "preprocessing": {"artifact": "wrong-float32.npz"},
        },
        "data_registry/split_indices/ethereum_fraud/fixture.json": {
            "immutable": True,
            "fingerprint": "fixture-split",
            "indices_artifact": "split.npz",
            "indices_sha256": g.sha256_file(split_path),
            "counts": {"train": {"rows": 6}},
        },
        "evaluation_registry/ethereum_feature_provenance.yaml": {
            "feature_order_fingerprint": g.stable_sha256(names),
            "features": [{"original_source_name": n, "used_by_hgb": True} for n in names],
        },
    }
    for path, value in records.items():
        g.write(path, value, tmp_path)

    def predict(matrix):
        assert matrix.shape == (699, 34)
        assert np.allclose(matrix, ((validation - mean) / scale).astype(np.float32))
        return np.column_stack([1 - probabilities, probabilities])

    with (
        patch.object(
            g.HistGradientBoostingClassifier, "fit", side_effect=AssertionError("fit forbidden")
        ),
        patch.object(
            g.HistGradientBoostingClassifier, "predict_proba", side_effect=predict
        ) as inference,
        patch.object(g, "selected_rows", wraps=g.selected_rows) as rows,
    ):
        result = g.recover(tmp_path)
        assert inference.call_count == 1
        numeric_calls = [c for c in rows.call_args_list if c.args[1] == "numeric_features"]
        assert len(numeric_calls) == 2
        assert np.array_equal(numeric_calls[0].args[2], np.arange(6))
        assert np.array_equal(numeric_calls[1].args[2], np.arange(6, 705))
        assert result["maximum_metric_delta"] == 0
        assert g.recover(tmp_path) == result
        assert inference.call_count == 1


def test_json_scientific_notation_preserves_frozen_fingerprint(tmp_path):
    protocol = {"epsilon": 1e-12}
    g.write("protocol.yaml", protocol, tmp_path)
    assert g.stable_sha256(g.read("protocol.yaml", tmp_path)) == g.stable_sha256(protocol)


def test_case_schema_rejects_legal_and_llm_claims():
    import jsonschema

    policy = {
        "dataset": "fixture",
        "target_unit": "account",
        "model_id": "fixture",
        "model_fingerprint": "a" * 64,
        "threshold": 0.5,
        "confidence_threshold": 0.9,
        "config_checksum": "b" * 64,
    }
    case = g.govern("a" * 24, 0.6, 0.6, policy, 1)
    schema = g.read("src/cetra_aml/schemas/phase11_case.schema.json")
    jsonschema.validate(case, schema)
    case["llm_executed"] = True
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(case, schema)
