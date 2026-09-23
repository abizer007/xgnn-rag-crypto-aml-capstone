"""Execute only frozen Phase22 lanes; never modify upstream evidence."""

import argparse

from cetra_aml.evaluation.phase22.contracts import protocol
from cetra_aml.evaluation.phase22.registry import freeze


def main() -> None:
    """Dispatch a resumable lane without starting any later phase."""
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group(required=True)
    for mode in [
        "audit",
        "freeze-protocol",
        "train",
        "statistics",
        "report",
        "retrieval-ablations",
    ] + [f"p{i}" for i in range(169, 186)]:
        modes.add_argument("--" + mode, action="store_true")
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if args.audit or args.freeze_protocol:
        print(freeze()["fingerprint"])
        return
    p = protocol()
    if args.train:
        from cetra_aml.evaluation.phase22.execution import execute

        execute(p)
    elif any(getattr(args, f"p{i}") for i in (169, 170, 171, 173, 174, 175)):
        from cetra_aml.evaluation.phase22.execution import execute

        execute(p, tasks=[f"P{i}" for i in range(169, 186) if getattr(args, f"p{i}")])
    elif args.p179 or args.p185:
        from cetra_aml.evaluation.phase22.operational import calibration, systems

        (calibration if args.p179 else systems)(p)
    else:
        from cetra_aml.evaluation.phase22.reporting import report

        report(p)


if __name__ == "__main__":
    main()
