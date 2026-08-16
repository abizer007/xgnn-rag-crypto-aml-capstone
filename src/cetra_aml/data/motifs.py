"""Versioned AML motif definitions and deterministic risk-indicator detectors."""

from __future__ import annotations

import hashlib
from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path
from typing import Any, cast

import yaml

from cetra_aml.data.local import project_root
from cetra_aml.data.models import JsonRecord

RISK_DISCLAIMER = "Risk indicator for human review; not proof of laundering, fraud, or criminality."


def load_motif_library(path: Path | None = None) -> JsonRecord:
    """Load the versioned motif registry."""
    target = path or project_root() / "configs" / "motifs" / "library.yaml"
    value = yaml.safe_load(target.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("motif library must be a mapping")
    return value


def validate_motif_library(library: JsonRecord | None = None) -> JsonRecord:
    """Validate required definitions, uniqueness, placeholders, and safety wording."""
    selected = library or load_motif_library()
    motifs = selected.get("motifs")
    issues: list[JsonRecord] = []
    required = {
        "id",
        "name",
        "category",
        "pattern",
        "representation",
        "required",
        "optional",
        "thresholds",
        "temporal",
        "supported",
        "unsupported",
        "limitations",
        "false_positives",
        "guidance",
    }
    if not isinstance(motifs, list):
        return {"valid": False, "issues": [{"code": "MOTIFS_MISSING"}]}
    identifiers: list[str] = []
    for motif in motifs:
        if not isinstance(motif, dict):
            issues.append({"code": "INVALID_MOTIF_RECORD"})
            continue
        identifiers.append(str(motif.get("id")))
        missing = sorted(required - set(motif))
        if missing:
            issues.append(
                {"code": "MOTIF_FIELDS_MISSING", "id": motif.get("id"), "fields": missing}
            )
    if len(identifiers) != len(set(identifiers)):
        issues.append({"code": "DUPLICATE_MOTIF_ID"})
    return {"valid": not issues, "motif_count": len(identifiers), "issues": issues}


def _match_id(motif_id: str, nodes: Iterable[str], edges: Iterable[str]) -> str:
    payload = "|".join([motif_id, *sorted(nodes), *sorted(edges)]).encode()
    return hashlib.sha256(payload).hexdigest()[:24]


def _result(
    motif_id: str,
    nodes: Iterable[str],
    edge_ids: Iterable[str],
    *,
    evidence: JsonRecord,
    parameters: JsonRecord | None = None,
    detector_version: str = "1.0.0",
) -> JsonRecord:
    node_list, edge_list = sorted(set(nodes)), sorted(set(edge_ids))
    return {
        "schema_version": "1.0.0",
        "motif_instance_id": _match_id(motif_id, node_list, edge_list),
        "motif_id": motif_id,
        "node_ids": node_list,
        "edge_ids": edge_list,
        "evidence": evidence,
        "parameters": parameters or {},
        "time_range": None,
        "detector_version": detector_version,
        "configuration_version": "1.0.0",
        "interpretation": RISK_DISCLAIMER,
    }


def detect_motifs(
    edges: list[dict[str, Any]],
    *,
    minimum_degree: int = 3,
    maximum_cycle_length: int = 8,
    minimum_chain_hops: int = 3,
    rapid_delay: float = 3600.0,
    structuring_threshold: float = 10_000.0,
) -> JsonRecord:
    """Detect major structural and temporal motif families on a directed edge list."""
    outgoing: dict[str, list[dict[str, Any]]] = defaultdict(list)
    incoming: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for index, edge in enumerate(edges):
        edge.setdefault("edge_id", f"edge-{index}")
        source, target = str(edge["source_node"]), str(edge["destination_node"])
        outgoing[source].append(edge)
        incoming[target].append(edge)
    matches: list[JsonRecord] = []
    all_nodes = sorted(set(outgoing) | set(incoming))
    for node in all_nodes:
        predecessors = {str(edge["source_node"]) for edge in incoming[node]}
        successors = {str(edge["destination_node"]) for edge in outgoing[node]}
        if len(predecessors) >= minimum_degree:
            matches.append(
                _result(
                    "fan_in",
                    predecessors | {node},
                    [str(edge["edge_id"]) for edge in incoming[node]],
                    evidence={"predecessor_count": len(predecessors)},
                )
            )
        if len(successors) >= minimum_degree:
            matches.append(
                _result(
                    "fan_out",
                    successors | {node},
                    [str(edge["edge_id"]) for edge in outgoing[node]],
                    evidence={"successor_count": len(successors)},
                )
            )
        if len(predecessors) >= 2 and len(successors) >= 2:
            matches.append(
                _result(
                    "gather_scatter",
                    predecessors | successors | {node},
                    [str(edge["edge_id"]) for edge in incoming[node] + outgoing[node]],
                    evidence={"center": node},
                )
            )
        if len(predecessors | successors) >= max(minimum_degree, 4):
            matches.append(
                _result(
                    "hub_and_spoke",
                    predecessors | successors | {node},
                    [str(edge["edge_id"]) for edge in incoming[node] + outgoing[node]],
                    evidence={"center": node, "neighbor_count": len(predecessors | successors)},
                )
            )
        timed_outgoing = [
            edge for edge in outgoing[node] if isinstance(edge.get("timestamp"), (int, float))
        ]
        timed_outgoing.sort(key=lambda edge: (float(edge["timestamp"]), str(edge["edge_id"])))
        for start in range(len(timed_outgoing)):
            window_edges = [
                edge
                for edge in timed_outgoing[start:]
                if float(edge["timestamp"]) - float(timed_outgoing[start]["timestamp"])
                <= rapid_delay
            ]
            if len({str(edge["destination_node"]) for edge in window_edges}) >= minimum_degree:
                matches.append(
                    _result(
                        "burst_dispersion",
                        {node} | {str(edge["destination_node"]) for edge in window_edges},
                        [str(edge["edge_id"]) for edge in window_edges],
                        evidence={"window": rapid_delay},
                    )
                )
                break
        small_edges = []
        for edge in timed_outgoing:
            try:
                if float(edge.get("amount", float("inf"))) < structuring_threshold:
                    small_edges.append(edge)
            except (TypeError, ValueError):
                continue
        if len(small_edges) >= minimum_degree:
            matches.append(
                _result(
                    "structuring",
                    {node} | {str(edge["destination_node"]) for edge in small_edges},
                    [str(edge["edge_id"]) for edge in small_edges],
                    evidence={
                        "count": len(small_edges),
                        "configured_per_transfer_maximum": structuring_threshold,
                    },
                )
            )
    for center in all_nodes:
        branches = {str(edge["destination_node"]) for edge in outgoing[center]}
        convergence: dict[str, list[str]] = defaultdict(list)
        for branch in branches:
            for edge in outgoing[branch]:
                convergence[str(edge["destination_node"])].append(branch)
        for target, paths in sorted(convergence.items()):
            if target != center and len(set(paths)) >= 2:
                branch_set = set(paths)
                used = [
                    edge for edge in outgoing[center] if str(edge["destination_node"]) in branch_set
                ]
                used.extend(
                    edge
                    for branch in branch_set
                    for edge in outgoing[branch]
                    if str(edge["destination_node"]) == target
                )
                matches.append(
                    _result(
                        "scatter_gather",
                        {center, target} | branch_set,
                        [str(edge["edge_id"]) for edge in used],
                        evidence={"branch_count": len(branch_set)},
                    )
                )
    seen_cycles: set[tuple[str, ...]] = set()
    for cycle_start in all_nodes:
        stack: list[tuple[str, list[str], list[str]]] = [(cycle_start, [cycle_start], [])]
        while stack:
            node, path, edge_path = stack.pop()
            if len(path) > maximum_cycle_length:
                continue
            for edge in outgoing[node]:
                target = str(edge["destination_node"])
                next_edges = [*edge_path, str(edge["edge_id"])]
                if target == cycle_start and len(path) >= 2:
                    rotations = [tuple(path[index:] + path[:index]) for index in range(len(path))]
                    canonical = min(rotations)
                    if canonical not in seen_cycles:
                        seen_cycles.add(canonical)
                        matches.append(
                            _result(
                                "directed_cycle",
                                path,
                                next_edges,
                                evidence={"cycle_length": len(path)},
                            )
                        )
                    continue
                if target not in path:
                    stack.append((target, [*path, target], next_edges))
    seen_chains: set[tuple[str, ...]] = set()
    for chain_start in all_nodes:
        chain_stack: list[tuple[str, list[str], list[str], list[float]]] = [
            (chain_start, [chain_start], [], [])
        ]
        while chain_stack:
            node, path, edge_path, amounts = chain_stack.pop()
            if len(edge_path) >= minimum_chain_hops:
                key = tuple(path)
                if key not in seen_chains:
                    seen_chains.add(key)
                    matches.append(
                        _result(
                            "transfer_chain",
                            path,
                            edge_path,
                            evidence={"hop_count": len(edge_path)},
                            parameters={"minimum_hops": minimum_chain_hops},
                        )
                    )
                    decreasing = all(
                        amounts[index] > amounts[index + 1] for index in range(len(amounts) - 1)
                    )
                    side_outputs = all(
                        len(outgoing[intermediate]) >= 2 for intermediate in path[1:-1]
                    )
                    if decreasing and side_outputs:
                        matches.append(
                            _result(
                                "peeling_chain",
                                path,
                                edge_path,
                                evidence={
                                    "hop_count": len(edge_path),
                                    "strictly_decreasing_amounts": True,
                                    "intermediate_side_outputs": True,
                                },
                                parameters={"minimum_hops": minimum_chain_hops},
                            )
                        )
                continue
            for edge in reversed(sorted(outgoing[node], key=lambda item: str(item["edge_id"]))):
                target = str(edge["destination_node"])
                if target in path:
                    continue
                try:
                    amount = float(edge.get("amount", float("nan")))
                except (TypeError, ValueError):
                    amount = float("nan")
                chain_stack.append(
                    (
                        target,
                        [*path, target],
                        [*edge_path, str(edge["edge_id"])],
                        [*amounts, amount],
                    )
                )
    for node in all_nodes:
        for received in incoming[node]:
            if not isinstance(received.get("timestamp"), (int, float)):
                continue
            for sent in outgoing[node]:
                if not isinstance(sent.get("timestamp"), (int, float)):
                    continue
                delay = float(sent["timestamp"]) - float(received["timestamp"])
                if 0 <= delay <= rapid_delay:
                    matches.append(
                        _result(
                            "rapid_pass_through",
                            {str(received["source_node"]), node, str(sent["destination_node"])},
                            [str(received["edge_id"]), str(sent["edge_id"])],
                            evidence={"inter_event_delay": delay},
                        )
                    )
    edge_lookup = {str(edge["edge_id"]): edge for edge in edges}
    for match in matches:
        timestamps = [
            float(edge_lookup[edge_id]["timestamp"])
            for edge_id in cast(list[str], match["edge_ids"])
            if isinstance(edge_lookup[edge_id].get("timestamp"), (int, float))
        ]
        match["time_range"] = (
            {"minimum": min(timestamps), "maximum": max(timestamps), "semantics": "source"}
            if timestamps
            else None
        )
    unique = {str(match["motif_instance_id"]): match for match in matches}
    ordered = [unique[key] for key in sorted(unique)]
    return {
        "schema_version": "1.0.0",
        "detector_version": "1.0.0",
        "configuration_version": "1.0.0",
        "risk_statement": RISK_DISCLAIMER,
        "match_count": len(ordered),
        "matches": ordered,
        "unsupported_placeholders": [
            "bridge_hop",
            "cross_chain_transition",
            "chain_hopping",
            "exchange_cashout",
        ],
    }
