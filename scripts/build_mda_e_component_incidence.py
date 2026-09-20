"""Build a disk-backed component-to-incident-edge view for fast MDA-E extraction."""

from __future__ import annotations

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

from cetra_aml.data.integrity import stable_sha256  # noqa: E402
from cetra_aml.data.local import atomic_write_text  # noqa: E402

NATIVE = ROOT / "data/prepared/elliptic2/mda_e/native_one_hop.sqlite"
OUTPUT = ROOT / "data/prepared/elliptic2/mda_e/component_incidence.sqlite"
MANIFEST = ROOT / "evaluation_registry/mda_e_component_incidence_manifest.json"


def main() -> int:
    """Duplicate only component incidence rows into a reproducible ordered SQLite view."""
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite component incidence: {OUTPUT}")
    index_manifest = json.loads(
        (ROOT / "evaluation_registry/mda_e_index_manifest.json").read_text(encoding="utf-8")
    )
    with np.load(ROOT / "data/prepared/elliptic2/subgraph_view.npz", allow_pickle=False) as data:
        node_ids = data["node_id"].astype(np.int64)
        components = data["node_component_index"].astype(np.int64)
    core_map = dict(zip(node_ids.tolist(), components.tolist(), strict=True))
    source = sqlite3.connect(f"file:{NATIVE.as_posix()}?mode=ro", uri=True)
    target = sqlite3.connect(OUTPUT)
    target.executescript(
        """
        PRAGMA journal_mode=WAL;
        PRAGMA synchronous=NORMAL;
        CREATE TABLE staging_edges (
          component INTEGER NOT NULL,
          source INTEGER NOT NULL,
          target INTEGER NOT NULL,
          tx_id INTEGER NOT NULL,
          source_row INTEGER NOT NULL,
          features BLOB NOT NULL
        );
        """
    )
    started = time.perf_counter()
    source_edges = 0
    incidence_rows = 0
    batch: list[tuple[int, int, int, int, int, bytes]] = []
    for source_row, left, right, tx_id, features in source.execute(
        "SELECT source_row, source, target, tx_id, features FROM edges ORDER BY source_row"
    ):
        source_edges += 1
        left_component = core_map.get(int(left))
        right_component = core_map.get(int(right))
        if left_component is not None:
            batch.append(
                (
                    int(left_component),
                    int(left),
                    int(right),
                    int(tx_id),
                    int(source_row),
                    features,
                )
            )
        if right_component is not None and right_component != left_component:
            batch.append(
                (
                    int(right_component),
                    int(left),
                    int(right),
                    int(tx_id),
                    int(source_row),
                    features,
                )
            )
        if len(batch) >= 50_000:
            target.executemany("INSERT INTO staging_edges VALUES (?, ?, ?, ?, ?, ?)", batch)
            incidence_rows += len(batch)
            target.commit()
            batch.clear()
            if source_edges % 500_000 < 50_000:
                print(f"processed {source_edges:,} native edges", flush=True)
    if batch:
        target.executemany("INSERT INTO staging_edges VALUES (?, ?, ?, ?, ?, ?)", batch)
        incidence_rows += len(batch)
        target.commit()
    print("clustering component incidence rows", flush=True)
    target.executescript(
        """
        CREATE TABLE component_edges (
          component INTEGER NOT NULL,
          source INTEGER NOT NULL,
          target INTEGER NOT NULL,
          tx_id INTEGER NOT NULL,
          source_row INTEGER NOT NULL,
          features BLOB NOT NULL,
          PRIMARY KEY (component, source, target, tx_id, source_row)
        ) WITHOUT ROWID;
        INSERT INTO component_edges
          SELECT component, source, target, tx_id, source_row, features
          FROM staging_edges
          ORDER BY component, source, target, tx_id, source_row;
        DROP TABLE staging_edges;
        ANALYZE;
        """
    )
    target.commit()
    source.close()
    target.close()
    elapsed = time.perf_counter() - started
    manifest: dict[str, Any] = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_E",
        "source_index_fingerprint": index_manifest["fingerprint"],
        "source_edge_count": source_edges,
        "component_incidence_rows": incidence_rows,
        "component_count": 121810,
        "ordering": "component_source_target_tx_source_row",
        "labels_used": False,
        "bytes": OUTPUT.stat().st_size,
        "build_seconds": elapsed,
    }
    manifest["fingerprint"] = stable_sha256(manifest)
    atomic_write_text(MANIFEST, json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps(manifest, indent=2, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
