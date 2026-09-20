"""Validate deterministic CETRA-AML presentation-only Gephi exports."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import tempfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

from export_gephi_presentation import DEFAULT_OUTPUT, export_bundle

from cetra_aml.data.local import project_root

NUMERIC_COLUMNS = {
    "amlsim": {
        "nodes": {"local_degree", "local_in_degree", "local_out_degree"},
        "edges": {"transaction_id", "amount", "timestamp", "alert_id"},
    },
    "elliptic": {
        "nodes": {"hop_distance", "time_step", "local_degree", "risk_score"},
        "edges": set(),
    },
}


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def _assert_unique(rows: list[dict[str, str]], field: str, source: Path) -> None:
    values = [row[field] for row in rows]
    if any(not value for value in values) or len(values) != len(set(values)):
        raise ValueError(f"{source}: {field} values must be nonempty and unique")


def _assert_finite(rows: list[dict[str, str]], columns: set[str], source: Path) -> None:
    for row_number, row in enumerate(rows, start=2):
        for column in columns:
            value = row.get(column, "")
            if value == "":
                continue
            try:
                number = float(value)
            except ValueError as error:
                raise ValueError(f"{source}:{row_number} {column} is not numeric") from error
            if not math.isfinite(number):
                raise ValueError(f"{source}:{row_number} {column} is NaN or infinite")


def _parse_gexf(path: Path, csv_node_ids: set[str], csv_edge_ids: set[str]) -> None:
    root = ET.parse(path).getroot()
    graph = root.find("{*}graph")
    if graph is None or graph.attrib.get("defaultedgetype") != "directed":
        raise ValueError(f"{path}: GEXF graph must be directed")
    nodes_element = graph.find("{*}nodes")
    edges_element = graph.find("{*}edges")
    if nodes_element is None or edges_element is None:
        raise ValueError(f"{path}: missing GEXF nodes or edges")
    node_ids = {node.attrib["id"] for node in nodes_element.findall("{*}node")}
    edge_elements = edges_element.findall("{*}edge")
    edge_ids = {edge.attrib["id"] for edge in edge_elements}
    if node_ids != csv_node_ids or edge_ids != csv_edge_ids:
        raise ValueError(f"{path}: GEXF identifiers differ from CSV identifiers")
    for edge in edge_elements:
        if edge.attrib.get("type") != "directed":
            raise ValueError(f"{path}: edge {edge.attrib.get('id')} is not directed")
        if edge.attrib.get("source") not in node_ids or edge.attrib.get("target") not in node_ids:
            raise ValueError(f"{path}: edge endpoint does not resolve")


def _validate_core(
    root: Path,
    graph: dict[str, Any],
    edges: list[dict[str, str]],
) -> None:
    alert_id = str(graph["selected_alert_id"])
    typology = str(graph["stem"]).removeprefix("amlsim_").removesuffix("_showcase")
    raw_path = root / "data/AMLSim/alerts.csv"
    with raw_path.open("r", encoding="utf-8-sig", newline="") as stream:
        raw_rows = [row for row in csv.DictReader(stream) if row["ALERT_ID"] == alert_id]
    raw_ids = {int(row["TX_ID"]) for row in raw_rows if row["ALERT_TYPE"] == typology}
    expected = {int(value) for value in graph["core_transaction_ids"]}
    exported = {
        int(row["transaction_id"]) for row in edges if row["is_alert_core"].lower() == "true"
    }
    if not raw_rows or raw_ids != expected or exported != expected:
        raise ValueError(f"{graph['stem']}: source/core alert transactions were not preserved")


def _validate_graph(root: Path, output: Path, graph: dict[str, Any]) -> dict[str, object]:
    stem = str(graph["stem"])
    nodes_path = output / f"{stem}_nodes.csv"
    edges_path = output / f"{stem}_edges.csv"
    gexf_path = output / f"{stem}.gexf"
    nodes = _read_csv(nodes_path)
    edges = _read_csv(edges_path)
    _assert_unique(nodes, "Id", nodes_path)
    _assert_unique(edges, "Id", edges_path)
    node_ids = {row["Id"] for row in nodes}
    for row_number, edge in enumerate(edges, start=2):
        if edge["Source"] not in node_ids or edge["Target"] not in node_ids:
            raise ValueError(f"{edges_path}:{row_number} endpoint does not resolve")
        if edge["Type"] != "Directed":
            raise ValueError(f"{edges_path}:{row_number} Type must be Directed")
    family = "amlsim" if stem.startswith("amlsim_") else "elliptic"
    _assert_finite(nodes, NUMERIC_COLUMNS[family]["nodes"], nodes_path)
    _assert_finite(edges, NUMERIC_COLUMNS[family]["edges"], edges_path)
    node_limit, edge_limit = (75, 150) if family == "amlsim" else (120, 250)
    if len(nodes) > node_limit or len(edges) > edge_limit:
        raise ValueError(f"{stem}: graph limits exceeded")
    if len(nodes) != int(graph["node_count"]) or len(edges) != int(graph["edge_count"]):
        raise ValueError(f"{stem}: manifest counts differ from CSV counts")
    if family == "amlsim":
        _validate_core(root, graph, edges)
    _parse_gexf(gexf_path, node_ids, {row["Id"] for row in edges})
    return {
        "stem": stem,
        "nodes": len(nodes),
        "edges": len(edges),
        "gexf_parsed": True,
        "source_core_preserved": family == "amlsim",
    }


def _file_hashes(directory: Path) -> dict[str, str]:
    return {
        path.relative_to(directory).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(directory.iterdir())
        if path.is_file()
    }


def _validate_determinism(root: Path, output: Path) -> dict[str, str]:
    with tempfile.TemporaryDirectory(prefix="cetra-gephi-a-") as first_name:
        with tempfile.TemporaryDirectory(prefix="cetra-gephi-b-") as second_name:
            first = Path(first_name)
            second = Path(second_name)
            export_bundle(first, root)
            export_bundle(second, root)
            first_hashes = _file_hashes(first)
            second_hashes = _file_hashes(second)
            current_hashes = _file_hashes(output)
            if first_hashes != second_hashes:
                raise ValueError("repeated exports are not byte-identical")
            if first_hashes != current_hashes:
                raise ValueError(
                    "current presentation bundle differs from deterministic regeneration"
                )
            return first_hashes


def validate_bundle(output: Path = DEFAULT_OUTPUT, root: Path | None = None) -> dict[str, Any]:
    """Validate a generated bundle, including byte-identical repeated generation."""
    base = root or project_root()
    destination = output if output.is_absolute() else base / output
    manifest_path = destination / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("purpose") != "PRESENTATION_ONLY_GEPHI_EXPORT":
        raise ValueError("presentation manifest purpose is missing")
    results = [_validate_graph(base, destination, graph) for graph in manifest["graphs"]]
    hashes = _validate_determinism(base, destination)
    return {
        "status": "PASS",
        "graphs": results,
        "deterministic_repeated_export": True,
        "bundle_file_count": len(hashes),
        "bundle_sha256": hashlib.sha256(
            json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest(),
    }


def main() -> None:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    arguments = parser.parse_args()
    print(json.dumps(validate_bundle(arguments.output), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
