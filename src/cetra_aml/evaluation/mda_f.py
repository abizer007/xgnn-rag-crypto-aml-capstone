"""Contracts for the MDA-F topology-free Elliptic2 confirmation gate."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, cast

import numpy as np
import numpy.typing as npt
import torch
import yaml

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import atomic_write_text

IntArray = npt.NDArray[np.int64]
FloatArray = npt.NDArray[np.float64]

PROHIBITED_INPUT_TOKENS = (
    "cclabel",
    "label",
    "target",
    "component_id",
    "componentid",
    "node_id",
    "nodeid",
    "transaction_id",
    "transactionid",
    "split",
    "partition",
    "raw_row",
    "source_row",
    "annotation",
    "investigation",
    "blacklist",
    "case_id",
)


def topology_free_edge_index(edge_index: torch.Tensor) -> torch.Tensor:
    """Remove cross-node propagation while retaining source-edge association.

    MDA-E's registered ``none`` control is not an empty-edge representation. It
    maps every selected edge row ``u -> v`` to ``u -> u``. The original target
    connectivity is therefore unreachable, while edge multiplicity, the source
    endpoint, and its aligned native edge attributes remain available.
    """
    if edge_index.ndim != 2 or edge_index.shape[0] != 2:
        raise ValueError("edge_index must have shape [2, edge_count]")
    controlled = edge_index.clone()
    controlled[1] = controlled[0]
    return controlled


def configuration_id(configuration: dict[str, Any]) -> str:
    """Return the stable MDA-F identifier for a frozen candidate contract."""
    return f"mda-f-{stable_sha256(configuration)[:16]}"


def write_frozen_firewall(
    path: Path,
    *,
    methods: list[dict[str, Any]],
    metadata: dict[str, Any],
) -> dict[str, Any]:
    """Create the test-ready MDA-F firewall after all development gates pass."""
    if not methods or len(methods) > 2:
        raise ValueError("MDA-F must freeze one or two principal methods")
    frozen_methods: list[dict[str, Any]] = []
    for method in methods:
        configuration = cast(dict[str, Any], method["configuration"])
        fingerprint = stable_sha256(configuration)
        frozen_methods.append(
            {
                **method,
                "configuration_fingerprint": fingerprint,
                "configuration_id": f"mda-f-{fingerprint[:16]}",
                "frozen": True,
                "reservation_status": "UNUSED",
                "test_accessed": False,
                "canonical_test_count": 0,
                "invalidated_tests": 0,
            }
        )
    payload = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_F",
        "status": "TEST_READY",
        "freeze_status": "FROZEN",
        "policy": "EXACTLY_ONCE_PER_FROZEN_CONFIGURATION",
        "test_accessed_before_freeze": False,
        **metadata,
        "methods": frozen_methods,
        "canonical_test_evaluations": [],
        "invalidated_test_runs": [],
    }
    atomic_write_text(path, yaml.safe_dump(payload, sort_keys=False, width=110))
    return payload


def load_firewall(path: Path) -> dict[str, Any]:
    """Load an MDA-F firewall as a typed mapping."""
    return cast(dict[str, Any], yaml.safe_load(path.read_text(encoding="utf-8")))


def reserve_test_access(path: Path, candidate_id: str) -> str:
    """Reserve one canonical evaluation and reject pre-freeze or duplicate access."""
    firewall = load_firewall(path)
    method = next(
        (row for row in firewall.get("methods", []) if row["candidate_id"] == candidate_id),
        None,
    )
    if (
        firewall.get("freeze_status") != "FROZEN"
        or method is None
        or not method["frozen"]
        or firewall.get("status") not in {"TEST_READY", "CANONICAL_TEST_PARTIAL"}
    ):
        firewall["test_accessed_before_freeze"] = True
        atomic_write_text(path, yaml.safe_dump(firewall, sort_keys=False, width=110))
        raise PermissionError("MDA-F canonical test access requires a frozen candidate")
    if method["reservation_status"] != "UNUSED" or int(method["canonical_test_count"]) != 0:
        raise PermissionError("duplicate MDA-F canonical test access rejected")
    run_id = f"mda-f-test-{candidate_id}"
    method["reservation_status"] = "RESERVED"
    method["test_accessed"] = True
    method["canonical_test_count"] = 1
    firewall["canonical_test_count"] = sum(
        int(row["canonical_test_count"]) for row in firewall["methods"]
    )
    firewall["status"] = "CANONICAL_TEST_PARTIAL"
    firewall["canonical_test_evaluations"].append(
        {
            "run_id": run_id,
            "candidate_id": candidate_id,
            "configuration_id": method["configuration_id"],
            "configuration_fingerprint": method["configuration_fingerprint"],
            "status": "RESERVED",
        }
    )
    atomic_write_text(path, yaml.safe_dump(firewall, sort_keys=False, width=110))
    return run_id


def complete_test_access(path: Path, run_id: str, evidence_fingerprint: str) -> None:
    """Link an exactly-once reservation to its persisted evidence."""
    firewall = load_firewall(path)
    record = next(
        (row for row in firewall["canonical_test_evaluations"] if row["run_id"] == run_id),
        None,
    )
    if record is None or record["status"] != "RESERVED":
        raise ValueError("MDA-F canonical reservation is not open")
    method = next(
        row for row in firewall["methods"] if row["candidate_id"] == record["candidate_id"]
    )
    record["status"] = "EXECUTED_ONCE"
    record["evidence_fingerprint"] = evidence_fingerprint
    method["reservation_status"] = "EXECUTED_ONCE"
    if all(row["reservation_status"] == "EXECUTED_ONCE" for row in firewall["methods"]):
        firewall["status"] = "CANONICAL_TEST_EXECUTED"
    atomic_write_text(path, yaml.safe_dump(firewall, sort_keys=False, width=110))


def hashed_component_ids(component_ids: IntArray, split_fingerprint: str) -> npt.NDArray[np.str_]:
    """Return stable non-reversible component identifiers for prediction exports."""
    return np.asarray(
        [
            hashlib.sha256(f"MDA-F|{split_fingerprint}|{int(component_id)}".encode()).hexdigest()
            for component_id in component_ids
        ],
        dtype="<U64",
    )


def validate_prediction_arrays(
    component_hashes: npt.NDArray[np.str_],
    labels: IntArray,
    probabilities: FloatArray,
    raw_scores: FloatArray,
) -> None:
    """Fail closed on malformed or identifier-bearing canonical predictions."""
    size = labels.shape[0]
    if any(
        values.ndim != 1 or values.shape[0] != size
        for values in (component_hashes, probabilities, raw_scores)
    ):
        raise ValueError("prediction arrays must be aligned one-dimensional vectors")
    if not set(np.unique(labels).tolist()).issubset({0, 1}):
        raise ValueError("prediction labels must be binary")
    if not np.isfinite(probabilities).all() or not np.isfinite(raw_scores).all():
        raise ValueError("prediction scores must be finite")
    if bool(((probabilities < 0.0) | (probabilities > 1.0)).any()):
        raise ValueError("probabilities must lie in [0, 1]")
    if any(
        len(str(value)) != 64 or not all(c in "0123456789abcdef" for c in str(value))
        for value in component_hashes
    ):
        raise ValueError("component identifiers must be SHA-256 hashes")
    if len(set(component_hashes.tolist())) != size:
        raise ValueError("component hashes must be unique")


def direct_proxy_hits(names: list[str]) -> list[str]:
    """Return predictive input names that resemble prohibited direct proxies."""
    hits: list[str] = []
    for name in names:
        normalized = name.casefold().replace(" ", "_").replace("-", "_")
        if any(token in normalized for token in PROHIBITED_INPUT_TOKENS):
            hits.append(name)
    return hits
