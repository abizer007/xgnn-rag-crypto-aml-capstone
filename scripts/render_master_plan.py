"""Render or check the human-readable master plan from the YAML source of truth."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "planning/master_work_breakdown.yaml"
OUTPUT = ROOT / "docs/master_execution_plan.md"


def render(doc: dict[str, Any]) -> str:
    lines = [
        "# CETRA-AML Master Execution Plan",
        "",
        "> Generated from `planning/master_work_breakdown.yaml`; do not edit manually.",
        "",
        "This ledger covers all 200 canonical tasks across 24 phases. Status and artifact evidence are machine-validated.",
        "",
    ]
    tasks = doc["tasks"]
    for phase in range(1, 25):
        phase_tasks = [task for task in tasks if task["phase"] == phase]
        lines.extend([f"## Phase {phase}", ""])
        for task in phase_tasks:
            lines.extend(
                [
                    f"### {task['id']} — {task['canonical_title']}",
                    "",
                    f"- Canonical number: {task['canonical_number']}",
                    f"- Category: {task['category']}",
                    f"- Status: {task['status']}",
                    f"- Owner role: {task['owner_role']}",
                    f"- Dependencies: {', '.join(task['dependencies']) or 'none'}",
                    f"- Datasets: {', '.join(task['datasets']) or 'none declared'}",
                    f"- Metrics: {', '.join(task['evaluation_metrics']) or 'none declared'}",
                    f"- Expected output: {'; '.join(task['expected_outputs'])}",
                    f"- Acceptance: {'; '.join(task['acceptance_criteria'])}",
                    f"- Artifact evidence: {', '.join(task['artifacts']) or 'not yet applicable'}",
                    "",
                ]
            )
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    doc = yaml.safe_load(LEDGER.read_text(encoding="utf-8"))
    expected = render(doc)
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != expected:
            print(
                "generated master documentation is stale; run scripts/render_master_plan.py",
                file=sys.stderr,
            )
            return 1
        print("Generated master documentation matches the YAML ledger.")
        return 0
    OUTPUT.write_text(expected, encoding="utf-8", newline="\n")
    print(f"Rendered {len(doc['tasks'])} tasks to {OUTPUT.relative_to(ROOT)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
