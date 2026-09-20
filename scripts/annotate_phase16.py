"""Offline, one-item-at-a-time annotation for two independent humans."""

import argparse

from cetra_aml.knowledge.human_annotation import annotate

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--annotator", choices=["ANN_A", "ANN_B"])
    parser.add_argument("--adjudicate", action="store_true")
    parser.add_argument("--status", action="store_true")
    args = parser.parse_args()
    if not args.annotator and not args.adjudicate:
        parser.error("choose --annotator or --adjudicate")
    annotate("ADJUDICATOR" if args.adjudicate else args.annotator, status_only=args.status)
