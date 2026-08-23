"""Source-faithful MDA-D account and labelled-core subgraph data views."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, cast

import numpy as np
import numpy.typing as npt

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import project_root, sha256_file

IntArray = npt.NDArray[np.int64]
Float32Array = npt.NDArray[np.float32]


@dataclass(frozen=True, slots=True)
class EthereumAccounts:
    """Prepared unique-account table with quarantined identifiers absent."""

    identifiers: npt.NDArray[np.bytes_]
    features: Float32Array
    labels: npt.NDArray[np.int8]
    dataset_fingerprint: str
    prepared_checksum: str


@dataclass(frozen=True, slots=True)
class Elliptic2Core:
    """All labelled Elliptic2 cores in component-major sparse form."""

    component_ids: npt.NDArray[np.uint32]
    labels: npt.NDArray[np.int8]
    node_ids: npt.NDArray[np.uint64]
    node_component: IntArray
    node_offsets: IntArray
    node_features: Float32Array
    roles: npt.NDArray[np.int8]
    edge_source: IntArray
    edge_target: IntArray
    edge_component: IntArray
    edge_offsets: IntArray
    summaries: Float32Array
    summary_names: tuple[str, ...]
    dataset_fingerprint: str
    prepared_checksum: str


def _root(root: Path | None = None) -> Path:
    return root if root is not None else project_root()


def _manifest(dataset_id: str, root: Path) -> dict[str, Any]:
    value = json.loads(
        (root / "data" / "prepared" / dataset_id / "manifest.json").read_text(encoding="utf-8")
    )
    return cast(dict[str, Any], value)


def split_manifest(dataset_id: str, split_id: str, root: Path | None = None) -> dict[str, Any]:
    """Load and verify one immutable MDA-A split manifest."""
    base = _root(root)
    path = base / "data_registry" / "split_indices" / dataset_id / f"{split_id}.json"
    value = cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))
    if value.get("immutable") is not True:
        raise ValueError("MDA-D requires immutable source-identifier splits")
    artifact = base / str(value["indices_artifact"])
    if sha256_file(artifact) != value["indices_sha256"]:
        raise ValueError("split index checksum mismatch")
    return value


def load_partition_indices(
    dataset_id: str,
    split_id: str,
    partition: Literal["train", "validation", "test"],
    *,
    test_authorized: bool = False,
    root: Path | None = None,
) -> IntArray:
    """Load a partition while denying locked-test access before firewall reservation."""
    if partition == "test" and not test_authorized:
        raise PermissionError("MDA-D locked test is inaccessible before TEST_READY reservation")
    base = _root(root)
    manifest = split_manifest(dataset_id, split_id, base)
    with np.load(base / str(manifest["indices_artifact"]), allow_pickle=False) as arrays:
        return cast(IntArray, arrays[partition].astype(np.int64, copy=True))


def load_ethereum_accounts(root: Path | None = None) -> EthereumAccounts:
    """Load the MDA-A Ethereum account view without fabricating a graph."""
    base = _root(root)
    manifest = _manifest("ethereum_fraud", base)
    artifact = base / str(manifest["artifact"])
    if sha256_file(artifact) != manifest["artifact_sha256"]:
        raise ValueError("Ethereum prepared checksum mismatch")
    with np.load(artifact, allow_pickle=False) as arrays:
        identifiers = arrays["address"].copy()
        labels = arrays["label"].astype(np.int8, copy=True)
        known = arrays["label_known"].astype(bool, copy=False)
        ambiguous = arrays["label_ambiguous"].astype(bool, copy=False)
        if not bool(known.all()) or bool(ambiguous.any()) or set(np.unique(labels)) != {0, 1}:
            raise ValueError("quarantined or unknown Ethereum labels entered supervision")
        if np.unique(identifiers).size != identifiers.size:
            raise ValueError("duplicate Ethereum target identifiers remain after quarantine")
        if manifest["features"]["graph"] != "UNAVAILABLE_SOURCE_HAS_NO_EDGE_TABLE":
            raise ValueError("Ethereum graph availability contract changed")
        return EthereumAccounts(
            identifiers=identifiers,
            features=arrays["numeric_features"].astype(np.float32, copy=True),
            labels=labels,
            dataset_fingerprint=str(manifest["fingerprint"]),
            prepared_checksum=str(manifest["artifact_sha256"]),
        )


def fit_train_preprocessing(
    values: Float32Array, train_indices: IntArray
) -> tuple[Float32Array, dict[str, Any]]:
    """Impute, select, and standardize using permitted training rows only."""
    train = values[train_indices].astype(np.float64, copy=False)
    finite = np.isfinite(train)
    counts = finite.sum(0)
    means = np.divide(
        np.where(finite, train, 0.0).sum(0),
        counts,
        out=np.zeros(values.shape[1], dtype=np.float64),
        where=counts > 0,
    )
    centered = np.where(finite, train - means, 0.0)
    variance = np.divide(
        (centered * centered).sum(0),
        counts,
        out=np.zeros(values.shape[1], dtype=np.float64),
        where=counts > 0,
    )
    scales = np.sqrt(variance)
    keep = (counts > 0) & (scales > 0)
    if not bool(keep.any()):
        raise ValueError("no train-available nonconstant feature remains")
    transformed = (
        (np.where(np.isfinite(values), values, means)[:, keep] - means[keep]) / scales[keep]
    ).astype(np.float32)
    audit = {
        "fit_partition": "train_only",
        "input_dimension": int(values.shape[1]),
        "output_dimension": int(keep.sum()),
        "available_feature_mask": keep.tolist(),
        "mean_checksum": stable_sha256(means.tolist()),
        "scale_checksum": stable_sha256(scales.tolist()),
        "validation_or_test_statistics_used": False,
    }
    audit["fingerprint"] = stable_sha256(audit)
    return transformed, audit


def boundary_roles(
    node_count: int, edge_source: IntArray, edge_target: IntArray
) -> npt.NDArray[np.int8]:
    """Classify topology-only roles as SOURCE=0, SINK=1, INTERIOR=2, DEGENERATE=3."""
    incoming = np.bincount(edge_target, minlength=node_count)
    outgoing = np.bincount(edge_source, minlength=node_count)
    roles = np.full(node_count, 3, dtype=np.int8)
    roles[(incoming == 0) & (outgoing > 0)] = 0
    roles[(incoming > 0) & (outgoing == 0)] = 1
    roles[(incoming > 0) & (outgoing > 0)] = 2
    return roles


def _degree_summaries(values: npt.NDArray[np.int64]) -> list[float]:
    if values.size == 0:
        return [0.0] * 7
    return [
        float(values.mean()),
        float(values.std()),
        float(values.min()),
        float(np.quantile(values, 0.25)),
        float(np.median(values)),
        float(np.quantile(values, 0.75)),
        float(values.max()),
    ]


def _summarize_component(node_count: int, source: IntArray, target: IntArray) -> list[float]:
    edge_count = source.size
    incoming = np.bincount(target, minlength=node_count).astype(np.int64)
    outgoing = np.bincount(source, minlength=node_count).astype(np.int64)
    roles = boundary_roles(node_count, source, target)
    directed_pairs = set(zip(source.tolist(), target.tolist(), strict=True))
    reciprocal = sum((right, left) in directed_pairs for left, right in directed_pairs)
    self_loops = int(np.count_nonzero(source == target))
    density_denominator = node_count * max(node_count - 1, 1)
    # A directed cycle exists when topological elimination cannot consume every node.
    degree = incoming.copy()
    children: list[list[int]] = [[] for _ in range(node_count)]
    for left, right in zip(source.tolist(), target.tolist(), strict=True):
        if left != right:
            children[left].append(right)
    queue = [index for index, value in enumerate(degree.tolist()) if value == 0]
    consumed = 0
    depth = np.zeros(node_count, dtype=np.int64)
    cursor = 0
    while cursor < len(queue):
        node = queue[cursor]
        cursor += 1
        consumed += 1
        for child in children[node]:
            depth[child] = max(depth[child], depth[node] + 1)
            degree[child] -= 1
            if degree[child] == 0:
                queue.append(child)
    return [
        float(node_count),
        float(edge_count),
        float(edge_count / density_denominator),
        float(np.count_nonzero(roles == 0)),
        float(np.count_nonzero(roles == 1)),
        float(np.count_nonzero(roles == 2)),
        float(np.count_nonzero(roles == 3)),
        float(np.count_nonzero(outgoing > 1)),
        float(np.count_nonzero(incoming > 1)),
        float(reciprocal / max(edge_count, 1)),
        float(self_loops),
        float(consumed < node_count),
        float(depth.max()) if consumed == node_count else -1.0,
        *_degree_summaries(incoming),
        *_degree_summaries(outgoing),
    ]


SUMMARY_NAMES = (
    "node_count",
    "edge_count",
    "directed_density",
    "source_count",
    "sink_count",
    "interior_count",
    "degenerate_count",
    "branching_node_count",
    "merging_node_count",
    "reciprocity",
    "self_loop_count",
    "cycle_indicator",
    "dag_max_depth_or_minus_one",
    "in_degree_mean",
    "in_degree_std",
    "in_degree_min",
    "in_degree_q25",
    "in_degree_median",
    "in_degree_q75",
    "in_degree_max",
    "out_degree_mean",
    "out_degree_std",
    "out_degree_min",
    "out_degree_q25",
    "out_degree_median",
    "out_degree_q75",
    "out_degree_max",
)


def load_elliptic2_core(root: Path | None = None) -> Elliptic2Core:
    """Build the complete labelled-core view without reading background tables."""
    base = _root(root)
    manifest = _manifest("elliptic2", base)
    artifact = base / str(manifest["artifact"])
    if sha256_file(artifact) != manifest["artifact_sha256"]:
        raise ValueError("Elliptic2 prepared checksum mismatch")
    with np.load(artifact, allow_pickle=False) as arrays:
        component_ids = arrays["component_id"].astype(np.uint32, copy=True)
        labels = arrays["label"].astype(np.int8, copy=True)
        node_ids_raw = arrays["node_id"].astype(np.uint64, copy=True)
        node_component_raw = arrays["node_component_index"].astype(np.int64, copy=True)
        edge_source_ids = arrays["edge_source"].astype(np.uint64, copy=True)
        edge_target_ids = arrays["edge_target"].astype(np.uint64, copy=True)
        edge_component_raw = arrays["edge_component_index"].astype(np.int64, copy=True)
    if set(np.unique(labels)) != {0, 1} or np.unique(component_ids).size != component_ids.size:
        raise ValueError("Elliptic2 supervised component contract is invalid")
    node_order = np.argsort(node_component_raw, kind="stable")
    node_ids = node_ids_raw[node_order]
    node_component = node_component_raw[node_order]
    node_counts = np.bincount(node_component, minlength=component_ids.size)
    node_offsets = np.concatenate(([0], np.cumsum(node_counts))).astype(np.int64)
    id_to_position = {int(value): index for index, value in enumerate(node_ids.tolist())}
    edge_order = np.argsort(edge_component_raw, kind="stable")
    edge_component = edge_component_raw[edge_order]
    edge_source = np.fromiter(
        (id_to_position[int(value)] for value in edge_source_ids[edge_order]),
        dtype=np.int64,
        count=edge_source_ids.size,
    )
    edge_target = np.fromiter(
        (id_to_position[int(value)] for value in edge_target_ids[edge_order]),
        dtype=np.int64,
        count=edge_target_ids.size,
    )
    edge_counts = np.bincount(edge_component, minlength=component_ids.size)
    edge_offsets = np.concatenate(([0], np.cumsum(edge_counts))).astype(np.int64)
    incoming = np.bincount(edge_target, minlength=node_ids.size)
    outgoing = np.bincount(edge_source, minlength=node_ids.size)
    roles = boundary_roles(node_ids.size, edge_source, edge_target)
    component_sizes = node_counts[node_component]
    node_features = np.column_stack(
        (
            np.ones(node_ids.size),
            np.log1p(incoming),
            np.log1p(outgoing),
            roles == 0,
            roles == 1,
            roles == 2,
            roles == 3,
            np.log1p(component_sizes),
        )
    ).astype(np.float32)
    summaries = np.empty((component_ids.size, len(SUMMARY_NAMES)), dtype=np.float32)
    for component in range(component_ids.size):
        node_start, node_end = node_offsets[component : component + 2]
        edge_start, edge_end = edge_offsets[component : component + 2]
        local_source = edge_source[edge_start:edge_end] - node_start
        local_target = edge_target[edge_start:edge_end] - node_start
        summaries[component] = _summarize_component(
            int(node_end - node_start), local_source, local_target
        )
    return Elliptic2Core(
        component_ids=component_ids,
        labels=labels,
        node_ids=node_ids,
        node_component=node_component,
        node_offsets=node_offsets,
        node_features=node_features,
        roles=roles,
        edge_source=edge_source,
        edge_target=edge_target,
        edge_component=edge_component,
        edge_offsets=edge_offsets,
        summaries=summaries,
        summary_names=SUMMARY_NAMES,
        dataset_fingerprint=str(manifest["fingerprint"]),
        prepared_checksum=str(manifest["artifact_sha256"]),
    )


def controlled_component_edges(
    core: Elliptic2Core,
    control: Literal["real", "none", "shuffled"],
    *,
    seed: int,
) -> tuple[IntArray, IntArray, dict[str, Any]]:
    """Apply deterministic within-component topology controls without changing membership."""
    if control == "none":
        source = np.empty(0, dtype=np.int64)
        target = np.empty(0, dtype=np.int64)
    elif control == "real":
        source = core.edge_source.copy()
        target = core.edge_target.copy()
    else:
        source = core.edge_source.copy()
        target = core.edge_target.copy()
        rng = np.random.default_rng(seed)
        for component in range(core.component_ids.size):
            start, end = core.edge_offsets[component : component + 2]
            if end - start > 1:
                target[start:end] = target[start:end][rng.permutation(end - start)]
    payload = np.column_stack((source, target)).astype(np.int64, copy=False)
    audit = {
        "control": control,
        "seed": seed,
        "edge_count": int(source.size),
        "subgraph_count": int(core.component_ids.size),
        "labels_used": False,
        "node_features_changed": False,
        "split_membership_changed": False,
        "cross_subgraph_edges": int(
            np.count_nonzero(core.node_component[source] != core.node_component[target])
        )
        if source.size
        else 0,
        "checksum": hashlib.sha256(np.ascontiguousarray(payload).tobytes()).hexdigest(),
    }
    if control == "shuffled" and source.size != core.edge_source.size:
        raise AssertionError("shuffled control changed edge count")
    if audit["cross_subgraph_edges"]:
        raise ValueError("topology control crossed labelled subgraph boundaries")
    return source, target, audit


def split_safety_audit(core: Elliptic2Core, partitions: dict[str, IntArray]) -> dict[str, Any]:
    """Audit labelled IDs, core nodes, core edges, duplicates, and cheap near-duplicates."""
    names = tuple(partitions)
    overlaps: dict[str, Any] = {}
    for left_index, left in enumerate(names):
        for right in names[left_index + 1 :]:
            left_components = set(partitions[left].tolist())
            right_components = set(partitions[right].tolist())
            node_left = np.isin(core.node_component, partitions[left])
            node_right = np.isin(core.node_component, partitions[right])
            edge_left = np.isin(core.edge_component, partitions[left])
            edge_right = np.isin(core.edge_component, partitions[right])
            overlaps[f"{left}_vs_{right}"] = {
                "subgraph_ids": len(left_components & right_components),
                "core_nodes": int(np.count_nonzero(node_left & node_right)),
                "core_edges": int(np.count_nonzero(edge_left & edge_right)),
                "background_nodes": "NOT_MATERIALIZED_CORE_ONLY",
            }
    signature = np.round(core.summaries[:, :13], 6)
    hashes = [hashlib.sha256(row.tobytes()).hexdigest()[:16] for row in signature]
    signature_counts = len(hashes) - len(set(hashes))
    return {
        "prediction_unit": "CONNECTED_COMPONENT_SUBGRAPH_CLASSIFICATION",
        "partition_counts": {name: int(values.size) for name, values in partitions.items()},
        "overlaps": overlaps,
        "duplicate_component_ids": int(
            core.component_ids.size - np.unique(core.component_ids).size
        ),
        "duplicate_node_memberships": int(core.node_ids.size - np.unique(core.node_ids).size),
        "duplicate_exact_directed_edges": int(
            core.edge_source.size
            - np.unique(np.column_stack((core.edge_source, core.edge_target)), axis=0).shape[0]
        ),
        "structural_summary_signature_collisions": signature_counts,
        "near_duplicate_policy": "CHEAP_STRUCTURAL_SIGNATURE_ONLY_NOT_IDENTITY_EVIDENCE",
        "background_overlap": "SOURCE_INHERENT_NOT_MATERIALIZED_CORE_ONLY",
        "labels_used_for_membership": False,
        "fingerprint": stable_sha256(
            {
                name: hashlib.sha256(values.tobytes()).hexdigest()
                for name, values in partitions.items()
            }
        ),
    }
