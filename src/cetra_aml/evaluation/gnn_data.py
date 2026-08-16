"""Leakage-safe AMLSim graph loading for static Phase 5 GNN baselines."""

from __future__ import annotations

import json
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

IntArray = NDArray[np.int64]


@dataclass(frozen=True, slots=True)
class GraphPartition:
    """Supervised transaction edges belonging to one immutable partition."""

    rows: IntArray
    identifiers: torch.Tensor
    edge_index: torch.Tensor
    edge_features: torch.Tensor
    labels: torch.Tensor
    original_count: int
    sampled: bool


@dataclass(frozen=True, slots=True)
class Phase5GraphData:
    """Prepared sparse tensors and provenance for one Phase 5 split regime."""

    node_features: torch.Tensor
    message_edge_index: torch.Tensor
    train: GraphPartition
    validation: GraphPartition
    test: GraphPartition
    node_feature_names: tuple[str, ...]
    edge_feature_names: tuple[str, ...]
    dataset_checksum: str
    prepared_checksum: str
    graph_checksum: str
    split_id: str
    split_fingerprint: str
    split_artifact_checksum: str
    feature_fingerprint: str
    leakage_audit: dict[str, Any]


def _required(arrays: dict[str, NDArray[Any]], names: tuple[str, ...], source: str) -> None:
    missing = sorted(set(names) - set(arrays))
    if missing:
        raise ValueError(f"{source} missing required features: {missing}")


def _verified_npz(path: Path, checksum: str) -> dict[str, NDArray[Any]]:
    if not path.is_file():
        raise FileNotFoundError(f"required prepared artifact is absent: {path}")
    if sha256_file(path) != checksum:
        raise ValueError(f"prepared artifact checksum mismatch: {path}")
    with np.load(path, allow_pickle=False) as loaded:
        return {name: loaded[name] for name in loaded.files}


def _standardize(train: NDArray[np.float64], values: NDArray[np.float64]) -> NDArray[np.float64]:
    if not np.isfinite(train).all() or not np.isfinite(values).all():
        raise ValueError("Phase 5 features must be finite before preprocessing")
    mean = train.mean(axis=0)
    scale = train.std(axis=0)
    scale[scale < 1e-12] = 1.0
    return cast(NDArray[np.float64], (values - mean) / scale)


def _account_features(
    node_count: int,
    source: IntArray,
    destination: IntArray,
    amount: NDArray[np.float64],
) -> NDArray[np.float64]:
    incoming = np.bincount(destination, minlength=node_count).astype(np.float64)
    outgoing = np.bincount(source, minlength=node_count).astype(np.float64)
    incoming_amount = np.bincount(destination, weights=amount, minlength=node_count)
    outgoing_amount = np.bincount(source, weights=amount, minlength=node_count)
    values = np.column_stack(
        (
            np.log1p(incoming),
            np.log1p(outgoing),
            np.log1p(incoming_amount),
            np.log1p(outgoing_amount),
        )
    )
    return _standardize(values, values)


def _edge_matrix(transaction: dict[str, NDArray[Any]], rows: IntArray) -> NDArray[np.float64]:
    return np.column_stack(
        (
            np.log1p(transaction["amount"][rows].astype(np.float64)),
            transaction["timestamp"][rows].astype(np.float64),
            transaction["tx_type"][rows].astype(np.float64),
        )
    )


def audit_topology_policy(
    split_codes: NDArray[Any],
    message_rows: IntArray,
    timestamps: IntArray,
    *,
    split_id: str,
) -> dict[str, Any]:
    """Fail closed if any held-out or future transaction enters message passing."""
    if message_rows.ndim != 1 or message_rows.size == 0:
        raise ValueError("message topology must contain training transaction rows")
    if int(message_rows.min()) < 0 or int(message_rows.max()) >= len(split_codes):
        raise ValueError("message topology references a missing transaction row")
    visible_codes = split_codes[message_rows]
    if np.any(visible_codes != 0):
        raise ValueError("future or held-out edges are visible to message passing")
    maximum = int(timestamps[message_rows].max())
    temporal = split_id == "amlsim_temporal_v1"
    if temporal and maximum > 139:
        raise ValueError("future edge exceeds the temporal training cutoff")
    return {
        "status": "PASS",
        "topology_policy": "STRICT_TRAIN_EDGES_ONLY",
        "message_edge_count": len(message_rows),
        "message_edges_equal_selected_training_edges": True,
        "validation_edges_visible": False,
        "test_edges_visible": False,
        "future_edges_visible": False,
        "full_graph_structural_features_used": False,
        "temporal_cutoffs_enforced": temporal,
        "training_timestamp_maximum": maximum,
    }


def _partition(
    transaction: dict[str, NDArray[Any]],
    rows: IntArray,
    edge_features: NDArray[np.float64],
    original_count: int,
) -> GraphPartition:
    endpoints = np.stack(
        (
            transaction["source_index"][rows].astype(np.int64),
            transaction["target_index"][rows].astype(np.int64),
        )
    )
    return GraphPartition(
        rows=rows,
        identifiers=torch.from_numpy(transaction["tx_id"][rows].astype(np.int64)),
        edge_index=torch.from_numpy(endpoints),
        edge_features=torch.from_numpy(edge_features.astype(np.float32)),
        labels=torch.from_numpy(transaction["fraud"][rows].astype(np.float32)),
        original_count=original_count,
        sampled=len(rows) != original_count,
    )


def load_amlsim_graph(
    *,
    split_id: str,
    row_limits: dict[str, int | None],
    seed: int,
    root: Path | None = None,
) -> Phase5GraphData:
    """Load checksum-verified AMLSim tensors under a strict train-edge topology policy."""
    base = root or project_root()
    aliases = {
        "stratified_random": "amlsim_stratified_random_v1",
        "amlsim_stratified_random_v1": "amlsim_stratified_random_v1",
        "temporal": "amlsim_temporal_v1",
        "amlsim_temporal_v1": "amlsim_temporal_v1",
    }
    if split_id not in aliases:
        raise ValueError(f"unsupported Phase 5 split: {split_id}")
    canonical = aliases[split_id]
    split_key = "temporal" if canonical == "amlsim_temporal_v1" else "stratified_random"
    prepared_root = base / "data" / "prepared" / "amlsim"
    manifest = json.loads((prepared_root / "manifest.json").read_text(encoding="utf-8"))
    graph_manifest = json.loads(
        (prepared_root / "graph" / "manifest.json").read_text(encoding="utf-8")
    )
    split_path = base / "data_registry" / "split_indices" / "amlsim" / f"{canonical}.json"
    split_manifest = json.loads(split_path.read_text(encoding="utf-8"))
    split_validation = validate_registered_split(split_path, repository_root=base)
    if split_validation["valid"] is not True:
        raise ValueError(
            f"registered split failed immutable validation: {split_validation['issues']}"
        )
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
    _required(graph, ("node_ids", "edge_ids", "source", "destination"), "graph artifact")
    _required(split, ("tx_id", split_key), "split artifact")
    if not (
        np.array_equal(transaction["tx_id"], graph["edge_ids"])
        and np.array_equal(transaction["tx_id"], split["tx_id"])
        and np.array_equal(transaction["source_index"], graph["source"])
        and np.array_equal(transaction["target_index"], graph["destination"])
    ):
        raise ValueError("transaction, graph and split artifacts are not edge-aligned")
    codes = split[split_key]
    labels = transaction["fraud"].astype(np.int64)
    selected: list[IntArray] = []
    originals: list[int] = []
    for offset, (name, code) in enumerate((("train", 0), ("validation", 1), ("test", 2))):
        original = np.flatnonzero(codes == code).astype(np.int64)
        rows = deterministic_stratified_sample(
            original, labels, row_limits.get(name), seed + offset
        )
        selected.append(rows)
        originals.append(len(original))
    train_rows, validation_rows, test_rows = selected
    if canonical == "amlsim_temporal_v1":
        timestamps = transaction["timestamp"].astype(np.int64)
        if not (
            int(timestamps[train_rows].max()) <= 139
            and int(timestamps[validation_rows].min()) >= 140
            and int(timestamps[test_rows].min()) >= 170
        ):
            raise ValueError("temporal cutoff violation in registered split")
    train_source = transaction["source_index"][train_rows].astype(np.int64)
    train_destination = transaction["target_index"][train_rows].astype(np.int64)
    train_amount = transaction["amount"][train_rows].astype(np.float64)
    node_values = _account_features(
        len(transaction["account_ids"]), train_source, train_destination, train_amount
    )
    raw_edges = [_edge_matrix(transaction, rows) for rows in selected]
    edge_values = [_standardize(raw_edges[0], values) for values in raw_edges]
    message_edge_index = torch.from_numpy(np.stack((train_source, train_destination)))
    leakage_audit = audit_topology_policy(
        codes,
        train_rows,
        transaction["timestamp"].astype(np.int64),
        split_id=canonical,
    )
    node_names = (
        "train_snapshot_log_in_degree",
        "train_snapshot_log_out_degree",
        "train_snapshot_log_weighted_in_degree",
        "train_snapshot_log_weighted_out_degree",
    )
    edge_names = ("log_amount", "timestamp", "tx_type")
    feature_policy: dict[str, Any] = {
        "node_features": list(node_names),
        "edge_features": list(edge_names),
        "node_origin": "structural_recomputed_from_message_passing_train_edges_only",
        "edge_origin": "source_native_direct_transaction_fields",
        "preprocessing": "fixed_log1p_then_train_only_standardization",
        "full_graph_structural_features_used": False,
        "temporal_feature_policy": "direct timestamp only; no future-derived field",
    }
    parts = [
        _partition(transaction, rows, values, original)
        for rows, values, original in zip(selected, edge_values, originals, strict=True)
    ]
    return Phase5GraphData(
        node_features=torch.from_numpy(node_values.astype(np.float32)),
        message_edge_index=message_edge_index,
        train=parts[0],
        validation=parts[1],
        test=parts[2],
        node_feature_names=node_names,
        edge_feature_names=edge_names,
        dataset_checksum=str(manifest["source_raw_checksums"][1]),
        prepared_checksum=str(manifest["prepared_checksums"]["transactions.npz"]),
        graph_checksum=str(graph_manifest["checksum"]),
        split_id=canonical,
        split_fingerprint=str(split_manifest["split_fingerprint"]),
        split_artifact_checksum=sha256_file(split_path),
        feature_fingerprint=stable_sha256(feature_policy),
        leakage_audit=leakage_audit,
    )
