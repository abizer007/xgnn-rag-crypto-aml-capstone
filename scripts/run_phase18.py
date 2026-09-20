"""Run deterministic Phase18 engineering; no network or model execution."""

import argparse
import json
from pathlib import Path

from cetra_aml.knowledge.provenance import ROOT, freeze_json, read
from cetra_aml.knowledge.report_run import (
    RESULTS,
    activity,
    audit,
    evaluate_bound_report,
    evaluate_phase17_run,
)


def main() -> None:
    """Dispatch explicitly selected offline work and record its actual outcome."""
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    for name in ("audit", "run-fixtures", "build-blinded-fixtures", "test-regeneration", "report"):
        modes.add_argument("--" + name, action="store_true")
    modes.add_argument(
        "--evaluate-report", type=Path, help="JSON bundle containing report and context"
    )
    modes.add_argument("--evaluate-phase17-run")
    args = parser.parse_args()

    def operation() -> dict:
        if args.audit:
            return audit()
        if args.evaluate_report:
            return evaluate_bound_report(read(args.evaluate_report))
        if args.evaluate_phase17_run:
            return evaluate_phase17_run(args.evaluate_phase17_run)
        if args.report:
            from cetra_aml.knowledge.report_validation import validate

            return validate()
        from cetra_aml.knowledge.report_evaluation_fixtures import run_evaluation_fixtures

        evaluation = run_evaluation_fixtures()
        if args.build_blinded_fixtures or args.test_regeneration:
            return evaluation
        from cetra_aml.knowledge.report_fixtures import run_fixtures

        result = {
            "scope": "SYNTHETIC_TEST_ONLY",
            "safety": run_fixtures(),
            "evaluation": evaluation,
        }
        freeze_json(ROOT / RESULTS, result)
        return {
            "scope": result["scope"],
            "fixture_count": result["safety"]["fixture_count"],
            "passed": result["safety"]["passed"],
            "failed": result["safety"]["failed"],
            "artifact": RESULTS,
            "real_model_calls": 0,
        }

    print(json.dumps(activity(next(k for k, v in vars(args).items() if v), operation), indent=2))


if __name__ == "__main__":
    main()
