"""Complete the compact five-table MDA-E source audit after background streaming."""

from __future__ import annotations

import csv
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any, cast

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cetra_aml.data.local import atomic_write_text, sha256_file  # noqa: E402


def _audit_small(path: Path, expected_header: list[str]) -> dict[str, Any]:
    row_count = 0
    missing = [0] * len(expected_header)
    first_ids: set[str] = set()
    duplicate_first_ids = 0
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader)
        if header != expected_header:
            raise ValueError(f"header mismatch: {path.name}")
        for row_count, row in enumerate(reader, start=1):
            if len(row) != len(header):
                raise ValueError(f"column mismatch in {path.name} row {row_count}")
            for index, value in enumerate(row):
                if not value.strip():
                    missing[index] += 1
            if row[0] in first_ids:
                duplicate_first_ids += 1
            first_ids.add(row[0])
    return {
        "filename": path.name,
        "byte_size": path.stat().st_size,
        "sha256": sha256_file(path),
        "row_count": row_count,
        "column_count": len(expected_header),
        "source_field_names": expected_header,
        "missing_counts": dict(zip(expected_header, missing, strict=True)),
        "duplicate_first_identifier_count": duplicate_first_ids,
    }


def main() -> int:
    """Verify all non-background source tables and attach their lineage to the index manifest."""
    prepared = cast(
        dict[str, Any],
        json.loads((ROOT / "data/prepared/elliptic2/manifest.json").read_text(encoding="utf-8")),
    )
    registered = {row["filename"]: row for row in prepared["source_raw"]}
    base = ROOT / "data/Elliptic2"
    audits = [
        _audit_small(base / "nodes.csv", ["clId", "ccId"]),
        _audit_small(base / "edges.csv", ["clId1", "clId2", "txId"]),
        _audit_small(base / "connected_components.csv", ["ccId", "ccLabel"]),
    ]
    for audit in audits:
        expected = registered[audit["filename"]]
        if audit["byte_size"] != expected["byte_size"]:
            raise ValueError(f"size mismatch: {audit['filename']}")
        if audit["sha256"] != expected["sha256"]:
            raise ValueError(f"checksum mismatch: {audit['filename']}")
        if audit["row_count"] != expected["row_count"]:
            raise ValueError(f"row count mismatch: {audit['filename']}")
    labels: dict[str, int] = {}
    with (base / "connected_components.csv").open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            label = str(row["ccLabel"])
            labels[label] = labels.get(label, 0) + 1
    manifest_path = ROOT / "evaluation_registry/mda_e_index_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    index_path = ROOT / "data/prepared/elliptic2/mda_e/native_one_hop.sqlite"
    connection = sqlite3.connect(f"file:{index_path.as_posix()}?mode=ro", uri=True)
    indexed_node_ids = {
        int(row[0]) for row in connection.execute("SELECT node_id FROM nodes").fetchall()
    }
    raw_node_samples: dict[int, np.ndarray[Any, Any]] = {}
    with (base / "background_nodes.csv").open(
        "r", encoding="utf-8", newline="", buffering=1024 * 1024
    ) as handle:
        reader = csv.reader(handle)
        next(reader)
        for row in reader:
            identifier = int(row[0])
            if identifier in indexed_node_ids:
                raw_node_samples[identifier] = np.asarray(row[1:], dtype=np.float32)
                if len(raw_node_samples) == 64:
                    break
    indexed_edges = connection.execute(
        "SELECT source_row, source, target, tx_id, features FROM edges ORDER BY source_row LIMIT 64"
    ).fetchall()
    edge_by_row = {int(row[0]): row for row in indexed_edges}
    raw_edge_samples: dict[int, list[str]] = {}
    maximum_edge_row = max(edge_by_row)
    with (base / "background_edges.csv").open(
        "r", encoding="utf-8", newline="", buffering=1024 * 1024
    ) as handle:
        reader = csv.reader(handle)
        next(reader)
        for source_row, row in enumerate(reader, start=1):
            if source_row in edge_by_row:
                raw_edge_samples[source_row] = row
            if source_row >= maximum_edge_row:
                break
    for identifier, raw_features in raw_node_samples.items():
        blob = connection.execute(
            "SELECT features FROM nodes WHERE node_id=?", (identifier,)
        ).fetchone()[0]
        np.testing.assert_array_equal(np.frombuffer(blob, dtype="<f4"), raw_features)
    for source_row, indexed in edge_by_row.items():
        raw = raw_edge_samples[source_row]
        if (int(raw[0]), int(raw[1]), int(raw[2])) != (
            int(indexed[1]),
            int(indexed[2]),
            int(indexed[3]),
        ):
            raise ValueError(f"sampled edge identifier mismatch at row {source_row}")
        np.testing.assert_array_equal(
            np.frombuffer(indexed[4], dtype="<f4"), np.asarray(raw[3:], dtype=np.float32)
        )
    connection.close()
    manifest["five_table_source_audit"] = {
        "background_tables": {
            name: {
                "byte_size": manifest["source_audit"][name]["byte_size"],
                "sha256": manifest["source_checksums"][name],
                "row_count": manifest["source_audit"][name]["registered_row_count"],
                "column_count": manifest["source_audit"][name]["column_count"],
                "selected_one_hop_missing_counts": manifest[
                    "selected_node_missing_counts"
                    if name == "background_nodes.csv"
                    else "selected_edge_missing_counts"
                ],
                "full_duplicate_identifier_count": "UNAVAILABLE_WITHOUT_FULL_DUPLICATE_INDEX",
            }
            for name in ("background_nodes.csv", "background_edges.csv")
        },
        "labelled_tables": audits,
        "labels": labels,
        "source_provenance": (base / "Source.txt").read_text(encoding="utf-8").strip(),
        "licence_usage_status": "PENDING_VERIFICATION",
        "semantic_status": "SEMANTICS_UNVERIFIED",
        "graph_endpoint_integrity": "ALL_SELECTED_ONE_HOP_ENDPOINTS_PRESENT",
        "background_subgraph_relationship": "LABELLED_CORES_EMBEDDED_IN_SHARED_DIRECTED_BACKGROUND_GRAPH",
        "sampled_raw_lookup_validation": {
            "node_rows": len(raw_node_samples),
            "edge_rows": len(raw_edge_samples),
            "identifier_alignment": "PASS",
            "feature_alignment": "EXACT_FLOAT32_PASS",
        },
    }
    atomic_write_text(manifest_path, json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print("MDA-E five-table source audit passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
