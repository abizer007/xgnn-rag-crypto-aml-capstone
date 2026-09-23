"""Actual offline clean-environment attempt over a hash-verified worktree overlay."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from .contracts import read, safe_path, sha


def verify_manifest(root: Path, bindings: dict[str, str], *, package: bool = True) -> list[str]:
    """Resolve every included file and reject missing, unsafe, or mismatched content."""
    errors = []
    for name, checksum in bindings.items():
        try:
            path = safe_path(root, name, package=package)
            if not path.is_file() or sha(path) != checksum:
                errors.append(f"manifest hash mismatch: {name}")
        except ValueError as exc:
            errors.append(str(exc))
    return errors


def audit(root: Path) -> dict[str, Any]:
    """Create a separate venv, attempt no-index installation, and preserve receipts."""
    manifest = read(root, "reproducibility/MANIFEST.json")
    bindings = {}
    for key in ("code_hashes", "files", "source_hashes", "publication_hashes"):
        bindings.update(manifest[key])
    # Explicit public dependency closure required by the frozen generator/checker.
    supplemental = [
        "src/cetra_aml/__init__.py",
        "pyproject.toml",
        "README.md",
        "planning/master_work_breakdown.yaml",
        "publication_registry/phase23_publication_manifest.yaml",
        "publication_registry/claim_map.yaml",
        "evaluation_registry/phase23_file_manifest.json",
        "evaluation_registry/phase23_firewall.yaml",
        "evaluation_registry/phase23_evidence.json",
        "docs/responsible_use.md",
    ]
    baseline = read(root, "publication_registry/phase23_baseline.json")
    supplemental += list(baseline["protected_sources"])
    for name in supplemental:
        safe_path(root, name, package=True)
        bindings[name] = sha(root / name)
    critical = verify_manifest(root, bindings)
    snapshot = Path(tempfile.mkdtemp(prefix="cetra_aml_phase24_repro_"))
    for name in bindings:
        destination = safe_path(snapshot, name, package=True)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(safe_path(root, name, package=True), destination)
    critical += verify_manifest(snapshot, bindings)
    receipts = []
    environment = dict(os.environ)
    environment.update(
        PIP_NO_INDEX="1",
        PIP_DISABLE_PIP_VERSION_CHECK="1",
        PYTHONNOUSERSITE="1",
        PYTHONPATH=str(snapshot / "src"),
    )

    def run(command: list[str]) -> int:
        started = time.monotonic()
        try:
            process = subprocess.run(
                command,
                cwd=snapshot,
                env=environment,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=180,
                check=False,
            )
            code, output = process.returncode, process.stdout + process.stderr
        except (OSError, subprocess.TimeoutExpired) as exc:
            code, output = 127, str(exc)
        receipts.append(
            {
                "command": command,
                "exit_code": code,
                "duration_seconds": time.monotonic() - started,
                "output": output,
            }
        )
        return code

    launcher = shutil.which("py")
    python311 = False
    for version in ("3.11", "3.12"):
        code = run([launcher or "py", "-" + version, "--version"])
        if version == "3.11" and code == 0:
            python311 = True
    interpreter = (
        [launcher or "py", "-3.11"]
        if python311
        else [getattr(sys, "_base_executable", sys.executable)]
    )
    created = run([*interpreter, "-m", "venv", str(snapshot / "clean-env")]) == 0
    python = snapshot / "clean-env" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    versions = {
        p["name"].lower(): p["version"]
        for p in read(root, "reproducibility/environments.json")["scientific_packages"]
    }
    dependencies = [
        f"{name}=={versions[name.lower()]}" for name in ("PyYAML", "Pillow", "jsonschema")
    ]
    installation = (
        run([str(python), "-m", "pip", "install", "--no-index", *dependencies]) if created else 127
    )
    targets = [
        [str(python), "-c", "import cetra_aml.publication.generation"],
        *[
            [str(python), "scripts/" + script, *flags]
            for script, flags in [
                ("run_phase23.py", ["--all"]),
                ("run_phase23.py", ["--check"]),
                ("validate_phase23.py", []),
                ("validate_reproducibility.py", []),
            ]
        ],
    ]
    if installation == 0:
        for command in targets:
            run(command)
    else:
        # An actual isolated import makes the dependency block independently observable.
        run(targets[0])
    parity = verify_manifest(snapshot, manifest["publication_hashes"])
    status = (
        "CLEAN_REPRODUCTION_BLOCKED_OFFLINE_DEPENDENCY"
        if installation
        else "CLEAN_PUBLICATION_REPRODUCTION_VERIFIED"
    )
    if installation == 0 and any(r["exit_code"] for r in receipts[-len(targets) :]):
        status = "CLEAN_REPRODUCTION_FAILURE"
    if parity or critical:
        status = "CLEAN_REPRODUCTION_HASH_MISMATCH"
    return {
        "schema_version": "1.0.0",
        "status": status,
        "fresh_environment": created,
        "system_site_packages": False,
        "network_used": False,
        "python_contract": "3.11",
        "runtime": sys.version,
        "python_311_status": "AVAILABLE"
        if python311
        else "PYTHON_3_11_CONTRACT_NOT_RUNTIME_VERIFIED",
        "dependency_outcome": "CLEAN_ENV_DEPENDENCY_FETCH_REQUIRED"
        if installation
        else "INSTALLED_OFFLINE",
        "snapshot_path": str(snapshot),
        "snapshot_file_count": len(bindings),
        "snapshot_bindings": bindings,
        "worktree_overlay_head": manifest["head"],
        "git_head_complete": False,
        "copied_hash_parity": not parity,
        "regenerated_hash_parity": None if installation else not parity,
        "private_input_status": "PRIVATE_INPUTS_REQUIRED_NOT_COPIED",
        "receipts": receipts,
        "unexecuted_targets": targets[1:] if installation else [],
        "critical_findings": critical + parity,
        "limitations": [
            "Snapshot-copy parity is not regenerated-output parity",
            "Existing scientific venv was never represented as clean",
            "No scientific retraining or private input copying",
        ],
    }
