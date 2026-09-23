"""Generate publication assets from frozen registries without scientific execution."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from cetra_aml.publication.contracts import ROOT, canonical
from cetra_aml.publication.generation import generate
from cetra_aml.publication.validation import file_manifest, validate


def main() -> int:
    """Run a publication build or read-only integrity check."""
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in [
        "audit",
        "tables",
        "figures",
        "failure-catalogue",
        "model-cards",
        "dataset-cards",
        "corpus-card",
        "responsible-use",
        "reproducibility",
        "all",
        "generate-publication-artifacts",
        "check",
        "inventory",
    ]:
        parser.add_argument("--" + flag, action="store_true")
    parser.add_argument("--output-root", type=Path)
    args = parser.parse_args()
    if args.inventory:
        path = ROOT / "evaluation_registry/phase23_file_manifest.json"
        path.write_text(canonical(file_manifest()), encoding="utf-8", newline="\n")
        return 0
    if args.check or args.audit:
        result = validate()
        print(json.dumps(result, indent=2))
        return int(result["status"] != "PASS")
    # All component modes refresh the complete dependency closure and inventories.
    # No mode can leave provenance/cards stale relative to regenerated tables.
    print(json.dumps(generate(destination=args.output_root), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
