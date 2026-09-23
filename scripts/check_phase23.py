"""Execute authorized verification commands with append-only exact receipts."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    """Run one explicit check and preserve its exact result, including failures."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--classification", default="ACTUAL_RESULT")
    parser.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.args
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        parser.error("a verification command is required")
    if command[0] == "python":
        command[0] = sys.executable
    started = dt.datetime.now(dt.UTC).isoformat()
    begin = time.perf_counter()
    result = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    duration = time.perf_counter() - begin
    path = ROOT / "evaluation_registry/phase23_verification.json"
    receipt = (
        json.loads(path.read_text())
        if path.exists()
        else {"schema_version": "1.0.0", "commands": []}
    )
    display = (
        [".\\.venv\\Scripts\\python.exe", *command[1:]] if command[0] == sys.executable else command
    )
    receipt["commands"].append(
        {
            "command": subprocess.list2cmdline(display),
            "started_at": started,
            "duration_seconds": duration,
            "exit_code": result.returncode,
            "classification": args.classification,
            "output": result.stdout + result.stderr,
        }
    )
    path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(result.stdout + result.stderr, end="")
    print(f"Receipt: exit={result.returncode}, seconds={duration:.3f}")
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
