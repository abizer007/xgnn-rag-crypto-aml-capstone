"""Quantitative realism and contamination audits for Phase 8 synthetic graphs."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

from cetra_aml.augmentation.synthesis import CompiledSyntheticSubgraph
from cetra_aml.data.integrity import stable_sha256

FloatArray = NDArray[np.float64]


@dataclass(frozen=True, slots=True)
class RealismGraph:
    """Privacy-bounded graph summary used for realism and copy detection."""

    graph_id: str
    split: str
    account_ids: tuple[str, ...]
    transaction_ids: tuple[str, ...]
    source_accounts: tuple[str, ...]
    destination_accounts: tuple[str, ...]
    timestamps: tuple[int, ...]
    amounts: tuple[float, ...]
    transaction_types: tuple[int, ...]
    motif_roles: tuple[str, ...]

    @property
    def structure_fingerprint(self) -> str:
        """Return an identifier-independent directed structure checksum."""
        accounts = {value: index for index, value in enumerate(sorted(self.account_ids))}
        edges = sorted(
            (
                accounts[source],
                accounts[destination],
                int(timestamp - min(self.timestamps)),
                round(float(np.log1p(amount)), 8),
                int(transaction_type),
            )
            for source, destination, timestamp, amount, transaction_type in zip(
                self.source_accounts,
                self.destination_accounts,
                self.timestamps,
                self.amounts,
                self.transaction_types,
                strict=True,
            )
        )
        return stable_sha256(
            {
                "node_count": len(accounts),
                "edges": edges,
                "motif_roles": sorted(self.motif_roles),
            }
        )

    @property
    def event_sequence_fingerprint(self) -> str:
        """Return a checksum over ordered structure, amount, and type values."""
        order = np.argsort(np.asarray(self.timestamps), kind="stable")
        sequence = [
            {
                "source": self.source_accounts[int(index)],
                "destination": self.destination_accounts[int(index)],
                "relative_time": int(self.timestamps[int(index)] - min(self.timestamps)),
                "amount": float(self.amounts[int(index)]),
                "type": int(self.transaction_types[int(index)]),
            }
            for index in order
        ]
        return stable_sha256(cast(Any, sequence))


def realism_graph_from_compiled(value: CompiledSyntheticSubgraph) -> RealismGraph:
    """Convert a compiled synthetic graph without dropping its namespaced provenance."""
    indegree = {account: 0 for account in value.account_ids}
    outdegree = {account: 0 for account in value.account_ids}
    for source, destination in zip(value.source_accounts, value.destination_accounts, strict=True):
        outdegree[source] += 1
        indegree[destination] += 1
    roles = tuple(
        "collector" if indegree[account] > 1 else "disperser" if outdegree[account] > 1 else "relay"
        for account in value.account_ids
    )
    return RealismGraph(
        graph_id=f"synthetic:{value.scenario_id}",
        split="train",
        account_ids=value.account_ids,
        transaction_ids=value.transaction_ids,
        source_accounts=value.source_accounts,
        destination_accounts=value.destination_accounts,
        timestamps=value.relative_steps,
        amounts=value.amounts,
        transaction_types=value.transaction_types,
        motif_roles=roles,
    )


def _degrees(graph: RealismGraph) -> tuple[list[int], list[int]]:
    indegree = {account: 0 for account in graph.account_ids}
    outdegree = {account: 0 for account in graph.account_ids}
    for source, destination in zip(graph.source_accounts, graph.destination_accounts, strict=True):
        outdegree[source] += 1
        indegree[destination] += 1
    return list(indegree.values()), list(outdegree.values())


def _weak_components(graph: RealismGraph) -> int:
    neighbors: dict[str, set[str]] = {account: set() for account in graph.account_ids}
    for source, destination in zip(graph.source_accounts, graph.destination_accounts, strict=True):
        neighbors[source].add(destination)
        neighbors[destination].add(source)
    remaining = set(neighbors)
    count = 0
    while remaining:
        count += 1
        stack = [remaining.pop()]
        while stack:
            current = stack.pop()
            reached = neighbors[current] & remaining
            remaining -= reached
            stack.extend(reached)
    return count


def _mean_shortest_path(graph: RealismGraph) -> float:
    neighbors: dict[str, set[str]] = {account: set() for account in graph.account_ids}
    for source, destination in zip(graph.source_accounts, graph.destination_accounts, strict=True):
        neighbors[source].add(destination)
        neighbors[destination].add(source)
    distances: list[int] = []
    for start in graph.account_ids:
        visited = {start: 0}
        queue = [start]
        while queue:
            current = queue.pop(0)
            for neighbor in neighbors[current]:
                if neighbor not in visited:
                    visited[neighbor] = visited[current] + 1
                    queue.append(neighbor)
        distances.extend(distance for node, distance in visited.items() if node != start)
    return float(np.mean(distances)) if distances else 0.0


def graph_metric_vector(graph: RealismGraph) -> FloatArray:
    """Return structural, temporal, and event dimensions used in all quantitative tests."""
    indegree, outdegree = _degrees(graph)
    node_count = len(graph.account_ids)
    edge_count = len(graph.transaction_ids)
    density = edge_count / max(node_count * (node_count - 1), 1)
    times = np.asarray(graph.timestamps, dtype=np.float64)
    amounts = np.log1p(np.asarray(graph.amounts, dtype=np.float64))
    ordering = np.diff(np.sort(times)) if len(times) > 1 else np.asarray([0.0])
    return np.asarray(
        [
            node_count,
            edge_count,
            density,
            float(np.mean(indegree)),
            float(np.std(indegree)),
            float(np.max(indegree, initial=0)),
            float(np.mean(outdegree)),
            float(np.std(outdegree)),
            float(np.max(outdegree, initial=0)),
            _weak_components(graph),
            _mean_shortest_path(graph),
            float(times.max(initial=0.0) - times.min(initial=0.0)),
            float(np.mean(ordering)),
            float(np.std(ordering)),
            float(np.mean(amounts)),
            float(np.std(amounts)),
            len(set(graph.transaction_types)),
            len(set(graph.motif_roles)),
        ],
        dtype=np.float64,
    )


def _wasserstein(first: FloatArray, second: FloatArray) -> float:
    quantiles = np.linspace(0.0, 1.0, max(len(first), len(second), 2))
    return float(np.mean(np.abs(np.quantile(first, quantiles) - np.quantile(second, quantiles))))


def _jensen_shannon(first: FloatArray, second: FloatArray, bins: int = 16) -> float:
    minimum = float(min(first.min(initial=0.0), second.min(initial=0.0)))
    maximum = float(max(first.max(initial=1.0), second.max(initial=1.0)))
    if maximum <= minimum:
        return 0.0
    first_hist, edges = np.histogram(first, bins=bins, range=(minimum, maximum), density=False)
    second_hist, _ = np.histogram(second, bins=edges, density=False)
    p = (first_hist.astype(np.float64) + 1e-12) / (first_hist.sum() + bins * 1e-12)
    q = (second_hist.astype(np.float64) + 1e-12) / (second_hist.sum() + bins * 1e-12)
    midpoint = (p + q) / 2.0
    return float(0.5 * np.sum(p * np.log(p / midpoint)) + 0.5 * np.sum(q * np.log(q / midpoint)))


def _squared_distances(first: FloatArray, second: FloatArray) -> FloatArray:
    return cast(
        FloatArray,
        np.maximum(
            np.sum(first * first, axis=1, keepdims=True)
            + np.sum(second * second, axis=1)[None, :]
            - 2.0 * first @ second.T,
            0.0,
        ),
    )


def maximum_mean_discrepancy(first: FloatArray, second: FloatArray) -> float:
    """Return RBF MMD with a pooled median-distance bandwidth."""
    pooled = np.concatenate((first, second), axis=0)
    pairwise = _squared_distances(pooled, pooled)
    positive = pairwise[pairwise > 0]
    bandwidth = float(np.median(positive)) if positive.size else 1.0
    bandwidth = max(bandwidth, 1e-9)
    k_xx = np.exp(-_squared_distances(first, first) / (2.0 * bandwidth))
    k_yy = np.exp(-_squared_distances(second, second) / (2.0 * bandwidth))
    k_xy = np.exp(-_squared_distances(first, second) / (2.0 * bandwidth))
    return float(max(k_xx.mean() + k_yy.mean() - 2.0 * k_xy.mean(), 0.0))


def _standardize_against_real(
    real: FloatArray, synthetic: FloatArray
) -> tuple[FloatArray, FloatArray]:
    mean = real.mean(axis=0, keepdims=True)
    scale = real.std(axis=0, keepdims=True)
    scale[scale < 1e-9] = 1.0
    return (real - mean) / scale, (synthetic - mean) / scale


def evaluate_synthetic_realism(
    real_training_graphs: Sequence[RealismGraph],
    synthetic_graphs: Sequence[RealismGraph],
    *,
    real_embeddings: FloatArray,
    synthetic_embeddings: FloatArray,
    seed: int,
) -> dict[str, Any]:
    """Compare real training positives and synthetic graphs across required dimensions."""
    if not real_training_graphs or not synthetic_graphs:
        raise ValueError("realism evaluation requires real and synthetic graphs")
    if len(real_embeddings) != len(real_training_graphs) or len(synthetic_embeddings) != len(
        synthetic_graphs
    ):
        raise ValueError("learned embeddings must align with realism graphs")
    real = np.stack([graph_metric_vector(graph) for graph in real_training_graphs])
    synthetic = np.stack([graph_metric_vector(graph) for graph in synthetic_graphs])
    real_scaled, synthetic_scaled = _standardize_against_real(real, synthetic)
    names = (
        "node_count",
        "edge_count",
        "density",
        "mean_in_degree",
        "std_in_degree",
        "max_in_degree",
        "mean_out_degree",
        "std_out_degree",
        "max_out_degree",
        "component_count",
        "mean_path_length",
        "native_step_span",
        "mean_inter_event_delta",
        "std_inter_event_delta",
        "mean_log_amount",
        "std_log_amount",
        "transaction_type_cardinality",
        "motif_role_cardinality",
    )
    per_dimension = {
        name: {
            "wasserstein": _wasserstein(real[:, index], synthetic[:, index]),
            "jensen_shannon": _jensen_shannon(real[:, index], synthetic[:, index]),
            "real_mean": float(real[:, index].mean()),
            "synthetic_mean": float(synthetic[:, index].mean()),
        }
        for index, name in enumerate(names)
    }
    normalized_real_embeddings, normalized_synthetic_embeddings = _standardize_against_real(
        real_embeddings.astype(np.float64), synthetic_embeddings.astype(np.float64)
    )
    distances = np.sqrt(
        _squared_distances(normalized_synthetic_embeddings, normalized_real_embeddings)
    )
    cosine_real = real_embeddings / np.maximum(
        np.linalg.norm(real_embeddings, axis=1, keepdims=True), 1e-9
    )
    cosine_synthetic = synthetic_embeddings / np.maximum(
        np.linalg.norm(synthetic_embeddings, axis=1, keepdims=True), 1e-9
    )
    cosine_distance = 1.0 - cosine_synthetic @ cosine_real.T
    classifier_auc: float | None = None
    if len(real) >= 4 and len(synthetic) >= 4:
        features = np.concatenate((real_scaled, synthetic_scaled))
        labels = np.concatenate((np.zeros(len(real_scaled)), np.ones(len(synthetic_scaled))))
        train_x, test_x, train_y, test_y = train_test_split(
            features, labels, test_size=0.4, stratify=labels, random_state=seed
        )
        classifier = LogisticRegression(max_iter=500, random_state=seed).fit(train_x, train_y)
        classifier_auc = float(roc_auc_score(test_y, classifier.predict_proba(test_x)[:, 1]))
    return {
        "status": "QUANTITATIVE_FIXTURE_REALISM_COMPLETE",
        "real_training_positive_count": len(real_training_graphs),
        "synthetic_count": len(synthetic_graphs),
        "per_dimension": per_dimension,
        "summary": {
            "structural_temporal_event_mmd": maximum_mean_discrepancy(
                real_scaled, synthetic_scaled
            ),
            "embedding_mmd": maximum_mean_discrepancy(
                normalized_real_embeddings, normalized_synthetic_embeddings
            ),
            "mean_nearest_real_embedding_distance": float(distances.min(axis=1).mean()),
            "mean_nearest_real_cosine_distance": float(cosine_distance.min(axis=1).mean()),
            "classifier_two_sample_roc_auc": classifier_auc,
        },
        "interpretation_limit": (
            "Multiple diagnostics are descriptive; no metric or classifier inability proves realism."
        ),
    }


def audit_synthetic_contamination(
    synthetic_graphs: Sequence[RealismGraph],
    reference_graphs: Mapping[str, Sequence[RealismGraph]],
    *,
    synthetic_embeddings: FloatArray,
    reference_embeddings: Mapping[str, FloatArray],
    near_feature_distance_threshold: float,
    near_embedding_cosine_threshold: float,
) -> dict[str, Any]:
    """Reject exact or near copies, with validation/test thresholds fixed by configuration."""
    if (
        not 0.0 <= near_feature_distance_threshold
        or not 0.0 <= near_embedding_cosine_threshold <= 1.0
    ):
        raise ValueError("contamination thresholds are invalid")
    synthetic_features = np.stack([graph_metric_vector(graph) for graph in synthetic_graphs])
    rejections: list[dict[str, Any]] = []
    exact_graph_matches = 0
    exact_sequence_matches = 0
    transaction_id_overlap = 0
    account_id_overlap = 0
    feature_vector_equalities = 0
    near_validation_test = 0
    for split, graphs in reference_graphs.items():
        if len(reference_embeddings[split]) != len(graphs):
            raise ValueError("reference contamination embeddings do not align")
        reference_features = np.stack([graph_metric_vector(graph) for graph in graphs])
        real_scaled, synthetic_scaled = _standardize_against_real(
            reference_features, synthetic_features
        )
        feature_distances = np.sqrt(_squared_distances(synthetic_scaled, real_scaled))
        real_embedding = reference_embeddings[split].astype(np.float64)
        synthetic_embedding = synthetic_embeddings.astype(np.float64)
        real_norm = real_embedding / np.maximum(
            np.linalg.norm(real_embedding, axis=1, keepdims=True), 1e-9
        )
        synthetic_norm = synthetic_embedding / np.maximum(
            np.linalg.norm(synthetic_embedding, axis=1, keepdims=True), 1e-9
        )
        embedding_similarity = synthetic_norm @ real_norm.T
        structure = {graph.structure_fingerprint for graph in graphs}
        sequences = {graph.event_sequence_fingerprint for graph in graphs}
        real_transactions = {value for graph in graphs for value in graph.transaction_ids}
        real_accounts = {value for graph in graphs for value in graph.account_ids}
        for index, graph in enumerate(synthetic_graphs):
            graph_match = graph.structure_fingerprint in structure
            sequence_match = graph.event_sequence_fingerprint in sequences
            tx_overlap = len(set(graph.transaction_ids) & real_transactions)
            entity_overlap = len(set(graph.account_ids) & real_accounts)
            exact_feature = bool(
                np.any(np.all(reference_features == synthetic_features[index], axis=1))
            )
            feature_near = float(feature_distances[index].min()) <= near_feature_distance_threshold
            embedding_near = (
                float(embedding_similarity[index].max()) >= near_embedding_cosine_threshold
            )
            exact_graph_matches += int(graph_match)
            exact_sequence_matches += int(sequence_match)
            transaction_id_overlap += tx_overlap
            account_id_overlap += entity_overlap
            feature_vector_equalities += int(exact_feature)
            validation_or_test_near = (
                split in {"validation", "test"} and feature_near and embedding_near
            )
            near_validation_test += int(validation_or_test_near)
            if (
                graph_match
                or sequence_match
                or tx_overlap
                or entity_overlap
                or exact_feature
                or validation_or_test_near
            ):
                rejections.append(
                    {
                        "synthetic_id": graph.graph_id,
                        "reference_split": split,
                        "exact_graph": graph_match,
                        "exact_sequence": sequence_match,
                        "transaction_id_overlap": tx_overlap,
                        "account_id_overlap": entity_overlap,
                        "feature_vector_equality": exact_feature,
                        "nearest_feature_distance": float(feature_distances[index].min()),
                        "maximum_embedding_similarity": float(embedding_similarity[index].max()),
                    }
                )
    rejected_ids = {record["synthetic_id"] for record in rejections}
    return {
        "status": "PASS" if not rejected_ids else "FAIL",
        "synthetic_count": len(synthetic_graphs),
        "admitted_count": len(synthetic_graphs) - len(rejected_ids),
        "rejected_count": len(rejected_ids),
        "exact_graph_fingerprint_matches": exact_graph_matches,
        "exact_event_sequence_matches": exact_sequence_matches,
        "transaction_id_overlap_count": transaction_id_overlap,
        "account_id_overlap_count": account_id_overlap,
        "feature_vector_equality_count": feature_vector_equalities,
        "near_validation_test_rejection_count": near_validation_test,
        "thresholds": {
            "standardized_feature_distance": near_feature_distance_threshold,
            "embedding_cosine_similarity": near_embedding_cosine_threshold,
            "combination_rule": "both_feature_and_embedding_thresholds_for_near_copy",
        },
        "rejections": rejections,
    }
