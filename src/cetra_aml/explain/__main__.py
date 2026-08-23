"""Command-line interface for Phase 9A explanation workflows."""

from __future__ import annotations

import argparse
import json

from cetra_aml.explain.phase9a import (
    develop_phase9a,
    freeze_phase9a,
    run_canonical_phase9a,
    smoke_phase9a,
)


def main() -> int:
    """Run development, freeze, canonical test, or a bounded smoke workflow."""
    parser = argparse.ArgumentParser(prog="python -m cetra_aml.explain")
    parser.add_argument("command", choices=("develop", "freeze", "run", "explain"))
    parser.add_argument("--phase", default="9a")
    parser.add_argument("--dataset", default="ethereum_fraud")
    parser.add_argument("--model", default="histogram_gradient_boosting")
    parser.add_argument("--method", default="tree_shap")
    parser.add_argument("--split", default="validation")
    parser.add_argument("--profile", default="canonical")
    args = parser.parse_args()
    if (
        args.phase.lower() != "9a"
        or args.dataset != "ethereum_fraud"
        or args.model != "histogram_gradient_boosting"
        or args.method != "tree_shap"
    ):
        parser.error("Phase 9A supports only the frozen Ethereum HGB with TreeSHAP")
    if args.command in {"develop", "explain"}:
        result = smoke_phase9a() if args.profile == "smoke" else develop_phase9a()
    elif args.command == "freeze":
        result = freeze_phase9a()
    else:
        if args.split != "test":
            parser.error("canonical run requires --split test")
        result = run_canonical_phase9a()
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
