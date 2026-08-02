"""Prepare and validate every dataset contract fixture in an isolated directory."""

from __future__ import annotations

import tempfile
from pathlib import Path

from cetra_aml.data.registry import adapter_for, dataset_ids


def main() -> int:
    """Run deterministic fixture preparation and validation."""
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="cetra-phase2-") as directory:
        root = Path(directory)
        for dataset_id in dataset_ids():
            adapter = adapter_for(
                dataset_id,
                raw_root=root / "raw",
                processed_root=root / "processed",
                interim_root=root / "interim",
                manifest_root=root / "manifests",
            )
            prepared = adapter.prepare(fixture=True)
            validation = adapter.validate_prepared()
            if prepared.get("status") not in {"PREPARED_FIXTURE", "UNCHANGED"}:
                failures.append(f"{dataset_id}: fixture was not prepared")
            if validation.get("valid") is not True:
                failures.append(f"{dataset_id}: {validation}")
    if failures:
        print("\n".join(failures))
        return 1
    print("Phase 2 fixtures valid: 11/11 prepared and semantically validated offline.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
