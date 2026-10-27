from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

from cetra_aml.data.local import atomic_write_text, project_root, sha256_file

HANDOFF_DOCS = (
    "docs/phase25/phase25a_completion_report.md",
    "docs/phase25/independent_scientific_audit.md",
    "docs/phase25/corrective_training_protocol.md",
    "docs/phase25/phase25b_completion_report.md",
    "docs/phase25/phase25b_convergence_benchmark.md",
    "docs/phase25/phase25b_graph_value_study.md",
    "docs/phase25/phase25b_motif_rehabilitation.md",
)


def _record_artifacts(root: Path, record_path: Path) -> list[Path]:
    value = json.loads(record_path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("status") != "SUCCEEDED":
        return []
    record = cast(dict[str, Any], value)
    artifacts = record.get("artifacts", {})
    if not isinstance(artifacts, dict):
        return []
    paths: list[Path] = []
    for artifact in artifacts.values():
        if isinstance(artifact, dict) and isinstance(artifact.get("path"), str):
            paths.append(root / str(artifact["path"]))
    return paths


def main() -> int:
    """Freeze the exact Phase 25A/25B handoff consumed by Phase 25C."""
    root = project_root()
    files = {root / value for value in HANDOFF_DOCS}
    for directory in (
        root / "configs/models/phase25a",
        root / "configs/models/phase25b",
        root / "evaluation_registry/phase25a",
        root / "evaluation_registry/phase25b",
    ):
        files.update(path for path in directory.rglob("*") if path.is_file())
    files.update(
        {
            root / "src/cetra_aml/evaluation/phase25.py",
            root / "src/cetra_aml/models/cetra_motif.py",
        }
    )
    for registry in (
        root / "evaluation_registry/phase25a/runs",
        root / "evaluation_registry/phase25b/runs",
    ):
        for record_path in registry.glob("*.json"):
            files.update(_record_artifacts(root, record_path))
    missing = sorted(path for path in files if not path.is_file())
    if missing:
        raise FileNotFoundError(f"Phase 25 handoff files missing: {missing}")
    hashes = {
        path.relative_to(root).as_posix(): sha256_file(path)
        for path in sorted(files, key=lambda item: item.as_posix())
    }
    manifest = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25C",
        "status": "FROZEN_PHASE25A_PHASE25B_HANDOFF_HASHES",
        "generated_at": datetime.now(tz=UTC).isoformat(),
        "file_count": len(hashes),
        "files": hashes,
        "scope": {
            "handoff_documents": list(HANDOFF_DOCS),
            "configuration_directories": [
                "configs/models/phase25a",
                "configs/models/phase25b",
            ],
            "registry_directories": [
                "evaluation_registry/phase25a",
                "evaluation_registry/phase25b",
            ],
            "referenced_run_artifacts": True,
        },
    }
    output = root / "evaluation_registry/phase25c/phase25ab_preservation_manifest.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(output, json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "PASS", "file_count": len(hashes)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
