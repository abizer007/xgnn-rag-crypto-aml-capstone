"""Build deterministic, presentation-only Gephi exports from registered evidence.

This utility reads checksum-registered prepared artifacts and frozen predictions. It does
not train a model, alter a split, or write anywhere outside the requested output directory.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

import numpy as np
import yaml

from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.evaluation.mda_b import load_partition_indices, load_transaction_data

GEXF_NAMESPACE = "http://www.gexf.net/1.2draft"
DEFAULT_OUTPUT = Path("artifacts/gephi/presentation")
AMLSIM_NODE_COLUMNS = (
    "Id",
    "Label",
    "node_type",
    "membership",
    "motif_type",
    "is_alert_core",
    "is_target",
    "local_degree",
    "local_in_degree",
    "local_out_degree",
    "partition",
    "notes",
)
AMLSIM_EDGE_COLUMNS = (
    "Id",
    "Source",
    "Target",
    "Type",
    "transaction_id",
    "amount",
    "timestamp",
    "fraud",
    "alert_id",
    "alert_type",
    "is_alert_core",
    "is_context",
    "partition",
)
ELLIPTIC_NODE_COLUMNS = (
    "Id",
    "Label",
    "ground_truth",
    "is_target",
    "hop_distance",
    "time_step",
    "local_degree",
    "partition",
    "risk_score",
    "prediction",
)
ELLIPTIC_EDGE_COLUMNS = ("Id", "Source", "Target", "Type")


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected mapping in {path}")
    return value


def _read_yaml(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected mapping in {path}")
    return value


def _verified_npz(path: Path, expected_sha256: str) -> dict[str, np.ndarray[Any, Any]]:
    if sha256_file(path) != expected_sha256:
        raise ValueError(f"checksum mismatch: {path}")
    with np.load(path, allow_pickle=False) as arrays:
        return {name: arrays[name].copy() for name in arrays.files}


def _jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_number} must contain an object")
            records.append(value)
    return records


def _csv_text(columns: Sequence[str], rows: Sequence[Mapping[str, object]]) -> str:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n", extrasaction="raise")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def _scalar_text(value: object) -> str:
    if isinstance(value, (bool, np.bool_)):
        return "true" if bool(value) else "false"
    if isinstance(value, (float, np.floating)):
        number = float(value)
        if not np.isfinite(number):
            raise ValueError("non-finite values cannot be exported")
        return format(number, ".17g")
    if isinstance(value, (int, np.integer)):
        return str(int(value))
    return str(value)


def _attribute_type(values: Iterable[object]) -> str:
    concrete = [value for value in values if value != "" and value is not None]
    if concrete and all(isinstance(value, (bool, np.bool_)) for value in concrete):
        return "boolean"
    if concrete and all(isinstance(value, (int, np.integer)) for value in concrete):
        return "integer"
    if concrete and all(
        isinstance(value, (int, float, np.integer, np.floating)) for value in concrete
    ):
        return "double"
    return "string"


def _gexf_text(
    *,
    nodes: Sequence[Mapping[str, object]],
    edges: Sequence[Mapping[str, object]],
    node_columns: Sequence[str],
    edge_columns: Sequence[str],
    description: str,
) -> str:
    ET.register_namespace("", GEXF_NAMESPACE)
    root = ET.Element(f"{{{GEXF_NAMESPACE}}}gexf", {"version": "1.2"})
    meta = ET.SubElement(root, f"{{{GEXF_NAMESPACE}}}meta")
    ET.SubElement(meta, f"{{{GEXF_NAMESPACE}}}creator").text = "CETRA-AML presentation exporter"
    ET.SubElement(meta, f"{{{GEXF_NAMESPACE}}}description").text = description
    graph = ET.SubElement(
        root,
        f"{{{GEXF_NAMESPACE}}}graph",
        {"mode": "static", "defaultedgetype": "directed"},
    )

    node_attributes = [column for column in node_columns if column not in {"Id", "Label"}]
    node_defs = ET.SubElement(
        graph, f"{{{GEXF_NAMESPACE}}}attributes", {"class": "node", "mode": "static"}
    )
    for column in node_attributes:
        ET.SubElement(
            node_defs,
            f"{{{GEXF_NAMESPACE}}}attribute",
            {
                "id": column,
                "title": column,
                "type": _attribute_type(row.get(column, "") for row in nodes),
            },
        )

    edge_attributes = [
        column for column in edge_columns if column not in {"Id", "Source", "Target"}
    ]
    edge_defs = ET.SubElement(
        graph, f"{{{GEXF_NAMESPACE}}}attributes", {"class": "edge", "mode": "static"}
    )
    for column in edge_attributes:
        ET.SubElement(
            edge_defs,
            f"{{{GEXF_NAMESPACE}}}attribute",
            {
                "id": column,
                "title": column,
                "type": _attribute_type(row.get(column, "") for row in edges),
            },
        )

    node_elements = ET.SubElement(graph, f"{{{GEXF_NAMESPACE}}}nodes")
    for row in nodes:
        element = ET.SubElement(
            node_elements,
            f"{{{GEXF_NAMESPACE}}}node",
            {"id": str(row["Id"]), "label": str(row.get("Label", ""))},
        )
        values = ET.SubElement(element, f"{{{GEXF_NAMESPACE}}}attvalues")
        for column in node_attributes:
            value = row.get(column, "")
            if value != "" and value is not None:
                ET.SubElement(
                    values,
                    f"{{{GEXF_NAMESPACE}}}attvalue",
                    {"for": column, "value": _scalar_text(value)},
                )

    edge_elements = ET.SubElement(graph, f"{{{GEXF_NAMESPACE}}}edges")
    for row in edges:
        element = ET.SubElement(
            edge_elements,
            f"{{{GEXF_NAMESPACE}}}edge",
            {
                "id": str(row["Id"]),
                "source": str(row["Source"]),
                "target": str(row["Target"]),
                "type": "directed",
            },
        )
        values = ET.SubElement(element, f"{{{GEXF_NAMESPACE}}}attvalues")
        for column in edge_attributes:
            value = row.get(column, "")
            if value != "" and value is not None:
                ET.SubElement(
                    values,
                    f"{{{GEXF_NAMESPACE}}}attvalue",
                    {"for": column, "value": _scalar_text(value)},
                )

    ET.indent(root, space="  ")
    payload = ET.tostring(root, encoding="unicode", xml_declaration=True, short_empty_elements=True)
    return payload + ("" if payload.endswith("\n") else "\n")


def _write_graph(
    output: Path,
    stem: str,
    nodes: Sequence[Mapping[str, object]],
    edges: Sequence[Mapping[str, object]],
    node_columns: Sequence[str],
    edge_columns: Sequence[str],
    description: str,
) -> None:
    atomic_write_text(output / f"{stem}_nodes.csv", _csv_text(node_columns, nodes))
    atomic_write_text(output / f"{stem}_edges.csv", _csv_text(edge_columns, edges))
    atomic_write_text(
        output / f"{stem}.gexf",
        _gexf_text(
            nodes=nodes,
            edges=edges,
            node_columns=node_columns,
            edge_columns=edge_columns,
            description=description,
        ),
    )


def _raw_alert_rows(root: Path) -> dict[int, list[dict[str, str]]]:
    path = root / "data/AMLSim/alerts.csv"
    grouped: dict[int, list[dict[str, str]]] = defaultdict(list)
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            grouped[int(row["ALERT_ID"])].append(row)
    return grouped


def _select_amlsim_alert(
    records: Sequence[Mapping[str, Any]],
    typology: str,
    transaction: Mapping[str, np.ndarray[Any, Any]],
    raw_alerts: Mapping[int, Sequence[Mapping[str, str]]],
) -> tuple[Mapping[str, Any], np.ndarray[Any, Any]]:
    tx_row = {int(value): index for index, value in enumerate(transaction["tx_id"])}
    candidates = sorted(
        (record for record in records if record.get("source_typology") == typology),
        key=lambda record: int(str(record["subgraph_id"]).split(":", maxsplit=1)[1]),
    )
    for record in candidates:
        alert_id = int(str(record["subgraph_id"]).split(":", maxsplit=1)[1])
        member_ids = [int(value) for value in record["member_transaction_ids"]]
        if len(member_ids) != int(record["edge_count"]) or any(
            tx_id not in tx_row for tx_id in member_ids
        ):
            continue
        rows = np.asarray([tx_row[tx_id] for tx_id in member_ids], dtype=np.int64)
        accounts = {
            *(
                str(transaction["account_ids"][int(value)])
                for value in transaction["source_index"][rows]
            ),
            *(
                str(transaction["account_ids"][int(value)])
                for value in transaction["target_index"][rows]
            ),
        }
        raw_rows = raw_alerts.get(alert_id, ())
        raw_ids = {int(row["TX_ID"]) for row in raw_rows}
        complete = (
            raw_ids == set(member_ids)
            and accounts == {str(value) for value in record["member_account_ids"]}
            and np.all(transaction["alert_id"][rows].astype(np.int64) == alert_id)
            and all(row["ALERT_TYPE"] == typology for row in raw_rows)
        )
        if complete:
            return record, rows
    raise ValueError(f"no complete source-verified AMLSim {typology} alert exists")


def _amlsim_graph(
    *,
    typology: str,
    record: Mapping[str, Any],
    core_rows: np.ndarray[Any, Any],
    transaction: Mapping[str, np.ndarray[Any, Any]],
    typologies: Mapping[str, str],
) -> tuple[list[dict[str, object]], list[dict[str, object]], dict[str, Any]]:
    account_ids = transaction["account_ids"]
    source_indices = transaction["source_index"].astype(np.int64)
    target_indices = transaction["target_index"].astype(np.int64)
    timestamps = transaction["timestamp"].astype(np.int64)
    tx_ids = transaction["tx_id"].astype(np.int64)
    alert_ids = transaction["alert_id"].astype(np.int64)
    core_set = {int(value) for value in core_rows}
    core_accounts = {
        *(int(value) for value in source_indices[core_rows]),
        *(int(value) for value in target_indices[core_rows]),
    }
    cutoff = int(timestamps[core_rows].max())
    connected = np.isin(source_indices, list(core_accounts)) | np.isin(
        target_indices, list(core_accounts)
    )
    eligible = np.flatnonzero(connected & (timestamps <= cutoff))
    context_candidates = sorted(
        (int(row) for row in eligible if int(row) not in core_set),
        key=lambda row: (-int(timestamps[row]), int(tx_ids[row])),
    )
    selected_rows = sorted(core_set, key=lambda row: (int(timestamps[row]), int(tx_ids[row])))
    selected_accounts = set(core_accounts)
    for row in context_candidates:
        if len(selected_rows) >= 150:
            break
        endpoints = {int(source_indices[row]), int(target_indices[row])}
        if len(selected_accounts | endpoints) > 75:
            continue
        selected_rows.append(row)
        selected_accounts.update(endpoints)

    if typology == "fan_in":
        receiver_counts: dict[int, int] = defaultdict(int)
        for row in core_rows:
            receiver_counts[int(target_indices[int(row)])] += 1
        maximum = max(receiver_counts.values())
        target_candidates = sorted(
            key for key, value in receiver_counts.items() if value == maximum
        )
        if len(target_candidates) != 1 or maximum != len(core_rows):
            raise ValueError("selected fan_in alert lacks a unique common receiver")
        target_account = target_candidates[0]
        target_note = (
            "topology-derived common receiver; not a model prediction or legal attribution"
        )
    else:
        first_core = min(core_set, key=lambda row: (int(timestamps[row]), int(tx_ids[row])))
        target_account = int(source_indices[first_core])
        target_note = (
            "deterministic presentation anchor; cycle alerts have no privileged account target"
        )

    indegree = {account: 0 for account in selected_accounts}
    outdegree = {account: 0 for account in selected_accounts}
    for row in selected_rows:
        outdegree[int(source_indices[row])] += 1
        indegree[int(target_indices[row])] += 1

    split = str(record["split_assignment"])
    nodes: list[dict[str, object]] = []
    for account in sorted(selected_accounts, key=lambda value: int(str(account_ids[value]))):
        account_id = str(account_ids[account])
        core = account in core_accounts
        target = account == target_account
        label = ""
        if core:
            label = f"Account {account_id}"
        if target:
            label = (
                f"Fan-in receiver {account_id}"
                if typology == "fan_in"
                else f"Cycle anchor {account_id}"
            )
        notes = "one-hop causal presentation context"
        if core:
            notes = "source-alert participant; AMLSim simulator semantics only"
        if target:
            notes = target_note
        nodes.append(
            {
                "Id": account_id,
                "Label": label,
                "node_type": "account",
                "membership": "alert_core" if core else "context",
                "motif_type": typology if core else "",
                "is_alert_core": core,
                "is_target": target,
                "local_degree": indegree[account] + outdegree[account],
                "local_in_degree": indegree[account],
                "local_out_degree": outdegree[account],
                "partition": split if core else "presentation_context_not_in_core_subgraph",
                "notes": notes,
            }
        )

    edges: list[dict[str, object]] = []
    for row in selected_rows:
        is_core = row in core_set
        source_alert_id = int(alert_ids[row])
        edges.append(
            {
                "Id": f"tx:{int(tx_ids[row])}",
                "Source": str(account_ids[int(source_indices[row])]),
                "Target": str(account_ids[int(target_indices[row])]),
                "Type": "Directed",
                "transaction_id": int(tx_ids[row]),
                "amount": float(transaction["amount"][row]),
                "timestamp": int(timestamps[row]),
                "fraud": bool(transaction["fraud"][row]),
                "alert_id": source_alert_id,
                "alert_type": typologies.get(str(source_alert_id), "")
                if source_alert_id >= 0
                else "",
                "is_alert_core": is_core,
                "is_context": not is_core,
                "partition": split if is_core else "presentation_context_not_in_core_subgraph",
            }
        )

    alert_id = int(str(record["subgraph_id"]).split(":", maxsplit=1)[1])
    metadata = {
        "dataset": "AMLSim local Kaggle example snapshot",
        "source_representation": "account nodes and directed synthetic transaction edges",
        "selected_alert_id": alert_id,
        "selected_target": str(account_ids[target_account]),
        "target_semantics": target_note,
        "target_selection_rule": (
            f"ALERT_TYPE={typology}; ALERT_ID ascending; first complete Phase 7 source-alert subgraph"
        ),
        "context_selection_rule": (
            "one incident transaction hop from core accounts; timestamp at or before the core "
            "cutoff; most recent timestamp first, then transaction ID ascending"
        ),
        "core_transaction_ids": sorted(int(tx_ids[row]) for row in core_set),
        "causal_cutoff_timestamp": cutoff,
        "phase7_subgraph_partition": split,
        "node_count": len(nodes),
        "edge_count": len(edges),
        "model_predictions_used": False,
        "model_score_included": False,
        "fraud_semantics": (
            "source AMLSim simulator field preserved; it is not a claim of legally proven money laundering"
        ),
    }
    return nodes, edges, metadata


def _load_amlsim_inputs(
    root: Path,
) -> tuple[
    dict[str, np.ndarray[Any, Any]],
    list[dict[str, Any]],
    dict[str, str],
    dict[int, list[dict[str, str]]],
    dict[str, str],
]:
    manifest_path = root / "data/prepared/amlsim/manifest.json"
    manifest = _read_json(manifest_path)
    transaction_path = root / "data/prepared/amlsim/transactions.npz"
    transaction = _verified_npz(
        transaction_path, str(manifest["prepared_checksums"]["transactions.npz"])
    )
    registry_path = root / "evaluation_registry/phase7_subgraph_registry.yaml"
    registry = _read_yaml(registry_path)
    source = registry["artifacts"]["source_alerts"]
    source_path = root / str(source["path"])
    if sha256_file(source_path) != str(source["sha256"]):
        raise ValueError("Phase 7 source-alert subgraph checksum mismatch")
    records = _jsonl(source_path)
    typologies = {
        str(key): str(value)
        for key, value in _read_json(root / "data/prepared/amlsim/alert_typologies.json").items()
    }
    raw_alerts = _raw_alert_rows(root)
    lineage = {
        "prepared_manifest": manifest_path.relative_to(root).as_posix(),
        "prepared_transactions": transaction_path.relative_to(root).as_posix(),
        "phase7_subgraph_registry": registry_path.relative_to(root).as_posix(),
        "phase7_source_alert_subgraphs": source_path.relative_to(root).as_posix(),
        "raw_accounts": "data/AMLSim/accounts.csv",
        "raw_alerts": "data/AMLSim/alerts.csv",
        "raw_transactions": "data/AMLSim/transactions.csv",
    }
    return transaction, records, typologies, raw_alerts, lineage


def _registered_elliptic_prediction(
    root: Path,
) -> tuple[dict[str, Any], dict[str, np.ndarray[Any, Any]]]:
    evidence_path = root / "evaluation_registry/mda_b_evidence.json"
    evidence = _read_json(evidence_path)
    primary_dataset = str(evidence["primary_dataset"])
    primary_split = str(evidence["primary_split"])
    candidates = [
        result
        for result in evidence["results"]
        if result.get("dataset_id") == primary_dataset
        and result.get("split_id") == primary_split
        and result.get("status") == "CANONICAL_TEST_EXECUTED_ONCE"
    ]
    if not candidates:
        raise FileNotFoundError("no registered canonical primary Elliptic test predictions")
    result = candidates[0]
    prediction_manifest = result["artifacts"]["prediction_manifest"]
    path = root / str(prediction_manifest["artifact"])
    arrays = _verified_npz(path, str(prediction_manifest["checksum"]))
    required = {"transaction_id", "label", "probability", "predicted_label", "time_step"}
    if not required.issubset(arrays):
        raise ValueError("registered Elliptic prediction artifact is incomplete")
    metadata = {
        "evidence_path": evidence_path.relative_to(root).as_posix(),
        "artifact_path": path.relative_to(root).as_posix(),
        "artifact_sha256": str(prediction_manifest["checksum"]),
        "experiment_id": str(result["experiment_id"]),
        "model_name": str(result["model_name"]),
        "split_id": primary_split,
        "threshold": float(result["threshold"]),
        "score_kind": str(result["metrics"]["score_kind"]),
        "selection_rule": (
            "first registered CANONICAL_TEST_EXECUTED_ONCE result in MDA-B evidence matching "
            "the registered primary dataset and primary split; no metric-based model cherry-picking"
        ),
    }
    return metadata, arrays


def _hop_distances(adjacency: Mapping[int, set[int]], target: int) -> dict[int, int]:
    distances = {target: 0}
    frontier = [target]
    for distance in (1, 2):
        next_frontier: list[int] = []
        for node in sorted(frontier):
            for neighbor in sorted(adjacency.get(node, ())):
                if neighbor not in distances:
                    distances[neighbor] = distance
                    next_frontier.append(neighbor)
        frontier = next_frontier
    return distances


def _elliptic_graph(
    root: Path,
) -> tuple[list[dict[str, object]], list[dict[str, object]], dict[str, Any]]:
    data = load_transaction_data("elliptic", root)
    prediction_metadata, predictions = _registered_elliptic_prediction(root)
    id_to_index = {int(value): index for index, value in enumerate(data.transaction_ids)}
    adjacency: dict[int, set[int]] = defaultdict(set)
    for source, target in data.edge_index.T:
        source_index = int(source)
        target_index = int(target)
        adjacency[source_index].add(target_index)
        adjacency[target_index].add(source_index)

    correct_illicit_ids = sorted(
        int(value)
        for value in predictions["transaction_id"][
            (predictions["label"].astype(np.int8) == 1)
            & (predictions["predicted_label"].astype(np.int8) == 1)
        ]
    )
    selected_id: int | None = None
    distances: dict[int, int] = {}
    selected_edge_indices: list[int] = []
    fallback: tuple[int, dict[int, int], list[int]] | None = None
    for transaction_id in correct_illicit_ids:
        target_index = id_to_index.get(transaction_id)
        if target_index is None:
            continue
        candidate_distances = _hop_distances(adjacency, target_index)
        candidate_nodes = set(candidate_distances)
        candidate_edges = [
            index
            for index, (source, target) in enumerate(data.edge_index.T)
            if int(source) in candidate_nodes and int(target) in candidate_nodes
        ]
        if len(candidate_nodes) <= 120 and len(candidate_edges) <= 250 and fallback is None:
            fallback = (transaction_id, candidate_distances, candidate_edges)
        if 30 <= len(candidate_nodes) <= 100 and len(candidate_edges) <= 250:
            selected_id = transaction_id
            distances = candidate_distances
            selected_edge_indices = candidate_edges
            break
    if selected_id is None:
        if fallback is None:
            raise ValueError(
                "no correctly detected illicit target has a bounded complete two-hop graph"
            )
        selected_id, distances, selected_edge_indices = fallback

    selected_indices = set(distances)
    prediction_lookup = {
        int(transaction_id): (float(probability), int(predicted_label))
        for transaction_id, probability, predicted_label in zip(
            predictions["transaction_id"],
            predictions["probability"],
            predictions["predicted_label"],
            strict=True,
        )
    }
    partition_by_index: dict[int, str] = {}
    for partition, export_name in (
        ("train", "train"),
        ("validation", "validation"),
        ("test", "locked_test"),
    ):
        indices = load_partition_indices(
            "elliptic",
            str(prediction_metadata["split_id"]),
            partition,  # type: ignore[arg-type]
            test_authorized=partition == "test",
            root=root,
        )
        for index in indices:
            if int(index) in selected_indices:
                partition_by_index[int(index)] = export_name

    indegree = {index: 0 for index in selected_indices}
    outdegree = {index: 0 for index in selected_indices}
    edges: list[dict[str, object]] = []
    for ordinal, edge_index in enumerate(selected_edge_indices):
        source = int(data.edge_index[0, edge_index])
        target = int(data.edge_index[1, edge_index])
        outdegree[source] += 1
        indegree[target] += 1
        edges.append(
            {
                "Id": f"flow:{ordinal:03d}",
                "Source": str(int(data.transaction_ids[source])),
                "Target": str(int(data.transaction_ids[target])),
                "Type": "Directed",
            }
        )

    label_map = {1: "illicit", 0: "licit", -1: "unknown", -2: "unknown"}
    nodes: list[dict[str, object]] = []
    ordered_indices = sorted(selected_indices, key=lambda index: int(data.transaction_ids[index]))
    for index in ordered_indices:
        transaction_id = int(data.transaction_ids[index])
        score_prediction = prediction_lookup.get(transaction_id)
        nodes.append(
            {
                "Id": str(transaction_id),
                "Label": f"Target transaction {transaction_id}"
                if transaction_id == selected_id
                else "",
                "ground_truth": label_map[int(data.labels[index])],
                "is_target": transaction_id == selected_id,
                "hop_distance": distances[index],
                "time_step": int(data.time_step[index]),
                "local_degree": indegree[index] + outdegree[index],
                "partition": partition_by_index.get(index, "unassigned_unknown_context"),
                "risk_score": score_prediction[0] if score_prediction is not None else "",
                "prediction": (
                    "illicit"
                    if score_prediction is not None and score_prediction[1] == 1
                    else "licit"
                )
                if score_prediction is not None
                else "",
            }
        )

    target_index = id_to_index[selected_id]
    target_score, target_prediction = prediction_lookup[selected_id]
    metadata = {
        "dataset": "Elliptic Data Set (real Bitcoin transaction graph)",
        "source_representation": "Bitcoin transaction nodes and directed transaction-flow relations",
        "selected_target_id": str(selected_id),
        "target_ground_truth": label_map[int(data.labels[target_index])],
        "target_prediction": "illicit" if target_prediction == 1 else "licit",
        "target_risk_score": target_score,
        "qualitative_example_selection": "correctly_detected_example_not_representative",
        "target_selection_rule": (
            "transaction ID ascending among true-illicit, predicted-illicit nodes in the deterministically "
            "selected frozen canonical artifact; first complete two-hop neighborhood with 30-100 nodes "
            "and no more than 250 edges"
        ),
        "neighborhood_rule": (
            "two hops over incoming-or-outgoing adjacency with directed source edges preserved; complete "
            "induced edge set; deterministic transaction-ID expansion"
        ),
        "node_count": len(nodes),
        "edge_count": len(edges),
        "model_predictions_used": True,
        "model_score_included": True,
        "nodes_with_model_score": sum(node["risk_score"] != "" for node in nodes),
        "score_semantics": (
            f"{prediction_metadata['score_kind']} from the exact registered test artifact; not calibrated"
        ),
        "prediction_source": prediction_metadata,
        "prepared_manifest": "data/prepared/elliptic/manifest.json",
        "prepared_graph": "data/prepared/elliptic/transaction_view.npz",
        "raw_labels": "data/Elliptic/elliptic_txs_classes.csv",
        "raw_edges": "data/Elliptic/elliptic_txs_edgelist.csv",
        "raw_features": "data/Elliptic/elliptic_txs_features.csv",
        "split_registry": (
            f"data_registry/split_indices/elliptic/{prediction_metadata['split_id']}.json"
        ),
    }
    return nodes, edges, metadata


def _readme(graphs: Sequence[Mapping[str, Any]]) -> str:
    by_stem = {str(graph["stem"]): graph for graph in graphs}
    fan = by_stem["amlsim_fan_in_showcase"]
    cycle = by_stem["amlsim_cycle_showcase"]
    elliptic = by_stem.get("elliptic_illicit_neighborhood_showcase")
    elliptic_section = ""
    if elliptic is not None:
        elliptic_section = f"""
## Elliptic illicit neighborhood showcase

- **Dataset:** {elliptic["dataset"]}
- **Source representation:** {elliptic["source_representation"]}
- **Selected target:** transaction `{elliptic["selected_target_id"]}`
- **Target selection rule:** {elliptic["target_selection_rule"]}
- **Size:** {elliptic["node_count"]} nodes, {elliptic["edge_count"]} directed edges
- **Model predictions used:** yes; the score is an uncalibrated illicit probability from `{elliptic["prediction_source"]["artifact_path"]}`. Scores and predictions are blank for neighborhood nodes absent from that exact artifact.
- **Selection disclosure:** `qualitative_example_selection = \"{elliptic["qualitative_example_selection"]}\"`
- **Red/highlight meaning:** red means the source ground-truth label is illicit; the enlarged target is the deterministically selected qualitative example.
- **What it shows:** a bounded two-hop view of directed Bitcoin transaction-flow relations around one source-labeled illicit transaction, with source labels and exact frozen predictions where available.
- **What it does not prove:** this is not an unbiased evaluation sample, an attribution of criminal identity, a complete flow of funds, or proof that neighboring transactions are illicit.
- **Suggested title:** *A Local Transaction-Flow Neighborhood Around a Source-Labeled Illicit Bitcoin Transaction*

Faculty explanation: This view places one source-labeled illicit Elliptic transaction inside its complete two-hop local transaction-flow neighborhood. It is a deliberately selected, correctly detected qualitative example and must not be presented as representative model performance or proof about neighboring transactions.
"""

    def amlsim_section(title: str, graph: Mapping[str, Any]) -> str:
        return f"""
## {title}

- **Dataset:** {graph["dataset"]}
- **Source representation:** {graph["source_representation"]}
- **Selected ALERT_ID:** `{graph["selected_alert_id"]}`
- **Target selection rule:** {graph["target_selection_rule"]}
- **Size:** {graph["node_count"]} nodes, {graph["edge_count"]} directed edges
- **Model predictions used:** no; no transaction-level model score is included.
- **Red/highlight meaning:** red means membership in the selected source-defined alert core; the enlarged account is a presentation anchor described in `target_semantics`, not a model target.
- **What it shows:** the exact source alert transactions plus one bounded causal hop of account-transaction context at or before native step {graph["causal_cutoff_timestamp"]}.
- **What it does not prove:** the source simulator alert/fraud semantics do not establish real-world laundering, criminal intent, or a GNN explanation; motif structure is a review indicator only.
- **Suggested title:** *AMLSim {title.replace(" showcase", "").title()}: Source Alert Core With Pre-Cutoff Context*

Faculty explanation: The red edges are the exact transactions assigned by AMLSim to source alert `{graph["selected_alert_id"]}`, while grey edges are deterministic one-hop context no later than the alert cutoff. The topology demonstrates how CETRA-MoTIF consumes source-defined graph structure, not that the accounts committed laundering or that the context is a model explanation.
"""

    return f"""# CETRA-AML Gephi presentation bundle

These exports are a deterministic presentation layer over checksum-registered repository evidence. They do not retrain a model, change a split or registry, alter raw data, or create scientific results.
{amlsim_section("AMLSim fan-in showcase", fan)}
{amlsim_section("AMLSim cycle showcase", cycle)}
{elliptic_section}
## Recommended Gephi styling

| Graph | Element | Ranking/partition field | Recommended style |
|---|---|---|---|
| AMLSim | Nodes | `membership` | `alert_core` red; `context` light grey |
| AMLSim | Nodes | `is_target` | Largest/highlighted; interpret only using `target_semantics` |
| AMLSim | Edges | `is_alert_core` | Core red; context grey; show arrows |
| AMLSim | Edges | `amount` | Optional thickness ranking; use a restrained/logarithmic scale because amount is source data, not risk |
| Elliptic | Nodes | `ground_truth` | `illicit` red; `licit` blue; `unknown` grey |
| Elliptic | Nodes | `is_target` | Largest/highlighted |
| Elliptic | Nodes | `risk_score` | Optional size ranking only where a genuine nonblank score exists; it is uncalibrated |
| Elliptic | Edges | — | Grey with arrows visible |

Suggested layout: start with ForceAtlas 2 for readability, then use Noverlap and Label Adjust. Preserve arrow direction and avoid interpreting spatial distance as a learned quantity.

## File conventions and safeguards

- GEXF uses a static directed graph; CSV `Type` is always `Directed`.
- Empty score/prediction cells mean the exact registered artifact has no prediction for that node.
- AMLSim `fraud` preserves the simulator field and is not a legal finding.
- AMLSim context is selected by native timestamp descending (most recent first) and transaction ID ascending, never randomly.
- Elliptic hop distance treats incoming and outgoing relations as adjacency for neighborhood expansion while preserving every exported edge's source direction.
- Run `python scripts/validate_gephi_exports.py` to verify IDs, endpoints, limits, source-core preservation, deterministic byte identity, finite numerics, and GEXF parsing.
"""


def export_bundle(output: Path = DEFAULT_OUTPUT, root: Path | None = None) -> dict[str, Any]:
    """Generate the complete deterministic presentation bundle and return its manifest."""
    base = root or project_root()
    destination = output if output.is_absolute() else base / output
    destination.mkdir(parents=True, exist_ok=True)
    transaction, records, typologies, raw_alerts, amlsim_lineage = _load_amlsim_inputs(base)
    graphs: list[dict[str, Any]] = []
    for typology in ("fan_in", "cycle"):
        record, core_rows = _select_amlsim_alert(records, typology, transaction, raw_alerts)
        nodes, edges, metadata = _amlsim_graph(
            typology=typology,
            record=record,
            core_rows=core_rows,
            transaction=transaction,
            typologies=typologies,
        )
        stem = f"amlsim_{typology}_showcase"
        _write_graph(
            destination,
            stem,
            nodes,
            edges,
            AMLSIM_NODE_COLUMNS,
            AMLSIM_EDGE_COLUMNS,
            f"Presentation-only AMLSim {typology} alert core with bounded pre-cutoff context",
        )
        graphs.append({"stem": stem, **metadata, "source_lineage": amlsim_lineage})

    elliptic_generated = False
    elliptic_skip_reason = ""
    try:
        nodes, edges, metadata = _elliptic_graph(base)
        stem = "elliptic_illicit_neighborhood_showcase"
        _write_graph(
            destination,
            stem,
            nodes,
            edges,
            ELLIPTIC_NODE_COLUMNS,
            ELLIPTIC_EDGE_COLUMNS,
            "Presentation-only bounded Elliptic transaction-flow neighborhood",
        )
        graphs.append({"stem": stem, **metadata})
        elliptic_generated = True
    except (FileNotFoundError, KeyError) as error:
        elliptic_skip_reason = str(error)

    manifest = {
        "schema_version": "1.0.0",
        "purpose": "PRESENTATION_ONLY_GEPHI_EXPORT",
        "scientific_evidence_modified": False,
        "model_training_performed": False,
        "raw_data_modified": False,
        "elliptic_generated": elliptic_generated,
        "elliptic_skip_reason": elliptic_skip_reason,
        "graphs": graphs,
    }
    atomic_write_text(
        destination / "manifest.json", json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    atomic_write_text(destination / "README.md", _readme(graphs))
    return manifest


def main() -> None:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    arguments = parser.parse_args()
    manifest = export_bundle(arguments.output)
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
