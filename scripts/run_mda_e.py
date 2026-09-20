"""Execute explicit MDA-E real-data stages without implicit locked-test access."""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cetra_aml.data.local import atomic_write_text, sha256_file  # noqa: E402
from cetra_aml.data.mda_e import (  # noqa: E402
    EDGE_FEATURE_COUNT,
    NODE_FEATURE_COUNT,
    BoundedContext,
    Elliptic2NativeIndex,
    build_native_index,
)

INDEX = ROOT / "data/prepared/elliptic2/mda_e/native_one_hop.sqlite"
MANIFEST = ROOT / "evaluation_registry/mda_e_index_manifest.json"
CONTEXT = ROOT / "data/prepared/elliptic2/mda_e/context"
CONTEXT_MANIFEST = ROOT / "evaluation_registry/mda_e_context_manifest.json"
COMPONENT_INCIDENCE = ROOT / "data/prepared/elliptic2/mda_e/component_incidence.sqlite"
COMPONENT_INCIDENCE_MANIFEST = ROOT / "evaluation_registry/mda_e_component_incidence_manifest.json"


def _write_json(path: Path, value: dict[str, Any]) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def build_index(args: argparse.Namespace) -> int:
    """Run Stage B after the builder's embedded Stage A integrity gate."""
    manifest = build_native_index(
        INDEX,
        root=ROOT,
        commit_rows=args.commit_rows,
        verify_sha256=not args.skip_sha256,
    )
    lookups = []
    index = Elliptic2NativeIndex(INDEX)
    with np.load(ROOT / "data/prepared/elliptic2/subgraph_view.npz", allow_pickle=False) as data:
        core_ids = data["node_id"][:64].astype(np.int64).tolist()
    started = time.perf_counter()
    for identifier in core_ids:
        rows = index.lookup_nodes([int(identifier)])
        if len(rows) != 1 or rows[0].features.shape != (NODE_FEATURE_COUNT,):
            raise ValueError(f"sampled node lookup failed: {identifier}")
        lookups.append(identifier)
    node_seconds = time.perf_counter() - started
    started = time.perf_counter()
    edge_rows = sum(len(index.incident_edges([int(identifier)])) for identifier in core_ids)
    edge_seconds = time.perf_counter() - started
    manifest["lookup_validation"] = {
        "sampled_core_nodes": len(lookups),
        "sampled_incident_edges": edge_rows,
        "node_lookups_per_second": len(lookups) / max(node_seconds, 1e-12),
        "edge_seed_lookups_per_second": len(lookups) / max(edge_seconds, 1e-12),
        "node_feature_alignment": NODE_FEATURE_COUNT,
        "edge_feature_alignment": EDGE_FEATURE_COUNT,
        "status": "PASS",
    }
    manifest["index_bytes"] = INDEX.stat().st_size
    _write_json(MANIFEST, manifest)
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return 0


def smoke(_: argparse.Namespace) -> int:
    """Run bounded Stage C extraction without labels or test metrics."""
    index = Elliptic2NativeIndex(INDEX)
    with np.load(ROOT / "data/prepared/elliptic2/subgraph_view.npz", allow_pickle=False) as data:
        component = int(data["node_component_index"][0])
        core = data["node_id"][data["node_component_index"] == component].astype(np.int64)
    first = index.bounded_one_hop(core.tolist(), maximum_added_nodes=16, maximum_edges=64)
    second = index.bounded_one_hop(core.tolist(), maximum_added_nodes=16, maximum_edges=64)
    if first.audit["fingerprint"] != second.audit["fingerprint"]:
        raise ValueError("bounded extraction is not repeatable")
    if first.node_features.shape[1] != 43 or first.edge_features.shape[1] != 95:
        raise ValueError("native feature alignment failed")
    print(json.dumps(first.audit, indent=2, sort_keys=True))
    return 0


def _summary(values: np.ndarray[Any, Any], width: int) -> np.ndarray[Any, Any]:
    if values.shape[0] == 0:
        return np.zeros(width * 4, dtype=np.float32)
    return np.concatenate((values.mean(0), values.std(0), values.min(0), values.max(0))).astype(
        np.float32
    )


def _bounded_component(
    indexed_node_ids: np.ndarray[Any, Any],
    indexed_node_features: np.ndarray[Any, Any],
    incidence_connection: sqlite3.Connection,
    component: int,
    core: list[int],
    maximum_added_nodes: int,
    maximum_edges: int,
) -> BoundedContext:
    rows = incidence_connection.execute(
        "SELECT source, target, tx_id, source_row, features FROM component_edges "
        "WHERE component=? ORDER BY source, target, tx_id, source_row",
        (component,),
    ).fetchall()
    core_set = set(core)
    neighbors = sorted(({int(row[0]) for row in rows} | {int(row[1]) for row in rows}) - core_set)[
        :maximum_added_nodes
    ]
    allowed = core_set | set(neighbors)
    selected = [row for row in rows if int(row[0]) in allowed and int(row[1]) in allowed][
        :maximum_edges
    ]
    selected_node_ids = np.asarray(sorted(allowed), dtype=np.int64)
    selected_positions = np.searchsorted(indexed_node_ids, selected_node_ids)
    if np.any(selected_positions >= indexed_node_ids.size) or not np.array_equal(
        indexed_node_ids[selected_positions], selected_node_ids
    ):
        raise ValueError(f"component {component} has a missing selected endpoint")
    node_ids = selected_node_ids
    positions = {int(value): offset for offset, value in enumerate(node_ids.tolist())}
    edge_index = (
        np.asarray(
            [[positions[int(row[0])], positions[int(row[1])]] for row in selected],
            dtype=np.int64,
        )
        .reshape((-1, 2))
        .T
    )
    node_features = indexed_node_features[selected_positions]
    edge_features = np.asarray(
        [np.frombuffer(row[4], dtype="<f4").copy() for row in selected], dtype=np.float32
    ).reshape((-1, EDGE_FEATURE_COUNT))
    core_mask = np.asarray([int(value) in core_set for value in node_ids], dtype=np.bool_)
    audit = {
        "maximum_hops": 1,
        "maximum_added_nodes": maximum_added_nodes,
        "maximum_edges": maximum_edges,
        "direction_policy": "incoming_and_outgoing",
        "ordering_policy": "node_id_then_source_target_tx_source_row",
        "sampling_policy": "NONE_DETERMINISTIC_TRUNCATION",
        "missing_endpoint_policy": "FAIL_CLOSED",
        "labels_used": False,
        "core_node_count": len(core),
        "added_node_count": len(neighbors),
        "edge_count": len(selected),
        "fingerprint": hashlib.sha256(
            np.ascontiguousarray(np.concatenate((node_ids, edge_index.reshape(-1)))).tobytes()
        ).hexdigest(),
    }
    return BoundedContext(node_ids, node_features, edge_index, edge_features, core_mask, audit)


def build_context(args: argparse.Namespace) -> int:
    """Materialize bounded contexts into deterministic ignored NumPy shards."""
    if CONTEXT.exists() and any(CONTEXT.iterdir()):
        raise FileExistsError(f"refusing to overwrite existing context cache: {CONTEXT}")
    CONTEXT.mkdir(parents=True, exist_ok=True)
    index = Elliptic2NativeIndex(INDEX)
    incidence_manifest = json.loads(COMPONENT_INCIDENCE_MANIFEST.read_text(encoding="utf-8"))
    if incidence_manifest["source_index_fingerprint"] != index.metadata()["fingerprint"]:
        raise ValueError("component incidence source fingerprint mismatch")
    with np.load(ROOT / "data/prepared/elliptic2/subgraph_view.npz", allow_pickle=False) as data:
        node_ids = data["node_id"].astype(np.int64)
        node_component = data["node_component_index"].astype(np.int64)
        component_count = int(data["component_id"].size)
    order = np.argsort(node_component, kind="stable")
    ordered_ids = node_ids[order]
    counts = np.bincount(node_component, minlength=component_count)
    offsets = np.concatenate(([0], np.cumsum(counts))).astype(np.int64)
    summary_rows = np.empty(
        (component_count, (NODE_FEATURE_COUNT + EDGE_FEATURE_COUNT) * 4), dtype=np.float32
    )
    shard_records: list[dict[str, np.ndarray[Any, Any]]] = []
    shards: list[dict[str, Any]] = []
    started = time.perf_counter()

    def flush(shard_number: int) -> None:
        if not shard_records:
            return
        component_indices = np.asarray(
            [row["component_index"][0] for row in shard_records], dtype=np.int64
        )
        node_counts = np.asarray(
            [row["node_features"].shape[0] for row in shard_records], dtype=np.int64
        )
        edge_counts = np.asarray(
            [row["edge_features"].shape[0] for row in shard_records], dtype=np.int64
        )
        node_offsets = np.concatenate(([0], np.cumsum(node_counts))).astype(np.int64)
        edge_offsets = np.concatenate(([0], np.cumsum(edge_counts))).astype(np.int64)
        path = CONTEXT / f"context-{shard_number:04d}.npz"
        np.savez(
            path,
            component_index=component_indices,
            node_offsets=node_offsets,
            edge_offsets=edge_offsets,
            node_features=np.concatenate([row["node_features"] for row in shard_records]),
            edge_features=np.concatenate([row["edge_features"] for row in shard_records]),
            edge_index=np.concatenate([row["edge_index"] for row in shard_records], axis=1),
            core_mask=np.concatenate([row["core_mask"] for row in shard_records]),
        )
        digest = sha256_file(path)
        shards.append(
            {
                "path": path.relative_to(ROOT).as_posix(),
                "sha256": digest,
                "bytes": path.stat().st_size,
                "components": len(shard_records),
                "nodes": int(node_counts.sum()),
                "edges": int(edge_counts.sum()),
            }
        )
        shard_records.clear()

    connection = sqlite3.connect(f"file:{INDEX.as_posix()}?mode=ro", uri=True)
    connection.execute("PRAGMA query_only=ON")
    indexed_node_count = int(index.metadata()["indexed_node_count"])
    indexed_node_ids = np.empty(indexed_node_count, dtype=np.int64)
    indexed_node_features = np.empty((indexed_node_count, NODE_FEATURE_COUNT), dtype=np.float32)
    loaded_nodes = 0
    for loaded_nodes, (identifier, features) in enumerate(
        connection.execute("SELECT node_id, features FROM nodes ORDER BY node_id"), start=1
    ):
        indexed_node_ids[loaded_nodes - 1] = int(identifier)
        indexed_node_features[loaded_nodes - 1] = np.frombuffer(features, dtype="<f4")
    if loaded_nodes != indexed_node_count:
        raise ValueError(
            f"indexed node count mismatch: expected {indexed_node_count}, got {loaded_nodes}"
        )
    incidence_connection = sqlite3.connect(
        f"file:{COMPONENT_INCIDENCE.as_posix()}?mode=ro", uri=True
    )
    incidence_connection.execute("PRAGMA query_only=ON")
    for component in range(component_count):
        core = ordered_ids[offsets[component] : offsets[component + 1]].tolist()
        context = _bounded_component(
            indexed_node_ids,
            indexed_node_features,
            incidence_connection,
            component,
            core,
            args.maximum_added_nodes,
            args.maximum_edges,
        )
        core_positions = np.flatnonzero(context.core_mask)
        core_edge_mask = np.isin(context.edge_index[0], core_positions) & np.isin(
            context.edge_index[1], core_positions
        )
        summary_rows[component] = np.concatenate(
            (
                _summary(context.node_features[context.core_mask], NODE_FEATURE_COUNT),
                _summary(context.edge_features[core_edge_mask], EDGE_FEATURE_COUNT),
            )
        )
        shard_records.append(
            {
                "component_index": np.asarray([component], dtype=np.int64),
                "node_features": context.node_features,
                "edge_features": context.edge_features,
                "edge_index": context.edge_index,
                "core_mask": context.core_mask,
            }
        )
        if len(shard_records) >= args.shard_components:
            flush(len(shards))
            print(f"cached {component + 1}/{component_count} components", flush=True)
    flush(len(shards))
    connection.close()
    incidence_connection.close()
    summary_path = CONTEXT / "feature_only_summary.npy"
    np.save(summary_path, summary_rows, allow_pickle=False)
    summary_sha = sha256_file(summary_path)
    elapsed = time.perf_counter() - started
    manifest = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_E",
        "index_fingerprint": index.metadata()["fingerprint"],
        "component_incidence_fingerprint": incidence_manifest["fingerprint"],
        "context": {
            "maximum_hops": 1,
            "maximum_added_nodes": args.maximum_added_nodes,
            "maximum_edges": args.maximum_edges,
            "direction_policy": "incoming_and_outgoing",
            "ordering_policy": "node_id_then_source_target_tx_source_row",
            "labels_used_for_selection": False,
        },
        "component_count": component_count,
        "shards": shards,
        "summary": {
            "path": summary_path.relative_to(ROOT).as_posix(),
            "sha256": summary_sha,
            "shape": list(summary_rows.shape),
        },
        "build_seconds": elapsed,
        "total_bytes": sum(row["bytes"] for row in shards) + summary_path.stat().st_size,
        "components_per_second": component_count / max(elapsed, 1e-12),
        "full_source_loaded": False,
        "task_scoped_node_array": {
            "nodes": indexed_node_count,
            "bytes": int(indexed_node_ids.nbytes + indexed_node_features.nbytes),
            "ordering": "node_id_ascending",
        },
    }
    manifest["fingerprint"] = hashlib.sha256(
        json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    _write_json(CONTEXT_MANIFEST, manifest)
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return 0


def main() -> int:
    """Dispatch explicit MDA-E stages."""
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    builder = subparsers.add_parser("build-index")
    builder.add_argument("--commit-rows", type=int, default=10_000)
    builder.add_argument("--skip-sha256", action="store_true")
    builder.set_defaults(handler=build_index)
    smoke_parser = subparsers.add_parser("smoke")
    smoke_parser.set_defaults(handler=smoke)
    context_parser = subparsers.add_parser("build-context")
    context_parser.add_argument("--maximum-added-nodes", type=int, default=16)
    context_parser.add_argument("--maximum-edges", type=int, default=64)
    context_parser.add_argument("--shard-components", type=int, default=1000)
    context_parser.set_defaults(handler=build_context)
    args = parser.parse_args()
    return int(args.handler(args))


if __name__ == "__main__":
    raise SystemExit(main())
