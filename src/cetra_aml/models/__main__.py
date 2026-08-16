"""Command-line interface for registered static and temporal graph models."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from cetra_aml.data.local import project_root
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
from cetra_aml.models.cetra_motif import PHASE7_MODELS
from cetra_aml.models.gnn import SUPPORTED_MODELS
from cetra_aml.models.temporal import TEMPORAL_MODELS
from cetra_aml.schema_validation import validate_record


def parser() -> argparse.ArgumentParser:
    """Build the registered model CLI parser."""
    value = argparse.ArgumentParser(prog="python -m cetra_aml.models")
    sub = value.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    train = sub.add_parser("train")
    train.add_argument("--dataset", choices=("amlsim",), default="amlsim")
    train.add_argument(
        "--model", choices=(*SUPPORTED_MODELS, *TEMPORAL_MODELS, *PHASE7_MODELS), required=True
    )
    train.add_argument(
        "--split",
        choices=("amlsim_stratified_random_v1", "amlsim_temporal_v1"),
        required=True,
    )
    train.add_argument("--profile", choices=("smoke", "development", "full"), default="smoke")
    train.add_argument("--seed", type=int, default=42)
    train.add_argument("--mode", choices=("development", "canonical"), default="development")
    suite = sub.add_parser("train-suite")
    suite.add_argument("--profile", choices=("smoke", "development", "full"), default="smoke")
    suite.add_argument("--phase", choices=(5, 6, 7), type=int, default=5)
    suite.add_argument("--mode", choices=("development", "canonical"), default="development")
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
    for path in paths:
        record = json.loads(path.read_text(encoding="utf-8"))
        if validate:
            validate_record(
                record,
                (
                    "phase7_experiment"
                    if str(record.get("experiment_id", "")).startswith("phase7-")
                    else (
                        "phase6_experiment"
                        if str(record.get("experiment_id", "")).startswith("phase6-")
                        else "phase5_experiment"
                    )
                ),
            )
        records.append(
            {
                "experiment_id": record["experiment_id"],
                "model": record["model_name"],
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
            print(
                json.dumps(
                    {
                        "models": list((*SUPPORTED_MODELS, *TEMPORAL_MODELS, *PHASE7_MODELS)),
                        "static_models": list(SUPPORTED_MODELS),
                        "temporal_models": list(TEMPORAL_MODELS),
                        "phase7_models": list(PHASE7_MODELS),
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
            requests: list[GNNRunRequest | Phase6RunRequest | Phase7RunRequest] = [
                (
                    Phase7RunRequest(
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
                run_phase7_experiment(request)
                if isinstance(request, Phase7RunRequest)
                else (
                    run_phase6_experiment(request)
                    if isinstance(request, Phase6RunRequest)
                    else run_phase5_experiment(request)
                )
            )
            results.append(
                {
                    "experiment_id": result["experiment_id"],
                    "model": result["model_name"],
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
