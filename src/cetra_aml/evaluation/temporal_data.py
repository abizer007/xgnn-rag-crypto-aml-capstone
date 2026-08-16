"""Leakage-safe bounded temporal-history construction for Phase 6."""

from __future__ import annotations

import json
import time
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import numpy as np
import torch
from numpy.typing import NDArray

from cetra_aml.data.integrity import sha256_file, stable_sha256
from cetra_aml.data.local import project_root
from cetra_aml.data.split_registry import validate_registered_split
from cetra_aml.evaluation.features import deterministic_stratified_sample
from cetra_aml.evaluation.gnn_data import _required, _verified_npz

IntArray = NDArray[np.int64]


@dataclass(frozen=True, slots=True)
class TemporalPartition:
    """One supervised partition with event-aligned causal endpoint histories."""

    rows: IntArray
    identifiers: torch.Tensor
    timestamps: torch.Tensor
    endpoints: torch.Tensor
    edge_features: torch.Tensor
    labels: torch.Tensor
    source_history: torch.Tensor
    destination_history: torch.Tensor
    source_mask: torch.Tensor
    destination_mask: torch.Tensor
    original_count: int
    sampled: bool


@dataclass(frozen=True, slots=True)
class Phase6TemporalData:
    """Prepared Phase 6 tensors plus causal-policy provenance."""

    node_features: torch.Tensor
    train: TemporalPartition
    validation: TemporalPartition
    test: TemporalPartition
    node_feature_names: tuple[str, ...]
    edge_feature_names: tuple[str, ...]
    history_feature_names: tuple[str, ...]
    dataset_checksum: str
    prepared_checksum: str
    graph_checksum: str
    split_id: str
    split_fingerprint: str
    split_artifact_checksum: str
    feature_fingerprint: str
    history_build_seconds: float
    temporal_policy: dict[str, Any]
    leakage_audit: dict[str, Any]


def stable_event_order(timestamps: IntArray, identifiers: IntArray) -> IntArray:
    """Return the canonical timestamp then transaction-ID event ordering."""
    if timestamps.shape != identifiers.shape or timestamps.ndim != 1:
        raise ValueError("timestamps and transaction IDs must be aligned vectors")
    return cast(IntArray, np.lexsort((identifiers, timestamps)).astype(np.int64))


def _history_values(
    history: deque[tuple[int, float, float, float]],
    current_timestamp: int,
    history_size: int,
) -> tuple[NDArray[np.float32], NDArray[np.bool_]]:
    values = np.zeros((history_size, 4), dtype=np.float32)
    mask = np.zeros(history_size, dtype=np.bool_)
    entries = list(history)
    start = history_size - len(entries)
    for offset, (timestamp, direction, amount, tx_type) in enumerate(entries, start=start):
        delta = current_timestamp - timestamp
        if delta < 0:
            raise ValueError("history contains an event beyond the causal cutoff")
        values[offset] = (direction, amount, tx_type, float(delta))
        mask[offset] = True
    return values, mask


def build_causal_histories(
    *,
    source: IntArray,
    destination: IntArray,
    timestamps: IntArray,
    identifiers: IntArray,
    split_codes: NDArray[np.uint8],
    standardized_log_amount: NDArray[np.float32],
    standardized_tx_type: NDArray[np.float32],
    selected_rows: tuple[IntArray, IntArray, IntArray],
    history_size: int,
    split_id: str,
) -> tuple[
    tuple[NDArray[np.float32], NDArray[np.float32], NDArray[np.bool_], NDArray[np.bool_]],
    ...,
]:
    """Build histories using predict-before-update and a local per-call state.

    Random-split state is updated only by training-assigned events. Temporal-split
    evaluation state may evolve through prior observed validation/test transaction
    features, never their labels. The state is local to this function and therefore
    cannot leak across experiments.
    """
    count = len(source)
    arrays = (
        destination,
        timestamps,
        identifiers,
        split_codes,
        standardized_log_amount,
        standardized_tx_type,
    )
    if history_size < 1 or any(len(value) != count for value in arrays):
        raise ValueError("causal history inputs must be aligned and history size positive")
    if split_id not in {"amlsim_stratified_random_v1", "amlsim_temporal_v1"}:
        raise ValueError(f"unsupported temporal split: {split_id}")
    partition_code = np.full(count, -1, dtype=np.int8)
    local_index = np.full(count, -1, dtype=np.int64)
    outputs: list[
        tuple[NDArray[np.float32], NDArray[np.float32], NDArray[np.bool_], NDArray[np.bool_]]
    ] = []
    for code, rows in enumerate(selected_rows):
        partition_code[rows] = code
        local_index[rows] = np.arange(len(rows), dtype=np.int64)
        outputs.append(
            (
                np.zeros((len(rows), history_size, 4), dtype=np.float32),
                np.zeros((len(rows), history_size, 4), dtype=np.float32),
                np.zeros((len(rows), history_size), dtype=np.bool_),
                np.zeros((len(rows), history_size), dtype=np.bool_),
            )
        )
    node_count = int(max(source.max(initial=0), destination.max(initial=0))) + 1
    state: list[deque[tuple[int, float, float, float]]] = [
        deque(maxlen=history_size) for _ in range(node_count)
    ]
    order = stable_event_order(timestamps, identifiers)
    for row_value in order:
        row = int(row_value)
        current_timestamp = int(timestamps[row])
        part = int(partition_code[row])
        if part >= 0:
            index = int(local_index[row])
            source_values, source_mask = _history_values(
                state[int(source[row])], current_timestamp, history_size
            )
            destination_values, destination_mask = _history_values(
                state[int(destination[row])], current_timestamp, history_size
            )
            outputs[part][0][index] = source_values
            outputs[part][1][index] = destination_values
            outputs[part][2][index] = source_mask
            outputs[part][3][index] = destination_mask
        may_update = split_id == "amlsim_temporal_v1" or int(split_codes[row]) == 0
        if may_update:
            amount = float(standardized_log_amount[row])
            tx_type = float(standardized_tx_type[row])
            # Both endpoint updates occur only after all current-event histories are captured.
            state[int(source[row])].append((current_timestamp, 1.0, amount, tx_type))
            state[int(destination[row])].append((current_timestamp, -1.0, amount, tx_type))
    return tuple(outputs)


def _partition(
    transaction: dict[str, NDArray[Any]],
    rows: IntArray,
    edge_values: NDArray[np.float64],
    histories: tuple[
        NDArray[np.float32], NDArray[np.float32], NDArray[np.bool_], NDArray[np.bool_]
    ],
    original_count: int,
) -> TemporalPartition:
    endpoints = np.stack(
        (
            transaction["source_index"][rows].astype(np.int64),
            transaction["target_index"][rows].astype(np.int64),
        )
    )
    return TemporalPartition(
        rows=rows,
        identifiers=torch.from_numpy(transaction["tx_id"][rows].astype(np.int64)),
        timestamps=torch.from_numpy(transaction["timestamp"][rows].astype(np.int64)),
        endpoints=torch.from_numpy(endpoints),
        edge_features=torch.from_numpy(edge_values.astype(np.float32)),
        labels=torch.from_numpy(transaction["fraud"][rows].astype(np.float32)),
        source_history=torch.from_numpy(histories[0]),
        destination_history=torch.from_numpy(histories[1]),
        source_mask=torch.from_numpy(histories[2]),
        destination_mask=torch.from_numpy(histories[3]),
        original_count=original_count,
        sampled=len(rows) != original_count,
    )


def load_amlsim_temporal(
    *,
    split_id: str,
    row_limits: dict[str, int | None],
    history_size: int,
    seed: int,
    root: Path | None = None,
) -> Phase6TemporalData:
    """Load AMLSim and construct sparse bounded histories under the canonical policies."""
    base = root or project_root()
    aliases = {
        "stratified_random": "amlsim_stratified_random_v1",
        "amlsim_stratified_random_v1": "amlsim_stratified_random_v1",
        "temporal": "amlsim_temporal_v1",
        "amlsim_temporal_v1": "amlsim_temporal_v1",
    }
    if split_id not in aliases:
        raise ValueError(f"unsupported Phase 6 split: {split_id}")
    canonical = aliases[split_id]
    split_key = "temporal" if canonical == "amlsim_temporal_v1" else "stratified_random"
    prepared_root = base / "data" / "prepared" / "amlsim"
    manifest = json.loads((prepared_root / "manifest.json").read_text(encoding="utf-8"))
    graph_manifest = json.loads(
        (prepared_root / "graph" / "manifest.json").read_text(encoding="utf-8")
    )
    split_path = base / "data_registry" / "split_indices" / "amlsim" / f"{canonical}.json"
    split_manifest = json.loads(split_path.read_text(encoding="utf-8"))
    validation = validate_registered_split(split_path, repository_root=base)
    if validation["valid"] is not True:
        raise ValueError(f"registered split failed immutable validation: {validation['issues']}")
    split_metadata = json.loads(
        (base / "data_registry" / "split_indices" / "amlsim" / "metadata.json").read_text(
            encoding="utf-8"
        )
    )
    transaction = _verified_npz(
        prepared_root / "transactions.npz",
        str(manifest["prepared_checksums"]["transactions.npz"]),
    )
    graph = _verified_npz(
        prepared_root / "graph" / "account_transaction_graph.npz",
        str(graph_manifest["checksum"]),
    )
    split = _verified_npz(
        base / "data_registry" / "split_indices" / "amlsim" / "indices.npz",
        str(split_metadata["checksum"]),
    )
    _required(
        transaction,
        (
            "account_ids",
            "tx_id",
            "source_index",
            "target_index",
            "amount",
            "timestamp",
            "fraud",
            "tx_type",
        ),
        "transactions.npz",
    )
    _required(graph, ("edge_ids", "source", "destination"), "graph artifact")
    _required(split, ("tx_id", split_key), "split artifact")
    if not (
        np.array_equal(transaction["tx_id"], graph["edge_ids"])
        and np.array_equal(transaction["tx_id"], split["tx_id"])
        and np.array_equal(transaction["source_index"], graph["source"])
        and np.array_equal(transaction["target_index"], graph["destination"])
    ):
        raise ValueError("transaction, graph and split artifacts are not edge-aligned")
    codes = split[split_key].astype(np.uint8)
    labels = transaction["fraud"].astype(np.int64)
    timestamps = transaction["timestamp"].astype(np.int64)
    selected: list[IntArray] = []
    originals: list[int] = []
    for offset, (name, code) in enumerate((("train", 0), ("validation", 1), ("test", 2))):
        original = np.flatnonzero(codes == code).astype(np.int64)
        rows = deterministic_stratified_sample(
            original, labels, row_limits.get(name), seed + offset
        )
        rows = rows[
            stable_event_order(timestamps[rows], transaction["tx_id"][rows].astype(np.int64))
        ]
        selected.append(rows)
        originals.append(len(original))
    train_rows, validation_rows, test_rows = selected
    if canonical == "amlsim_temporal_v1" and not (
        int(timestamps[train_rows].max()) <= 139
        and int(timestamps[validation_rows].min()) >= 140
        and int(timestamps[test_rows].min()) >= 170
    ):
        raise ValueError("temporal cutoff violation in registered split")
    node_values = np.ones((len(transaction["account_ids"]), 1), dtype=np.float32)
    edge_values = np.column_stack(
        (
            np.log1p(transaction["amount"].astype(np.float64)),
            np.log1p(timestamps.astype(np.float64)),
            transaction["tx_type"].astype(np.float64),
        )
    )
    history_started = time.perf_counter()
    histories = build_causal_histories(
        source=transaction["source_index"].astype(np.int64),
        destination=transaction["target_index"].astype(np.int64),
        timestamps=timestamps,
        identifiers=transaction["tx_id"].astype(np.int64),
        split_codes=codes,
        standardized_log_amount=edge_values[:, 0].astype(np.float32),
        standardized_tx_type=edge_values[:, 2].astype(np.float32),
        selected_rows=(train_rows, validation_rows, test_rows),
        history_size=history_size,
        split_id=canonical,
    )
    history_seconds = time.perf_counter() - history_started
    temporal_policy: dict[str, Any] = {
        "ordering": "timestamp_ascending_then_transaction_id_ascending",
        "prediction_update_order": "predict_before_update",
        "history_strategy": "bounded_last_k_account_events",
        "maximum_history": history_size,
        "event_cutoff": "strictly_before_current_event_in_canonical_order",
        "random_split_state_updates": "training_assigned_events_only",
        "temporal_split_training_cutoff": 139,
        "temporal_split_evaluation_state": "prior_observed_transaction_features_labels_hidden",
        "state_lifetime": "new_local_state_per_loader_call",
        "batch_policy": "precomputed_causally_isolated_histories",
    }
    feature_policy = {
        "node_features": ["constant_account_bias"],
        "edge_features": ["log_amount", "log_native_timestamp", "tx_type"],
        "history_features": [
            "endpoint_direction",
            "log_amount",
            "tx_type",
            "native_step_delta",
        ],
        "preprocessing": "fixed_log1p_only_no_fitted_statistics",
        "future_derived_features_used": False,
        "labels_used_for_history": False,
        "temporal_policy": temporal_policy,
    }
    partitions = tuple(
        _partition(transaction, rows, edge_values[rows], history, original)
        for rows, history, original in zip(selected, histories, originals, strict=True)
    )
    leakage_audit = {
        "status": "PASS",
        "future_events_visible": False,
        "current_event_updates_before_prediction": False,
        "same_timestamp_order": "TX_ID_ASCENDING",
        "training_timestamp_maximum": int(timestamps[train_rows].max()),
        "pretraining_maximum_timestamp": int(timestamps[train_rows].max()),
        "validation_or_test_labels_used_for_state": False,
        "full_graph_structural_features_used": False,
        "batch_induced_temporal_exchange": False,
    }
    return Phase6TemporalData(
        node_features=torch.from_numpy(node_values.astype(np.float32)),
        train=partitions[0],
        validation=partitions[1],
        test=partitions[2],
        node_feature_names=("constant_account_bias",),
        edge_feature_names=("log_amount", "log_native_timestamp", "tx_type"),
        history_feature_names=(
            "endpoint_direction",
            "log_amount",
            "tx_type",
            "native_step_delta",
        ),
        dataset_checksum=str(manifest["source_raw_checksums"][1]),
        prepared_checksum=str(manifest["prepared_checksums"]["transactions.npz"]),
        graph_checksum=str(graph_manifest["checksum"]),
        split_id=canonical,
        split_fingerprint=str(split_manifest["split_fingerprint"]),
        split_artifact_checksum=sha256_file(split_path),
        feature_fingerprint=stable_sha256(feature_policy),
        history_build_seconds=history_seconds,
        temporal_policy=temporal_policy,
        leakage_audit=leakage_audit,
    )
