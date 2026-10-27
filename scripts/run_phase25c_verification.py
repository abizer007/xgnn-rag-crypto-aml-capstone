from __future__ import annotations

import json
import subprocess
import time
from datetime import UTC, datetime
from typing import Any

from cetra_aml.data.local import atomic_write_text, project_root

COMMANDS: tuple[tuple[str, ...], ...] = (
    (".venv/Scripts/python.exe", "-m", "ruff", "format", "--check", "src", "tests", "scripts"),
    (".venv/Scripts/python.exe", "-m", "ruff", "check", "src", "tests", "scripts"),
    (".venv/Scripts/python.exe", "-m", "mypy", "src"),
    (".venv/Scripts/python.exe", "-m", "pytest"),
    (".venv/Scripts/python.exe", "scripts/validate_master_plan.py"),
    (".venv/Scripts/python.exe", "scripts/render_master_plan.py", "--check"),
    (".venv/Scripts/python.exe", "scripts/validate_dataset_registry.py"),
    (".venv/Scripts/python.exe", "scripts/validate_evidence_matrix.py"),
    (".venv/Scripts/python.exe", "-m", "pytest", "tests/test_smoke_graph.py", "-q"),
    (".venv/Scripts/python.exe", "scripts/validate_phase25a.py", "--real-local"),
    (
        ".venv/Scripts/python.exe",
        "scripts/validate_phase25b.py",
        "--real-local",
        "--require-complete",
    ),
    (".venv/Scripts/python.exe", "scripts/validate_phase25c.py", "--require-complete"),
)


def _display(command: tuple[str, ...]) -> str:
    return " ".join(command)


def main() -> int:
    """Run and record the complete Phase 25C offline acceptance gate."""
    root = project_root()
    output_path = root / "evaluation_registry/phase25c/verification.json"
    started = datetime.now(tz=UTC)
    rows: list[dict[str, Any]] = []
    for command in COMMANDS:
        command_started = time.perf_counter()
        process = subprocess.run(
            command,
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
        )
        combined = process.stdout
        if process.stderr:
            combined = f"{combined}\nSTDERR:\n{process.stderr}" if combined else process.stderr
        rows.append(
            {
                "command": _display(command),
                "exit_code": process.returncode,
                "seconds": time.perf_counter() - command_started,
                "output": combined,
            }
        )
        interim = {
            "schema_version": "1.0.0",
            "phase": "PHASE_25C",
            "status": "RUNNING",
            "started_at": started.isoformat(),
            "commands": rows,
        }
        atomic_write_text(output_path, json.dumps(interim, indent=2, sort_keys=True) + "\n")
    passed = all(row["exit_code"] == 0 for row in rows)
    finished = datetime.now(tz=UTC)
    result = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25C",
        "status": "PASS" if passed else "FAIL",
        "started_at": started.isoformat(),
        "finished_at": finished.isoformat(),
        "elapsed_seconds": (finished - started).total_seconds(),
        "commands": rows,
        "passed_count": sum(row["exit_code"] == 0 for row in rows),
        "command_count": len(rows),
    }
    atomic_write_text(output_path, json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "status": result["status"],
                "passed_count": result["passed_count"],
                "command_count": result["command_count"],
                "elapsed_seconds": result["elapsed_seconds"],
            },
            sort_keys=True,
        )
    )
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
