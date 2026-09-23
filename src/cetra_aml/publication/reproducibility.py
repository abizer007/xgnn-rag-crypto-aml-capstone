"""Portable, metadata-only reproducibility requirements; no data copying."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .contracts import Sources, canonical


def requirements(s: Sources) -> list[dict[str, Any]]:
    """Discover only explicit hash/path bindings in loaded evidence metadata."""
    found: dict[str, dict[str, Any]] = {}

    def walk(value: Any, source: str) -> None:
        if isinstance(value, dict):
            path, checksum = value.get("path"), value.get("sha256")
            if isinstance(path, str) and isinstance(checksum, str):
                path = path.replace("\\", "/")
                if path.startswith(("artifacts/", "data/")) and "phase16" not in path.lower():
                    found[path] = {
                        "path": path,
                        "sha256": checksum,
                        "source_phase_registry": source,
                        "level": "REPRODUCIBLE_WITH_PRIVATE_LOCAL_ARTIFACTS",
                        "reconstructable": "Requires lawful source data and frozen upstream configuration; no bitwise CUDA guarantee",
                    }
            for key, child in value.items():
                if key not in {"id_mapping", "identifier_mapping"}:
                    walk(child, source)
        elif isinstance(value, list):
            for child in value:
                walk(child, source)

    for path, data in sorted(s.cache.items()):
        if path.startswith("evaluation_registry/"):
            walk(data, path)
    return [found[k] for k in sorted(found)]


def package(s: Sources) -> dict[str, str]:
    """Create a metadata allowlist, environment snapshot and non-executing recipes."""
    baseline = s.read("publication_registry/phase23_baseline.json")
    dashboard = s.read("evaluation_registry/phase20_dashboard_environment.json")
    environment = {
        "scientific_python": baseline["python"],
        "scientific_packages": baseline["packages"],
        "dashboard_python": dashboard["python"],
        "dashboard_packages": dashboard["packages"],
        "target_python": "3.11",
        "runtime_caveat": "Observed scientific/dashboard runtime is Python 3.12; Python 3.11 verification not performed",
        "hardware": s.read("evaluation_registry/mda_e_evidence.json")["environment"],
        "cuda": "seed-controlled but not bitwise guaranteed; historical CPU seed42 versus later CUDA; CuBLAS warnings recorded upstream",
    }
    files = {
        "README.md": "# Reproducibility package\n\nMetadata-only worktree reproduction contract. PRIVATE_INPUTS_REQUIRED for historical experiments. Publication artifacts regenerate from repository registries without training, inference, downloads or private annotations.\n\nThe base commit is recorded in MANIFEST.json. Phase21/22/23 work is intentionally uncommitted: Git HEAD alone does not contain the current project. Preserve the reviewed worktree overlay and match its file hashes. A clean clone of the base commit alone cannot reproduce this state. No clean-environment reproduction audit was performed (Phase24).\n\nSee [commands](COMMANDS.md), [environments](ENVIRONMENTS.md), [data](DATA_REQUIREMENTS.md), [private artifacts](ARTIFACT_REQUIREMENTS.md), [expected results](EXPECTED_RESULTS.md) and [blockers](KNOWN_BLOCKERS.md).\n",
        "ENVIRONMENTS.md": "# Environments\n\nThe JSON snapshot records scientific and isolated dashboard environments separately. Python 3.11 is the contract target; observed runtime is Python 3.12. Do not claim a verified Python 3.11 run. Restore compatible lawfully obtained dependencies from the exact environment snapshot. Publication generation uses existing Pillow, PyYAML and jsonschema only; SVG is the vector format, PNG uses Pillow. PDF export is not provided because no installed vector PDF backend is available. No dependency download occurred.\n\nGPU/Torch/CUDA/driver are historical observations, not a new hardware benchmark. CUDA is seed-controlled but not bitwise guaranteed; preserve CPU/CUDA distinctions and CuBLAS warnings.\n",
        "DATA_REQUIREMENTS.md": "# Lawful external data\n\nRefer to ../data_registry/datasets.yaml and ../data_registry/dataset_roles.yaml for all registered official sources and exact rights states. Users must obtain inputs lawfully under applicable terms; no unofficial mirrors. Source code or public access does not establish dataset redistribution permission. Preserve checksums and split manifests; never regenerate split indices silently. Unknown labels remain separate.\n\nHistorical experiments: REPRODUCIBLE_WITH_LAWFUL_EXTERNAL_DATA plus the private artifact requirements. Publication projections: REPRODUCIBLE_FROM_REPOSITORY once the complete reviewed worktree overlay is restored. Unused datasets remain registered.\n",
        "ARTIFACT_REQUIREMENTS.md": "# Private artifact restoration\n\nprivate_artifact_requirements.json lists explicit upstream relative paths, expected SHA256, source registry and reproduction level. Restore only lawfully held inputs to those paths. Missing local files are PRIVATE_INPUTS_REQUIRED, not zero performance. Validation hashes available parents without running models. Do not package weights, prediction arrays, raw datasets, restricted corpus text or partial Phase16 annotations.\n",
        "COMMANDS.md": "# Commands\n\nFrom a clean copy of the reviewed worktree (base commit plus complete unstaged overlay), restore the versioned environment snapshot, then run:\n\n```powershell\n.\\.venv\\Scripts\\python.exe scripts/run_phase23.py --all\n.\\.venv\\Scripts\\python.exe scripts/run_phase23.py --check\n.\\.venv\\Scripts\\python.exe scripts/validate_reproducibility.py\n.\\.venv\\Scripts\\python.exe scripts/validate_phase23.py --real-local\n.\\.venv\\Scripts\\python.exe -m pytest tests/test_phase23.py -q\n```\n\nThe validator never downloads, trains or modifies data. --real-local verifies available bound private artifact hashes and reports missing parents.\n\nHistorical experiment recipes are the frozen Phase21/22 protocols, per-run configurations and existing scripts/run_phase21.py and scripts/run_phase22.py. Review their help and lawful input requirements before a future rerun. Do not rerun scientific experiments as part of Phase23 publication regeneration. Frozen expected metrics are tolerance/context references, not promises of bitwise CUDA reproduction.\n",
        "EXPECTED_RESULTS.md": "# Expected results\n\nCanonical values are in ../publication/data; output hashes and source bindings are in ../publication/provenance. No values are copied by hand here. Validation should report PUBLICATION_ARTIFACTS_READY separately from FULL_SCIENTIFIC_EVIDENCE_COMPLETE=false. Blocked results remain N/A. Binary SVG/PNG and canonical data regeneration are deterministic under the recorded environment.\n",
        "KNOWN_BLOCKERS.md": "# Known blockers\n\nPhase16: human relevance judgments incomplete, no completed qrels/canonical retriever (BLOCKED_UPSTREAM). Phase17: real-context provider/resource failure (RESOURCE_BLOCKED); real reports absent. Phase18: blinded human report/semantic-support labels absent. Phase21: inductive, cross-dataset, cross-chain and RAG/report scientific evaluation unavailable. Phase22: P172/P176/P177/P178 components/contracts unavailable and P180-P184 upstream gated. See publication blocked-studies table.\n\nHistorical development graph controls are HISTORICAL_ONLY in their original scope. Private predictions/checkpoints require local restoration. Licence/currentness/anonymous-feature semantics remain unresolved. Legacy validator progression/checksum guards must be classified only from exact failure receipts. No Phase24 audits have been run.\n",
        "environments.json": canonical(environment),
        "private_artifact_requirements.json": canonical(
            {"schema_version": "1.0.0", "requirements": requirements(s)}
        ),
    }
    return {"reproducibility/" + k: v for k, v in files.items()}


def safe_package_path(path: str) -> bool:
    """Reject traversal, binaries, raw data, corpus/annotation copies and credentials."""
    p = Path(path)
    bad = {"data", "raw", "corpus", "annotations", "phase16", ".env", "secrets"}
    return (
        not p.is_absolute()
        and ".." not in p.parts
        and not any(part.lower() in bad for part in p.parts)
        and p.suffix in {".md", ".json"}
    )
