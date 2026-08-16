"""Prepared-artifact-only Phase 4 feature loading and deterministic sampling."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

from cetra_aml.data.integrity import sha256_file
from cetra_aml.data.local import project_root
from cetra_aml.evaluation.readiness import require_view_for_split

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int64]


@dataclass(frozen=True, slots=True)
class FeaturePartition:
    """One supervised partition with provenance-preserving identifiers."""

    identifiers: IntArray
    features: FloatArray
    labels: IntArray
    feature_names: tuple[str, ...]
    original_count: int
    sampled: bool
    class_distribution: dict[str, int]


@dataclass(frozen=True, slots=True)
class PreparedFeatureSet:
    """Train/validation/test matrices created from registered prepared artifacts."""

    train: FeaturePartition
    validation: FeaturePartition
    test: FeaturePartition
    dataset_checksum: str
    prepared_artifact_checksum: str
    split_checksum: str
    feature_view_checksum: str
    unknown_total: int
    unknown_excluded: int
    unknown_retained_context: int


def _verified_npz(path: Path, expected: str) -> dict[str, NDArray[Any]]:
    if not path.is_file():
        raise FileNotFoundError(f"required prepared artifact is absent: {path}")
    if sha256_file(path) != expected:
        raise ValueError(f"prepared artifact checksum mismatch: {path}")
    with np.load(path, allow_pickle=False) as loaded:
        return {key: loaded[key] for key in loaded.files}


def deterministic_stratified_sample(
    indices: IntArray, labels: IntArray, limit: int | None, seed: int
) -> IntArray:
    """Bound a partition without crossing split boundaries or losing a present class."""
    if limit is None or limit >= len(indices):
        return indices.copy()
    if limit < 2:
        raise ValueError("row limit must be at least two for binary supervised evaluation")
    rng = np.random.default_rng(seed)
    unique_labels = np.unique(labels[indices])
    candidates_by_label: list[NDArray[np.int64]] = []
    counts: list[int] = []
    for label in unique_labels:
        candidates = indices[labels[indices] == label].copy()
        rng.shuffle(candidates)
        proportion = len(candidates) / len(indices)
        count = max(1, min(len(candidates), round(limit * proportion)))
        candidates_by_label.append(candidates)
        counts.append(count)
    while sum(counts) > limit:
        reducible = [index for index, count in enumerate(counts) if count > 1]
        if not reducible:
            raise ValueError("row limit cannot preserve all observed classes")
        largest = max(reducible, key=lambda index: counts[index])
        counts[largest] -= 1
    selected = [values[:count] for values, count in zip(candidates_by_label, counts, strict=True)]
    result = np.concatenate(selected)
    if len(result) < limit:
        remaining = np.setdiff1d(indices, result, assume_unique=False)
        rng.shuffle(remaining)
        result = np.concatenate((result, remaining[: limit - len(result)]))
    result.sort()
    return cast(IntArray, result.astype(np.int64, copy=False))


class AMLSimFeatureLoader:
    """Load only checksum-verified AMLSim Phase 3 outputs for Phase 4."""

    def __init__(self, root: Path | None = None) -> None:
        self.root = root or project_root()
        prepared_root = self.root / "data" / "prepared" / "amlsim"
        self.prepared_manifest = json.loads(
            (prepared_root / "manifest.json").read_text(encoding="utf-8")
        )
        self.split_manifest = json.loads(
            (self.root / "data_registry" / "split_indices" / "amlsim" / "metadata.json").read_text(
                encoding="utf-8"
            )
        )
        self.prepared_root = prepared_root

    def _load_arrays(self, feature_view_id: str) -> tuple[dict[str, NDArray[Any]], ...]:
        checksums = self.prepared_manifest["prepared_checksums"]
        transaction = _verified_npz(
            self.prepared_root / "transactions.npz", str(checksums["transactions.npz"])
        )
        split = _verified_npz(
            self.root / "data_registry" / "split_indices" / "amlsim" / "indices.npz",
            str(self.split_manifest["checksum"]),
        )
        structural: dict[str, NDArray[Any]] = {}
        temporal: dict[str, NDArray[Any]] = {}
        if feature_view_id in {"F2", "F4", "F6", "F7"}:
            manifest = json.loads(
                (self.prepared_root / "structural_features" / "manifest.json").read_text(
                    encoding="utf-8"
                )
            )
            structural = _verified_npz(
                self.prepared_root / "structural_features" / "node_features.npz",
                str(manifest["checksum"]),
            )
        if feature_view_id in {"F3", "F5", "F6", "F7"}:
            manifest = json.loads(
                (self.prepared_root / "temporal_features" / "manifest.json").read_text(
                    encoding="utf-8"
                )
            )
            if (
                manifest.get("causal") is not True
                or manifest.get("future_records_used") is not False
            ):
                raise ValueError("temporal feature manifest is not fail-closed causal")
            temporal = _verified_npz(
                self.prepared_root / "temporal_features" / "transaction_features.npz",
                str(manifest["checksum"]),
            )
        return transaction, split, structural, temporal

    @staticmethod
    def _matrix(
        feature_view_id: str,
        rows: IntArray,
        transaction: dict[str, NDArray[Any]],
        structural: dict[str, NDArray[Any]],
        temporal: dict[str, NDArray[Any]],
    ) -> tuple[FloatArray, tuple[str, ...]]:
        columns: list[FloatArray] = []
        names: list[str] = []
        if feature_view_id == "F0":
            columns.append(transaction["amount"][rows].astype(np.float64))
            names.append("amount")
        if feature_view_id in {"F1", "F4", "F5", "F6", "F7"}:
            direct = ("amount", "timestamp", "tx_type")
            for name in direct:
                columns.append(transaction[name][rows].astype(np.float64))
                names.append(name)
        if feature_view_id in {"F2", "F4", "F6", "F7"}:
            structural_names = tuple(
                name for name in structural if name not in {"node_ids", "weak_component_id"}
            )
            for side, index_name in (
                ("source", "source_index"),
                ("destination", "target_index"),
            ):
                node_rows = transaction[index_name][rows].astype(np.int64)
                for name in structural_names:
                    columns.append(structural[name][node_rows].astype(np.float64))
                    names.append(f"{side}_{name}")
        if feature_view_id in {"F3", "F5", "F6", "F7"}:
            for name in ("previous_outgoing", "previous_incoming"):
                columns.append(temporal[name][rows].astype(np.float64))
                names.append(name)
            windows = temporal["windows"].astype(np.int64)
            for direction in ("outgoing", "incoming"):
                values = temporal[f"rolling_{direction}_count"][rows].astype(np.float64)
                for index, window in enumerate(windows):
                    columns.append(values[:, index])
                    names.append(f"rolling_{direction}_count_w{int(window)}")
        if feature_view_id == "F7":
            raise ValueError(
                "F7 is not available for AMLSim: source-alert motif scope leaks target"
            )
        if not columns:
            raise ValueError(f"unsupported feature view: {feature_view_id}")
        return np.column_stack(columns), tuple(names)

    def load(
        self,
        *,
        feature_view_id: str,
        split_id: str,
        row_limits: dict[str, int | None],
        seed: int,
    ) -> PreparedFeatureSet:
        """Validate manifests, preserve splits and materialize bounded feature partitions."""
        view = require_view_for_split("amlsim", feature_view_id, split_id)
        transaction, split, structural, temporal = self._load_arrays(feature_view_id)
        if not np.array_equal(transaction["tx_id"], split["tx_id"]):
            raise ValueError("prepared transaction and split identifiers do not align")
        labels = transaction["fraud"].astype(np.int64)
        codes = split[split_id]
        parts: list[FeaturePartition] = []
        for offset, (name, code) in enumerate((("train", 0), ("validation", 1), ("test", 2))):
            original = np.flatnonzero(codes == code).astype(np.int64)
            selected = deterministic_stratified_sample(
                original, labels, row_limits.get(name), seed + offset
            )
            matrix, names = self._matrix(
                feature_view_id, selected, transaction, structural, temporal
            )
            selected_labels = labels[selected]
            distribution = {
                "positive": int(selected_labels.sum()),
                "negative": int(len(selected_labels) - selected_labels.sum()),
            }
            if min(distribution.values()) == 0:
                raise ValueError(f"sampled {name} partition lacks both supervised classes")
            parts.append(
                FeaturePartition(
                    identifiers=transaction["tx_id"][selected].astype(np.int64),
                    features=matrix,
                    labels=selected_labels,
                    feature_names=names,
                    original_count=len(original),
                    sampled=len(selected) != len(original),
                    class_distribution=distribution,
                )
            )
        identifier_sets = [set(part.identifiers.tolist()) for part in parts]
        if any(
            identifier_sets[left] & identifier_sets[right]
            for left, right in ((0, 1), (0, 2), (1, 2))
        ):
            raise ValueError("train/validation/test identifier overlap detected")
        return PreparedFeatureSet(
            train=parts[0],
            validation=parts[1],
            test=parts[2],
            dataset_checksum=str(self.prepared_manifest["source_raw_checksums"][1]),
            prepared_artifact_checksum=str(
                self.prepared_manifest["prepared_checksums"]["transactions.npz"]
            ),
            split_checksum=str(self.split_manifest["checksum"]),
            feature_view_checksum=str(view["configuration_hash"]),
            unknown_total=int(self.prepared_manifest["unknown_label_count"]),
            unknown_excluded=0,
            unknown_retained_context=0,
        )
