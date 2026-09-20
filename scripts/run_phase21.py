"""Run independently restartable Phase21 lanes without upstream registry mutations."""

import argparse

from cetra_aml.evaluation.phase21.audit import audit
from cetra_aml.evaluation.phase21.contracts import protocol
from cetra_aml.evaluation.phase21.lanes import historical_lanes, robustness, statistical
from cetra_aml.evaluation.phase21.predictive import replay
from cetra_aml.evaluation.phase21.seeds import five_seed


def main() -> None:
    """Execute one explicit lane; existing successful cells are always reused."""
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    for mode in (
        "audit",
        "predictive",
        "temporal",
        "rolling",
        "inductive",
        "typology",
        "cross-dataset",
        "cross-chain",
        "explanations",
        "operational",
        "robustness",
        "governance",
        "five-seed",
        "bootstrap",
        "statistics",
        "report",
    ):
        group.add_argument("--" + mode, action="store_true")
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Explicit acknowledgement; safe reuse is always enabled",
    )
    args = parser.parse_args()
    if args.audit:
        print(audit()["fingerprint"])
        return
    p = protocol()
    if args.predictive:
        replay(p)
    elif args.five_seed:
        five_seed(p)
    elif args.bootstrap or args.statistics:
        statistical(p)
    elif args.robustness:
        robustness(p)
    elif args.report:
        from cetra_aml.evaluation.phase21.reporting import report

        report(p)
    else:
        historical_lanes(p)


if __name__ == "__main__":
    main()
