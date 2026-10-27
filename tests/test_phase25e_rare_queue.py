from __future__ import annotations

import json
from pathlib import Path

from cetra_aml.evaluation.phase25_overnight import (
    _process_status,
    _recover_stale_process_state,
    discover_experiments,
    load_overnight_config,
)


def _root() -> Path:
    return Path(__file__).parents[1]


def test_phase25e_queue_is_exactly_five_matched_rare_runs() -> None:
    root = _root()
    config = load_overnight_config(root / "configs/models/phase25e/extended_rare.yaml")
    specs = discover_experiments(root, config, maximum_epochs=1000)

    assert [spec.seed for spec in specs] == [13, 29, 42, 71, 101]
    assert {spec.loss for spec in specs} == {"cetra_rare"}
    assert {spec.variant for spec in specs} == {"full"}
    assert {spec.comparison for spec in specs} == {"rare_benchmark"}
    assert config["base_training_config"] == ("configs/models/phase25c/native_motif_and_rare.yaml")
    assert config["training"]["default_maximum_epochs"] == 1000
    assert config["training"]["early_stopping_patience"] == 40
    assert config["training"]["device"] == "cuda"
    assert config["training"]["allow_cpu_fallback"] is False
    assert config["training"]["test_partition_access"] == "forbidden"


def test_stale_pid_and_running_state_are_archived_without_touching_unknown_lock(
    tmp_path: Path,
) -> None:
    registry = tmp_path / "registry"
    artifacts = tmp_path / "artifacts"
    registry.mkdir()
    artifacts.mkdir()
    dead_pid = 2_147_483_647
    assert _process_status(dead_pid) == "DEAD"
    (artifacts / "scheduler.pid").write_text(json.dumps({"pid": dead_pid}), encoding="utf-8")
    (registry / "scheduler_state.json").write_text(
        json.dumps({"pid": dead_pid, "status": "RUNNING"}), encoding="utf-8"
    )
    config = {
        "execution": {
            "pid_path": "artifacts/scheduler.pid",
            "scheduler_state_path": "registry/scheduler_state.json",
        }
    }

    recovered = _recover_stale_process_state(tmp_path, config)

    assert len(recovered) == 2
    assert not (artifacts / "scheduler.pid").exists()
    assert not (registry / "scheduler_state.json").exists()
    assert len(list(artifacts.glob("scheduler.stale-*.pid"))) == 1
    assert len(list(registry.glob("scheduler_state.stale-*.json"))) == 1
