from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import torch

from cetra_aml.data.local import sha256_file
from cetra_aml.evaluation.phase25_overnight import (
    TRAINER_IDENTITY_SHA256,
    ExperimentSpec,
    RuntimePolicy,
    ShutdownController,
    _atomic_torch_save,
    _capture_rng_state,
    _iter_protected_source_files,
    _load_checkpoint,
    _restore_rng_state,
    load_overnight_config,
    reusable_success,
    runtime_budget_expired,
    unresolved_convergence,
)


def _root() -> Path:
    return Path(__file__).parents[1]


def _spec(tmp_path: Path, fingerprint: str = "a" * 64) -> ExperimentSpec:
    source = tmp_path / "source.json"
    source.write_text("{}\n", encoding="utf-8")
    return ExperimentSpec(
        priority=10,
        family="test",
        comparison="motif_ablation",
        variant="full",
        loss="inverse_frequency_bce",
        seed=42,
        source_record_path=source,
        source_record={"experiment_id": "phase25c-source"},
        configuration_fingerprint=fingerprint,
        experiment_id=f"phase25o-test-{fingerprint[:12]}",
        artifact_root=tmp_path / "artifacts",
        registry_path=tmp_path / "record.json",
    )


def test_source_preservation_scope_excludes_later_phase_documents(tmp_path: Path) -> None:
    docs = tmp_path / "docs/phase25"
    docs.mkdir(parents=True)
    for name in (
        "phase25a_completion_report.md",
        "phase25c_completion_report.md",
        "phase25d_completion_report.md",
        "overnight_training_summary.md",
    ):
        (docs / name).write_text(name, encoding="utf-8")

    protected = {
        path.relative_to(tmp_path).as_posix() for path in _iter_protected_source_files(tmp_path)
    }

    assert protected == {
        "docs/phase25/phase25a_completion_report.md",
        "docs/phase25/phase25c_completion_report.md",
    }


def test_overnight_config_freezes_cuda_firewalls_and_extended_policy() -> None:
    config = load_overnight_config(_root() / "configs/models/phase25/overnight_training.yaml")
    training = config["training"]
    scientific = config["scientific_contract"]
    assert training["device"] == "cuda"
    assert training["allow_cpu_fallback"] is False
    assert training["default_maximum_epochs"] == 1000
    assert training["configurable_maximum_epochs"] == 2000
    assert 30 <= training["early_stopping_patience"] <= 50
    assert training["test_partition_access"] == "forbidden"
    assert scientific["amlsim_test_features_tensorized"] is False
    assert scientific["amlsim_test_labels_used"] is False
    assert scientific["exact_continuation_from_phase25c_claimed"] is False
    assert TRAINER_IDENTITY_SHA256 == (
        "c64dacfc2c2df0a6c58edb54ba57115af63b9e8fab3c37101246f1f494944b9d"
    )


def test_ceiling_classifier_distinguishes_natural_stop_from_late_improvement() -> None:
    eligibility = {
        "promising_best_epoch_tail": 20,
        "trailing_window_epochs": 20,
        "minimum_trailing_ap_gain": 0.0001,
    }
    history = [{"validation_average_precision": 0.1 + epoch / 10_000.0} for epoch in range(1, 201)]
    ceiling_record: dict[str, Any] = {
        "training": {"maximum_epochs": 200, "stopped_epoch": 200, "best_epoch": 200}
    }
    natural_record: dict[str, Any] = {
        "training": {"maximum_epochs": 200, "stopped_epoch": 80, "best_epoch": 60}
    }
    assert unresolved_convergence(ceiling_record, history, eligibility)[0] is True
    assert unresolved_convergence(natural_record, history[:80], eligibility)[0] is False


def test_rng_and_checkpoint_round_trip_preserves_identity(tmp_path: Path) -> None:
    spec = _spec(tmp_path)
    torch.manual_seed(71)
    state = _capture_rng_state()
    expected = torch.rand(4)
    _restore_rng_state(state)
    assert torch.equal(torch.rand(4), expected)
    checkpoint = {
        "configuration_fingerprint": spec.configuration_fingerprint,
        "experiment_id": spec.experiment_id,
        "test_partition_accessed": False,
        "rng_state": state,
    }
    path = tmp_path / "latest_checkpoint.pt"
    _atomic_torch_save(path, checkpoint)
    loaded = _load_checkpoint(path, spec)
    assert loaded["experiment_id"] == spec.experiment_id
    assert loaded["configuration_fingerprint"] == spec.configuration_fingerprint


def test_duplicate_prevention_requires_schema_and_artifact_fingerprints(
    tmp_path: Path,
) -> None:
    spec = _spec(tmp_path)
    artifact = tmp_path / "artifact.json"
    artifact.write_text("{}\n", encoding="utf-8")
    entry = {"path": artifact.relative_to(tmp_path).as_posix(), "sha256": sha256_file(artifact)}
    record = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25_OVERNIGHT",
        "experiment_id": spec.experiment_id,
        "identity": {
            "comparison": "motif_ablation",
            "variant": "full",
            "loss": "inverse_frequency_bce",
            "seed": 42,
        },
        "status": "SUCCEEDED",
        "configuration_fingerprint": spec.configuration_fingerprint,
        "dataset": {"dataset_id": "amlsim", "prepared_checksum": "fixture"},
        "split": {
            "split_id": "amlsim_temporal_v1",
            "split_fingerprint": "fixture",
            "split_checksum": "fixture",
            "test_partition_loaded": False,
            "test_labels_used": False,
        },
        "model": {"name": "cetra_motif", "variant": "full", "configuration": {}},
        "training": {
            "seed": 42,
            "loss": "inverse_frequency_bce",
            "maximum_epochs": 1000,
            "minimum_diagnostic_epochs": 30,
            "early_stopping_patience": 40,
            "minimum_meaningful_improvement": 0.0001,
            "stopped_epoch": 50,
            "selection_metric": "validation_average_precision",
            "training_seconds": 1.0,
            "resume_count": 0,
            "continuation_mode": "fresh_versioned_run",
        },
        "selection": {
            "best_validation_average_precision": 0.5,
            "best_epoch": 40,
            "test_labels_used": False,
        },
        "gpu": {"requested": "cuda", "resolved": "cuda:0", "monitor": {}},
        "artifacts": {
            "latest_checkpoint": entry,
            "learning_curve": entry,
            "gpu_samples": entry,
        },
        "provenance": {
            "source_phase25c_experiment_id": "phase25c-source",
            "source_phase25c_record_sha256": "b" * 64,
        },
        "test_partition_accessed": False,
    }
    spec.registry_path.write_text(__import__("json").dumps(record), encoding="utf-8")
    assert reusable_success(tmp_path, spec) is True
    artifact.write_text("changed\n", encoding="utf-8")
    try:
        reusable_success(tmp_path, spec)
    except ValueError as exc:
        assert "checksum mismatch" in str(exc)
    else:
        raise AssertionError("checksum-corrupt completed evidence was reused")


def test_shutdown_and_runtime_budget_are_bounded() -> None:
    controller = ShutdownController()
    controller.request("TEST_INTERRUPT")
    assert controller.requested.is_set()
    assert controller.reason == "TEST_INTERRUPT"
    policy = RuntimePolicy(
        deadline_monotonic=time.monotonic() - 1.0,
        maximum_epochs=1000,
        minimum_epochs=30,
        patience=40,
        minimum_improvement=0.0001,
        checkpoint_interval=5,
        progress_interval=1,
    )
    assert runtime_budget_expired(policy) is True
