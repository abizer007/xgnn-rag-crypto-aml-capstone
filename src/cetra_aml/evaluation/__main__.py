"""Command-line interface for registered Phase 4 non-GNN baselines."""

from __future__ import annotations

import argparse
import json
import sys

from cetra_aml.evaluation.phase4 import RunRequest, run_experiment, suite_requests


def parser() -> argparse.ArgumentParser:
    """Build the Phase 4 CLI parser."""
    value = argparse.ArgumentParser(prog="python -m cetra_aml.evaluation")
    sub = value.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run")
    run.add_argument("--profile", choices=("smoke", "development", "full"), required=True)
    run.add_argument("--model", required=True)
    run.add_argument("--feature-view", choices=tuple(f"F{i}" for i in range(8)), required=True)
    run.add_argument("--split", choices=("stratified_random", "temporal"), required=True)
    run.add_argument("--seed", type=int, default=42)
    suite = sub.add_parser("run-suite")
    suite.add_argument("--profile", choices=("smoke", "development", "full"), required=True)
    return value


def main(argv: list[str] | None = None) -> int:
    """Run one experiment or the bounded registered suite."""
    args = parser().parse_args(argv)
    try:
        if args.command == "run":
            result = run_experiment(
                RunRequest(args.model, args.feature_view, args.split, args.profile, args.seed)
            )
            print(json.dumps(result, indent=2, sort_keys=True))
            return 0
        results = []
        for request in suite_requests(args.profile):
            result = run_experiment(request)
            results.append(
                {
                    "experiment_id": result["experiment_id"],
                    "model": result["model"],
                    "feature_view": request.feature_view_id,
                    "split": request.split_id,
                    "test_illicit_pr_auc": result["metrics"]["test"]["illicit_pr_auc"],
                    "status": result["failure_status"],
                }
            )
        print(json.dumps({"profile": args.profile, "results": results}, indent=2, sort_keys=True))
        return 0
    except (KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
        print(json.dumps({"status": "FAILED", "error": str(exc)}, indent=2), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
