"""Validate and launch the loopback-only Phase20 investigator console."""

from __future__ import annotations

import argparse
import http.client
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from cetra_aml.dashboard.fixtures import fixture_package
from cetra_aml.dashboard.loader import load_cases
from cetra_aml.dashboard.view_models import build_view
from cetra_aml.knowledge.provenance import ROOT


def main() -> int:
    """No server is started by validation or ordinary tests."""
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--fixture", action="store_true")
    mode.add_argument("--real-local", action="store_true")
    parser.add_argument("--validate", "--validate-only", action="store_true", dest="validate")
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument(
        "--serve",
        action="store_true",
        help="Explicitly launch the local console (also the default unless --validate).",
    )
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--port", type=int, default=8501)
    parser.add_argument("--data-root", type=Path)
    args = parser.parse_args()
    if args.fixture:
        packages = [fixture_package(d) for d in ("ethereum", "elliptic2", "amlsim")]
    else:
        packages = [json.loads(p) for p in load_cases(ROOT, args.data_root).packages]
    for package in packages:
        build_view(package)
    print(
        json.dumps(
            {"status": "PACKAGES_VALIDATED", "cases": len(packages), "fixture_only": args.fixture}
        )
    )
    if args.validate:
        return 0
    for dependency in ("streamlit", "plotly"):
        if importlib.util.find_spec(dependency) is None:
            print("DASHBOARD_DEPENDENCY_UNAVAILABLE:" + dependency)
            return 2
    environment = os.environ.copy()
    environment["CETRA_DASHBOARD_FIXTURE"] = "1" if args.fixture else "0"
    environment["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
    if args.data_root:
        environment["CETRA_DASHBOARD_DATA_ROOT"] = str(args.data_root.resolve())
    command = [
        sys.executable,
        "-c",
        f"from cetra_aml.dashboard.runtime import run_server; run_server(smoke={args.smoke!r})",
        "run",
        str(ROOT / "dashboard/streamlit_app.py"),
        "--server.address=127.0.0.1",
        f"--server.port={args.port}",
        "--server.headless=true",
        "--browser.gatherUsageStats=false",
        "--server.fileWatcherType=none",
    ]
    print(f"Local console: http://127.0.0.1:{args.port}", flush=True)
    if args.smoke:
        # Refuse an occupied port so a different server cannot satisfy our probe.
        import socket

        with socket.socket() as candidate:
            candidate.bind(("127.0.0.1", args.port))
        started = time.perf_counter()
        process = subprocess.Popen(
            command,
            cwd=ROOT,
            env=environment,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        healthy = False
        startup = None
        forced = False
        try:
            while time.perf_counter() - started < 45 and process.poll() is None:
                connection = http.client.HTTPConnection("127.0.0.1", args.port, timeout=1)
                try:
                    connection.request("GET", "/_stcore/health")
                    response = connection.getresponse()
                    healthy = response.status == 200 and response.read() == b"ok"
                    if healthy:
                        startup = time.perf_counter() - started
                        break
                except OSError:
                    pass
                finally:
                    connection.close()
                time.sleep(0.1)
        finally:
            try:
                output, _ = process.communicate(input="q", timeout=10)
            except subprocess.TimeoutExpired:
                forced = True
                process.kill()
                output, _ = process.communicate(timeout=10)
        remote_attempt = "DASHBOARD_REMOTE_NETWORK_BLOCKED" in output
        print(
            json.dumps(
                {
                    "status": "LOCAL_SERVER_SMOKE_PASSED"
                    if healthy and not forced and not remote_attempt
                    else "LOCAL_SERVER_SMOKE_FAILED",
                    "fixture_only": args.fixture,
                    "startup_seconds": startup,
                    "health_probe": healthy,
                    "server_address": "127.0.0.1",
                    "port": args.port,
                    "shutdown": "TERMINATED_AND_REAPED" if not forced else "KILLED_AND_REAPED",
                    "process_running": process.poll() is None,
                    "remote_network_attempt_detected": remote_attempt,
                    "server_output": output,
                }
            )
        )
        return 0 if healthy and not forced and not remote_attempt else 1
    return subprocess.run(
        command,
        cwd=ROOT,
        env=environment,
        check=False,
    ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
