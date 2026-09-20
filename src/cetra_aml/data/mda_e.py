"""Disk-backed native Elliptic2 access and bounded-context contracts for MDA-E.

The raw Elliptic2 background tables are never materialized as a pandas frame or one
full-graph tensor.  The index contains only rows incident to registered labelled-core
nodes, which is the complete source material needed for deterministic one-hop context.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
import struct
import time
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import numpy as np
import numpy.typing as npt

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import project_root, sha256_file

NODE_FEATURE_COUNT = 43
EDGE_FEATURE_COUNT = 95
NODE_HEADER = ("clId", *(f"feat#{index}" for index in range(1, NODE_FEATURE_COUNT + 1)))
EDGE_HEADER = (
    "clId1",
    "clId2",
    "txId",
    *(f"feat#{index}" for index in range(1, EDGE_FEATURE_COUNT + 1)),
)
INDEX_VERSION = "mda-e-elliptic2-one-hop-v1"
Float32Array = npt.NDArray[np.float32]
Int64Array = npt.NDArray[np.int64]


@dataclass(frozen=True, slots=True)
class NativeNode:
    """One native Elliptic2 background node returned from the disk index."""

    identifier: int
    features: Float32Array


@dataclass(frozen=True, slots=True)
class NativeEdge:
    """One native Elliptic2 background edge returned from the disk index."""

    source: int
    target: int
    transaction_id: int
    source_row: int
    features: Float32Array


@dataclass(frozen=True, slots=True)
class BoundedContext:
    """A deterministic native-feature graph for one labelled prediction unit."""

    node_ids: Int64Array
    node_features: Float32Array
    edge_index: Int64Array
    edge_features: Float32Array
    core_mask: npt.NDArray[np.bool_]
    audit: dict[str, Any]


@dataclass(frozen=True, slots=True)
class SplitAwareFeatureProcessor:
    """Immutable train-fitted numerical feature transform."""

    means: npt.NDArray[np.float64]
    scales: npt.NDArray[np.float64]
    keep: npt.NDArray[np.bool_]
    add_missing_indicators: bool
    fingerprint: str

    @classmethod
    def fit(
        cls,
        values: Float32Array,
        train_rows: Int64Array,
        *,
        add_missing_indicators: bool = True,
    ) -> SplitAwareFeatureProcessor:
        """Fit imputation/scaling statistics using training rows only."""
        train = values[train_rows].astype(np.float64, copy=False)
        finite = np.isfinite(train)
        counts = finite.sum(axis=0)
        means = np.divide(
            np.where(finite, train, 0.0).sum(axis=0),
            counts,
            out=np.zeros(values.shape[1], dtype=np.float64),
            where=counts > 0,
        )
        centered = np.where(finite, train - means, 0.0)
        variance = np.divide(
            np.square(centered).sum(axis=0),
            counts,
            out=np.zeros(values.shape[1], dtype=np.float64),
            where=counts > 0,
        )
        scales = np.sqrt(variance)
        keep = (counts > 0) & (scales > 0)
        if not bool(keep.any()):
            raise ValueError("no train-available nonconstant native feature remains")
        payload = {
            "fit_partition": "train_only",
            "input_dimension": int(values.shape[1]),
            "kept_indices": np.flatnonzero(keep).tolist(),
            "mean_checksum": stable_sha256(means.tolist()),
            "scale_checksum": stable_sha256(scales.tolist()),
            "add_missing_indicators": add_missing_indicators,
            "validation_or_test_statistics_used": False,
        }
        return cls(means, scales, keep, add_missing_indicators, stable_sha256(payload))

    def transform(self, values: Float32Array) -> Float32Array:
        """Apply the frozen transform without fitting on the supplied rows."""
        missing = ~np.isfinite(values)
        imputed = np.where(missing, self.means, values)
        scaled = ((imputed[:, self.keep] - self.means[self.keep]) / self.scales[self.keep]).astype(
            np.float32
        )
        if not self.add_missing_indicators:
            return cast(Float32Array, scaled)
        indicators = missing[:, self.keep].astype(np.float32)
        return cast(Float32Array, np.concatenate((scaled, indicators), axis=1))

    def audit(self) -> dict[str, Any]:
        """Return compact, serializable fitted-state evidence."""
        return {
            "fit_partition": "train_only",
            "input_dimension": int(self.keep.size),
            "output_dimension": int(self.keep.sum()) * (2 if self.add_missing_indicators else 1),
            "kept_indices": np.flatnonzero(self.keep).tolist(),
            "validation_or_test_statistics_used": False,
            "fingerprint": self.fingerprint,
        }


def _pack(values: Sequence[str], expected: int) -> bytes:
    if len(values) != expected:
        raise ValueError(f"expected {expected} features, received {len(values)}")
    parsed = [float(value) if value.strip() else float("nan") for value in values]
    return struct.pack(f"<{expected}f", *parsed)


def _unpack(value: bytes, expected: int) -> Float32Array:
    return np.frombuffer(value, dtype="<f4", count=expected).copy()


class Elliptic2NativeIndex:
    """Read-only deterministic access to an MDA-E SQLite one-hop index."""

    def __init__(self, path: Path) -> None:
        self.path = path
        if not path.is_file():
            raise FileNotFoundError(f"MDA-E index is unavailable: {path}")

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(f"file:{self.path.as_posix()}?mode=ro", uri=True)
        connection.execute("PRAGMA query_only=ON")
        return connection

    def metadata(self) -> dict[str, Any]:
        """Return the index manifest stored inside SQLite."""
        with self._connect() as connection:
            rows = connection.execute("SELECT key, value FROM metadata ORDER BY key").fetchall()
        return {str(key): json.loads(str(value)) for key, value in rows}

    def lookup_nodes(
        self,
        identifiers: Sequence[int],
        *,
        connection: sqlite3.Connection | None = None,
    ) -> list[NativeNode]:
        """Look up bounded node identifiers in deterministic native-ID order."""
        unique = sorted(set(int(value) for value in identifiers))
        if not unique:
            return []
        placeholders = ",".join("?" for _ in unique)
        active = connection if connection is not None else self._connect()
        try:
            rows = active.execute(
                f"SELECT node_id, features FROM nodes WHERE node_id IN ({placeholders}) "
                "ORDER BY node_id",
                unique,
            ).fetchall()
        finally:
            if connection is None:
                active.close()
        return [
            NativeNode(int(row[0]), _unpack(cast(bytes, row[1]), NODE_FEATURE_COUNT))
            for row in rows
        ]

    def incident_edges(
        self,
        identifiers: Sequence[int],
        *,
        connection: sqlite3.Connection | None = None,
    ) -> list[NativeEdge]:
        """Look up source/destination incidence with a stable source-row tie-break."""
        unique = sorted(set(int(value) for value in identifiers))
        if not unique:
            return []
        placeholders = ",".join("?" for _ in unique)
        parameters = [*unique, *unique]
        active = connection if connection is not None else self._connect()
        try:
            rows = active.execute(
                f"SELECT source, target, tx_id, source_row, features FROM edges "
                f"WHERE source IN ({placeholders}) OR target IN ({placeholders}) "
                "ORDER BY source, target, tx_id, source_row",
                parameters,
            ).fetchall()
        finally:
            if connection is None:
                active.close()
        return [
            NativeEdge(
                int(row[0]),
                int(row[1]),
                int(row[2]),
                int(row[3]),
                _unpack(cast(bytes, row[4]), EDGE_FEATURE_COUNT),
            )
            for row in rows
        ]

    def bounded_one_hop(
        self,
        core_node_ids: Sequence[int],
        *,
        maximum_added_nodes: int,
        maximum_edges: int,
        missing_endpoint_policy: str = "FAIL_CLOSED",
        connection: sqlite3.Connection | None = None,
    ) -> BoundedContext:
        """Extract label-agnostic one-hop context using lexicographic source ordering."""
        if maximum_added_nodes < 0 or maximum_edges < 0:
            raise ValueError("context budgets must be non-negative")
        core = sorted(set(int(value) for value in core_node_ids))
        if not core:
            raise ValueError("at least one core node is required")
        incident = self.incident_edges(core, connection=connection)
        neighbors = sorted(
            ({edge.source for edge in incident} | {edge.target for edge in incident}) - set(core)
        )[:maximum_added_nodes]
        allowed = set(core) | set(neighbors)
        selected = [edge for edge in incident if edge.source in allowed and edge.target in allowed][
            :maximum_edges
        ]
        node_rows = self.lookup_nodes(sorted(allowed), connection=connection)
        available = {row.identifier for row in node_rows}
        missing = sorted(allowed - available)
        if missing and missing_endpoint_policy == "FAIL_CLOSED":
            raise ValueError(f"native node lookup missing {len(missing)} selected endpoints")
        if missing:
            selected = [
                edge for edge in selected if edge.source in available and edge.target in available
            ]
        node_ids = np.asarray([row.identifier for row in node_rows], dtype=np.int64)
        positions = {int(value): index for index, value in enumerate(node_ids.tolist())}
        edge_index = (
            np.asarray(
                [[positions[edge.source], positions[edge.target]] for edge in selected],
                dtype=np.int64,
            )
            .reshape((-1, 2))
            .T
        )
        edge_features = np.asarray([edge.features for edge in selected], dtype=np.float32).reshape(
            (-1, EDGE_FEATURE_COUNT)
        )
        node_features = np.asarray([row.features for row in node_rows], dtype=np.float32).reshape(
            (-1, NODE_FEATURE_COUNT)
        )
        core_mask = np.asarray([int(value) in set(core) for value in node_ids], dtype=np.bool_)
        audit = {
            "maximum_hops": 1,
            "maximum_added_nodes": maximum_added_nodes,
            "maximum_edges": maximum_edges,
            "direction_policy": "incoming_and_outgoing",
            "ordering_policy": "node_id_then_source_target_tx_source_row",
            "sampling_policy": "NONE_DETERMINISTIC_TRUNCATION",
            "duplicate_edge_policy": "PRESERVE_SOURCE_ROWS",
            "self_loop_policy": "PRESERVE_WITHIN_BUDGET",
            "missing_endpoint_policy": missing_endpoint_policy,
            "labels_used": False,
            "model_scores_used": False,
            "core_node_count": len(core),
            "added_node_count": int((~core_mask).sum()),
            "edge_count": len(selected),
            "fingerprint": hashlib.sha256(
                np.ascontiguousarray(np.concatenate((node_ids, edge_index.reshape(-1)))).tobytes()
            ).hexdigest(),
        }
        return BoundedContext(node_ids, node_features, edge_index, edge_features, core_mask, audit)


def _source_manifest(root: Path) -> dict[str, Any]:
    return cast(
        dict[str, Any],
        json.loads((root / "data/prepared/elliptic2/manifest.json").read_text(encoding="utf-8")),
    )


def _core_node_ids(root: Path) -> set[int]:
    manifest = _source_manifest(root)
    artifact = root / str(manifest["artifact"])
    if sha256_file(artifact) != manifest["artifact_sha256"]:
        raise ValueError("Elliptic2 prepared core checksum mismatch")
    with np.load(artifact, allow_pickle=False) as arrays:
        return set(int(value) for value in arrays["node_id"].tolist())


def _validate_sources(root: Path) -> dict[str, dict[str, Any]]:
    manifest = _source_manifest(root)
    expected = {str(row["filename"]): row for row in manifest["source_raw"]}
    base = root / "data/Elliptic2"
    headers = {
        "background_nodes.csv": NODE_HEADER,
        "background_edges.csv": EDGE_HEADER,
    }
    audit: dict[str, dict[str, Any]] = {}
    for filename, header in headers.items():
        path = base / filename
        registered = expected[filename]
        if path.stat().st_size != int(registered["byte_size"]):
            raise ValueError(f"source size mismatch: {filename}")
        with path.open("r", encoding="utf-8", newline="") as handle:
            actual = tuple(next(csv.reader(handle)))
        if actual != header:
            raise ValueError(f"native source header mismatch: {filename}")
        audit[filename] = {
            "path": path.as_posix(),
            "byte_size": path.stat().st_size,
            "registered_sha256": registered["sha256"],
            "registered_row_count": registered["row_count"],
            "column_count": len(actual),
            "source_field_names": list(actual),
        }
    return audit


def build_native_index(
    output: Path,
    *,
    root: Path | None = None,
    commit_rows: int = 10_000,
    verify_sha256: bool = True,
) -> dict[str, Any]:
    """Build the complete labelled-core one-hop index by streaming both background tables."""
    base = root if root is not None else project_root()
    source_audit = _validate_sources(base)
    core_ids = _core_node_ids(base)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(f"refusing to overwrite existing MDA-E index: {output}")
    started = time.perf_counter()
    connection = sqlite3.connect(output)
    try:
        connection.executescript(
            """
            PRAGMA journal_mode=WAL;
            PRAGMA synchronous=NORMAL;
            PRAGMA temp_store=FILE;
            CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE nodes (node_id INTEGER PRIMARY KEY, features BLOB NOT NULL);
            CREATE TABLE edges (
              source_row INTEGER PRIMARY KEY,
              source INTEGER NOT NULL,
              target INTEGER NOT NULL,
              tx_id INTEGER NOT NULL,
              features BLOB NOT NULL
            );
            """
        )
        edge_path = base / "data/Elliptic2/background_edges.csv"
        neighbors = set(core_ids)
        edge_rows = 0
        selected_edges = 0
        missing_edge_values = np.zeros(EDGE_FEATURE_COUNT, dtype=np.int64)
        batch: list[tuple[int, int, int, int, bytes]] = []
        with edge_path.open("r", encoding="utf-8", newline="", buffering=1024 * 1024) as handle:
            if tuple(next(csv.reader([handle.readline()]))) != EDGE_HEADER:
                raise ValueError("edge header changed during build")
            for edge_rows, line in enumerate(handle, start=1):
                prefix = line.rstrip("\r\n").split(",", 3)
                if len(prefix) != 4:
                    raise ValueError(f"edge row {edge_rows} lacks native feature columns")
                source, target, tx_id = int(prefix[0]), int(prefix[1]), int(prefix[2])
                if source in core_ids or target in core_ids:
                    features = prefix[3].split(",")
                    if len(features) != EDGE_FEATURE_COUNT:
                        raise ValueError(
                            f"edge row {edge_rows} has {len(features)} native features"
                        )
                    missing_edge_values += np.asarray([not value.strip() for value in features])
                    batch.append(
                        (edge_rows, source, target, tx_id, _pack(features, EDGE_FEATURE_COUNT))
                    )
                    neighbors.add(source)
                    neighbors.add(target)
                    selected_edges += 1
                    if len(batch) >= commit_rows:
                        connection.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?)", batch)
                        connection.commit()
                        batch.clear()
        if batch:
            connection.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?)", batch)
            connection.commit()
        node_path = base / "data/Elliptic2/background_nodes.csv"
        node_rows = 0
        selected_nodes = 0
        duplicate_selected_nodes = 0
        missing_node_values = np.zeros(NODE_FEATURE_COUNT, dtype=np.int64)
        node_batch: list[tuple[int, bytes]] = []
        with node_path.open("r", encoding="utf-8", newline="", buffering=1024 * 1024) as handle:
            if tuple(next(csv.reader([handle.readline()]))) != NODE_HEADER:
                raise ValueError("node header changed during build")
            for node_rows, line in enumerate(handle, start=1):
                identifier_text, separator, feature_text = line.rstrip("\r\n").partition(",")
                if not separator:
                    raise ValueError(f"node row {node_rows} lacks native feature columns")
                identifier = int(identifier_text)
                if identifier in neighbors:
                    features = feature_text.split(",")
                    if len(features) != NODE_FEATURE_COUNT:
                        raise ValueError(
                            f"node row {node_rows} has {len(features)} native features"
                        )
                    missing_node_values += np.asarray([not value.strip() for value in features])
                    node_batch.append((identifier, _pack(features, NODE_FEATURE_COUNT)))
                    selected_nodes += 1
                    if len(node_batch) >= commit_rows:
                        try:
                            connection.executemany("INSERT INTO nodes VALUES (?, ?)", node_batch)
                        except sqlite3.IntegrityError as error:
                            duplicate_selected_nodes += 1
                            raise ValueError("duplicate selected native node identifier") from error
                        connection.commit()
                        node_batch.clear()
        if node_batch:
            connection.executemany("INSERT INTO nodes VALUES (?, ?)", node_batch)
            connection.commit()
        missing_endpoints = int(len(neighbors) - selected_nodes)
        if missing_endpoints:
            raise ValueError(f"{missing_endpoints} selected one-hop node endpoints are absent")
        if edge_rows != source_audit["background_edges.csv"]["registered_row_count"]:
            raise ValueError("background edge row count mismatch")
        if node_rows != source_audit["background_nodes.csv"]["registered_row_count"]:
            raise ValueError("background node row count mismatch")
        connection.executescript(
            """
            CREATE INDEX edges_source_index ON edges(source, target, tx_id, source_row);
            CREATE INDEX edges_target_index ON edges(target, source, tx_id, source_row);
            ANALYZE;
            """
        )
        source_checksums: dict[str, str] = {}
        if verify_sha256:
            for filename in ("background_nodes.csv", "background_edges.csv"):
                checksum = sha256_file(base / "data/Elliptic2" / filename)
                if checksum != source_audit[filename]["registered_sha256"]:
                    raise ValueError(f"source checksum mismatch: {filename}")
                source_checksums[filename] = checksum
        elapsed = time.perf_counter() - started
        metadata: dict[str, Any] = {
            "index_version": INDEX_VERSION,
            "scope": "ALL_ROWS_INCIDENT_TO_ANY_REGISTERED_LABELLED_CORE_NODE",
            "source_audit": source_audit,
            "source_checksums": source_checksums or "REGISTERED_NOT_REHASHED_THIS_RUN",
            "core_node_count": len(core_ids),
            "indexed_node_count": selected_nodes,
            "indexed_edge_count": selected_edges,
            "full_node_rows_streamed": node_rows,
            "full_edge_rows_streamed": edge_rows,
            "native_node_feature_count": NODE_FEATURE_COUNT,
            "native_edge_feature_count": EDGE_FEATURE_COUNT,
            "selected_node_missing_counts": missing_node_values.tolist(),
            "selected_edge_missing_counts": missing_edge_values.tolist(),
            "duplicate_selected_node_identifiers": duplicate_selected_nodes,
            "missing_selected_endpoints": missing_endpoints,
            "build_seconds": elapsed,
            "index_bytes_before_close": output.stat().st_size,
            "build_configuration": {"commit_rows": commit_rows, "verify_sha256": verify_sha256},
        }
        metadata["fingerprint"] = stable_sha256(metadata)
        connection.executemany(
            "INSERT INTO metadata VALUES (?, ?)",
            [(key, json.dumps(value, sort_keys=True)) for key, value in metadata.items()],
        )
        connection.commit()
    except Exception:
        connection.close()
        raise
    connection.close()
    final = Elliptic2NativeIndex(output).metadata()
    final["index_bytes"] = output.stat().st_size
    return final


def aggregate_context_features(contexts: Iterable[BoundedContext]) -> Float32Array:
    """Create deterministic mean/std/min/max graph summaries without message passing."""
    rows: list[Float32Array] = []
    for context in contexts:
        node = context.node_features
        edge = context.edge_features
        node_summary = np.concatenate((node.mean(0), node.std(0), node.min(0), node.max(0)))
        if edge.shape[0]:
            edge_summary = np.concatenate((edge.mean(0), edge.std(0), edge.min(0), edge.max(0)))
        else:
            edge_summary = np.zeros(EDGE_FEATURE_COUNT * 4, dtype=np.float32)
        rows.append(np.concatenate((node_summary, edge_summary)).astype(np.float32))
    return np.asarray(rows, dtype=np.float32)
