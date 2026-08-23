"""Command-line interface for registered static and temporal graph models."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Literal, cast

from cetra_aml.data.local import project_root
from cetra_aml.evaluation.mda_b import (
    MDA_B_MODELS,
    MdaBRunRequest,
    develop_mda_b,
    freeze_mda_b,
    run_mda_b_suite,
    test_mda_b,
)
from cetra_aml.evaluation.mda_c import run_mda_c, write_mda_c_evidence
from cetra_aml.evaluation.mda_d import (
    ELLIPTIC2_MODELS,
    ETHEREUM_MODELS,
    MdaDRunRequest,
    develop_mda_d,
    freeze_mda_d,
    test_mda_d,
)
from cetra_aml.evaluation.mda_d import (
    firewall_summary as mda_d_firewall_summary,
)
from cetra_aml.evaluation.phase5 import GNNRunRequest, phase5_requests, run_phase5_experiment
from cetra_aml.evaluation.phase6 import (
    Phase6RunRequest,
    phase6_requests,
    run_phase6_experiment,
    run_pretraining_only,
)
from cetra_aml.evaluation.phase7 import (
    Phase7RunRequest,
    freeze_canonical_configuration,
    phase7_canonical_requests,
    phase7_development_requests,
    run_phase7_experiment,
    run_typology_held_out_stress,
)
from cetra_aml.evaluation.phase7_data import write_phase7_subgraph_artifacts
from cetra_aml.evaluation.phase8 import (
    PHASE8_METHODS,
    Phase8RunRequest,
    freeze_phase8_configurations,
    phase8_canonical_requests,
    phase8_development_requests,
    run_phase8_experiment,
    run_phase8_suite,
)
from cetra_aml.evaluation.phase8_scarcity import (
    freeze_phase8_scarcity_configurations,
    run_phase8_scarcity,
)
from cetra_aml.evaluation.phase8_synthesis import run_phase8_synthesis_realism
from cetra_aml.models.cetra_motif import PHASE7_MODELS
from cetra_aml.models.gnn import SUPPORTED_MODELS
from cetra_aml.models.temporal import TEMPORAL_MODELS
from cetra_aml.schema_validation import validate_record


def parser() -> argparse.ArgumentParser:
    """Build the registered model CLI parser."""
    value = argparse.ArgumentParser(prog="python -m cetra_aml.models")
    sub = value.add_subparsers(dest="command", required=True)
    list_parser = sub.add_parser("list")
    list_parser.add_argument(
        "--dataset",
        choices=(
            "amlsim",
            "elliptic",
            "elliptic_plus_plus",
            "elliptic2",
            "ethereum_fraud",
            "yelpchi",
            "amazon_fraud_graph",
        ),
    )
    for command in ("develop", "freeze", "test"):
        workflow = sub.add_parser(command)
        workflow.add_argument("--sprint", choices=("mda-b", "mda-c", "mda-d"), default="mda-b")
        workflow.add_argument(
            "--dataset",
            choices=("elliptic", "elliptic_plus_plus", "ethereum_fraud", "elliptic2"),
            required=True,
        )
        workflow.add_argument(
            "--model",
            choices=(*MDA_B_MODELS, "cetra_guard", *ETHEREUM_MODELS, *ELLIPTIC2_MODELS),
            required=True,
        )
        workflow.add_argument(
            "--split",
            choices=(
                "elliptic_stratified_random_v1",
                "elliptic_temporal_v1",
                "elliptic_plus_plus_stratified_random_v1",
                "elliptic_plus_plus_temporal_v1",
            ),
        )
        workflow.add_argument("--seed", type=int, default=42)
        workflow.add_argument("--graph-control", choices=("real", "none", "shuffled"))
        workflow.add_argument(
            "--context", choices=("core_only", "bounded_background"), default="core_only"
        )
        if command == "develop":
            workflow.add_argument(
                "--profile", choices=("smoke", "development"), default="development"
            )
    validate = sub.add_parser("validate")
    validate.add_argument("--sprint", choices=("mda-c", "mda-d"), required=True)
    train = sub.add_parser("train")
    train.add_argument("--dataset", choices=("amlsim",), default="amlsim")
    train.add_argument(
        "--model",
        choices=(*SUPPORTED_MODELS, *TEMPORAL_MODELS, *PHASE7_MODELS, *PHASE8_METHODS),
        required=True,
    )
    train.add_argument(
        "--split",
        choices=("amlsim_stratified_random_v1", "amlsim_temporal_v1"),
        required=True,
    )
    train.add_argument(
        "--profile", choices=("smoke", "development", "full", "canonical"), default="smoke"
    )
    train.add_argument("--seed", type=int, default=42)
    train.add_argument("--mode", choices=("development", "canonical"), default="development")
    suite = sub.add_parser("train-suite")
    suite.add_argument(
        "--profile", choices=("smoke", "development", "full", "canonical"), default="smoke"
    )
    suite.add_argument("--phase", choices=(5, 6, 7, 8), type=int, default=5)
    suite.add_argument("--mode", choices=("development", "canonical"), default="development")
    suite.add_argument("--sprint", choices=("mda-b",))
    suite.add_argument("--dataset", choices=("amlsim", "elliptic"), default="amlsim")
    pretrain = sub.add_parser("pretrain")
    pretrain.add_argument("--dataset", choices=("amlsim",), default="amlsim")
    pretrain.add_argument("--model", choices=("contrastive_temporal",), required=True)
    pretrain.add_argument(
        "--split",
        choices=("amlsim_stratified_random_v1", "amlsim_temporal_v1"),
        required=True,
    )
    pretrain.add_argument("--profile", choices=("smoke", "full"), default="smoke")
    pretrain.add_argument("--seed", type=int, default=42)
    artifacts = sub.add_parser("artifacts")
    artifacts.add_argument("--validate", action="store_true")
    build_subgraphs = sub.add_parser("build-subgraphs")
    build_subgraphs.add_argument("--dataset", choices=("amlsim",), default="amlsim")
    build_subgraphs.add_argument("--seed", type=int, default=42)
    freeze = sub.add_parser("freeze-phase7")
    freeze.add_argument("--trial-id")
    sub.add_parser("freeze-phase8")
    sub.add_parser("phase8-synthesis-realism")
    sub.add_parser("freeze-phase8-scarcity")
    sub.add_parser("phase8-scarcity")
    camouflage = sub.add_parser("evaluate-camouflage")
    camouflage.add_argument("--dataset", choices=("amlsim",), default="amlsim")
    camouflage.add_argument("--model", choices=("cetra_motif",), default="cetra_motif")
    camouflage.add_argument(
        "--split",
        choices=("amlsim_stratified_random_v1", "amlsim_temporal_v1"),
        required=True,
    )
    sub.add_parser("typology-stress")
    return value


def _registered_artifacts(root: Path, validate: bool) -> list[dict[str, object]]:
    records: list[dict[str, object]] = []
    paths = sorted((root / "experiments" / "registry").glob("phase5-*.json"))
    paths.extend(sorted((root / "experiments" / "registry").glob("phase6-full-*.json")))
    paths.extend(sorted((root / "experiments" / "registry").glob("phase6-smoke-*.json")))
    paths.extend(sorted((root / "experiments" / "registry").glob("phase7-*.json")))
    paths.extend(sorted((root / "experiments" / "registry").glob("phase8-*.json")))
    for path in paths:
        record = json.loads(path.read_text(encoding="utf-8"))
        if validate:
            validate_record(
                record,
                (
                    "phase8_experiment"
                    if str(record.get("experiment_id", "")).startswith("phase8-")
                    else (
                        "phase7_experiment"
                        if str(record.get("experiment_id", "")).startswith("phase7-")
                        else (
                            "phase6_experiment"
                            if str(record.get("experiment_id", "")).startswith("phase6-")
                            else "phase5_experiment"
                        )
                    )
                ),
            )
        records.append(
            {
                "experiment_id": record["experiment_id"],
                "model": record.get("model_name", record.get("method_name")),
                "split": record["split_id"],
                "profile": str(
                    record.get("profile", "full" if record["full_data_result"] else "smoke")
                ),
                "status": record["status"],
            }
        )
    return records


def main(argv: list[str] | None = None) -> int:
    """List models, train one/suite, or validate existing local manifests."""
    args = parser().parse_args(argv)
    try:
        if args.command == "list":
            if args.dataset and args.dataset != "amlsim":
                print(
                    json.dumps(
                        {
                            "dataset": args.dataset,
                            "models": list(MDA_B_MODELS),
                            "target_contract_preserved": True,
                        },
                        indent=2,
                    )
                )
                return 0
            print(
                json.dumps(
                    {
                        "models": list(
                            (*SUPPORTED_MODELS, *TEMPORAL_MODELS, *PHASE7_MODELS, *PHASE8_METHODS)
                        ),
                        "static_models": list(SUPPORTED_MODELS),
                        "temporal_models": list(TEMPORAL_MODELS),
                        "phase7_models": list(PHASE7_MODELS),
                        "phase8_methods": list(PHASE8_METHODS),
                    },
                    indent=2,
                )
            )
            return 0
        if args.command == "develop":
            if args.sprint == "mda-d":
                control = args.graph_control or "real"
                records = develop_mda_d(
                    MdaDRunRequest(args.dataset, args.model, control, args.context, args.seed)
                )
                print(
                    json.dumps(
                        {
                            "trials": [
                                {
                                    "trial_id": record["trial_id"],
                                    "validation_pr_auc": record["validation_metrics"][
                                        "illicit_pr_auc"
                                    ],
                                    "test_accessed": record["test_accessed"],
                                }
                                for record in records
                            ]
                        },
                        indent=2,
                    )
                )
                return 0
            if args.sprint == "mda-c":
                if args.dataset != "elliptic" or args.model != "cetra_guard":
                    raise ValueError("MDA-C development supports only elliptic/cetra_guard")
                record = run_mda_c(
                    profile=args.profile,
                    graph_control=args.graph_control,
                )
                print(
                    json.dumps(
                        {
                            "status": record["status"],
                            "controls": list(record["controls"]),
                            "maximum_timestep_used": record["maximum_timestep_used"],
                            "legacy_steps_42_49_usage": record["legacy_steps_42_49_usage"],
                        },
                        indent=2,
                    )
                )
                return 0
            if args.split is None:
                raise ValueError("MDA-B development requires --split")
            records = develop_mda_b(
                MdaBRunRequest(args.dataset, args.model, args.split, args.seed, args.profile)
            )
            print(
                json.dumps(
                    {
                        "trials": [
                            {
                                "trial_id": record["trial_id"],
                                "validation_pr_auc": record["validation_metrics"]["illicit_pr_auc"],
                                "test_accessed": record["test_accessed"],
                            }
                            for record in records
                        ]
                    },
                    indent=2,
                )
            )
            return 0
        if args.command == "freeze":
            if args.sprint == "mda-d":
                print(
                    json.dumps(
                        freeze_mda_d(
                            MdaDRunRequest(
                                args.dataset,
                                args.model,
                                args.graph_control or "real",
                                args.context,
                                args.seed,
                            )
                        ),
                        indent=2,
                    )
                )
                return 0
            if args.sprint == "mda-c":
                if args.dataset != "elliptic" or args.model != "cetra_guard":
                    raise ValueError("MDA-C freeze supports only elliptic/cetra_guard")
                record = run_mda_c(profile="development")
                path = write_mda_c_evidence(record)
                print(
                    json.dumps(
                        {
                            "status": record["status"],
                            "evidence": str(path),
                            "research_path_decision": record["research_path_decision"],
                        },
                        indent=2,
                    )
                )
                return 0
            if args.split is None:
                raise ValueError("MDA-B freeze requires --split")
            print(json.dumps(freeze_mda_b(args.dataset, args.model, args.split), indent=2))
            return 0
        if args.command == "test":
            if args.sprint == "mda-d":
                record = test_mda_d(
                    MdaDRunRequest(
                        args.dataset,
                        args.model,
                        args.graph_control or "real",
                        args.context,
                        args.seed,
                    )
                )
                print(json.dumps(record, indent=2))
                return 0
            if args.sprint == "mda-c":
                raise PermissionError("MDA-C does not expose the reused Elliptic legacy test")
            if args.split is None:
                raise ValueError("MDA-B test requires --split")
            record = test_mda_b(
                MdaBRunRequest(args.dataset, args.model, args.split, args.seed, "canonical")
            )
            print(
                json.dumps(
                    {
                        "experiment_id": record["experiment_id"],
                        "status": record["status"],
                        "metrics": record["metrics"],
                    },
                    indent=2,
                )
            )
            return 0
        if args.command == "validate":
            if args.sprint == "mda-d":
                print(json.dumps(mda_d_firewall_summary(), indent=2))
                return 0
            evidence = project_root() / "evaluation_registry/mda_c_evidence.json"
            if not evidence.exists():
                raise FileNotFoundError("MDA-C rolling evidence is not frozen")
            record = json.loads(evidence.read_text(encoding="utf-8"))
            validate_record(record, "mda_c_evidence")
            if record["maximum_timestep_used"] > 41:
                raise ValueError("MDA-C evidence crossed the development firewall")
            if set(record["controls"]) != {"real", "none", "shuffled"}:
                raise ValueError("MDA-C graph controls are incomplete")
            print(
                json.dumps(
                    {
                        "sprint": "mda-c",
                        "status": "PASS",
                        "evidence_present": True,
                        "maximum_timestep_used": record["maximum_timestep_used"],
                        "legacy_steps_42_49_usage": record["legacy_steps_42_49_usage"],
                        "research_path_decision": record["research_path_decision"],
                    },
                    indent=2,
                )
            )
            return 0
        if args.command == "artifacts":
            records = _registered_artifacts(project_root(), bool(args.validate))
            print(json.dumps({"count": len(records), "records": records}, indent=2))
            return 0
        if args.command == "build-subgraphs":
            print(json.dumps(write_phase7_subgraph_artifacts(seed=args.seed), indent=2))
            return 0
        if args.command == "freeze-phase7":
            print(
                json.dumps(
                    freeze_canonical_configuration(selected_trial_id=args.trial_id), indent=2
                )
            )
            return 0
        if args.command == "freeze-phase8":
            print(json.dumps(freeze_phase8_configurations(), indent=2, sort_keys=True))
            return 0
        if args.command == "phase8-synthesis-realism":
            print(json.dumps(run_phase8_synthesis_realism(), indent=2, sort_keys=True))
            return 0
        if args.command == "freeze-phase8-scarcity":
            print(json.dumps(freeze_phase8_scarcity_configurations(), indent=2, sort_keys=True))
            return 0
        if args.command == "phase8-scarcity":
            print(json.dumps(run_phase8_scarcity(), indent=2, sort_keys=True))
            return 0
        if args.command == "evaluate-camouflage":
            candidates = sorted(
                project_root().glob(
                    f"experiments/registry/phase7-canonical-full-cetra_motif-{args.split}-*.json"
                )
            )
            if not candidates:
                raise FileNotFoundError("canonical evaluation record is unavailable")
            record = json.loads(candidates[-1].read_text(encoding="utf-8"))
            print(json.dumps(record["robustness"], indent=2, sort_keys=True))
            return 0
        if args.command == "typology-stress":
            print(json.dumps(run_typology_held_out_stress(), indent=2, sort_keys=True))
            return 0
        if args.command == "pretrain":
            pretraining = run_pretraining_only(
                Phase6RunRequest(args.model, args.split, args.profile, args.seed)
            )
            print(json.dumps(pretraining, indent=2, sort_keys=True))
            return 0
        if args.command == "train":
            requests: list[
                GNNRunRequest | Phase6RunRequest | Phase7RunRequest | Phase8RunRequest
            ] = [
                (
                    Phase8RunRequest(
                        args.model,
                        args.split,
                        args.profile,
                        args.seed,
                        args.mode,
                        "configured",
                    )
                    if args.model in PHASE8_METHODS
                    else Phase7RunRequest(
                        args.model, args.split, args.profile, args.seed, args.mode, "full"
                    )
                    if args.model in PHASE7_MODELS
                    else (
                        Phase6RunRequest(args.model, args.split, args.profile, args.seed)
                        if args.model in TEMPORAL_MODELS
                        else GNNRunRequest(args.model, args.split, args.profile, args.seed)
                    )
                )
            ]
        else:
            if args.sprint == "mda-b":
                suite_profile = "canonical" if args.profile == "canonical" else "development"
                suite_results = run_mda_b_suite(
                    dataset_id=args.dataset,
                    profile=cast(Literal["development", "canonical"], suite_profile),
                )
                print(
                    json.dumps(
                        {
                            "sprint": "mda-b",
                            "dataset": args.dataset,
                            "result_count": len(suite_results),
                        },
                        indent=2,
                    )
                )
                return 0
            if args.phase == 8:
                phase8_requests = (
                    phase8_canonical_requests()
                    if args.mode == "canonical"
                    else phase8_development_requests(args.profile)
                )
                phase8_results = run_phase8_suite(phase8_requests)
                print(
                    json.dumps(
                        {
                            "results": [
                                {
                                    "experiment_id": result["experiment_id"],
                                    "method": result["method_name"],
                                    "split": result["split_id"],
                                    "test_illicit_pr_auc": (
                                        result["metrics"]["test"]["illicit_pr_auc"]
                                        if result["metrics"]["test"] is not None
                                        else None
                                    ),
                                    "status": result["status"],
                                }
                                for result in phase8_results
                            ]
                        },
                        indent=2,
                        sort_keys=True,
                    )
                )
                return 0
            if args.phase == 7:
                requests = (
                    list(phase7_canonical_requests())
                    if args.mode == "canonical"
                    else list(phase7_development_requests(args.profile))
                )
            elif args.phase == 6:
                requests = list(phase6_requests(args.profile))
            else:
                requests = list(phase5_requests(args.profile))
        results: list[dict[str, object]] = []
        for request in requests:
            result = (
                run_phase8_experiment(request)
                if isinstance(request, Phase8RunRequest)
                else (
                    run_phase7_experiment(request)
                    if isinstance(request, Phase7RunRequest)
                    else (
                        run_phase6_experiment(request)
                        if isinstance(request, Phase6RunRequest)
                        else run_phase5_experiment(request)
                    )
                )
            )
            results.append(
                {
                    "experiment_id": result["experiment_id"],
                    "model": result.get("model_name", result.get("method_name")),
                    "split": result["split_id"],
                    "full_data_result": result["full_data_result"],
                    "test_illicit_pr_auc": (
                        result["metrics"]["test"]["illicit_pr_auc"]
                        if result["metrics"].get("test") is not None
                        else None
                    ),
                    "status": result["status"],
                }
            )
        print(json.dumps({"results": results}, indent=2, sort_keys=True))
        return 0
    except (KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
        print(json.dumps({"status": "FAILED", "error": str(exc)}, indent=2), file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print(
            json.dumps(
                {"status": "ABORTED", "error": "interrupted; no success manifest was written"},
                indent=2,
            ),
            file=sys.stderr,
        )
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
