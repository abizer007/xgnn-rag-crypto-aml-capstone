"""Generate deterministic local dataset-role documentation."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data_registry/dataset_roles.yaml"
OUTPUT = ROOT / "docs/dataset_catalog.md"


def render(document: dict[str, Any]) -> str:
    lines = [
        "# Local Dataset Catalog",
        "",
        "> Generated from `data_registry/dataset_roles.yaml`; do not edit manually.",
        "",
        "Local availability does not imply completed integration or permission for redistribution.",
        "",
        "| Identifier | Local folder | Role | Status | Source |",
        "|---|---|---|---|---|",
    ]
    for record in document["roles"]:
        urls = "<br>".join(
            f"[source {index}]({url})" for index, url in enumerate(record["source_urls"], 1)
        )
        folder = record["local_folder"] or "not present"
        lines.append(
            f"| `{record['canonical_identifier']}` | `{folder}` | {record['research_role']} | "
            f"`{record['integration_status']}` | {urls or 'UNAVAILABLE'} |"
        )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    document = yaml.safe_load(SOURCE.read_text(encoding="utf-8"))
    expected = render(document)
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != expected:
            print("dataset catalog is stale", file=sys.stderr)
            return 1
        print("Generated dataset catalog matches the role registry.")
        return 0
    OUTPUT.write_text(expected, encoding="utf-8", newline="\n")
    print(f"Rendered {len(document['roles'])} dataset roles to docs/dataset_catalog.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
