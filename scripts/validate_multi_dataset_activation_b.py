"""Validate MDA-B portability contracts, firewall state, and frozen evidence."""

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

from cetra_aml.evaluation.mda_b import MDA_B_MODELS, secondary_adapter_smoke  # noqa: E402
from cetra_aml.schema_validation import validate_record  # noqa: E402


def _yaml(path: str) -> dict[str, Any]:
    value = yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a mapping")
    return cast(dict[str, Any], value)


def _json(path: str) -> dict[str, Any]:
    value = json.loads((ROOT / path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain an object")
    return cast(dict[str, Any], value)


def validate(*, real_local: bool) -> dict[str, Any]:
    """Validate versioned contracts and, optionally, local scientific artifacts."""
    config = _yaml("configs/models/mda_b/canonical.yaml")
    if set(cast(dict[str, Any], config["models"])) != set(MDA_B_MODELS):
        raise ValueError("canonical MDA-B model registry differs from the required ladder")
    if config["threshold"] != 0.5 or config["primary_split"] != "elliptic_temporal_v1":
        raise ValueError("primary endpoint or fixed threshold changed")

    hypotheses = _yaml("evaluation_registry/mda_b_hypotheses.yaml")
    ids = {item["id"] for item in cast(list[dict[str, Any]], hypotheses["hypotheses"])}
    if ids != {f"MDA-B-H{index}" for index in range(1, 7)}:
        raise ValueError("MDA-B hypothesis registry is incomplete")
    allowed = set(cast(list[str], hypotheses["allowed_statuses"]))
    if not all(item["status"] in allowed for item in hypotheses["hypotheses"]):
        raise ValueError("MDA-B hypothesis status is outside the predeclared vocabulary")

    policy = _yaml("evaluation_registry/mda_b_feature_policy.yaml")
    strict = cast(dict[str, Any], cast(dict[str, Any], policy["elliptic"])["strict_temporal"])
    if "source_aggregated_features_1_72" not in strict["rejected"]:
        raise ValueError("strict Elliptic policy does not reject unsafe source aggregates")
    behavior = cast(dict[str, Any], policy["elliptic_plus_plus_behavioral_audit"])
    if len(cast(list[Any], behavior["features"])) != 17:
        raise ValueError("Elliptic++ behavioral audit must classify all 17 fields")

    motif = _yaml("evaluation_registry/mda_b_motif_portability.yaml")
    if cast(dict[str, Any], motif["relation_channel"])["availability"] != "UNAVAILABLE":
        raise ValueError("Elliptic relation channel must remain unavailable")
    if any(
        item["availability"] == "AVAILABLE" and not item["definition"] for item in motif["roles"]
    ):
        raise ValueError("every enabled Elliptic motif role needs an explicit definition")

    for dataset_id in ("elliptic2", "ethereum_fraud", "yelpchi", "amazon_fraud_graph"):
        if secondary_adapter_smoke(dataset_id)["test_accessed"]:
            raise ValueError(f"secondary adapter smoke accessed test for {dataset_id}")

    development = _yaml("evaluation_registry/mda_b_development_trials.yaml")
    trials = cast(list[dict[str, Any]], development["trials"])
    if any(item["test_accessed"] for item in trials):
        raise ValueError("a development trial accessed locked test")
    firewall = _yaml("evaluation_registry/mda_b_test_firewall.yaml")
    if firewall["test_accessed_before_freeze"]:
        raise ValueError("MDA-B firewall records pre-freeze test access")
    evaluations = cast(list[dict[str, Any]], firewall["canonical_test_evaluations"])
    keys = [
        (item["dataset"], item["model"], item["split"])
        for item in evaluations
        if item["status"] in {"RESERVED", "EXECUTED_ONCE"}
    ]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate non-invalidated canonical test access detected")
    methods = cast(list[dict[str, Any]], firewall["methods"])
    if any(int(item["canonical_test_count"]) > 1 for item in methods):
        raise ValueError("one-shot canonical test count exceeded")

    frozen = _yaml("evaluation_registry/mda_b_frozen_configs.yaml")
    if frozen["test_accessed_before_freeze"]:
        raise ValueError("frozen registry records pre-freeze test access")
    fingerprints = [
        item["configuration_fingerprint"]
        for item in cast(list[dict[str, Any]], frozen["frozen_configurations"])
    ]
    if len(fingerprints) != len(set(fingerprints)):
        raise ValueError("frozen configuration fingerprints are not unique")

    evidence = _json("evaluation_registry/mda_b_evidence.json")
    validate_record(evidence, "mda_b_evidence")
    results = cast(list[dict[str, Any]], evidence["results"])
    for result in results:
        if result["threshold"] != 0.5 or result["threshold_tuned"] or result["calibration_applied"]:
            raise ValueError("threshold/calibration boundary changed")
        if "temporal" in result["split_id"] and (
            result["feature_policy"] != "STRICT_SOURCE_LOCAL_93"
            or result["topology_policy"] != "STRICT_CAUSAL_TRANSACTION_SUBGRAPH"
        ):
            raise ValueError("unsafe feature/topology policy entered a temporal canonical result")

    if real_local:
        manifest = _json("data/prepared/elliptic/manifest.json")
        if manifest["graph"]["node_count"] != 203769 or manifest["graph"]["edge_count"] != 234355:
            raise ValueError("Elliptic graph contract changed")
        artifact = ROOT / manifest["artifact"]
        if not artifact.exists():
            raise FileNotFoundError("real-local Elliptic artifact is unavailable")
        with np.load(artifact, allow_pickle=False) as arrays:
            labels = arrays["label"]
            if int((labels == -1).sum()) != 157205:
                raise ValueError("Elliptic unknown-label count changed")
        expected = len(MDA_B_MODELS) * 2 + 2
        if len(results) < expected:
            raise ValueError(
                f"real-local MDA-B evidence incomplete: {len(results)} results; expected at least {expected}"
            )
        if not all(item["status"] == "EXECUTED_ONCE" for item in evaluations):
            raise ValueError("real-local canonical evidence contains incomplete test reservations")

    return {
        "status": "PASS",
        "mode": "real-local" if real_local else "fixture/default",
        "development_trials": len(trials),
        "frozen_configurations": len(fingerprints),
        "canonical_results": len(results),
        "canonical_test_evaluations": len(evaluations),
        "invalidated_tests": len(cast(list[Any], firewall["invalidated_test_runs"])),
        "secondary_adapters": 4,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--real-local", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(validate(real_local=bool(args.real_local)), indent=2, sort_keys=True))
        return 0
    except (KeyError, OSError, TypeError, ValueError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, indent=2), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
