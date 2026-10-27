"""Strict chronological data access for the Phase 25H Elliptic protocol.

The historical prepared ``transaction_view.npz`` stores every native time step in
one archive.  Loading its feature or label arrays therefore materializes the
locked assessment population.  Phase 25H instead streams the registered raw
sources, decodes features and labels only for rows at or before an explicit
cutoff, and remaps the retained graph to a compact stable node index.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import numpy as np
import numpy.typing as npt

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import sha256_file

FloatArray = npt.NDArray[np.float32]
Float64Array = npt.NDArray[np.float64]
IntArray = npt.NDArray[np.int64]
UInt8Array = npt.NDArray[np.uint8]
UInt64Array = npt.NDArray[np.uint64]

LOCAL_FEATURE_DIMENSION = 93
TRAINING_END_INCLUSIVE = 34
VALIDATION_END_INCLUSIVE = 41
ASSESSMENT_END_INCLUSIVE = 49


@dataclass(frozen=True, slots=True)
class CutoffDataset:
    """Raw-source rows decoded only through one chronological cutoff."""

    transaction_ids: UInt64Array
    time_step: UInt8Array
    local_features: FloatArray
    labels: npt.NDArray[np.int8]
    edge_index: IntArray
    global_rows: IntArray
    cutoff_inclusive: int
    raw_source_sha256: dict[str, str]
    skipped_future_feature_rows: int
    skipped_future_label_rows: int
    skipped_invisible_edges: int
    causal_order_violations_excluded: int
    fingerprint: str


@dataclass(frozen=True, slots=True)
class PreprocessingState:
    """Train-only imputation and standardization state."""

    means: Float64Array
    scales: Float64Array
    keep: npt.NDArray[np.bool_]
    audit: dict[str, Any]


@dataclass(frozen=True, slots=True)
class TemporalScope:
    """Compact node/edge tensors visible at one native-time cutoff."""

    transaction_ids: UInt64Array
    time_step: UInt8Array
    features: FloatArray
    labels: npt.NDArray[np.int8]
    edge_index: IntArray
    global_rows: IntArray
    source_rows: IntArray
    cutoff_inclusive: int
    fingerprint: str


def _raw_paths(root: Path) -> dict[str, Path]:
    directory = root / "data" / "Elliptic"
    return {
        "elliptic_txs_features.csv": directory / "elliptic_txs_features.csv",
        "elliptic_txs_classes.csv": directory / "elliptic_txs_classes.csv",
        "elliptic_txs_edgelist.csv": directory / "elliptic_txs_edgelist.csv",
    }


def verify_raw_sources(root: Path, expected_sha256: dict[str, str]) -> dict[str, str]:
    """Verify all registered raw-source hashes without decoding their contents."""
    paths = _raw_paths(root)
    if set(expected_sha256) != set(paths):
        raise ValueError("raw-source fingerprint inventory is incomplete")
    actual: dict[str, str] = {}
    for name, path in paths.items():
        digest = sha256_file(path)
        if digest != expected_sha256[name]:
            raise ValueError(f"raw-source hash drift: {name}")
        actual[name] = digest
    return actual


def _load_permitted_features(
    path: Path, cutoff_inclusive: int
) -> tuple[UInt64Array, UInt8Array, FloatArray, IntArray, int]:
    identifiers: list[int] = []
    time_steps: list[int] = []
    features: list[npt.NDArray[np.float32]] = []
    global_rows: list[int] = []
    skipped = 0
    with path.open("r", encoding="utf-8", newline="") as stream:
        for global_row, raw_line in enumerate(stream):
            line = raw_line.rstrip("\r\n")
            first = line.find(",")
            second = line.find(",", first + 1)
            if first < 1 or second < 0:
                raise ValueError(f"malformed Elliptic feature row {global_row}")
            transaction_id = int(line[:first])
            time_step = int(line[first + 1 : second])
            if time_step > cutoff_inclusive:
                skipped += 1
                continue
            values = np.fromstring(line[second + 1 :], sep=",", dtype=np.float64)
            if values.size < LOCAL_FEATURE_DIMENSION:
                raise ValueError(f"short Elliptic feature row {global_row}")
            identifiers.append(transaction_id)
            time_steps.append(time_step)
            features.append(values[:LOCAL_FEATURE_DIMENSION].astype(np.float32))
            global_rows.append(global_row)
    if not features:
        raise ValueError("cutoff produced an empty Elliptic feature scope")
    return (
        np.asarray(identifiers, dtype=np.uint64),
        np.asarray(time_steps, dtype=np.uint8),
        np.stack(features).astype(np.float32, copy=False),
        np.asarray(global_rows, dtype=np.int64),
        skipped,
    )


def _load_permitted_labels(
    path: Path, identifiers: UInt64Array
) -> tuple[npt.NDArray[np.int8], int]:
    positions = {int(value): index for index, value in enumerate(identifiers)}
    labels = np.full(len(identifiers), -1, dtype=np.int8)
    observed = np.zeros(len(identifiers), dtype=np.bool_)
    skipped = 0
    with path.open("r", encoding="utf-8", newline="") as stream:
        header = stream.readline().strip()
        if header != "txId,class":
            raise ValueError("unexpected Elliptic class header")
        for row_number, raw_line in enumerate(stream, start=2):
            line = raw_line.rstrip("\r\n")
            separator = line.find(",")
            if separator < 1:
                raise ValueError(f"malformed Elliptic class row {row_number}")
            transaction_id = int(line[:separator])
            position = positions.get(transaction_id)
            if position is None:
                skipped += 1
                continue
            source_class = line[separator + 1 :]
            if source_class == "1":
                label = 1
            elif source_class == "2":
                label = 0
            elif source_class == "unknown":
                label = -1
            else:
                raise ValueError(f"unsupported Elliptic class at row {row_number}")
            labels[position] = label
            observed[position] = True
    if not bool(observed.all()):
        raise ValueError("one or more permitted feature rows have no source class")
    return labels, skipped


def _load_permitted_edges(
    path: Path, identifiers: UInt64Array, time_step: UInt8Array
) -> tuple[IntArray, int, int]:
    positions = {int(value): index for index, value in enumerate(identifiers)}
    sources: list[int] = []
    destinations: list[int] = []
    skipped = 0
    violations = 0
    with path.open("r", encoding="utf-8", newline="") as stream:
        header = stream.readline().strip()
        if header != "txId1,txId2":
            raise ValueError("unexpected Elliptic edge header")
        for row_number, raw_line in enumerate(stream, start=2):
            left, separator, right = raw_line.rstrip("\r\n").partition(",")
            if not separator:
                raise ValueError(f"malformed Elliptic edge row {row_number}")
            source = positions.get(int(left))
            destination = positions.get(int(right))
            if source is None or destination is None:
                skipped += 1
                continue
            if int(time_step[source]) > int(time_step[destination]):
                violations += 1
                continue
            sources.append(source)
            destinations.append(destination)
    return (
        np.asarray((sources, destinations), dtype=np.int64),
        skipped,
        violations,
    )


def _dataset_fingerprint(
    identifiers: UInt64Array,
    time_step: UInt8Array,
    features: FloatArray,
    labels: npt.NDArray[np.int8],
    edge_index: IntArray,
    cutoff_inclusive: int,
) -> str:
    digest = hashlib.sha256()
    for value in (identifiers, time_step, features, labels, edge_index):
        digest.update(np.ascontiguousarray(value).tobytes())
    digest.update(str(cutoff_inclusive).encode("ascii"))
    return digest.hexdigest()


def load_cutoff_dataset(
    root: Path,
    *,
    cutoff_inclusive: int,
    expected_raw_sha256: dict[str, str],
) -> CutoffDataset:
    """Decode only raw rows permitted by ``cutoff_inclusive``.

    Future feature vectors and source classes are skipped before numeric or
    semantic decoding.  Edge identifiers are retained only when both endpoints
    are already in the permitted node set, and backward-time edges are rejected.
    """
    if not TRAINING_END_INCLUSIVE <= cutoff_inclusive <= ASSESSMENT_END_INCLUSIVE:
        raise ValueError("unsupported Phase 25H cutoff")
    actual_hashes = verify_raw_sources(root, expected_raw_sha256)
    paths = _raw_paths(root)
    identifiers, time_step, features, global_rows, skipped_features = _load_permitted_features(
        paths["elliptic_txs_features.csv"], cutoff_inclusive
    )
    labels, skipped_labels = _load_permitted_labels(paths["elliptic_txs_classes.csv"], identifiers)
    edge_index, skipped_edges, violations = _load_permitted_edges(
        paths["elliptic_txs_edgelist.csv"], identifiers, time_step
    )
    return CutoffDataset(
        transaction_ids=identifiers,
        time_step=time_step,
        local_features=features,
        labels=labels,
        edge_index=edge_index,
        global_rows=global_rows,
        cutoff_inclusive=cutoff_inclusive,
        raw_source_sha256=actual_hashes,
        skipped_future_feature_rows=skipped_features,
        skipped_future_label_rows=skipped_labels,
        skipped_invisible_edges=skipped_edges,
        causal_order_violations_excluded=violations,
        fingerprint=_dataset_fingerprint(
            identifiers,
            time_step,
            features,
            labels,
            edge_index,
            cutoff_inclusive,
        ),
    )


def fit_preprocessing(features: FloatArray, train_rows: IntArray) -> PreprocessingState:
    """Fit the registered imputation/standardization rule on labeled train rows only."""
    if features.ndim != 2 or features.shape[1] != LOCAL_FEATURE_DIMENSION:
        raise ValueError("Phase 25H requires the strict 93-feature local view")
    if train_rows.ndim != 1 or not len(train_rows):
        raise ValueError("preprocessing requires non-empty training rows")
    train = features[train_rows].astype(np.float64, copy=False)
    finite = np.isfinite(train)
    counts = finite.sum(axis=0)
    means = np.divide(
        np.where(finite, train, 0.0).sum(axis=0),
        counts,
        out=np.zeros(train.shape[1], dtype=np.float64),
        where=counts > 0,
    )
    centered = np.where(finite, train - means, 0.0)
    variance = np.divide(
        (centered * centered).sum(axis=0),
        counts,
        out=np.zeros(train.shape[1], dtype=np.float64),
        where=counts > 0,
    )
    scales = np.sqrt(variance)
    keep = (counts > 0) & (scales > 0)
    if not bool(keep.any()):
        raise ValueError("feature view has no train-available nonconstant fields")
    scales[~keep] = 1.0
    return PreprocessingState(
        means=means,
        scales=scales,
        keep=keep,
        audit={
            "fit_partition": "train_labeled_steps_1_34_only",
            "input_dimension": int(features.shape[1]),
            "output_dimension": int(keep.sum()),
            "mean_checksum": stable_sha256(means.tolist()),
            "scale_checksum": stable_sha256(scales.tolist()),
            "available_feature_mask": keep.tolist(),
            "validation_or_assessment_statistics_used": False,
        },
    )


def transform_features(features: FloatArray, state: PreprocessingState) -> FloatArray:
    """Apply a frozen train-only preprocessing state to already permitted rows."""
    if features.ndim != 2 or features.shape[1] != len(state.means):
        raise ValueError("feature matrix is incompatible with preprocessing state")
    imputed = np.where(np.isfinite(features), features, state.means)
    return cast(
        FloatArray,
        ((imputed[:, state.keep] - state.means[state.keep]) / state.scales[state.keep]).astype(
            np.float32
        ),
    )


def labeled_rows(dataset: CutoffDataset, *, start_inclusive: int, end_inclusive: int) -> IntArray:
    """Return stable local indices for known labels inside a time interval."""
    mask = (
        (dataset.time_step >= start_inclusive)
        & (dataset.time_step <= end_inclusive)
        & np.isin(dataset.labels, [0, 1])
    )
    return np.flatnonzero(mask).astype(np.int64)


def build_temporal_scope(
    dataset: CutoffDataset,
    preprocessing: PreprocessingState,
    *,
    cutoff_inclusive: int,
) -> TemporalScope:
    """Filter, causally validate, and compact-remap a visible graph prefix."""
    if cutoff_inclusive > dataset.cutoff_inclusive:
        raise ValueError("scope cutoff exceeds decoded dataset cutoff")
    visible = dataset.time_step <= cutoff_inclusive
    source_rows = np.flatnonzero(visible).astype(np.int64)
    if not len(source_rows):
        raise ValueError("temporal scope is empty")
    remap = np.full(len(dataset.time_step), -1, dtype=np.int64)
    remap[source_rows] = np.arange(len(source_rows), dtype=np.int64)
    source, destination = dataset.edge_index
    permitted_edges = visible[source] & visible[destination]
    old_edges = dataset.edge_index[:, permitted_edges]
    if old_edges.size and np.any(dataset.time_step[old_edges[0]] > dataset.time_step[old_edges[1]]):
        raise ValueError("future-to-past edge entered strict temporal scope")
    edges = remap[old_edges]
    if edges.size and (int(edges.min()) < 0 or int(edges.max()) >= len(source_rows)):
        raise ValueError("stable node remapping produced an invalid endpoint")
    features = transform_features(dataset.local_features[source_rows], preprocessing)
    digest = hashlib.sha256()
    for value in (
        dataset.transaction_ids[source_rows],
        dataset.time_step[source_rows],
        features,
        dataset.labels[source_rows],
        edges,
    ):
        digest.update(np.ascontiguousarray(value).tobytes())
    digest.update(str(cutoff_inclusive).encode("ascii"))
    return TemporalScope(
        transaction_ids=dataset.transaction_ids[source_rows],
        time_step=dataset.time_step[source_rows],
        features=features,
        labels=dataset.labels[source_rows],
        edge_index=edges.astype(np.int64, copy=False),
        global_rows=dataset.global_rows[source_rows],
        source_rows=source_rows,
        cutoff_inclusive=cutoff_inclusive,
        fingerprint=digest.hexdigest(),
    )


def remap_dataset_rows(scope: TemporalScope, dataset_rows: IntArray) -> IntArray:
    """Map decoded-dataset row indices into one compact temporal scope."""
    inverse = np.full(int(scope.source_rows.max()) + 1, -1, dtype=np.int64)
    inverse[scope.source_rows] = np.arange(len(scope.source_rows), dtype=np.int64)
    if dataset_rows.size and int(dataset_rows.max()) >= len(inverse):
        raise ValueError("requested row is outside the temporal scope")
    result = inverse[dataset_rows]
    if np.any(result < 0):
        raise ValueError("requested row is not visible at the temporal cutoff")
    return result.astype(np.int64, copy=False)
