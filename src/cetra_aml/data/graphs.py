"""Role-aware canonical graph construction and split-aware structural features."""

from __future__ import annotations

import hashlib
import math
from collections import Counter, defaultdict, deque
from collections.abc import Iterable, Sequence
from typing import Any, cast

from cetra_aml.data.models import JsonRecord


def stable_edge_id(dataset_id: str, original_id: str, source: str, target: str) -> str:
    """Create a stable edge identifier from source provenance."""
    payload = f"{dataset_id}|{original_id}|{source}|{target}".encode()
    return hashlib.sha256(payload).hexdigest()[:24]


def account_transaction_graph(
    dataset_id: str,
    transactions: Iterable[dict[str, Any]],
    *,
    graph_id: str | None = None,
    source_file: str = "UNKNOWN",
) -> JsonRecord:
    """Construct an account-as-node, transaction-as-edge canonical graph view."""
    nodes: dict[str, JsonRecord] = {}
    edges: list[JsonRecord] = []
    selected_graph_id = graph_id or f"{dataset_id}:account_transaction"
    for index, row in enumerate(transactions):
        original_id = str(row.get("id", row.get("transaction_id", index)))
        source = str(row["source"])
        target = str(row["target"])
        nodes.setdefault(
            source,
            {
                "graph_id": selected_graph_id,
                "node_id": source,
                "node_type": "account",
                "dataset_id": dataset_id,
                "original_entity_identifier": source,
                "source_file_provenance": source_file,
            },
        )
        nodes.setdefault(
            target,
            {
                "graph_id": selected_graph_id,
                "node_id": target,
                "node_type": "account",
                "dataset_id": dataset_id,
                "original_entity_identifier": target,
                "source_file_provenance": source_file,
            },
        )
        edge: JsonRecord = {
            "graph_id": selected_graph_id,
            "edge_id": stable_edge_id(dataset_id, original_id, source, target),
            "edge_type": "transaction",
            "relation_type": str(row.get("relation", row.get("type", "transfer"))),
            "source_node": source,
            "destination_node": target,
            "direction": "directed",
            "original_record_identifier": original_id,
            "dataset_id": dataset_id,
            "source_file_provenance": source_file,
            "split_visibility": str(row.get("split_visibility", "unassigned")),
        }
        for key in ("timestamp", "amount", "currency", "label", "label_provenance", "subgraph_id"):
            if row.get(key) is not None:
                edge[key] = row[key]
        edges.append(edge)
    return {
        "schema_version": "1.0.0",
        "graph_id": selected_graph_id,
        "dataset_id": dataset_id,
        "representation": "account_transaction_multigraph",
        "directed": True,
        "nodes": list(nodes.values()),
        "edges": edges,
    }


def transaction_node_graph(
    dataset_id: str,
    node_records: Sequence[dict[str, Any]],
    edge_records: Sequence[dict[str, Any]],
) -> JsonRecord:
    """Preserve a source-native transaction-as-node graph such as Elliptic."""
    graph_id = f"{dataset_id}:transaction_node"
    nodes = [
        {
            "graph_id": graph_id,
            "node_id": str(row["id"]),
            "node_type": "transaction",
            "dataset_id": dataset_id,
            "original_record_identifier": str(row["id"]),
            **{key: row[key] for key in ("timestamp", "label", "feature_reference") if key in row},
        }
        for row in node_records
    ]
    edges = []
    for index, row in enumerate(edge_records):
        source, target = str(row["source"]), str(row["target"])
        edges.append(
            {
                "graph_id": graph_id,
                "edge_id": stable_edge_id(dataset_id, str(row.get("id", index)), source, target),
                "edge_type": "payment_flow",
                "relation_type": "transaction_flow",
                "source_node": source,
                "destination_node": target,
                "direction": "directed",
                "original_record_identifier": str(row.get("id", index)),
                "dataset_id": dataset_id,
            }
        )
    return {
        "schema_version": "1.0.0",
        "graph_id": graph_id,
        "dataset_id": dataset_id,
        "representation": "transaction_as_node",
        "directed": True,
        "nodes": nodes,
        "edges": edges,
    }


def bipartite_graph(
    dataset_id: str,
    relations: Sequence[dict[str, Any]],
    *,
    left_type: str = "address",
    right_type: str = "transaction",
) -> JsonRecord:
    """Construct a typed bipartite view without collapsing node namespaces."""
    transactions = []
    for index, relation in enumerate(relations):
        transactions.append(
            {
                "id": str(relation.get("id", index)),
                "source": f"{left_type}:{relation['left']}",
                "target": f"{right_type}:{relation['right']}",
                "relation": str(relation.get("relation", "participates_in")),
            }
        )
    graph = account_transaction_graph(dataset_id, transactions, graph_id=f"{dataset_id}:bipartite")
    graph["representation"] = "bipartite"
    for node in cast(list[dict[str, Any]], graph["nodes"]):
        node["node_type"] = str(node["node_id"]).split(":", 1)[0]
    return graph


class _UnionFind:
    def __init__(self, nodes: Iterable[str]) -> None:
        self.parent = {node: node for node in nodes}

    def find(self, node: str) -> str:
        parent = self.parent[node]
        if parent != node:
            self.parent[node] = self.find(parent)
        return self.parent[node]

    def union(self, left: str, right: str) -> None:
        left_root, right_root = self.find(left), self.find(right)
        if left_root != right_root:
            if left_root > right_root:
                left_root, right_root = right_root, left_root
            self.parent[right_root] = left_root


def _strong_components(nodes: list[str], successors: dict[str, set[str]]) -> dict[str, int]:
    visited: set[str] = set()
    order: list[str] = []
    for start in nodes:
        if start in visited:
            continue
        stack: list[tuple[str, bool]] = [(start, False)]
        while stack:
            node, expanded = stack.pop()
            if expanded:
                order.append(node)
                continue
            if node in visited:
                continue
            visited.add(node)
            stack.append((node, True))
            stack.extend(
                (neighbor, False)
                for neighbor in sorted(successors[node], reverse=True)
                if neighbor not in visited
            )
    predecessors: dict[str, set[str]] = {node: set() for node in nodes}
    for source, targets in successors.items():
        for target in targets:
            predecessors[target].add(source)
    component: dict[str, int] = {}
    for start in reversed(order):
        if start in component:
            continue
        identifier = len(set(component.values()))
        component_stack = [start]
        component[start] = identifier
        while component_stack:
            node = component_stack.pop()
            for neighbor in predecessors[node]:
                if neighbor not in component:
                    component[neighbor] = identifier
                    component_stack.append(neighbor)
    return component


def structural_features(
    graph: JsonRecord,
    *,
    allowed_edge_ids: set[str] | None = None,
    pagerank_iterations: int = 30,
) -> JsonRecord:
    """Compute deterministic directed/weighted features using only visible edges."""
    raw_nodes = graph.get("nodes")
    raw_edges = graph.get("edges")
    if not isinstance(raw_nodes, list) or not isinstance(raw_edges, list):
        raise ValueError("graph requires node and edge lists")
    nodes = sorted(str(node["node_id"]) for node in raw_nodes if isinstance(node, dict))
    node_set = set(nodes)
    successors: dict[str, set[str]] = {node: set() for node in nodes}
    predecessors: dict[str, set[str]] = {node: set() for node in nodes}
    out_degree = Counter[str]()
    in_degree = Counter[str]()
    weighted_out: dict[str, float] = defaultdict(float)
    weighted_in: dict[str, float] = defaultdict(float)
    counterparties: dict[str, Counter[str]] = defaultdict(Counter)
    visible_edges: list[dict[str, Any]] = []
    for edge in raw_edges:
        if not isinstance(edge, dict):
            continue
        edge_id = str(edge.get("edge_id"))
        if allowed_edge_ids is not None and edge_id not in allowed_edge_ids:
            continue
        source, target = str(edge["source_node"]), str(edge["destination_node"])
        if source not in node_set or target not in node_set:
            raise ValueError(f"edge references unknown node: {source}->{target}")
        amount_raw = edge.get("amount", 1.0)
        try:
            amount = float(amount_raw)
        except (TypeError, ValueError):
            amount = 1.0
        visible_edges.append(edge)
        successors[source].add(target)
        predecessors[target].add(source)
        out_degree[source] += 1
        in_degree[target] += 1
        weighted_out[source] += amount
        weighted_in[target] += amount
        counterparties[source][target] += 1
        counterparties[target][source] += 1
    union = _UnionFind(nodes)
    for edge in visible_edges:
        union.union(str(edge["source_node"]), str(edge["destination_node"]))
    roots = sorted({union.find(node) for node in nodes})
    root_id = {root: index for index, root in enumerate(roots)}
    component_sizes = Counter(union.find(node) for node in nodes)
    strong = _strong_components(nodes, successors)
    reciprocal_pairs = {
        (source, target)
        for source in nodes
        for target in successors[source]
        if source in successors[target]
    }
    n = max(len(nodes), 1)
    rank = {node: 1.0 / n for node in nodes}
    damping = 0.85
    for _ in range(pagerank_iterations):
        dangling = sum(rank[node] for node in nodes if not successors[node]) / n
        updated = {node: (1 - damping) / n + damping * dangling for node in nodes}
        for source in nodes:
            if successors[source]:
                share = damping * rank[source] / len(successors[source])
                for target in successors[source]:
                    updated[target] += share
        rank = updated
    hub = {node: 1.0 for node in nodes}
    authority = {node: 1.0 for node in nodes}
    for _ in range(20):
        authority = {node: sum(hub[parent] for parent in predecessors[node]) for node in nodes}
        norm = sum(value * value for value in authority.values()) ** 0.5 or 1.0
        authority = {node: value / norm for node, value in authority.items()}
        hub = {node: sum(authority[child] for child in successors[node]) for node in nodes}
        norm = sum(value * value for value in hub.values()) ** 0.5 or 1.0
        hub = {node: value / norm for node, value in hub.items()}
    rows: list[JsonRecord] = []
    for node in nodes:
        neighborhood = successors[node] | predecessors[node]
        possible = len(neighborhood) * max(len(neighborhood) - 1, 1)
        linked = sum(
            1 for left in neighborhood for right in neighborhood if right in successors[left]
        )
        two_hop = (
            set().union(*(successors[item] | predecessors[item] for item in neighborhood))
            if neighborhood
            else set()
        )
        repeated = sum(count - 1 for count in counterparties[node].values() if count > 1)
        rows.append(
            {
                "node_id": node,
                "in_degree": in_degree[node],
                "out_degree": out_degree[node],
                "total_degree": in_degree[node] + out_degree[node],
                "weighted_in_degree": float(weighted_in[node]),
                "weighted_out_degree": float(weighted_out[node]),
                "unique_predecessor_count": len(predecessors[node]),
                "unique_successor_count": len(successors[node]),
                "one_hop_count": len(neighborhood),
                "two_hop_count": len(two_hop - {node}),
                "pagerank": rank[node],
                "weak_component_id": root_id[union.find(node)],
                "strong_component_id": strong[node],
                "component_size": component_sizes[union.find(node)],
                "local_clustering_coefficient": linked / possible if possible else 0.0,
                "reciprocity": sum(
                    (node, target) in reciprocal_pairs for target in successors[node]
                )
                / max(len(successors[node]), 1),
                "ego_network_size": len(neighborhood) + 1,
                "fan_in_score": len(predecessors[node]),
                "fan_out_score": len(successors[node]),
                "neighborhood_density": linked / possible if possible else 0.0,
                "hub_score": hub[node],
                "authority_score": authority[node],
                "bridge_node_indicator": len(neighborhood) > 1
                and len({union.find(item) for item in neighborhood}) > 1,
                "repeated_counterparty_count": repeated,
            }
        )
    return {
        "schema_version": "1.0.0",
        "dataset_id": graph.get("dataset_id"),
        "graph_id": graph.get("graph_id"),
        "computation_scope": "training_visible_edges"
        if allowed_edge_ids is not None
        else "full_public_graph",
        "label_fields_used": [],
        "edge_count_used": len(visible_edges),
        "features": rows,
    }


def connected_components(graph: JsonRecord) -> list[set[str]]:
    """Return weakly connected node sets for disjoint-subgraph splitting."""
    raw_nodes = graph.get("nodes", [])
    raw_edges = graph.get("edges", [])
    nodes = {
        str(node["node_id"])
        for node in cast(list[object], raw_nodes if isinstance(raw_nodes, list) else [])
        if isinstance(node, dict)
    }
    adjacency: dict[str, set[str]] = {node: set() for node in nodes}
    for edge in cast(list[object], raw_edges if isinstance(raw_edges, list) else []):
        if isinstance(edge, dict):
            source, target = str(edge["source_node"]), str(edge["destination_node"])
            adjacency[source].add(target)
            adjacency[target].add(source)
    components: list[set[str]] = []
    unseen = set(nodes)
    while unseen:
        start = min(unseen)
        current: set[str] = set()
        queue = deque([start])
        unseen.remove(start)
        while queue:
            node = queue.popleft()
            current.add(node)
            for neighbor in sorted(adjacency[node]):
                if neighbor in unseen:
                    unseen.remove(neighbor)
                    queue.append(neighbor)
        components.append(current)
    return components


def validate_graph(graph: JsonRecord) -> JsonRecord:
    """Validate canonical graph integrity without mutating or symmetrizing the graph."""
    raw_nodes = graph.get("nodes")
    raw_edges = graph.get("edges")
    if not isinstance(raw_nodes, list) or not isinstance(raw_edges, list):
        return {
            "schema_version": "1.0.0",
            "valid": False,
            "issues": [{"code": "GRAPH_TABLES_MISSING", "severity": "BLOCKER"}],
        }
    nodes = [node for node in raw_nodes if isinstance(node, dict)]
    edges = [edge for edge in raw_edges if isinstance(edge, dict)]
    node_ids = [str(node.get("node_id")) for node in nodes]
    edge_ids = [str(edge.get("edge_id")) for edge in edges]
    node_set = set(node_ids)
    issues: list[JsonRecord] = []
    duplicate_nodes = len(node_ids) - len(node_set)
    duplicate_edges = len(edge_ids) - len(set(edge_ids))
    if duplicate_nodes:
        issues.append(
            {"code": "DUPLICATE_NODE_ID", "severity": "BLOCKER", "count": duplicate_nodes}
        )
    if duplicate_edges:
        issues.append(
            {"code": "DUPLICATE_EDGE_ID", "severity": "BLOCKER", "count": duplicate_edges}
        )
    missing_endpoints = 0
    self_loops = 0
    pairs: Counter[tuple[str, str]] = Counter()
    incident = Counter[str]()
    non_finite = 0
    timestamp_count = 0
    for edge in edges:
        source = str(edge.get("source_node"))
        target = str(edge.get("destination_node"))
        if source not in node_set or target not in node_set:
            missing_endpoints += 1
        if source == target:
            self_loops += 1
        pairs[(source, target)] += 1
        incident[source] += 1
        incident[target] += 1
        if edge.get("timestamp") is not None:
            timestamp_count += 1
        for value in edge.values():
            if isinstance(value, float) and not math.isfinite(value):
                non_finite += 1
    for node in nodes:
        for value in node.values():
            if isinstance(value, float) and not math.isfinite(value):
                non_finite += 1
    if missing_endpoints:
        issues.append(
            {
                "code": "MISSING_EDGE_ENDPOINT",
                "severity": "BLOCKER",
                "count": missing_endpoints,
            }
        )
    if non_finite:
        issues.append({"code": "NON_FINITE_VALUE", "severity": "ERROR", "count": non_finite})
    directed = graph.get("directed") is True
    direction_violations = sum(
        1 for edge in edges if directed and edge.get("direction") != "directed"
    )
    if direction_violations:
        issues.append(
            {
                "code": "EDGE_DIRECTION_MISMATCH",
                "severity": "BLOCKER",
                "count": direction_violations,
            }
        )
    reversible = all(
        str(node.get("original_entity_identifier", node.get("node_id"))) == str(node.get("node_id"))
        for node in nodes
    )
    if not reversible:
        issues.append({"code": "NODE_MAPPING_NOT_REVERSIBLE", "severity": "BLOCKER"})
    components = connected_components(graph) if not missing_endpoints else []
    label_count = sum(node.get("label") is not None for node in nodes) + sum(
        edge.get("label") is not None for edge in edges
    )
    multi_edges = sum(count - 1 for count in pairs.values() if count > 1)
    return {
        "schema_version": "1.0.0",
        "graph_id": graph.get("graph_id"),
        "valid": not issues,
        "issues": issues,
        "node_count": len(nodes),
        "edge_count": len(edges),
        "duplicate_node_ids": duplicate_nodes,
        "duplicate_edge_ids": duplicate_edges,
        "missing_edge_endpoints": missing_endpoints,
        "directed": directed,
        "direction_violations": direction_violations,
        "self_loop_count": self_loops,
        "multi_edge_count": multi_edges,
        "isolated_node_count": sum(incident[node] == 0 for node in node_ids),
        "connected_component_count": len(components),
        "component_sizes": sorted((len(component) for component in components), reverse=True),
        "label_coverage_count": label_count,
        "timestamp_coverage_count": timestamp_count,
        "non_finite_value_count": non_finite,
        "mapping_reversible": reversible,
    }
