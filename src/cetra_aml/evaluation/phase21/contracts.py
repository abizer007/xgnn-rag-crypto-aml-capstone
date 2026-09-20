"""Fail-closed data, split, transfer, and artifact contracts."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import yaml

from cetra_aml.data.local import atomic_write_text, sha256_file

Array = npt.NDArray[Any]
ROOT = Path(__file__).resolve().parents[4]


def read(path: Path) -> Any:
    """Read one explicit public registry; never discover human annotation files."""
    text = path.read_text(encoding="utf-8-sig")
    return json.loads(text) if path.suffix == ".json" else yaml.safe_load(text)


def write(path: Path, value: Any) -> None:
    """Atomically write finite JSON (also valid YAML)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def digest(value: Any) -> str:
    """Hash canonical JSON without nonfinite values."""
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def array_digest(value: Array) -> str:
    """Bind dtype, shape and exact contiguous array contents."""
    return hashlib.sha256(
        str(value.dtype).encode()
        + str(value.shape).encode()
        + np.ascontiguousarray(value).tobytes()
    ).hexdigest()


def binding(path: Path, root: Path = ROOT) -> dict[str, str]:
    """Bind an existing artifact by SHA-256."""
    return {"path": path.relative_to(root).as_posix(), "sha256": sha256_file(path)}


def check_binding(value: dict[str, Any], root: Path = ROOT) -> Path:
    """Reject missing, escaped or modified artifacts before use."""
    path = (root / str(value["path"])).resolve()
    if (
        not path.is_relative_to(root.resolve())
        or not path.is_file()
        or sha256_file(path) != value["sha256"]
    ):
        raise ValueError(f"artifact binding mismatch: {value['path']}")
    return path


@dataclass(frozen=True)
class Predictions:
    """One native binary task with exact ordered, unique target identifiers."""

    ids: Array
    labels: Array
    scores: Array

    def __post_init__(self) -> None:
        if any(a.ndim != 1 for a in (self.ids, self.labels, self.scores)) or not len(self.ids):
            raise ValueError("nonempty one-dimensional arrays required")
        if len(self.ids) != len(self.labels) or len(self.ids) != len(self.scores):
            raise ValueError("prediction alignment mismatch")
        if len(np.unique(self.ids)) != len(self.ids):
            raise ValueError("duplicate target identifiers")
        if not np.isin(self.labels, [0, 1]).all():
            raise ValueError("unknown labels must not enter metrics")
        if not np.isfinite(self.scores).all() or ((self.scores < 0) | (self.scores > 1)).any():
            raise ValueError("invalid probability")

    def aligned(self, other: Predictions) -> None:
        """Require identical order and labels; no post-hoc intersection."""
        if not np.array_equal(self.ids, other.ids) or not np.array_equal(self.labels, other.labels):
            raise ValueError("paired target IDs/labels do not align")


def split_isolation(train: Array, validation: Array, test: Array) -> None:
    """Reject duplicate or overlapping partition memberships."""
    for a in (train, validation, test):
        if len(a) != len(np.unique(a)) or not len(a):
            raise ValueError("empty/duplicate partition")
    if any(
        np.intersect1d(a, b).size
        for a, b in ((train, validation), (train, test), (validation, test))
    ):
        raise ValueError("split leakage")


def temporal_isolation(train: Array, validation: Array, test: Array) -> None:
    """Require ordered, non-overlapping temporal boundaries."""
    if not all(a.size and np.isfinite(a).all() for a in (train, validation, test)) or not (
        train.max() < validation.min() and validation.max() < test.min()
    ):
        raise ValueError("temporal leakage")


def entity_isolation(train: Array, test: Array) -> None:
    """Check entity isolation, independently from row isolation."""
    if not train.size or not test.size or np.intersect1d(train, test).size:
        raise ValueError("entity isolation unavailable or violated")


def transfer_contract(value: dict[str, Any]) -> None:
    """Reject invented semantics and target-test normalization."""
    if (
        not value.get("shared_features")
        or value.get("semantic_equivalence") != "VERIFIED"
        or value.get("normalization_partition") != "source_train"
        or not value.get("unit_mapping")
        or not value.get("target_mapping")
    ):
        raise ValueError("TRANSFER_NOT_EVALUABLE_FEATURE_SEMANTICS")


def protocol(root: Path = ROOT) -> dict[str, Any]:
    """Load and verify an immutable protocol and all frozen input bindings."""
    value: dict[str, Any] = read(root / "evaluation_registry/phase21_protocol.yaml")
    fingerprint = value.pop("fingerprint")
    if digest(value) != fingerprint:
        raise ValueError("protocol changed: versioned amendment required")
    value["fingerprint"] = fingerprint
    for artifact in value["bindings"]:
        check_binding(artifact, root)
    return value
