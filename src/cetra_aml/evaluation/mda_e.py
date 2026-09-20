"""MDA-E graph-utility controls, metrics, and exactly-once test firewall."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, cast

import numpy as np
import numpy.typing as npt
import yaml

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import atomic_write_text

Int64Array = npt.NDArray[np.int64]
Float32Array = npt.NDArray[np.float32]


@dataclass(frozen=True, slots=True)
class TopologyControl:
    """A topology view with aligned, unchanged edge feature rows."""

    edge_index: Int64Array
    edge_features: Float32Array
    audit: dict[str, Any]


def epoch_random_seed(seed: int, epoch: int) -> int:
    """Map training epochs and the ``-1`` inference sentinel to valid RNG seeds."""
    if seed < 0 or epoch < -1:
        raise ValueError("seed must be non-negative and epoch must be at least -1")
    return seed if epoch == -1 else seed + epoch * 1009


def topology_control(
    edge_index: Int64Array,
    edge_features: Float32Array,
    control: Literal["real", "none", "shuffled"],
    *,
    seed: int,
) -> TopologyControl:
    """Create deterministic no-edge or target-permuted topology controls."""
    if edge_index.shape != (2, edge_features.shape[0]):
        raise ValueError("edge-feature alignment mismatch")
    if control == "none":
        controlled_index = np.vstack((edge_index[0], edge_index[0])).astype(np.int64, copy=False)
        controlled_features = edge_features.astype(np.float32, copy=True)
    else:
        controlled_index = edge_index.astype(np.int64, copy=True)
        controlled_features = edge_features.astype(np.float32, copy=True)
        if control == "shuffled" and controlled_index.shape[1] > 1:
            rng = np.random.default_rng(seed)
            controlled_index[1] = controlled_index[1, rng.permutation(controlled_index.shape[1])]
    audit = {
        "control": control,
        "seed": seed,
        "edge_count": int(controlled_index.shape[1]),
        "node_features_changed": False,
        "labels_changed": False,
        "edge_feature_values_changed": False,
        "edge_feature_alignment": "ROW_PRESERVED_FOR_ALL_CONTROLS",
        "connectivity_policy": "SOURCE_SELF_MESSAGE_NO_CROSS_NODE_PROPAGATION"
        if control == "none"
        else "DECLARED_TOPOLOGY",
        "labels_used": False,
        "fingerprint": hashlib.sha256(
            np.ascontiguousarray(controlled_index).tobytes()
            + np.ascontiguousarray(controlled_features).tobytes()
        ).hexdigest(),
    }
    return TopologyControl(controlled_index, controlled_features, audit)


def frozen_configuration_id(configuration: dict[str, Any]) -> str:
    """Return the stable identifier used for firewall reservations."""
    return f"mda-e-{stable_sha256(configuration)[:16]}"


def initialize_firewall(path: Path, candidates: list[dict[str, Any]]) -> dict[str, Any]:
    """Write a pre-test firewall containing preregistered candidate fingerprints."""
    methods = []
    for candidate in candidates:
        fingerprint = stable_sha256(candidate)
        methods.append(
            {
                "configuration": candidate,
                "configuration_fingerprint": fingerprint,
                "configuration_id": f"mda-e-{fingerprint[:16]}",
                "frozen": False,
                "test_accessed": False,
                "canonical_test_count": 0,
                "invalidated_tests": 0,
            }
        )
    firewall = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_E",
        "status": "DEVELOPMENT_ONLY",
        "policy": "EXACTLY_ONCE_PER_FROZEN_CONFIGURATION",
        "test_accessed_before_freeze": False,
        "methods": methods,
        "canonical_test_evaluations": [],
        "invalidated_test_runs": [],
    }
    atomic_write_text(path, yaml.safe_dump(firewall, sort_keys=False, width=110))
    return firewall


def _load_firewall(path: Path) -> dict[str, Any]:
    return cast(dict[str, Any], yaml.safe_load(path.read_text(encoding="utf-8")))


def freeze_configuration(path: Path, configuration_id: str) -> dict[str, Any]:
    """Freeze exactly one preregistered configuration before any test access."""
    firewall = _load_firewall(path)
    method = next(
        (value for value in firewall["methods"] if value["configuration_id"] == configuration_id),
        None,
    )
    if method is None:
        raise KeyError(f"unregistered configuration: {configuration_id}")
    if method["test_accessed"]:
        raise ValueError("cannot freeze a configuration after test access")
    method["frozen"] = True
    method["selection_status"] = "VALIDATION_SELECTED"
    firewall["status"] = "TEST_READY"
    atomic_write_text(path, yaml.safe_dump(firewall, sort_keys=False, width=110))
    return cast(dict[str, Any], method)


def reserve_test_access(path: Path, configuration_id: str) -> str:
    """Reserve the one permitted canonical test access or reject duplicates."""
    firewall = _load_firewall(path)
    method = next(
        (value for value in firewall["methods"] if value["configuration_id"] == configuration_id),
        None,
    )
    if method is None or not method["frozen"]:
        firewall["test_accessed_before_freeze"] = True
        atomic_write_text(path, yaml.safe_dump(firewall, sort_keys=False, width=110))
        raise PermissionError("MDA-E test access requires a frozen registered configuration")
    if int(method["canonical_test_count"]) != 0 or bool(method["test_accessed"]):
        raise PermissionError("duplicate canonical test access rejected")
    run_id = f"mda-e-test-{configuration_id}-{len(firewall['canonical_test_evaluations']) + 1}"
    method["test_accessed"] = True
    method["canonical_test_count"] = 1
    firewall["canonical_test_evaluations"].append(
        {
            "run_id": run_id,
            "configuration_id": configuration_id,
            "configuration_fingerprint": method["configuration_fingerprint"],
            "status": "RESERVED",
        }
    )
    firewall["status"] = "CANONICAL_TEST_RESERVED"
    atomic_write_text(path, yaml.safe_dump(firewall, sort_keys=False, width=110))
    return run_id


def complete_test_access(path: Path, run_id: str, evidence_fingerprint: str) -> None:
    """Close a reserved test access with immutable evidence linkage."""
    firewall = _load_firewall(path)
    record = next(
        (value for value in firewall["canonical_test_evaluations"] if value["run_id"] == run_id),
        None,
    )
    if record is None or record["status"] != "RESERVED":
        raise ValueError("test run is not in a reservable state")
    record["status"] = "EXECUTED_ONCE"
    record["evidence_fingerprint"] = evidence_fingerprint
    if all(value["status"] == "EXECUTED_ONCE" for value in firewall["canonical_test_evaluations"]):
        firewall["status"] = "CANONICAL_TEST_EXECUTED"
    atomic_write_text(path, yaml.safe_dump(firewall, sort_keys=False, width=110))


def serialize_evidence(path: Path, evidence: dict[str, Any]) -> str:
    """Write sorted JSON evidence and return its stable content fingerprint."""
    payload = dict(evidence)
    payload["evidence_fingerprint"] = stable_sha256(evidence)
    atomic_write_text(path, json.dumps(payload, indent=2, sort_keys=True) + "\n")
    return str(payload["evidence_fingerprint"])
