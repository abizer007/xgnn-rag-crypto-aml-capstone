"""Validate MDA-F contracts, evidence, firewall, and local large artifacts."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, cast

import numpy as np
import torch
import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cetra_aml.data.integrity import stable_sha256  # noqa: E402
from cetra_aml.data.local import sha256_file  # noqa: E402
from cetra_aml.data.mda_e_packed import PackedContext  # noqa: E402
from cetra_aml.evaluation.mda_f import validate_prediction_arrays  # noqa: E402

EXPECTED_INDEX = "e21081c98ae2e33f03e5d4754f411ce846bd3b87c51d96c770107fb43fce3419"
EXPECTED_CONTEXT = "7fa950fa7f9293288ea15318f0d9fd29210c1fb8861af856e3a62009185ae616"
EXPECTED_PACKED = "b56cde01b316dd2b395654430fd1e402946ea5d5ae1ed30c3da0f8ed0af78920"


def _json(path: str) -> dict[str, Any]:
    return cast(dict[str, Any], json.loads((ROOT / path).read_text(encoding="utf-8")))


def _yaml(path: str) -> dict[str, Any]:
    return cast(dict[str, Any], yaml.safe_load((ROOT / path).read_text(encoding="utf-8")))


def _assert_preregistration() -> None:
    config = _yaml("configs/models/mda_f/canonical.yaml")
    assert config["development_seeds"] == [42, 123, 3407]
    assert config["canonical_test_seed"] == 42
    assert config["threshold"] == 0.5
    assert config["test_policy"] == "EXACTLY_ONCE_PER_FROZEN_CONFIGURATION"
    assert config["models"] == _yaml("configs/models/mda_e/canonical.yaml")["models"]
    hypotheses = _yaml("evaluation_registry/mda_f_hypotheses.yaml")
    assert set(hypotheses["hypotheses"]) == {f"H-F{index}" for index in range(1, 7)}
    allowed = set(hypotheses["allowed_statuses"])
    assert all(row["status"] in allowed for row in hypotheses["hypotheses"].values())


def _assert_historical_evidence() -> None:
    utility = _json("evaluation_registry/mda_e_graph_utility.json")
    assert utility["status"] == "COMPLETE"
    assert utility["graph_utility_conclusion"] == "GRAPH_VALUE_NOT_SUPPORTED"
    assert utility["decision"] == "E-PATH-2_FEATURE_VALUE_SUPPORTED_GRAPH_VALUE_NOT_SUPPORTED"
    assert utility["freeze_status"] == "NOT_FROZEN_GATE_FAILED"
    mda_e_firewall = _yaml("evaluation_registry/mda_e_firewall.yaml")
    assert mda_e_firewall["test_accessed"] is False
    assert mda_e_firewall["canonical_test_evaluations"] == []


def _assert_development() -> None:
    representation = _json("evaluation_registry/mda_f_representation_audit.json")
    assert representation["status"] == "PASS"
    assert representation["terminology"] == "TOPOLOGY_FREE_NOT_GRAPH_FREE"
    assert all(representation["functional_checks"].values())
    assert representation["test_accessed"] is False
    provenance = _yaml("evaluation_registry/mda_f_feature_provenance.yaml")
    assert provenance["direct_leakage_result"] == "NO_DIRECT_KNOWN_PROXY_FOUND"
    assert provenance["semantic_limitation"] == "SEMANTIC_PROVENANCE_UNRESOLVED"
    assert provenance["direct_proxy_hits"] == []
    assert provenance["test_accessed"] is False
    concentration = _json("evaluation_registry/mda_f_predictive_concentration.json")
    assert concentration["partition_scope"] == "TRAIN_AND_VALIDATION_ONLY"
    assert concentration["test_accessed"] is False
    assert len(concentration["univariate_features"]) == 551
    assert {row["view"] for row in concentration["top_k_diagnostics"]} == {
        "top_1",
        "top_5",
        "top_10",
        "top_25",
        "all",
        "all_minus_top_1",
        "all_minus_top_5",
        "all_minus_top_10",
    }
    edge = _json("evaluation_registry/mda_f_edge_isolation.json")
    assert edge["status"] == "COMPLETE"
    assert edge["test_accessed"] is False
    assert edge["semantic_validity"] == "EDGE_ATTRIBUTES_FUNCTIONALLY_CONSUMED"
    assert [row["seed"] for row in edge["comparison_table"]] == [42, 123, 3407]
    assert edge["new_neural_trial_count"] <= 6
    assert edge["real_or_shuffled_trials_run"] == 0
    assert edge["packed_cache_fingerprint"] == EXPECTED_PACKED


def _assert_complete() -> None:
    exposure = _yaml("evaluation_registry/mda_f_test_exposure_audit.yaml")
    assert exposure["same_exact_component_ids_used_in_mda_d_test"] is True
    assert exposure["classification"] == "MODEL_PROTOCOL_HELD_OUT"
    assert (
        exposure["mda_e_or_mda_f_native_protocol_test_predictions_accessed_before_freeze"] is False
    )
    frozen = _yaml("evaluation_registry/mda_f_frozen_configs.yaml")
    assert frozen["status"] == "FROZEN"
    assert frozen["test_influence"] is False
    assert len(frozen["candidates"]) == 2
    assert {row["candidate_id"] for row in frozen["candidates"]} == {"F0", "F1"}
    assert frozen["packed_cache_fingerprint"] == EXPECTED_PACKED
    assert len(frozen["validation_prediction_artifacts"]) == 2
    assert len(frozen["train_prediction_artifacts"]) == 2
    for relative_path, checksum in frozen["historical_file_checksums"].items():
        assert sha256_file(ROOT / relative_path) == checksum, relative_path
    assert sha256_file(ROOT / frozen["configuration_file"]) == frozen["configuration_file_sha256"]
    firewall = _yaml("evaluation_registry/mda_f_test_firewall.yaml")
    assert firewall["freeze_status"] == "FROZEN"
    assert firewall["status"] == "CANONICAL_TEST_EXECUTED"
    assert firewall["test_accessed_before_freeze"] is False
    assert firewall["invalidations"] == 0
    assert len(firewall["methods"]) == 2
    assert len(firewall["canonical_test_evaluations"]) == 2
    for method in firewall["methods"]:
        assert method["frozen"] is True
        assert method["canonical_test_count"] == 1
        assert method["reservation_status"] == "EXECUTED_ONCE"
        assert stable_sha256(method["configuration"]) == method["configuration_fingerprint"]
    for row in firewall["canonical_test_evaluations"]:
        assert row["status"] == "EXECUTED_ONCE"
    evidence = _json("evaluation_registry/mda_f_evidence.json")
    schema = _json("src/cetra_aml/schemas/mda_f_evidence.schema.json")
    Draft202012Validator(schema).validate(evidence)
    unsigned = {key: value for key, value in evidence.items() if key != "evidence_fingerprint"}
    assert evidence["evidence_fingerprint"] == stable_sha256(unsigned)
    assert evidence["graph_utility_conclusion"] == "GRAPH_VALUE_NOT_SUPPORTED"
    assert evidence["ledger"] == {"complete": 40, "partial": 4, "planned": 156, "total": 200}
    assert len(evidence["canonical_results"]) == 2
    for result in evidence["canonical_results"]:
        unsigned_result = {
            key: value for key, value in result.items() if key != "evidence_fingerprint"
        }
        assert stable_sha256(unsigned_result) == result["evidence_fingerprint"]
        linked = next(
            row
            for row in firewall["canonical_test_evaluations"]
            if row["candidate_id"] == result["candidate_id"]
        )
        assert linked["evidence_fingerprint"] == result["evidence_fingerprint"]
        assert result["seed"] == 42 and result["threshold"] == 0.5
        assert result["prediction_artifact"]["appropriate_for_calibration_fitting"] is False
    for record in frozen["validation_prediction_artifacts"]:
        assert (
            record["in_sample"] is False and record["appropriate_for_calibration_fitting"] is True
        )
    for record in frozen["train_prediction_artifacts"]:
        assert (
            record["in_sample"] is True and record["appropriate_for_calibration_fitting"] is False
        )
    claims = _yaml("evaluation_registry/research_claims_mda_f.yaml")
    assert set(claims["claims"]) == {f"C-F{index}" for index in range(1, 6)}
    eligibility = _yaml("evaluation_registry/phase11_model_eligibility.yaml")
    assert eligibility["phase"] == 11
    assert "ethereum_hgb" in eligibility["models"]
    for path in (
        "docs/mda_f_report.md",
        "docs/mda_f_topology_free_semantics.md",
        "docs/topology_free_elliptic2_contract.md",
        "docs/mda_f_feature_provenance_audit.md",
    ):
        assert (ROOT / path).is_file()
    experiment_records = _json("evaluation_registry/mda_f_experiment_records.json")["records"]
    assert len(experiment_records) == 12
    experiment_schema = _json("src/cetra_aml/schemas/experiment_result.schema.json")
    for record in experiment_records:
        Draft202012Validator(experiment_schema).validate(record)


def _assert_real_local() -> None:
    index = _json("evaluation_registry/mda_e_index_manifest.json")
    context = _json("evaluation_registry/mda_e_context_manifest.json")
    packed_manifest = _json("evaluation_registry/mda_e_packed_cache_manifest.json")
    assert index["fingerprint"] == EXPECTED_INDEX
    assert context["fingerprint"] == EXPECTED_CONTEXT
    assert packed_manifest["fingerprint"] == EXPECTED_PACKED
    assert packed_manifest["source_context_fingerprint"] == EXPECTED_CONTEXT
    PackedContext.open(ROOT, packed_manifest, verify_checksums=True)
    assert torch.cuda.is_available()
    assert torch.cuda.device_count() >= 1
    assert "RTX 4050" in torch.cuda.get_device_name(0)
    frozen = _yaml("evaluation_registry/mda_f_frozen_configs.yaml")
    for candidate in frozen["candidates"]:
        artifact = ROOT / candidate["artifact"]["path"]
        assert sha256_file(artifact) == candidate["artifact"]["sha256"]
    for record in [
        *frozen["validation_prediction_artifacts"],
        *frozen["train_prediction_artifacts"],
        *[
            _json(f"evaluation_registry/mda_f_{candidate}_canonical_result.json")[
                "prediction_artifact"
            ]
            for candidate in ("f0", "f1")
        ],
    ]:
        path = ROOT / record["path"]
        assert sha256_file(path) == record["sha256"]
        with np.load(path, allow_pickle=False) as arrays:
            validate_prediction_arrays(
                arrays["component_hash"],
                arrays["label"],
                arrays["probability"],
                arrays["raw_score"],
            )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pre-freeze", action="store_true")
    parser.add_argument("--real-local", action="store_true")
    args = parser.parse_args()
    _assert_preregistration()
    _assert_historical_evidence()
    _assert_development()
    if not args.pre_freeze:
        _assert_complete()
    if args.real_local:
        if args.pre_freeze:
            packed_manifest = _json("evaluation_registry/mda_e_packed_cache_manifest.json")
            PackedContext.open(ROOT, packed_manifest, verify_checksums=True)
            assert torch.cuda.is_available()
        else:
            _assert_real_local()
    mode = "pre-freeze" if args.pre_freeze else "complete"
    local = " real-local" if args.real_local else ""
    print(f"MDA-F {mode}{local} validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
