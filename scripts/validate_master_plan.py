"""Validate one-to-one coverage and referential integrity of the master ledger."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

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


def load_yaml(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a mapping")
    return value


def canonical_titles() -> dict[int, str]:
    text = (ROOT / "docs/canonical_200_point_plan.md").read_text(encoding="utf-8")
    pairs = [
        (int(m.group(1)), m.group(2)) for m in re.finditer(r"(?m)^(\d+)\. \*\*(.+)\*\*$", text)
    ]
    if len(pairs) != 200 or [number for number, _ in pairs] != list(range(1, 201)):
        raise ValueError("canonical plan does not contain exactly the ordered tasks 1..200")
    return dict(pairs)


def expected_phase(number: int) -> int:
    return next(
        phase for phase, (start, end) in enumerate(PHASE_RANGES, 1) if start <= number <= end
    )


def validate() -> list[str]:
    errors: list[str] = []
    canonical = canonical_titles()
    ledger = load_yaml(ROOT / "planning/master_work_breakdown.yaml")
    datasets = {item["id"] for item in load_yaml(ROOT / "data_registry/datasets.yaml")["datasets"]}
    metric_registry = load_yaml(ROOT / "evaluation_registry/metrics.yaml")
    metrics = {item["id"] for item in metric_registry["metrics"]}
    tasks = ledger.get("tasks")
    if not isinstance(tasks, list):
        return ["ledger tasks must be a list"]
    ids = [task.get("id") for task in tasks]
    numbers = [task.get("canonical_number") for task in tasks]
    expected_ids = {f"P{number:03d}" for number in range(1, 201)}
    for missing in sorted(expected_ids - set(ids)):
        errors.append(f"missing task ID {missing}")
    for duplicate in sorted({item for item in ids if ids.count(item) > 1}):
        errors.append(f"duplicate task ID {duplicate}")
    for missing in sorted(set(range(1, 201)) - set(numbers)):
        errors.append(f"missing canonical number {missing}")
    for duplicate in sorted({item for item in numbers if numbers.count(item) > 1}):
        errors.append(f"duplicate canonical number {duplicate}")
    known_ids = set(ids)
    for task in tasks:
        task_id = task.get("id", "UNKNOWN")
        number = task.get("canonical_number")
        if not isinstance(number, int) or number not in canonical:
            errors.append(f"{task_id}: invalid canonical number")
            continue
        if task.get("canonical_title") != canonical[number]:
            errors.append(f"{task_id}: title differs from canonical plan")
        if task.get("phase") != expected_phase(number):
            errors.append(f"{task_id}: incorrect phase assignment")
        for dependency in task.get("dependencies", []):
            if dependency not in known_ids:
                errors.append(f"{task_id}: unknown dependency {dependency}")
        if not task.get("acceptance_criteria"):
            errors.append(f"{task_id}: no acceptance criteria")
        if not task.get("expected_outputs"):
            errors.append(f"{task_id}: no expected output")
        artifacts = task.get("artifacts", [])
        if task.get("status") == "complete":
            if not artifacts:
                errors.append(f"{task_id}: complete without recorded artifact")
            for artifact in artifacts:
                if not (ROOT / artifact).exists():
                    errors.append(f"{task_id}: recorded artifact does not exist: {artifact}")
        for dataset in task.get("datasets", []):
            if dataset not in datasets:
                errors.append(f"{task_id}: unknown dataset {dataset}")
        for metric in task.get("evaluation_metrics", []):
            if metric not in metrics:
                errors.append(f"{task_id}: unknown metric {metric}")
        if task.get("primary_selection_metric") == "accuracy":
            errors.append(f"{task_id}: accuracy cannot be the primary selection metric")
    if metric_registry.get("default_primary_metric") == "accuracy":
        errors.append("accuracy cannot be the registry default primary metric")
    accuracy = next((item for item in metric_registry["metrics"] if item["id"] == "accuracy"), None)
    if accuracy is None or accuracy.get("primary_eligible") is not False:
        errors.append("accuracy must be registered as ineligible for primary selection")
    return errors


def main() -> int:
    try:
        errors = validate()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"master plan validation failed: {exc}", file=sys.stderr)
        return 1
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
