"""Prepare or execute bounded Phase 17 engineering without Phase 16 judgment access."""

import argparse
import json
from pathlib import Path

from cetra_aml.knowledge.grounded_run import ROOT, RUN_ID, activity, prepare, run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--prepare", action="store_true")
    modes.add_argument("--local", action="store_true")
    modes.add_argument("--replay-selected-retriever", action="store_true")
    parser.add_argument("--retrieval-bundle", type=Path)
    parser.add_argument("--run-id", default=RUN_ID)
    args = parser.parse_args()
    if args.replay_selected_retriever and (not args.retrieval_bundle or args.run_id == RUN_ID):
        parser.error("Replay requires --retrieval-bundle and a new --run-id")
    result = activity(
        ROOT,
        "prepare" if args.prepare else "local_generation",
        lambda: (
            prepare()
            if args.prepare
            else run(
                selected_bundle=args.retrieval_bundle if args.replay_selected_retriever else None,
                run_id=args.run_id,
            )
        ),
    )
    print(json.dumps(result, indent=2))
