"""Resume an interrupted MDA-E index after its complete edge-selection pass."""

from __future__ import annotations

import csv
import json
import sqlite3
import sys
import time
from pathlib import Path
from typing import Any, cast

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cetra_aml.data.integrity import stable_sha256  # noqa: E402
from cetra_aml.data.local import atomic_write_text, sha256_file  # noqa: E402
from cetra_aml.data.mda_e import (  # noqa: E402
    EDGE_FEATURE_COUNT,
    INDEX_VERSION,
    NODE_FEATURE_COUNT,
    NODE_HEADER,
    Elliptic2NativeIndex,
    _pack,
)

INDEX = ROOT / "data/prepared/elliptic2/mda_e/native_one_hop.sqlite"
MANIFEST = ROOT / "evaluation_registry/mda_e_index_manifest.json"


def main() -> int:
    """Complete nodes, indexes, checksums, and metadata without rebuilding edges."""
    prepared = cast(
        dict[str, Any],
        json.loads((ROOT / "data/prepared/elliptic2/manifest.json").read_text(encoding="utf-8")),
    )
    registered = {str(row["filename"]): row for row in prepared["source_raw"]}
    started = time.perf_counter()
    connection = sqlite3.connect(INDEX)
    if connection.execute("SELECT COUNT(*) FROM metadata").fetchone()[0] != 0:
        raise ValueError("resume refused because index metadata already exists")
    edges_present = connection.execute("SELECT EXISTS(SELECT 1 FROM edges)").fetchone()[0]
    nodes_present = connection.execute("SELECT EXISTS(SELECT 1 FROM nodes)").fetchone()[0]
    if not edges_present or not nodes_present:
        raise ValueError("resume requires completed edge selection and a partial node table")
    neighbors: set[int] = set()
    selected_edges = 0
    missing_edge_values = np.zeros(EDGE_FEATURE_COUNT, dtype=np.int64)
    for source, target, features in connection.execute(
        "SELECT source, target, features FROM edges"
    ):
        neighbors.add(int(source))
        neighbors.add(int(target))
        missing_edge_values += np.isnan(np.frombuffer(features, dtype="<f4"))
        selected_edges += 1
    print(f"recovered {selected_edges} selected edges and {len(neighbors)} endpoints", flush=True)

    node_path = ROOT / "data/Elliptic2/background_nodes.csv"
    missing_node_values = np.zeros(NODE_FEATURE_COUNT, dtype=np.int64)
    seen_selected: set[int] = set()
    node_rows = 0
    batch: list[tuple[int, bytes]] = []
    with node_path.open("r", encoding="utf-8", newline="", buffering=1024 * 1024) as handle:
        if tuple(next(csv.reader([handle.readline()]))) != NODE_HEADER:
            raise ValueError("node header changed during resume")
        for node_rows, line in enumerate(handle, start=1):
            identifier_text, separator, feature_text = line.rstrip("\r\n").partition(",")
            if not separator:
                raise ValueError(f"node row {node_rows} lacks feature columns")
            identifier = int(identifier_text)
            if identifier in neighbors:
                if identifier in seen_selected:
                    raise ValueError("duplicate selected native node identifier")
                seen_selected.add(identifier)
                features = feature_text.split(",")
                if len(features) != NODE_FEATURE_COUNT:
                    raise ValueError(f"node row {node_rows} native feature count mismatch")
                missing_node_values += np.asarray([not value.strip() for value in features])
                batch.append((identifier, _pack(features, NODE_FEATURE_COUNT)))
                if len(batch) >= 50_000:
                    connection.executemany("INSERT OR IGNORE INTO nodes VALUES (?, ?)", batch)
                    connection.commit()
                    batch.clear()
                    print(f"node scan row {node_rows:,}", flush=True)
    if batch:
        connection.executemany("INSERT OR IGNORE INTO nodes VALUES (?, ?)", batch)
        connection.commit()
    if node_rows != int(registered["background_nodes.csv"]["row_count"]):
        raise ValueError("background node row count mismatch")
    missing_endpoints = len(neighbors - seen_selected)
    if missing_endpoints:
        raise ValueError(f"{missing_endpoints} selected endpoints are absent from native nodes")
    print("node resume complete; creating incidence indexes", flush=True)
    connection.executescript(
        """
        CREATE INDEX IF NOT EXISTS edges_source_index
          ON edges(source, target, tx_id, source_row);
        CREATE INDEX IF NOT EXISTS edges_target_index
          ON edges(target, source, tx_id, source_row);
        ANALYZE;
        """
    )
    source_audit: dict[str, Any] = {}
    source_checksums: dict[str, str] = {}
    for filename, column_count in (
        ("background_nodes.csv", 44),
        ("background_edges.csv", 98),
    ):
        path = ROOT / "data/Elliptic2" / filename
        row = registered[filename]
        if path.stat().st_size != int(row["byte_size"]):
            raise ValueError(f"source size mismatch: {filename}")
        checksum = sha256_file(path)
        if checksum != row["sha256"]:
            raise ValueError(f"source checksum mismatch: {filename}")
        source_checksums[filename] = checksum
        source_audit[filename] = {
            "path": path.as_posix(),
            "byte_size": path.stat().st_size,
            "registered_sha256": row["sha256"],
            "registered_row_count": row["row_count"],
            "column_count": column_count,
        }
        print(f"checksum verified: {filename}", flush=True)
    core_node_count = int(
        np.load(ROOT / "data/prepared/elliptic2/subgraph_view.npz", allow_pickle=False)[
            "node_id"
        ].size
    )
    elapsed = max(time.time() - INDEX.stat().st_ctime, time.perf_counter() - started)
    metadata: dict[str, Any] = {
        "index_version": INDEX_VERSION,
        "scope": "ALL_ROWS_INCIDENT_TO_ANY_REGISTERED_LABELLED_CORE_NODE",
        "source_audit": source_audit,
        "source_checksums": source_checksums,
        "core_node_count": core_node_count,
        "indexed_node_count": len(seen_selected),
        "indexed_edge_count": selected_edges,
        "full_node_rows_streamed": node_rows,
        "full_edge_rows_streamed": int(registered["background_edges.csv"]["row_count"]),
        "native_node_feature_count": NODE_FEATURE_COUNT,
        "native_edge_feature_count": EDGE_FEATURE_COUNT,
        "selected_node_missing_counts": missing_node_values.tolist(),
        "selected_edge_missing_counts": missing_edge_values.tolist(),
        "duplicate_selected_node_identifiers": 0,
        "missing_selected_endpoints": 0,
        "build_seconds": elapsed,
        "index_bytes_before_close": INDEX.stat().st_size,
        "build_configuration": {
            "commit_rows": 50_000,
            "verify_sha256": True,
            "resumed_after_interrupted_post_edge_pass": True,
        },
    }
    metadata["fingerprint"] = stable_sha256(metadata)
    connection.executemany(
        "INSERT INTO metadata VALUES (?, ?)",
        [(key, json.dumps(value, sort_keys=True)) for key, value in metadata.items()],
    )
    connection.commit()
    connection.close()
    index = Elliptic2NativeIndex(INDEX)
    final = index.metadata()
    with np.load(ROOT / "data/prepared/elliptic2/subgraph_view.npz", allow_pickle=False) as data:
        sample_ids = data["node_id"][:64].astype(np.int64).tolist()
    lookup_started = time.perf_counter()
    for identifier in sample_ids:
        if len(index.lookup_nodes([int(identifier)])) != 1:
            raise ValueError("sampled node lookup failed")
    node_seconds = time.perf_counter() - lookup_started
    lookup_started = time.perf_counter()
    incident_count = sum(len(index.incident_edges([int(value)])) for value in sample_ids)
    edge_seconds = time.perf_counter() - lookup_started
    final["lookup_validation"] = {
        "sampled_core_nodes": len(sample_ids),
        "sampled_incident_edges": incident_count,
        "node_lookups_per_second": len(sample_ids) / max(node_seconds, 1e-12),
        "edge_seed_lookups_per_second": len(sample_ids) / max(edge_seconds, 1e-12),
        "node_feature_alignment": NODE_FEATURE_COUNT,
        "edge_feature_alignment": EDGE_FEATURE_COUNT,
        "status": "PASS",
    }
    final["index_bytes"] = INDEX.stat().st_size
    atomic_write_text(MANIFEST, json.dumps(final, indent=2, sort_keys=True) + "\n")
    print(json.dumps(final, indent=2, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
