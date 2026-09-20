"""CPU-only Phase21 mathematical and firewall regression tests."""

from pathlib import Path

import numpy as np
import pytest
from jsonschema.exceptions import ValidationError
from sklearn.metrics import average_precision_score, matthews_corrcoef, roc_auc_score

from cetra_aml.evaluation.phase21.contracts import (
    Predictions,
    entity_isolation,
    split_isolation,
    temporal_isolation,
    transfer_contract,
)
from cetra_aml.evaluation.phase21.metrics import metrics
from cetra_aml.evaluation.phase21.predictive import aggregate_seeds
from cetra_aml.evaluation.phase21.statistics import bootstrap, group_indices, holm, permutation


def pred(scores: list[float], labels: list[int] | None = None) -> Predictions:
    return Predictions(
        np.arange(len(scores)),
        np.array(labels if labels is not None else [0, 0, 1, 1]),
        np.array(scores),
    )


def test_golden() -> None:
    p = pred([0.1, 0.4, 0.35, 0.8])
    m = metrics(p)
    assert m["illicit_pr_auc"] == pytest.approx(5 / 6)
    assert m["roc_auc"] == pytest.approx(0.75)
    assert m["precision"] == 1
    assert m["recall"] == 0.5
    assert m["illicit_f1"] == pytest.approx(2 / 3)
    assert m["mcc"] == pytest.approx(1 / np.sqrt(3))
    assert m["brier"] == pytest.approx(0.158125)


def test_metric_parity() -> None:
    rng = np.random.default_rng(3)
    y = rng.integers(0, 2, 100)
    p = Predictions(np.arange(100), y, rng.random(100))
    m = metrics(p)
    assert m["illicit_pr_auc"] == average_precision_score(y, p.scores)
    assert m["roc_auc"] == roc_auc_score(y, p.scores)
    assert m["mcc"] == pytest.approx(matthews_corrcoef(y, p.scores >= 0.5))


def test_collapse_undefined() -> None:
    m = metrics(pred([0.1] * 4))
    assert m["precision"] is None and m["mcc"] is None
    assert m["illicit_f1"] == 0 and m["predicted_positive_count"] == 0


@pytest.mark.parametrize(
    "scores,labels", [([0.1, float("nan")], [0, 1]), ([0.1, 1.2], [0, 1]), ([0.1, 0.2], [0, -1])]
)
def test_bad_predictions(scores: list[float], labels: list[int]) -> None:
    with pytest.raises(ValueError):
        pred(scores, labels)


def test_pair_ids_fail_closed() -> None:
    a = pred([0.1, 0.2, 0.8, 0.9])
    b = Predictions(a.ids[::-1], a.labels, a.scores)
    with pytest.raises(ValueError):
        permutation(a, b, a.ids, seed=1, resamples=10)


def test_group_bootstrap() -> None:
    groups = np.array([0, 0, 1, 1, 1])
    idx = group_indices(groups, np.random.default_rng(3))
    assert np.sum(idx == 0) == np.sum(idx == 1)
    assert np.sum(idx == 2) == np.sum(idx == 3) == np.sum(idx == 4)


def test_bootstrap_deterministic() -> None:
    p = pred([0.1, 0.4, 0.35, 0.8])
    a = bootstrap(p, p.ids, seed=4, resamples=30)
    assert a == bootstrap(p, p.ids, seed=4, resamples=30)
    z = bootstrap(p, p.ids, seed=4, resamples=30, b=p)
    assert z["intervals"]["illicit_pr_auc"]["low"] == 0
    assert z["intervals"]["illicit_pr_auc"]["high"] == 0


def test_permutation_identical_and_effect() -> None:
    a = pred([0.1, 0.2, 0.8, 0.9])
    r = permutation(a, a, a.ids, seed=2, resamples=50)
    assert r["raw_p"] == 1 and r["effect_size_ap"] == 0
    b = pred([0.9, 0.8, 0.2, 0.1])
    r = permutation(a, b, a.ids, seed=2, resamples=50)
    assert r["effect_size_ap"] == pytest.approx(1 - 5 / 12)
    assert 0 < r["raw_p"] <= 1


def test_holm() -> None:
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert holm([1, 1]) == [1, 1]


def test_isolation() -> None:
    split_isolation(np.array([0]), np.array([1]), np.array([2]))
    with pytest.raises(ValueError):
        split_isolation(np.array([0]), np.array([0]), np.array([2]))
    with pytest.raises(ValueError):
        temporal_isolation(np.array([0, 2]), np.array([1]), np.array([3]))
    with pytest.raises(ValueError):
        entity_isolation(np.array([1]), np.array([1, 2]))
    with pytest.raises(ValueError):
        transfer_contract({"shared_features": ["anonymous_0"]})


def test_failed_seed_not_dropped() -> None:
    seeds = [13, 29, 42, 71, 101]
    rows = [{"seed": s, "status": "VALID", "metrics": {"illicit_pr_auc": 0.5}} for s in seeds]
    assert aggregate_seeds(rows, seeds)["status"] == "VALID"
    rows[0]["status"] = "RESOURCE_BLOCKED"
    r = aggregate_seeds(rows, seeds)
    assert r["status"] == "PARTIAL" and r["missing_or_failed_seeds"] == [13]
    with pytest.raises(ValueError):
        aggregate_seeds(rows + rows[:1], seeds)


def test_training_ignores_test_labels(monkeypatch: pytest.MonkeyPatch) -> None:
    import copy

    import torch

    from cetra_aml.evaluation import mda_b
    from cetra_aml.evaluation.phase21.contracts import ROOT
    from cetra_aml.evaluation.phase21.seeds import seed_all, train_neural

    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
    config = mda_b.load_mda_b_config(ROOT)
    config["maximum_epochs"] = 2
    monkeypatch.setattr(mda_b, "load_mda_b_config", lambda root: config)
    rng = np.random.default_rng(11)
    inputs = mda_b.PreparedInputs(
        native=torch.tensor(rng.normal(size=(12, 3)), dtype=torch.float32),
        temporal=torch.zeros(12, 2),
        structural=torch.zeros(12, 2),
        motif=torch.zeros(12, 2),
        edge_index=torch.tensor([[0, 1, 2], [1, 2, 3]]),
        feature_policy="fixture",
        feature_fingerprint="fixture",
        topology_policy="fixture",
    )
    row = {
        "model": "gcn",
        "configuration": {"hidden_dim": 4, "layers": 1, "dropout": 0.2},
        "seed": 13,
    }
    y = np.array([0, 1] * 6, dtype=np.int8)
    seed_all(13)
    a, trace_a, _ = train_neural(
        row, copy.deepcopy(inputs), y, np.arange(8), np.array([8, 9]), ROOT
    )
    y[-2:] = 1 - y[-2:]
    seed_all(13)
    b, trace_b, _ = train_neural(
        row, copy.deepcopy(inputs), y, np.arange(8), np.array([8, 9]), ROOT
    )
    assert trace_a == trace_b
    assert all(torch.equal(a.state_dict()[k], b.state_dict()[k]) for k in a.state_dict())


def test_protocol_tamper(tmp_path: Path) -> None:
    from cetra_aml.evaluation.phase21.contracts import digest, protocol, write

    p = {"bindings": [], "seeds": [13, 29, 42, 71, 101]}
    p["fingerprint"] = digest(p)
    write(tmp_path / "evaluation_registry/phase21_protocol.yaml", p)
    assert protocol(tmp_path)["fingerprint"] == p["fingerprint"]
    p["seeds"] = [1, 2, 3, 4, 5]
    write(tmp_path / "evaluation_registry/phase21_protocol.yaml", p)
    with pytest.raises(ValueError, match="protocol changed"):
        protocol(tmp_path)


def test_result_schema_rejects_unbound() -> None:
    from cetra_aml.schema_validation import validate_record

    with pytest.raises(ValidationError):
        validate_record(
            {
                "schema_version": "1.0.0",
                "protocol_fingerprint": "a" * 64,
                "results": [{"status": "VALID"}],
            },
            "phase21_result",
        )


def test_resume_does_not_retrain(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from cetra_aml.data import mda_d
    from cetra_aml.evaluation.phase21.contracts import binding, digest, write
    from cetra_aml.evaluation.phase21.seeds import five_seed

    monkeypatch.setattr(
        mda_d,
        "load_ethereum_accounts",
        lambda *_: pytest.fail("resume must not load training data"),
    )
    artifact = tmp_path / "fixture.bin"
    artifact.write_bytes(b"fixture")
    p = {
        "fingerprint": "a" * 64,
        "five_seed_models": ["fixture"],
        "seeds": [13, 29, 42, 71, 101],
        "predictions": [
            {
                "id": "fixture",
                "dataset": "ethereum_fraud",
                "model": "histogram_gradient_boosting",
                "split": "fixture",
                "seed": 42,
            }
        ],
    }

    def cell(seed: int) -> dict:
        return {
            "id": "fixture",
            "seed": seed,
            "status": "VALID",
            "prediction": binding(artifact, tmp_path),
            "checkpoint": binding(artifact, tmp_path),
            "metrics": {"illicit_pr_auc": 0.5},
        }

    write(tmp_path / "evaluation_registry/phase21_predictive_results.json", {"results": [cell(42)]})
    for seed in [13, 29, 71, 101]:
        run_id = "phase21-train-" + digest([p["fingerprint"], "fixture", seed])[:18]
        write(tmp_path / f"evaluation_registry/phase21_seed_runs/{run_id}.json", cell(seed))
    result = five_seed(p, tmp_path)
    assert result["studies"][0]["status"] == "VALID"
    assert result["studies"][0]["completed_seeds"] == p["seeds"]


def test_bootstrap_one_class_reports_undefined() -> None:
    p = pred([0.1, 0.2], [0, 0])
    r = bootstrap(p, p.ids, seed=1, resamples=10)
    assert r["intervals"]["illicit_pr_auc"]["valid_resamples"] == 0
    assert r["intervals"]["illicit_pr_auc"]["low"] is None
