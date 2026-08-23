"""Causal graph falsification controls and descriptive graph-utility deltas."""

from __future__ import annotations

import hashlib
from typing import Any, Literal

import numpy as np
import numpy.typing as npt

GraphControl = Literal["real", "none", "shuffled"]
IntArray = npt.NDArray[np.int64]


def controlled_edges(
    edge_index: npt.NDArray[np.integer[Any]],
    time_step: npt.NDArray[np.uint8],
    control: GraphControl,
    *,
    seed: int,
) -> tuple[IntArray, dict[str, object]]:
    """Return a deterministic label-free causal edge view and its provenance."""
    edges = np.asarray(edge_index, dtype=np.int64)
    if edges.ndim != 2 or edges.shape[0] != 2:
        raise ValueError("edge index must have shape [2, edges]")
    if edges.size and (edges.min() < 0 or edges.max() >= len(time_step)):
        raise ValueError("edge endpoint is outside the node table")
    causal = edges[:, time_step[edges[0]] <= time_step[edges[1]]]
    if control == "real":
        result = causal.copy()
    elif control == "none":
        result = np.empty((2, 0), dtype=np.int64)
    elif control == "shuffled":
        result = causal.copy()
        generator = np.random.default_rng(seed)
        destination_time = time_step[result[1]]
        for step in np.unique(destination_time):
            members = np.flatnonzero(destination_time == step)
            if len(members) > 1:
                result[1, members] = result[1, generator.permutation(members)]
        if result.size and np.any(time_step[result[0]] > time_step[result[1]]):
            raise AssertionError("shuffled control introduced a future-to-past edge")
    else:
        raise ValueError(f"unsupported graph control: {control}")
    checksum = hashlib.sha256(np.ascontiguousarray(result).tobytes()).hexdigest()
    return result, {
        "control": control,
        "seed": seed,
        "edge_count": int(result.shape[1]),
        "source_causal_edge_count": int(causal.shape[1]),
        "checksum": checksum,
        "labels_used": False,
        "node_features_changed": False,
        "split_membership_changed": False,
        "future_to_past_edges": 0,
    }


def graph_utility_delta(real_pr_auc: float, comparison_pr_auc: float) -> float:
    """Return the study-specific descriptive PR-AUC difference."""
    return float(real_pr_auc - comparison_pr_auc)
