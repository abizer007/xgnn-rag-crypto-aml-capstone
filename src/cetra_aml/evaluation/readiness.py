"""Fail-closed access to Phase 4 model-readiness and task contracts."""

from __future__ import annotations

from pathlib import Path
from typing import Any, cast

import yaml

from cetra_aml.data.local import project_root


def _yaml(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"registry must contain a mapping: {path}")
    return cast(dict[str, Any], value)


class ModelReadinessRegistry:
    """Authorize trainers only for datasets that passed every Phase 4 gate."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or project_root() / "evaluation_registry" / "phase4_model_readiness.yaml"
        self.document = _yaml(self.path)
        records = self.document.get("datasets")
        if not isinstance(records, list):
            raise ValueError("model-readiness registry must contain a datasets list")
        self.records = {str(record["dataset_identifier"]): record for record in records}

    def require_eligible(self, dataset_id: str) -> dict[str, Any]:
        """Return an eligible record or reject the dataset with its registered reason."""
        if dataset_id not in self.records:
            raise KeyError(f"dataset is absent from model-readiness registry: {dataset_id}")
        record = self.records[dataset_id]
        if record.get("phase4_eligible") is not True:
            reason = record.get("unsupported_reason", "UNSPECIFIED")
            raise ValueError(f"dataset is not Phase 4 eligible: {dataset_id}: {reason}")
        return cast(dict[str, Any], record)


def load_prediction_task(task_id: str, directory: Path | None = None) -> dict[str, Any]:
    """Load one versioned prediction task after checking its identifier."""
    root = directory or project_root() / "evaluation_registry" / "prediction_tasks"
    path = root / f"{task_id}.yaml"
    if not path.is_file():
        raise FileNotFoundError(f"prediction task is not registered: {task_id}")
    task = _yaml(path)
    if task.get("task_identifier") != task_id:
        raise ValueError(f"prediction-task identifier mismatch: {path}")
    ModelReadinessRegistry().require_eligible(str(task["dataset_identifier"]))
    return task


def load_feature_views(dataset_id: str, path: Path | None = None) -> dict[str, dict[str, Any]]:
    """Load the versioned feature-view catalog for one eligible dataset."""
    ModelReadinessRegistry().require_eligible(dataset_id)
    target = path or project_root() / "evaluation_registry" / "feature_views" / f"{dataset_id}.yaml"
    document = _yaml(target)
    if document.get("dataset_identifier") != dataset_id:
        raise ValueError(f"feature-view dataset mismatch: {target}")
    views = document.get("feature_views")
    if not isinstance(views, list):
        raise ValueError("feature-view registry must contain a feature_views list")
    result = {str(view["feature_view_identifier"]): view for view in views}
    if len(result) != len(views):
        raise ValueError("duplicate feature-view identifier")
    return cast(dict[str, dict[str, Any]], result)


def require_view_for_split(dataset_id: str, feature_view_id: str, split_id: str) -> dict[str, Any]:
    """Reject unsupported or temporally non-causal feature/split combinations."""
    views = load_feature_views(dataset_id)
    if feature_view_id not in views:
        raise KeyError(f"feature view is not registered: {feature_view_id}")
    view = views[feature_view_id]
    if view.get("status") != "AVAILABLE":
        raise ValueError(f"feature view is unavailable: {feature_view_id}: {view.get('reason')}")
    allowed = view.get("eligible_split_strategies", [])
    if split_id not in allowed:
        raise ValueError(f"feature view {feature_view_id} is not authorized for split {split_id}")
    if split_id == "temporal" and view.get("temporal_causality_status") != "CAUSAL":
        raise ValueError(
            f"temporal training refused: feature view {feature_view_id} is marked "
            f"{view.get('temporal_causality_status')}"
        )
    return view
