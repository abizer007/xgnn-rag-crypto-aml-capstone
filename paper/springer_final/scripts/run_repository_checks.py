"""Run the required offline repository gates and retain every actual exit code."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "paper/springer_final/audits"


def main() -> None:
    """Run formatting, lint, strict typing, validators, smoke and the full suite."""
    commands = [
        ["-m", "ruff", "format", "--check", "."],
        ["-m", "ruff", "check", "."],
        ["-m", "mypy", "src"],
        ["scripts/validate_dataset_registry.py"],
        ["scripts/validate_dataset_cards.py"],
        ["scripts/validate_evidence_matrix.py"],
        ["scripts/validate_master_plan.py"],
        ["scripts/render_master_plan.py", "--check"],
        ["-m", "pytest", "tests/test_smoke_graph.py", "-q"],
        ["scripts/verify_phase25h_post_assessment.py", "--no-write"],
        ["-m", "pytest", "-q", "tests", "paper/springer_final/tests"],
    ]
    records = []
    for i, arguments in enumerate(commands, 1):
        result = subprocess.run(
            [sys.executable, *arguments],
            cwd=ROOT,
            text=True,
            capture_output=True,
            errors="replace",
            check=False,
        )
        log = OUT / f"gate_{i:02d}.log"
        log.write_text(result.stdout + "\n" + result.stderr, encoding="utf-8")
        records.append(
            {
                "command": [".venv/Scripts/python.exe", *arguments],
                "exit_code": result.returncode,
                "log": log.relative_to(ROOT).as_posix(),
                "output": (result.stdout + result.stderr).strip(),
            }
        )
        print(f"Gate{i:02d} exit={result.returncode}: {' '.join(arguments)}", flush=True)
    doc = {
        "schema_version": "1.0.0",
        "status": "PASS" if all(r["exit_code"] == 0 for r in records) else "FAIL",
        "checks": records,
    }
    (OUT / "repository_gates.json").write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": doc["status"], "gate_count": len(records)}), flush=True)


if __name__ == "__main__":
    main()
