"""Validate MDA-E native-feature, firewall, control, and decision consistency."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, cast

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def _json(path: str) -> dict[str, Any]:
    return cast(dict[str, Any], json.loads((ROOT / path).read_text(encoding="utf-8")))


def _yaml(path: str) -> dict[str, Any]:
    return cast(dict[str, Any], yaml.safe_load((ROOT / path).read_text(encoding="utf-8")))


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> int:
    """Fail closed on incomplete native audit or inconsistent graph-support claims."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--real-local", action="store_true")
    args = parser.parse_args()
    feature = _yaml("evaluation_registry/mda_e_elliptic2_feature_registry.yaml")
    _require(len(feature["node_fields"]) == 43, "MDA-E must audit exactly 43 native node fields")
    _require(len(feature["edge_fields"]) == 95, "MDA-E must audit exactly 95 native edge fields")
    expected_nodes = [f"feat#{index}" for index in range(1, 44)]
    expected_edges = [f"feat#{index}" for index in range(1, 96)]
    _require(
        [row["source_column_name"] for row in feature["node_fields"]] == expected_nodes,
        "native node field order mismatch",
    )
    _require(
        [row["source_column_name"] for row in feature["edge_fields"]] == expected_edges,
        "native edge field order mismatch",
    )
    prohibited = {"clId", "clId1", "clId2", "txId", "ccId", "ccLabel"}
    excluded = {row["source_column_name"] for row in feature["excluded_source_columns"]}
    _require(prohibited <= excluded, "identifier or label exclusion is incomplete")
    _require(
        not any(row["source_column_name"] in prohibited for row in feature["node_fields"]),
        "prohibited node field entered model registry",
    )
    _require(
        not any(row["source_column_name"] in prohibited for row in feature["edge_fields"]),
        "prohibited edge field entered model registry",
    )
    task = _yaml("evaluation_registry/prediction_tasks/elliptic2_subgraph_v1.yaml")
    _require(
        task["observation_unit"] == "source-defined connected-component subgraph",
        "MDA-E prediction unit changed",
    )
    _require(task["target_column"] == "ccLabel", "MDA-E source-defined target changed")

    hypotheses = _yaml("evaluation_registry/mda_e_hypotheses.yaml")
    _require(
        set(hypotheses["hypotheses"]) == {f"HME.{index}" for index in range(1, 7)},
        "HME registry incomplete",
    )
    allowed = set(hypotheses["allowed_statuses"])
    _require("PROVEN" not in allowed, "MDA-E hypotheses must not use PROVEN")
    _require(
        all(row["status"] in allowed for row in hypotheses["hypotheses"].values()),
        "invalid MDA-E hypothesis status",
    )

    firewall = _yaml("evaluation_registry/mda_e_firewall.yaml")
    _require(firewall["test_accessed_before_freeze"] is False, "test accessed before MDA-E freeze")
    for method in firewall["methods"]:
        _require(
            not method.get("test_accessed", False) or method.get("frozen", False),
            "MDA-E test access exists without freeze",
        )
        _require(int(method.get("canonical_test_count", 0)) <= 1, "duplicate MDA-E test access")

    evidence = _json("evaluation_registry/mda_e_evidence.json")
    schema = _json("src/cetra_aml/schemas/mda_e_evidence.schema.json")
    jsonschema.Draft202012Validator(schema).validate(evidence)
    utility = _json("evaluation_registry/mda_e_graph_utility.json")
    decision = utility.get("decision")
    controls = {
        (row.get("role"), row.get("control", "none"))
        for row in evidence["results"]
        if row.get("partition") == "test"
    }
    if decision == "E-PATH-1_GRAPH_VALUE_SUPPORTED":
        _require(
            {
                ("feature_only", "none"),
                ("node_edge", "real"),
                ("node_edge", "none"),
                ("node_edge", "shuffled"),
            }
            <= controls,
            "graph support lacks required controls",
        )
        _require(evidence["test_accessed"] is True, "graph support lacks canonical test evidence")
    if evidence["status"] == "BLOCKED_COMPUTE":
        _require(
            decision == "E-PATH-4_DATA_OR_COMPUTE_BLOCKED",
            "compute-blocked evidence requires E-PATH-4",
        )
        _require(evidence["test_accessed"] is False, "compute-blocked evidence accessed test")
        _require(not controls, "compute-blocked evidence contains test results")
        _require(
            not firewall["canonical_test_evaluations"],
            "compute-blocked firewall contains a canonical test evaluation",
        )
        blocked = {f"HME.{index}" for index in range(1, 6)}
        _require(
            all(hypotheses["hypotheses"][key]["status"] == "BLOCKED_COMPUTE" for key in blocked),
            "compute-blocked graph hypotheses must remain blocked",
        )
        _require(
            hypotheses["hypotheses"]["HME.6"]["status"] == "SUPPORTED_SINGLE_SEED",
            "completed bounded-context feasibility evidence was not recorded",
        )
    if decision == "E-PATH-2_FEATURE_VALUE_SUPPORTED_GRAPH_VALUE_NOT_SUPPORTED":
        _require(evidence["status"] == "COMPLETE", "E-PATH-2 evidence is not complete")
        _require(evidence["test_accessed"] is False, "E-PATH-2 must not access locked test")
        _require(not controls, "E-PATH-2 contains canonical test results")
        _require(not firewall["methods"], "E-PATH-2 froze a configuration after gate failure")
        _require(
            not firewall["canonical_test_evaluations"],
            "E-PATH-2 contains a canonical test evaluation",
        )
        progress = _yaml("evaluation_registry/mda_e_development_progress.yaml")
        completed = {
            (row["role"], row.get("control", "none"), int(row["seed"]))
            for row in progress["trials"]
        }
        _require(
            {
                *{("node_edge", "real", seed) for seed in (42, 123, 3407)},
                *{("node_edge", "none", seed) for seed in (42, 123, 3407)},
                *{("node_edge", "shuffled", seed) for seed in (42, 123, 3407)},
            }
            <= completed,
            "E-PATH-2 lacks the complete three-seed control matrix",
        )
        _require(
            utility["graph_utility_conclusion"] == "GRAPH_VALUE_NOT_SUPPORTED",
            "E-PATH-2 graph conclusion mismatch",
        )
        _require(utility["phase_9b_eligible"] is False, "E-PATH-2 opened Phase 9B")
    _require(
        decision
        in {
            None,
            "E-PATH-1_GRAPH_VALUE_SUPPORTED",
            "E-PATH-2_FEATURE_VALUE_SUPPORTED_GRAPH_VALUE_NOT_SUPPORTED",
            "E-PATH-3_GRAPH_UTILITY_INCONCLUSIVE",
            "E-PATH-4_DATA_OR_COMPUTE_BLOCKED",
        },
        "unknown MDA-E decision",
    )

    ledger = _yaml("planning/master_work_breakdown.yaml")
    phase9 = {row["id"]: row["status"] for row in ledger["tasks"] if 43 <= int(row["id"][1:]) <= 51}
    _require(
        phase9["P046"] == "complete" and phase9["P050"] == "complete", "Phase 9A status changed"
    )
    for task in ("P043", "P044", "P045", "P047", "P048", "P049", "P051"):
        _require(phase9[task] != "complete", f"{task} cannot be completed by MDA-E")

    index_manifest_path = ROOT / "evaluation_registry/mda_e_index_manifest.json"
    if evidence["status"] == "COMPLETE":
        _require(index_manifest_path.is_file(), "complete MDA-E evidence lacks index manifest")
        manifest = _json("evaluation_registry/mda_e_index_manifest.json")
        _require(manifest["native_node_feature_count"] == 43, "index node feature count mismatch")
        _require(manifest["native_edge_feature_count"] == 95, "index edge feature count mismatch")
        _require(manifest["missing_selected_endpoints"] == 0, "index has missing endpoints")
        _require(utility["status"] == "COMPLETE", "complete evidence lacks utility decision")
        preprocessing = _json("evaluation_registry/mda_e_preprocessing.json")
        _require(preprocessing["fit_partition"] == "train_only", "preprocessing was not train-fit")
        _require(
            preprocessing["validation_or_test_statistics_used"] is False,
            "future statistics entered preprocessing",
        )
        experiment_paths = sorted((ROOT / "experiments/registry/mda_e").glob("*.json"))
        if evidence["test_accessed"]:
            experiment_schema = _json("src/cetra_aml/schemas/experiment_result.schema.json")
            _require(len(experiment_paths) == 5, "MDA-E requires five canonical experiment records")
            for path in experiment_paths:
                jsonschema.Draft202012Validator(experiment_schema).validate(
                    json.loads(path.read_text(encoding="utf-8"))
                )
        else:
            _require(not experiment_paths, "test-free MDA-E evidence has experiment records")
    if args.real_local:
        from cetra_aml.data.mda_e import Elliptic2NativeIndex
        from cetra_aml.data.mda_e_packed import PackedContext

        index_path = ROOT / "data/prepared/elliptic2/mda_e/native_one_hop.sqlite"
        incidence_path = ROOT / "data/prepared/elliptic2/mda_e/component_incidence.sqlite"
        context_manifest = _json("evaluation_registry/mda_e_context_manifest.json")
        packed_manifest = _json("evaluation_registry/mda_e_packed_cache_manifest.json")
        _require(index_path.is_file(), "real-local MDA-E index is missing")
        _require(incidence_path.is_file(), "real-local component incidence is missing")
        _require(
            Elliptic2NativeIndex(index_path).metadata()["fingerprint"]
            == _json("evaluation_registry/mda_e_index_manifest.json")["fingerprint"],
            "real-local index fingerprint mismatch",
        )
        _require(
            packed_manifest["source_context_fingerprint"] == context_manifest["fingerprint"],
            "packed cache source fingerprint mismatch",
        )
        _require(packed_manifest["labels_present"] is False, "packed cache contains labels")
        PackedContext.open(ROOT, packed_manifest, verify_checksums=True)
        _require(
            incidence_path.stat().st_size
            == _json("evaluation_registry/mda_e_component_incidence_manifest.json")["bytes"],
            "real-local component incidence size mismatch",
        )
        print("MDA-E real-local artifact validation passed")
    print("MDA-E validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
