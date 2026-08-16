"""Causal subgraph, heterogeneous, motif-role, and camouflage data for Phase 7.

The module never changes raw AMLSim data.  It derives bounded model views from the
verified account/transaction representation and keeps source-alert supervision
separate from transaction labels and detector motif matches.
"""

from __future__ import annotations

import json
import time
from collections import defaultdict, deque
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any, Literal, cast

import numpy as np
import torch
from numpy.typing import NDArray

from cetra_aml.data.integrity import sha256_file, stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root
from cetra_aml.evaluation.gnn_data import _required, _verified_npz
from cetra_aml.evaluation.temporal_data import (
    Phase6TemporalData,
    TemporalPartition,
    build_causal_histories,
    load_amlsim_temporal,
    stable_event_order,
)

IntArray = NDArray[np.int64]
FloatArray = NDArray[np.float32]
BoolArray = NDArray[np.bool_]
SplitName = Literal["train", "validation", "test"]

SOURCE_ALERT_SUBGRAPH = "SOURCE_ALERT_SUBGRAPH"
MATCHED_NON_ALERT_SUBGRAPH = "MATCHED_NON_ALERT_SUBGRAPH"
VALID_SOURCE_LABELS = frozenset({SOURCE_ALERT_SUBGRAPH, MATCHED_NON_ALERT_SUBGRAPH})
VERIFIED_TYPOLOGIES = ("cycle", "fan_in")
MOTIF_ROLE_NAMES = (
    "potential_collector",
    "potential_disperser",
    "intermediate_relay",
    "repeated_counterparty",
    "chain_interior",
    "chain_endpoint",
    "cycle_participant",
    "rapid_pass_through_participant",
    "hub",
    "spoke",
)
SUBGRAPH_FEATURE_NAMES = (
    "permitted_event_fraction",
    "bounded_account_fraction",
    "native_step_span_fraction",
    "source_history_fraction",
    "destination_history_fraction",
    "mean_log_amount",
    "maximum_log_amount",
    "same_type_fraction",
)
RELATION_FEATURE_NAMES = (
    "source_prior_sends_fraction",
    "source_prior_receives_fraction",
    "destination_prior_sends_fraction",
    "destination_prior_receives_fraction",
)
CAMOUFLAGE_TYPES = (
    "historical_edge_masking",
    "feature_attenuation",
    "relation_masking",
    "history_truncation",
)


@dataclass(frozen=True, slots=True)
class EventRecord:
    """One verified account-to-account transaction event used by fixture APIs."""

    transaction_id: int
    source_account_id: int
    destination_account_id: int
    timestamp: int
    amount: float
    transaction_type: int = 0
    source_alert: bool = False


@dataclass(frozen=True, slots=True)
class SubgraphRecord:
    """Versioned source-alert or matched-non-alert subgraph contract."""

    subgraph_id: str
    member_transaction_ids: tuple[int, ...]
    member_account_ids: tuple[int, ...]
    causal_timestamp: int
    start_timestamp: int
    end_timestamp: int
    edge_count: int
    node_count: int
    source_label_type: str
    source_provenance: str
    split_assignment: SplitName
    source_typology: str | None
    matched_source_alert_id: str | None
    overlap_audit: Mapping[str, int | bool]

    def __post_init__(self) -> None:
        """Reject empty, malformed, future-bearing, or semantically invalid records."""
        if not self.subgraph_id or not self.member_transaction_ids or not self.member_account_ids:
            raise ValueError("subgraphs require identifiers, transactions, and accounts")
        if self.source_label_type not in VALID_SOURCE_LABELS:
            raise ValueError("invalid subgraph source label")
        if self.split_assignment not in {"train", "validation", "test"}:
            raise ValueError("invalid subgraph split assignment")
        if self.edge_count != len(self.member_transaction_ids) or self.node_count != len(
            self.member_account_ids
        ):
            raise ValueError("subgraph counts do not match member identifiers")
        if self.edge_count < 1 or self.node_count < 2:
            raise ValueError("subgraphs cannot be empty or endpoint-free")
        if not self.start_timestamp <= self.end_timestamp <= self.causal_timestamp:
            raise ValueError("subgraph timestamps violate the causal cutoff")
        if self.source_typology is not None and self.source_typology not in VERIFIED_TYPOLOGIES:
            raise ValueError("unverified typology in source subgraph record")
        if (
            self.source_label_type == MATCHED_NON_ALERT_SUBGRAPH
            and self.source_typology is not None
        ):
            raise ValueError("matched non-alert subgraphs cannot receive typology labels")

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-ready record."""
        return cast(dict[str, object], json.loads(json.dumps(asdict(self))))


@dataclass(frozen=True, slots=True)
class HeterogeneousEventGraph:
    """Sparse account/transaction-event graph at one causal event cutoff."""

    account_ids: torch.Tensor
    transaction_ids: torch.Tensor
    event_features: torch.Tensor
    sends_edge_index: torch.Tensor
    received_by_edge_index: torch.Tensor
    target_event_index: int
    causal_cutoff_timestamp: int

    def validate(self) -> None:
        """Validate node types, sparse relations, dimensions, and endpoints."""
        if self.account_ids.ndim != 1 or self.transaction_ids.ndim != 1:
            raise ValueError("heterogeneous node identifiers must be vectors")
        if self.event_features.ndim != 2 or len(self.event_features) != len(self.transaction_ids):
            raise ValueError("event features must align with transaction-event nodes")
        if not 0 <= self.target_event_index < len(self.transaction_ids):
            raise ValueError("target transaction-event node is missing")
        for name, edges in (
            ("sends", self.sends_edge_index),
            ("received_by", self.received_by_edge_index),
        ):
            if edges.dtype != torch.long or edges.ndim != 2 or edges.shape[0] != 2:
                raise ValueError(f"{name} relation must be sparse int64 [2, edges]")
            if edges.shape[1] != len(self.transaction_ids):
                raise ValueError(f"{name} relation must contain one edge per event")
        if self.sends_edge_index.numel() and (
            int(self.sends_edge_index[0].max()) >= len(self.account_ids)
            or int(self.sends_edge_index[1].max()) >= len(self.transaction_ids)
            or int(self.received_by_edge_index[0].max()) >= len(self.transaction_ids)
            or int(self.received_by_edge_index[1].max()) >= len(self.account_ids)
        ):
            raise ValueError("heterogeneous relation references a missing endpoint")


@dataclass(frozen=True, slots=True)
class Phase7Partition:
    """Temporal partition augmented only with causal Phase 7 context."""

    temporal: TemporalPartition
    motif_roles: torch.Tensor
    subgraph_features: torch.Tensor
    relation_features: torch.Tensor


@dataclass(frozen=True, slots=True)
class Phase7Data:
    """Phase 7 tensors and lineage for one immutable transaction split."""

    temporal: Phase6TemporalData
    train: Phase7Partition
    validation: Phase7Partition
    test: Phase7Partition
    context_build_seconds: float
    context_fingerprint: str
    context_policy: Mapping[str, object]


@dataclass(frozen=True, slots=True)
class SubgraphEventPartition:
    """Flattened causal events plus explicit membership for subgraph supervision."""

    events: Phase7Partition
    group_index: torch.Tensor
    group_ids: tuple[str, ...]
    labels: torch.Tensor
    typology_labels: torch.Tensor


@dataclass(frozen=True, slots=True)
class Phase7SubgraphData:
    """Train/validation/test source-alert and matched-negative event groups."""

    node_features: torch.Tensor
    train: SubgraphEventPartition
    validation: SubgraphEventPartition
    test: SubgraphEventPartition
    records_fingerprint: str
    split_id: str


@dataclass(frozen=True, slots=True)
class CamouflageConfig:
    """Causality-preserving perturbation policy for an ephemeral model view."""

    perturbation_type: str
    probability: float
    seed: int
    feature_indices: tuple[int, ...] = (1, 2)

    def __post_init__(self) -> None:
        if self.perturbation_type not in CAMOUFLAGE_TYPES:
            raise ValueError("unsupported camouflage perturbation")
        if not 0.0 <= self.probability <= 1.0:
            raise ValueError("camouflage probability must be in [0, 1]")


def _split_name(code: int) -> SplitName:
    return cast(SplitName, {0: "train", 1: "validation", 2: "test"}[code])


def _source_alert_records(
    transaction: Mapping[str, NDArray[Any]],
    assignments: Mapping[str, int],
    typologies: Mapping[str, str],
) -> list[SubgraphRecord]:
    records: list[SubgraphRecord] = []
    alert_ids = transaction["alert_id"].astype(np.int64)
    for alert_id in sorted(int(value) for value in np.unique(alert_ids) if int(value) >= 0):
        rows = np.flatnonzero(alert_ids == alert_id)
        timestamps = transaction["timestamp"][rows].astype(np.int64)
        tx_ids = tuple(int(value) for value in transaction["tx_id"][rows])
        accounts = tuple(
            sorted(
                {
                    *(int(value) for value in transaction["source_index"][rows]),
                    *(int(value) for value in transaction["target_index"][rows]),
                }
            )
        )
        key = str(alert_id)
        records.append(
            SubgraphRecord(
                subgraph_id=f"source_alert:{alert_id}",
                member_transaction_ids=tx_ids,
                member_account_ids=accounts,
                causal_timestamp=int(timestamps.max()),
                start_timestamp=int(timestamps.min()),
                end_timestamp=int(timestamps.max()),
                edge_count=len(tx_ids),
                node_count=len(accounts),
                source_label_type=SOURCE_ALERT_SUBGRAPH,
                source_provenance="data/AMLSim/alerts.csv:ALERT_ID",
                split_assignment=_split_name(int(assignments[key])),
                source_typology=typologies.get(key),
                matched_source_alert_id=None,
                overlap_audit={
                    "contains_source_alert_transaction": True,
                    "shared_transaction_count": 0,
                    "shared_edge_count": 0,
                },
            )
        )
    return records


def _candidate_negative_rows(
    *,
    eligible_by_time: Sequence[IntArray],
    start_timestamp: int,
    end_timestamp: int,
    count: int,
    used_rows: set[int],
    rng: np.random.Generator,
    source: IntArray,
    destination: IntArray,
    timestamps: IntArray,
    target_accounts: int,
    target_span: int,
) -> IntArray:
    window = np.concatenate(eligible_by_time[start_timestamp : end_timestamp + 1])
    window = np.asarray([row for row in window if int(row) not in used_rows], dtype=np.int64)
    if len(window) < count:
        window = np.concatenate(eligible_by_time)
        window = np.asarray([row for row in window if int(row) not in used_rows], dtype=np.int64)
    if len(window) < count:
        raise ValueError("insufficient non-alert transactions for deterministic matching")
    ordered = window[stable_event_order(timestamps[window], window)]
    best: IntArray | None = None
    best_score: tuple[int, int, tuple[int, ...]] | None = None
    maximum_start = len(ordered) - count
    starts = rng.integers(0, maximum_start + 1, size=min(96, maximum_start + 1))
    starts = np.unique(np.concatenate((np.array([0, maximum_start]), starts))).astype(np.int64)
    for start in starts:
        candidate = ordered[int(start) : int(start) + count]
        accounts = len(set(source[candidate].tolist()) | set(destination[candidate].tolist()))
        span = int(timestamps[candidate].max() - timestamps[candidate].min())
        score = (
            abs(accounts - target_accounts),
            abs(span - target_span),
            tuple(int(value) for value in candidate),
        )
        if best_score is None or score < best_score:
            best = candidate
            best_score = score
    if best is None:
        raise RuntimeError("deterministic negative matching produced no candidate")
    return best


def generate_matched_non_alert_subgraphs(
    transaction: Mapping[str, NDArray[Any]],
    source_alerts: Sequence[SubgraphRecord],
    *,
    seed: int,
) -> list[SubgraphRecord]:
    """Generate one deterministic, non-overlapping, size-matched negative per alert.

    Candidate windows contain only transactions whose source ``ALERT_ID`` is -1.
    Edge count is matched exactly; account count and native-step span are minimized
    lexicographically over a bounded deterministic candidate set.  A global used-row
    set prohibits negative edge reuse across declared subgraph partitions.
    """
    alert_ids = transaction["alert_id"].astype(np.int64)
    timestamps = transaction["timestamp"].astype(np.int64)
    source = transaction["source_index"].astype(np.int64)
    destination = transaction["target_index"].astype(np.int64)
    eligible = np.flatnonzero(alert_ids < 0).astype(np.int64)
    maximum_time = int(timestamps.max(initial=0))
    eligible_by_time = [
        eligible[timestamps[eligible] == timestamp] for timestamp in range(maximum_time + 1)
    ]
    used_rows: set[int] = set()
    records: list[SubgraphRecord] = []
    for positive in sorted(source_alerts, key=lambda item: item.subgraph_id):
        alert_id = int(positive.subgraph_id.split(":", maxsplit=1)[1])
        rng = np.random.default_rng(seed + alert_id * 104_729)
        rows = _candidate_negative_rows(
            eligible_by_time=eligible_by_time,
            start_timestamp=positive.start_timestamp,
            end_timestamp=positive.end_timestamp,
            count=positive.edge_count,
            used_rows=used_rows,
            rng=rng,
            source=source,
            destination=destination,
            timestamps=timestamps,
            target_accounts=positive.node_count,
            target_span=positive.end_timestamp - positive.start_timestamp,
        )
        used_rows.update(int(row) for row in rows)
        if np.any(alert_ids[rows] >= 0):
            raise RuntimeError("matched negative contains a source alert transaction")
        accounts = tuple(sorted(set(source[rows].tolist()) | set(destination[rows].tolist())))
        tx_ids = tuple(int(value) for value in transaction["tx_id"][rows])
        start = int(timestamps[rows].min())
        end = int(timestamps[rows].max())
        records.append(
            SubgraphRecord(
                subgraph_id=f"matched_non_alert:{alert_id}",
                member_transaction_ids=tx_ids,
                member_account_ids=accounts,
                causal_timestamp=end,
                start_timestamp=start,
                end_timestamp=end,
                edge_count=len(tx_ids),
                node_count=len(accounts),
                source_label_type=MATCHED_NON_ALERT_SUBGRAPH,
                source_provenance=(
                    "deterministic_size_matched_non_alert_window:"
                    f"source_alert:{alert_id}:seed:{seed}"
                ),
                split_assignment=positive.split_assignment,
                source_typology=None,
                matched_source_alert_id=positive.subgraph_id,
                overlap_audit={
                    "contains_source_alert_transaction": False,
                    "shared_transaction_count": 0,
                    "shared_edge_count": 0,
                },
            )
        )
    return records


def audit_subgraph_splits(records: Sequence[SubgraphRecord]) -> dict[str, object]:
    """Quantify edge/account overlap without overstating entity isolation."""
    by_split: dict[str, list[SubgraphRecord]] = defaultdict(list)
    for record in records:
        by_split[record.split_assignment].append(record)
    transaction_sets = {
        name: {tx for record in values for tx in record.member_transaction_ids}
        for name, values in by_split.items()
    }
    account_sets = {
        name: {account for record in values for account in record.member_account_ids}
        for name, values in by_split.items()
    }
    pairs: dict[str, dict[str, int]] = {}
    for left, right in (("train", "validation"), ("train", "test"), ("validation", "test")):
        pairs[f"{left}__{right}"] = {
            "shared_transaction_count": len(transaction_sets[left] & transaction_sets[right]),
            "shared_edge_count": len(transaction_sets[left] & transaction_sets[right]),
            "shared_account_count": len(account_sets[left] & account_sets[right]),
        }
    transaction_overlap = sum(item["shared_transaction_count"] for item in pairs.values())
    positive_ids = {
        tx
        for record in records
        if record.source_label_type == SOURCE_ALERT_SUBGRAPH
        for tx in record.member_transaction_ids
    }
    negative_ids = {
        tx
        for record in records
        if record.source_label_type == MATCHED_NON_ALERT_SUBGRAPH
        for tx in record.member_transaction_ids
    }
    negative_overlap = len(positive_ids & negative_ids)
    return {
        "status": "PASS" if transaction_overlap == 0 and negative_overlap == 0 else "FAIL",
        "split_pair_overlap": pairs,
        "source_alert_matched_negative_transaction_overlap": negative_overlap,
        "transaction_overlap_prohibited": True,
        "account_overlap_allowed_but_quantified": True,
        "entity_disjoint_claimed": False,
    }


def _replace_audit(
    records: Sequence[SubgraphRecord], audit: Mapping[str, object]
) -> list[SubgraphRecord]:
    pairs = cast(Mapping[str, Mapping[str, int]], audit["split_pair_overlap"])
    totals = {
        split: sum(
            values["shared_account_count"]
            for name, values in pairs.items()
            if split in name.split("__")
        )
        for split in ("train", "validation", "test")
    }
    return [
        replace(
            record,
            overlap_audit={
                **record.overlap_audit,
                "cross_split_shared_account_count": totals[record.split_assignment],
            },
        )
        for record in records
    ]


def build_phase7_subgraph_records(
    root: Path | None = None, *, seed: int = 42
) -> tuple[list[SubgraphRecord], dict[str, object]]:
    """Build all 391 positive and deterministic matched-negative AMLSim records."""
    base = root or project_root()
    prepared_root = base / "data" / "prepared" / "amlsim"
    manifest = json.loads((prepared_root / "manifest.json").read_text(encoding="utf-8"))
    transaction = _verified_npz(
        prepared_root / "transactions.npz",
        str(manifest["prepared_checksums"]["transactions.npz"]),
    )
    assignments = json.loads(
        (base / "data_registry" / "split_indices" / "amlsim" / "subgraph_disjoint.json").read_text(
            encoding="utf-8"
        )
    )["assignments"]
    typologies = json.loads((prepared_root / "alert_typologies.json").read_text(encoding="utf-8"))
    positives = _source_alert_records(transaction, assignments, typologies)
    negatives = generate_matched_non_alert_subgraphs(transaction, positives, seed=seed)
    records = [*positives, *negatives]
    audit = audit_subgraph_splits(records)
    if audit["status"] != "PASS":
        raise ValueError("Phase 7 subgraph leakage audit failed")
    return _replace_audit(records, audit), audit


def write_phase7_subgraph_artifacts(
    root: Path | None = None, *, seed: int = 42
) -> dict[str, object]:
    """Write reproducible subgraph contracts and a compact tracked manifest."""
    base = root or project_root()
    started = time.perf_counter()
    records, audit = build_phase7_subgraph_records(base, seed=seed)
    output = base / "data" / "prepared" / "amlsim" / "phase7_subgraphs"
    positives = [record for record in records if record.source_label_type == SOURCE_ALERT_SUBGRAPH]
    negatives = [
        record for record in records if record.source_label_type == MATCHED_NON_ALERT_SUBGRAPH
    ]
    paths = {
        "source_alerts": output / "source_alert_subgraphs.jsonl",
        "matched_negatives": output / "matched_non_alert_subgraphs.jsonl",
    }
    for name, values in (("source_alerts", positives), ("matched_negatives", negatives)):
        atomic_write_text(
            paths[name],
            "".join(json.dumps(record.to_dict(), sort_keys=True) + "\n" for record in values),
        )
    counts = {
        split: {
            "source_alert": sum(
                record.split_assignment == split
                and record.source_label_type == SOURCE_ALERT_SUBGRAPH
                for record in records
            ),
            "matched_non_alert": sum(
                record.split_assignment == split
                and record.source_label_type == MATCHED_NON_ALERT_SUBGRAPH
                for record in records
            ),
        }
        for split in ("train", "validation", "test")
    }
    sizes = np.asarray([record.edge_count for record in records], dtype=np.float64)
    nodes = np.asarray([record.node_count for record in records], dtype=np.float64)
    spans = np.asarray(
        [record.end_timestamp - record.start_timestamp for record in records], dtype=np.float64
    )
    manifest: dict[str, object] = {
        "schema_version": "1.0.0",
        "dataset_id": "amlsim",
        "registry_id": "amlsim_phase7_subgraphs_v1",
        "seed": seed,
        "source_alert_count": len(positives),
        "matched_non_alert_count": len(negatives),
        "split_counts": counts,
        "statistics": {
            "edge_count_mean": float(sizes.mean()),
            "edge_count_p95": float(np.percentile(sizes, 95)),
            "edge_count_maximum": int(sizes.max()),
            "node_count_mean": float(nodes.mean()),
            "node_count_p95": float(np.percentile(nodes, 95)),
            "node_count_maximum": int(nodes.max()),
            "native_step_span_mean": float(spans.mean()),
        },
        "negative_sampling": {
            "algorithm": "bounded_deterministic_temporal_window_lexicographic_size_match",
            "edge_count_match": "exact",
            "account_count_match": "minimum_absolute_difference_over_96_candidates",
            "native_step_span_match": "secondary_minimum_absolute_difference",
            "source_alert_transactions_allowed": False,
            "negative_edge_reuse_allowed": False,
            "prediction_used": False,
            "test_labels_used": False,
        },
        "overlap_audit": audit,
        "artifacts": {
            name: {
                "path": str(path.relative_to(base)).replace("\\", "/"),
                "sha256": sha256_file(path),
            }
            for name, path in paths.items()
        },
        "extraction_seconds": time.perf_counter() - started,
    }
    manifest["fingerprint"] = stable_sha256(cast(Any, manifest))
    atomic_write_text(
        output / "manifest.json", json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    return manifest


def build_heterogeneous_event_graph(
    events: Sequence[EventRecord],
    *,
    target_transaction_id: int,
    maximum_events: int,
    maximum_accounts: int,
    maximum_native_step_history: int,
) -> HeterogeneousEventGraph:
    """Build a sparse bounded account→event→account graph without future events."""
    if maximum_events < 1 or maximum_accounts < 2 or maximum_native_step_history < 0:
        raise ValueError("heterogeneous graph bounds must be positive")
    ordered = sorted(events, key=lambda item: (item.timestamp, item.transaction_id))
    targets = [event for event in ordered if event.transaction_id == target_transaction_id]
    if len(targets) != 1:
        raise ValueError("target transaction must exist exactly once")
    target = targets[0]
    cutoff_key = (target.timestamp, target.transaction_id)
    permitted = [
        event
        for event in ordered
        if (event.timestamp, event.transaction_id) <= cutoff_key
        and target.timestamp - event.timestamp <= maximum_native_step_history
    ]
    connected_accounts = {target.source_account_id, target.destination_account_id}
    selected: list[EventRecord] = []
    for event in reversed(permitted):
        if event is target or (
            event.source_account_id in connected_accounts
            or event.destination_account_id in connected_accounts
        ):
            candidate_accounts = connected_accounts | {
                event.source_account_id,
                event.destination_account_id,
            }
            if len(candidate_accounts) <= maximum_accounts:
                selected.append(event)
                connected_accounts = candidate_accounts
            if len(selected) == maximum_events:
                break
    selected = sorted(selected, key=lambda item: (item.timestamp, item.transaction_id))
    if not selected or target not in selected:
        raise RuntimeError("bounded graph omitted its target event")
    account_ids = sorted(connected_accounts)
    account_index = {identifier: index for index, identifier in enumerate(account_ids)}
    sends = torch.tensor(
        [
            [account_index[event.source_account_id] for event in selected],
            list(range(len(selected))),
        ],
        dtype=torch.long,
    )
    receives = torch.tensor(
        [
            list(range(len(selected))),
            [account_index[event.destination_account_id] for event in selected],
        ],
        dtype=torch.long,
    )
    features = torch.tensor(
        [
            [
                float(np.log1p(event.amount)),
                float(target.timestamp - event.timestamp),
                float(event.transaction_type),
            ]
            for event in selected
        ],
        dtype=torch.float32,
    )
    graph = HeterogeneousEventGraph(
        account_ids=torch.tensor(account_ids, dtype=torch.long),
        transaction_ids=torch.tensor(
            [event.transaction_id for event in selected], dtype=torch.long
        ),
        event_features=features,
        sends_edge_index=sends,
        received_by_edge_index=receives,
        target_event_index=selected.index(target),
        causal_cutoff_timestamp=target.timestamp,
    )
    graph.validate()
    return graph


def _bounded_context(
    *,
    source: IntArray,
    destination: IntArray,
    timestamps: IntArray,
    identifiers: IntArray,
    log_amount: FloatArray,
    tx_type: FloatArray,
    selected_rows: tuple[IntArray, IntArray, IntArray],
    history_size: int,
) -> tuple[tuple[FloatArray, FloatArray, FloatArray], ...]:
    count = len(source)
    partition_code = np.full(count, -1, dtype=np.int8)
    local_index = np.full(count, -1, dtype=np.int64)
    outputs: list[tuple[FloatArray, FloatArray, FloatArray]] = []
    for code, rows in enumerate(selected_rows):
        partition_code[rows] = code
        local_index[rows] = np.arange(len(rows), dtype=np.int64)
        outputs.append(
            (
                np.zeros((len(rows), len(MOTIF_ROLE_NAMES)), dtype=np.float32),
                np.zeros((len(rows), len(SUBGRAPH_FEATURE_NAMES)), dtype=np.float32),
                np.zeros((len(rows), len(RELATION_FEATURE_NAMES)), dtype=np.float32),
            )
        )
    node_count = int(max(source.max(initial=0), destination.max(initial=0))) + 1
    state: list[deque[tuple[int, int, int, float, float]]] = [
        deque(maxlen=history_size) for _ in range(node_count)
    ]
    outgoing: list[deque[int]] = [deque(maxlen=history_size) for _ in range(node_count)]
    order = stable_event_order(timestamps, identifiers)
    for row_value in order:
        row = int(row_value)
        src = int(source[row])
        dst = int(destination[row])
        timestamp = int(timestamps[row])
        src_history = list(state[src])
        dst_history = list(state[dst])
        part = int(partition_code[row])
        if part >= 0:
            src_out = [item for item in src_history if item[2] == 1]
            src_in = [item for item in src_history if item[2] == -1]
            dst_out = [item for item in dst_history if item[2] == 1]
            dst_in = [item for item in dst_history if item[2] == -1]
            repeated = any(item[1] == dst for item in src_history)
            direct_cycle = src in outgoing[dst]
            two_hop_cycle = any(src in outgoing[mid] for mid in outgoing[dst])
            rapid = any(timestamp - item[0] <= 2 for item in src_in)
            collector = len({item[1] for item in dst_in}) >= 2
            disperser = len({item[1] for item in src_out}) >= 2
            relay = bool(src_in)
            chain_interior = bool(src_in and src_out)
            chain_endpoint = bool(src_in) and not src_out
            hub = len({item[1] for item in [*src_history, *dst_history]}) >= 3
            spoke = bool(dst_in) and not hub
            roles = np.asarray(
                [
                    collector,
                    disperser,
                    relay,
                    repeated,
                    chain_interior,
                    chain_endpoint,
                    direct_cycle or two_hop_cycle,
                    rapid,
                    hub,
                    spoke,
                ],
                dtype=np.float32,
            )
            histories = [*src_history, *dst_history]
            accounts = {src, dst, *(item[1] for item in histories)}
            history_amounts = [item[3] for item in histories]
            earliest = min((item[0] for item in histories), default=timestamp)
            summary = np.asarray(
                [
                    min(len(histories), history_size * 2) / float(history_size * 2),
                    min(len(accounts), history_size * 2 + 2) / float(history_size * 2 + 2),
                    min(timestamp - earliest, 199) / 199.0,
                    len(src_history) / float(history_size),
                    len(dst_history) / float(history_size),
                    float(np.mean(history_amounts)) if history_amounts else 0.0,
                    float(np.max(history_amounts)) if history_amounts else 0.0,
                    (
                        sum(item[4] == float(tx_type[row]) for item in histories) / len(histories)
                        if histories
                        else 0.0
                    ),
                ],
                dtype=np.float32,
            )
            relations = np.asarray(
                [
                    len(src_out) / float(history_size),
                    len(src_in) / float(history_size),
                    len(dst_out) / float(history_size),
                    len(dst_in) / float(history_size),
                ],
                dtype=np.float32,
            )
            index = int(local_index[row])
            outputs[part][0][index] = roles
            outputs[part][1][index] = summary
            outputs[part][2][index] = relations
        # Current event becomes historical only after its representation is captured.
        state[src].append((timestamp, dst, 1, float(log_amount[row]), float(tx_type[row])))
        state[dst].append((timestamp, src, -1, float(log_amount[row]), float(tx_type[row])))
        outgoing[src].append(dst)
    return tuple(outputs)


def _augment_partition(
    temporal: TemporalPartition, context: tuple[FloatArray, FloatArray, FloatArray]
) -> Phase7Partition:
    return Phase7Partition(
        temporal=temporal,
        motif_roles=torch.from_numpy(context[0]),
        subgraph_features=torch.from_numpy(context[1]),
        relation_features=torch.from_numpy(context[2]),
    )


def load_amlsim_phase7(
    *,
    split_id: str,
    row_limits: dict[str, int | None],
    history_size: int,
    seed: int,
    root: Path | None = None,
) -> Phase7Data:
    """Load Phase 6 histories and add independently causal Phase 7 contexts."""
    base = root or project_root()
    temporal = load_amlsim_temporal(
        split_id=split_id,
        row_limits=row_limits,
        history_size=history_size,
        seed=seed,
        root=base,
    )
    manifest = json.loads(
        (base / "data" / "prepared" / "amlsim" / "manifest.json").read_text(encoding="utf-8")
    )
    transaction = _verified_npz(
        base / "data" / "prepared" / "amlsim" / "transactions.npz",
        str(manifest["prepared_checksums"]["transactions.npz"]),
    )
    _required(
        transaction,
        ("tx_id", "source_index", "target_index", "amount", "timestamp", "tx_type"),
        "transactions.npz",
    )
    started = time.perf_counter()
    contexts = _bounded_context(
        source=transaction["source_index"].astype(np.int64),
        destination=transaction["target_index"].astype(np.int64),
        timestamps=transaction["timestamp"].astype(np.int64),
        identifiers=transaction["tx_id"].astype(np.int64),
        log_amount=np.log1p(transaction["amount"].astype(np.float64)).astype(np.float32),
        tx_type=transaction["tx_type"].astype(np.float32),
        selected_rows=(temporal.train.rows, temporal.validation.rows, temporal.test.rows),
        history_size=history_size,
    )
    context_policy: dict[str, object] = {
        "schema_version": "1.0.0",
        "ordering": "timestamp_ascending_then_transaction_id_ascending",
        "prediction_update_order": "predict_before_update",
        "maximum_hops": 2,
        "maximum_events": history_size * 2,
        "maximum_accounts": history_size * 2 + 2,
        "maximum_native_step_history": "bounded_by_last_k_events_not_calendar_time",
        "motif_role_names": list(MOTIF_ROLE_NAMES),
        "motif_matches_used_as_labels": False,
        "future_alert_membership_used": False,
        "transaction_type_semantics": "source_categorical_feature_TRANSFER_only",
        "heterogeneous_node_types": ["account", "transaction_event"],
        "heterogeneous_relations": [
            "account__sends__transaction_event",
            "transaction_event__received_by__account",
        ],
    }
    partitions = tuple(
        _augment_partition(partition, context)
        for partition, context in zip(
            (temporal.train, temporal.validation, temporal.test), contexts, strict=True
        )
    )
    return Phase7Data(
        temporal=temporal,
        train=partitions[0],
        validation=partitions[1],
        test=partitions[2],
        context_build_seconds=time.perf_counter() - started,
        context_fingerprint=stable_sha256(cast(Any, context_policy)),
        context_policy=context_policy,
    )


def _subgraph_partition(
    *,
    transaction: Mapping[str, NDArray[Any]],
    rows: IntArray,
    histories: tuple[FloatArray, FloatArray, BoolArray, BoolArray],
    context: tuple[FloatArray, FloatArray, FloatArray],
    records: Sequence[SubgraphRecord],
) -> SubgraphEventPartition:
    edge_values = np.column_stack(
        (
            np.log1p(transaction["amount"][rows].astype(np.float64)),
            np.log1p(transaction["timestamp"][rows].astype(np.float64)),
            transaction["tx_type"][rows].astype(np.float64),
        )
    ).astype(np.float32)
    temporal = TemporalPartition(
        rows=rows,
        identifiers=torch.from_numpy(transaction["tx_id"][rows].astype(np.int64)),
        timestamps=torch.from_numpy(transaction["timestamp"][rows].astype(np.int64)),
        endpoints=torch.from_numpy(
            np.stack(
                (
                    transaction["source_index"][rows].astype(np.int64),
                    transaction["target_index"][rows].astype(np.int64),
                )
            )
        ),
        edge_features=torch.from_numpy(edge_values),
        labels=torch.from_numpy(transaction["fraud"][rows].astype(np.float32)),
        source_history=torch.from_numpy(histories[0]),
        destination_history=torch.from_numpy(histories[1]),
        source_mask=torch.from_numpy(histories[2]),
        destination_mask=torch.from_numpy(histories[3]),
        original_count=len(rows),
        sampled=False,
    )
    group_index = np.concatenate(
        [np.full(record.edge_count, index, dtype=np.int64) for index, record in enumerate(records)]
    )
    labels = np.asarray(
        [record.source_label_type == SOURCE_ALERT_SUBGRAPH for record in records], dtype=np.float32
    )
    typology_encoding = {"cycle": 0, "fan_in": 1}
    typology_labels = np.asarray(
        [typology_encoding.get(record.source_typology or "", -1) for record in records],
        dtype=np.int64,
    )
    return SubgraphEventPartition(
        events=_augment_partition(temporal, context),
        group_index=torch.from_numpy(group_index),
        group_ids=tuple(record.subgraph_id for record in records),
        labels=torch.from_numpy(labels),
        typology_labels=torch.from_numpy(typology_labels),
    )


def load_amlsim_phase7_subgraphs(
    records: Sequence[SubgraphRecord],
    *,
    history_size: int,
    root: Path | None = None,
) -> Phase7SubgraphData:
    """Create causal per-event tensors for registered subgraph supervision."""
    if not records:
        raise ValueError("subgraph event loading requires records")
    base = root or project_root()
    manifest = json.loads(
        (base / "data" / "prepared" / "amlsim" / "manifest.json").read_text(encoding="utf-8")
    )
    transaction = _verified_npz(
        base / "data" / "prepared" / "amlsim" / "transactions.npz",
        str(manifest["prepared_checksums"]["transactions.npz"]),
    )
    tx_lookup = {int(identifier): index for index, identifier in enumerate(transaction["tx_id"])}
    records_by_split = {
        split: sorted(
            (record for record in records if record.split_assignment == split),
            key=lambda item: item.subgraph_id,
        )
        for split in ("train", "validation", "test")
    }
    selected_values = tuple(
        np.asarray(
            [
                tx_lookup[identifier]
                for record in records_by_split[split]
                for identifier in record.member_transaction_ids
            ],
            dtype=np.int64,
        )
        for split in ("train", "validation", "test")
    )
    selected_rows: tuple[IntArray, IntArray, IntArray] = (
        selected_values[0],
        selected_values[1],
        selected_values[2],
    )
    if any(len(rows) != len(np.unique(rows)) for rows in selected_rows):
        raise ValueError("subgraph event membership overlaps within a declared split")
    source = transaction["source_index"].astype(np.int64)
    destination = transaction["target_index"].astype(np.int64)
    timestamps = transaction["timestamp"].astype(np.int64)
    identifiers = transaction["tx_id"].astype(np.int64)
    log_amount = np.log1p(transaction["amount"].astype(np.float64)).astype(np.float32)
    tx_type = transaction["tx_type"].astype(np.float32)
    histories = build_causal_histories(
        source=source,
        destination=destination,
        timestamps=timestamps,
        identifiers=identifiers,
        split_codes=np.zeros(len(source), dtype=np.uint8),
        standardized_log_amount=log_amount,
        standardized_tx_type=tx_type,
        selected_rows=selected_rows,
        history_size=history_size,
        split_id="amlsim_temporal_v1",
    )
    contexts = _bounded_context(
        source=source,
        destination=destination,
        timestamps=timestamps,
        identifiers=identifiers,
        log_amount=log_amount,
        tx_type=tx_type,
        selected_rows=selected_rows,
        history_size=history_size,
    )
    partitions = tuple(
        _subgraph_partition(
            transaction=transaction,
            rows=rows,
            histories=history,
            context=context,
            records=records_by_split[split],
        )
        for split, rows, history, context in zip(
            ("train", "validation", "test"),
            selected_rows,
            histories,
            contexts,
            strict=True,
        )
    )
    return Phase7SubgraphData(
        node_features=torch.ones((len(transaction["account_ids"]), 1), dtype=torch.float32),
        train=partitions[0],
        validation=partitions[1],
        test=partitions[2],
        records_fingerprint=records_fingerprint(records),
        split_id="amlsim_subgraph_disjoint_v1",
    )


def apply_camouflage(partition: Phase7Partition, config: CamouflageConfig) -> Phase7Partition:
    """Return a deterministic causal perturbation without mutating the input view."""
    temporal = partition.temporal
    source_history = temporal.source_history.clone()
    destination_history = temporal.destination_history.clone()
    source_mask = temporal.source_mask.clone()
    destination_mask = temporal.destination_mask.clone()
    relation_features = partition.relation_features.clone()
    generator = torch.Generator(device="cpu").manual_seed(config.seed)
    if config.probability == 0.0:
        return Phase7Partition(
            temporal=replace(
                temporal,
                source_history=source_history,
                destination_history=destination_history,
                source_mask=source_mask,
                destination_mask=destination_mask,
            ),
            motif_roles=partition.motif_roles.clone(),
            subgraph_features=partition.subgraph_features.clone(),
            relation_features=relation_features,
        )
    if config.perturbation_type == "historical_edge_masking":
        source_drop = torch.rand(source_mask.shape, generator=generator) < config.probability
        destination_drop = (
            torch.rand(destination_mask.shape, generator=generator) < config.probability
        )
        source_mask &= ~source_drop
        destination_mask &= ~destination_drop
        source_history[~source_mask] = 0.0
        destination_history[~destination_mask] = 0.0
    elif config.perturbation_type == "feature_attenuation":
        for values in (source_history, destination_history):
            selection = torch.rand(values.shape[:2], generator=generator) < config.probability
            for index in config.feature_indices:
                if not 0 <= index < values.shape[2] - 1:
                    raise ValueError("camouflage cannot modify native-step delta or invalid field")
                values[..., index][selection] *= 0.5
    elif config.perturbation_type == "relation_masking":
        selection = torch.rand(relation_features.shape, generator=generator) < config.probability
        relation_features[selection] = 0.0
    else:
        remove = round(source_mask.shape[1] * config.probability)
        if remove:
            source_mask[:, :remove] = False
            destination_mask[:, :remove] = False
            source_history[:, :remove] = 0.0
            destination_history[:, :remove] = 0.0
    return Phase7Partition(
        temporal=replace(
            temporal,
            source_history=source_history,
            destination_history=destination_history,
            source_mask=source_mask,
            destination_mask=destination_mask,
        ),
        motif_roles=partition.motif_roles.clone(),
        subgraph_features=partition.subgraph_features.clone(),
        relation_features=relation_features,
    )


def records_fingerprint(records: Sequence[SubgraphRecord]) -> str:
    """Fingerprint stable, ordered subgraph content for experiment lineage."""
    return stable_sha256(cast(Any, [record.to_dict() for record in records]))
