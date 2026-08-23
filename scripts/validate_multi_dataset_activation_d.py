"""Validate MDA-D contracts, firewall, evidence, and optional real-local source views."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, cast

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cetra_aml.data.mda_d import (  # noqa: E402
    load_elliptic2_core,
    load_ethereum_accounts,
    load_partition_indices,
    split_safety_audit,
)
from cetra_aml.schema_validation import validate_record  # noqa: E402


def _yaml(path: str) -> dict[str, Any]:
    value = yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a mapping")
    return cast(dict[str, Any], value)


def _json(path: str) -> dict[str, Any]:
    value = json.loads((ROOT / path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a mapping")
    return cast(dict[str, Any], value)


def _validate_fixture_contracts() -> dict[str, Any]:
    required = [
        "evaluation_registry/mda_d_hypotheses.yaml",
        "evaluation_registry/mda_d_candidate_novelty.yaml",
        "evaluation_registry/mda_d_feature_policy.yaml",
        "evaluation_registry/mda_d_model_provenance.yaml",
        "evaluation_registry/mda_d_literature_audit.yaml",
        "evaluation_registry/research_claims_mda_d.yaml",
        "evaluation_registry/mda_d_test_firewall.yaml",
        "evaluation_registry/mda_d_results_summary.yaml",
        "evaluation_registry/mda_d_graph_falsification.json",
        "evaluation_registry/mda_d_compute.json",
        "evaluation_registry/mda_d_granularity_evidence.json",
        "evaluation_registry/mda_d_elliptic2_split_audit.json",
        "configs/models/mda_d/canonical.yaml",
        "docs/granularity_aware_aml_contract.md",
        "docs/multi_dataset_activation_d_report.md",
    ]
    missing = [path for path in required if not (ROOT / path).is_file()]
    if missing:
        raise FileNotFoundError(f"missing MDA-D artifacts: {missing}")
    hypotheses = _yaml("evaluation_registry/mda_d_hypotheses.yaml")
    if [value["id"] for value in hypotheses["hypotheses"]] != [
        "H-D1",
        "H-D2",
        "H-D3",
        "H-D4",
        "H-D5",
        "H-D6",
    ]:
        raise ValueError("MDA-D hypotheses are incomplete or reordered")
    novelty = _yaml("evaluation_registry/mda_d_candidate_novelty.yaml")
    if novelty["candidate_thesis"]["status"] != "CANDIDATE_THESIS":
        raise ValueError("publication thesis maturity is overstated")
    feature_policy = _yaml("evaluation_registry/mda_d_feature_policy.yaml")
    if (
        feature_policy["policies"]["ethereum_fraud"]["graph_availability"]
        != "UNAVAILABLE_SOURCE_HAS_NO_EDGE_TABLE"
    ):
        raise ValueError("Ethereum graph fabrication detected")
    firewall = _yaml("evaluation_registry/mda_d_test_firewall.yaml")
    if firewall["test_accessed_before_freeze"] is not False:
        raise ValueError("MDA-D test firewall records pre-freeze access")
    for method in firewall["methods"]:
        if method["canonical_test_count"] not in {0, 1}:
            raise ValueError("exactly-once canonical test policy violated")
        if method["canonical_test_count"] and method["status"] != "TEST_EXECUTED":
            raise ValueError("executed method has inconsistent firewall status")
    if any(
        value["status"] != "PRISTINE_TEST_AVAILABLE"
        for value in firewall["fresh_test_audit"].values()
    ):
        raise ValueError("fresh-test audit does not preserve the verified pre-freeze state")
    provenance = _yaml("evaluation_registry/mda_d_model_provenance.yaml")
    if provenance["models"]["boundary_gin"] != "LITERATURE_ADAPTED":
        raise ValueError("boundary-role prior-art provenance is overstated")
    if provenance["models"]["cetra_shape"] != "IN_HOUSE_CANDIDATE_NOT_IMPLEMENTED_PENDING_GATE":
        raise ValueError("CETRA-SHAPE implementation status is inconsistent")
    configuration = _yaml("configs/models/mda_d/canonical.yaml")
    context = configuration["elliptic2"]["background_context"]
    if context != {
        "status": "NOT_EXECUTED",
        "maximum_hops": 1,
        "maximum_added_nodes": 128,
        "maximum_added_edges": 256,
        "direction_policy": "both",
        "truncation_policy": "deterministic_smallest_source_identifier",
    }:
        raise ValueError("bounded background-context preregistration changed")
    graph_falsification = _json("evaluation_registry/mda_d_graph_falsification.json")
    if graph_falsification["conclusion"] != "SUBGRAPH_TOPOLOGY_VALUE_NOT_SUPPORTED":
        raise ValueError("graph-utility decision does not follow the registered controls")
    if {
        graph_falsification["real_pr_auc"],
        graph_falsification["no_edge_pr_auc"],
        graph_falsification["shuffled_pr_auc"],
    } == {None}:
        raise ValueError("real/no-edge/shuffled controls are incomplete")
    compute = _json("evaluation_registry/mda_d_compute.json")
    if compute["total_oom_count"] != 0 or not compute["runs"]:
        raise ValueError("MDA-D compute evidence is incomplete")
    for run in compute["runs"]:
        for field in (
            "device",
            "training_seconds",
            "training_examples_per_second",
            "peak_allocated_mib",
            "peak_reserved_mib",
            "oom_count",
        ):
            if field not in run:
                raise ValueError(f"compute metadata missing {field}")
    evidence_path = ROOT / "evaluation_registry/mda_d_evidence.json"
    evidence_count = 0
    if evidence_path.exists():
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        validate_record(evidence, "mda_d_evidence")
        evidence_count = len(evidence["results"])
        for result in evidence["results"]:
            if result["dataset_id"] == "ethereum_fraud" and result["graph_control"] != "real":
                raise ValueError("Ethereum result incorrectly claims a graph control")
            if result["prediction_unit"] not in {
                "ACCOUNT_ADDRESS",
                "CONNECTED_COMPONENT_SUBGRAPH_CLASSIFICATION",
            }:
                raise ValueError("target granularity was collapsed")
            if result["environment"]["mixed_precision"] != "fp32":
                raise ValueError("canonical mixed-precision policy changed")
            if result["runtime"]["oom_count"] != 0:
                raise ValueError("unresolved canonical CUDA OOM")
    summary = _yaml("evaluation_registry/mda_d_results_summary.yaml")
    if summary["d_path_decision"] != "D-PATH-4":
        raise ValueError("D-PATH decision is inconsistent with inconclusive evidence")
    if summary["cetra_shape"] != "NOT_IMPLEMENTED_DEVELOPMENT_GATE_NOT_PASSED":
        raise ValueError("CETRA-SHAPE gate was bypassed")
    return {
        "required_artifacts": len(required),
        "firewall_methods": len(firewall["methods"]),
        "canonical_evidence_results": evidence_count,
        "graph_controls": 3,
        "compute_runs": len(compute["runs"]),
    }


def _validate_real_local() -> dict[str, Any]:
    ethereum = load_ethereum_accounts(ROOT)
    core = load_elliptic2_core(ROOT)
    split_id = "elliptic2_subgraph_random_v1"
    partitions = {
        name: load_partition_indices(
            "elliptic2",
            split_id,
            "test" if name == "test" else cast(Any, name),
            test_authorized=name == "test",
            root=ROOT,
        )
        for name in ("train", "validation", "test")
    }
    audit = split_safety_audit(core, partitions)
    for overlap in audit["overlaps"].values():
        if overlap["subgraph_ids"] or overlap["core_nodes"] or overlap["core_edges"]:
            raise ValueError("Elliptic2 core split overlap detected")
    if np.unique(ethereum.identifiers).size != ethereum.identifiers.size:
        raise ValueError("Ethereum duplicate target survived quarantine")
    return {
        "ethereum_accounts": int(ethereum.identifiers.size),
        "elliptic2_subgraphs": int(core.component_ids.size),
        "elliptic2_nodes": int(core.node_ids.size),
        "elliptic2_edges": int(core.edge_source.size),
        "split_audit_fingerprint": audit["fingerprint"],
    }


def main() -> int:
    """Validate default fixture/contracts and optionally the complete local prepared views."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--real-local", action="store_true")
    args = parser.parse_args()
    result: dict[str, Any] = {
        "sprint_id": "MULTI_DATASET_ACTIVATION_D",
        "mode": "real-local" if args.real_local else "fixture/default",
        "status": "PASS",
        "contracts": _validate_fixture_contracts(),
    }
    if args.real_local:
        result["real_local"] = _validate_real_local()
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
