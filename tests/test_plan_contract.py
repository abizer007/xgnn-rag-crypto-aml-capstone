from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PHASE_RANGES = [
    (1, 5),
    (6, 14),
    (15, 19),
    (20, 21),
    (22, 25),
    (26, 28),
    (29, 33),
    (34, 42),
    (43, 51),
    (52, 59),
    (60, 68),
    (69, 78),
    (79, 83),
    (84, 93),
    (94, 102),
    (103, 108),
    (109, 115),
    (116, 126),
    (127, 137),
    (138, 150),
    (151, 168),
    (169, 185),
    (186, 193),
    (194, 200),
]


def ledger() -> dict[str, object]:
    return yaml.safe_load(
        (ROOT / "planning/master_work_breakdown.yaml").read_text(encoding="utf-8")
    )


def test_canonical_plan_contains_exactly_200_items() -> None:
    text = (ROOT / "docs/canonical_200_point_plan.md").read_text(encoding="utf-8")
    numbers = [int(value) for value in re.findall(r"(?m)^(\d+)\. \*\*.+\*\*$", text)]
    assert numbers == list(range(1, 201))


def test_master_ledger_contains_p001_to_p200_exactly_once() -> None:
    tasks = ledger()["tasks"]
    assert isinstance(tasks, list)
    assert [task["id"] for task in tasks] == [f"P{i:03d}" for i in range(1, 201)]


def test_phase_mappings_are_exact() -> None:
    tasks = ledger()["tasks"]
    assert isinstance(tasks, list)
    for phase, (start, end) in enumerate(PHASE_RANGES, 1):
        assert [task["canonical_number"] for task in tasks if task["phase"] == phase] == list(
            range(start, end + 1)
        )


def registry_references() -> tuple[list[dict[str, object]], set[str], set[str]]:
    tasks = ledger()["tasks"]
    assert isinstance(tasks, list)
    dataset_doc = yaml.safe_load((ROOT / "data_registry/datasets.yaml").read_text(encoding="utf-8"))
    metric_doc = yaml.safe_load(
        (ROOT / "evaluation_registry/metrics.yaml").read_text(encoding="utf-8")
    )
    datasets = {item["id"] for item in dataset_doc["datasets"]}
    metrics = {item["id"] for item in metric_doc["metrics"]}
    return tasks, datasets, metrics


def test_all_dataset_references_resolve() -> None:
    tasks, datasets, _ = registry_references()
    assert all(set(task["datasets"]) <= datasets for task in tasks)


def test_all_metric_references_resolve() -> None:
    tasks, _, metrics = registry_references()
    assert all(set(task["evaluation_metrics"]) <= metrics for task in tasks)


def test_all_dependencies_resolve() -> None:
    tasks, _, _ = registry_references()
    task_ids = {task["id"] for task in tasks}
    assert all(set(task["dependencies"]) <= task_ids for task in tasks)


def test_completed_tasks_have_existing_artifact_evidence() -> None:
    tasks = ledger()["tasks"]
    assert isinstance(tasks, list)
    for task in tasks:
        if task["status"] == "complete":
            assert task["artifacts"]
            assert all((ROOT / artifact).exists() for artifact in task["artifacts"])
