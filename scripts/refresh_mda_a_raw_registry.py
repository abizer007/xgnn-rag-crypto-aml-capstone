"""Incrementally refresh raw checksums and exact CSV row counts for MDA-A changes."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any, cast

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cetra_aml.data.local import (  # noqa: E402
    atomic_write_text,
    inventory_local_files,
    write_integrity_registry,
)


def hash_and_count(path: Path, *, chunk_size: int = 8 * 1024 * 1024) -> tuple[str, int | None]:
    """Return SHA-256 and, for CSV files, exact data-row count in one bounded pass."""
    digest = hashlib.sha256()
    newline_count = 0
    last = b""
    with path.open("rb") as stream:
        while chunk := stream.read(chunk_size):
            digest.update(chunk)
            if path.suffix.lower() == ".csv":
                newline_count += chunk.count(b"\n")
                last = chunk[-1:]
    if path.suffix.lower() != ".csv":
        return digest.hexdigest(), None
    physical_lines = newline_count + int(bool(last and last != b"\n"))
    return digest.hexdigest(), max(physical_lines - 1, 0)


def main() -> int:
    """Reuse unchanged digests and stream every new or changed raw file exactly once."""
    registry = ROOT / "data_registry/checksums/raw/local_raw_files.jsonl"
    cached: dict[str, dict[str, Any]] = {}
    if registry.is_file():
        cached = {
            str(record["relative_path"]): record
            for line in registry.read_text(encoding="utf-8").splitlines()
            if line
            for record in [cast(dict[str, Any], json.loads(line))]
        }
    records = inventory_local_files(ROOT / "data", checksums=False)
    refreshed: list[dict[str, Any]] = []
    pending = 0
    for raw_record in records:
        record = cast(dict[str, Any], raw_record)
        relative = str(record["relative_path"])
        prior = cached.get(relative)
        if (
            prior
            and prior.get("byte_size") == record["byte_size"]
            and prior.get("modified_time") == record["modified_time"]
            and isinstance(prior.get("sha256"), str)
            and prior["sha256"] != "NOT_COMPUTED"
        ):
            record["sha256"] = prior["sha256"]
            if "row_count" in prior:
                record["row_count"] = prior["row_count"]
        else:
            pending += 1
            digest, row_count = hash_and_count(ROOT / "data" / relative)
            record["sha256"] = digest
            if row_count is not None:
                record["row_count"] = row_count
            print(
                f"hashed {relative}: {record['byte_size']} bytes"
                + (f", {row_count} data rows" if row_count is not None else ""),
                flush=True,
            )
        refreshed.append(record)
        partial = ROOT / "data_registry/checksums/raw/.mda_a_refresh.partial.json"
        atomic_write_text(partial, json.dumps(refreshed, indent=2, sort_keys=True) + "\n")
    summary = write_integrity_registry(refreshed)
    (ROOT / "data_registry/checksums/raw/.mda_a_refresh.partial.json").unlink(missing_ok=True)
    print(
        json.dumps(
            {"status": "PASS", "pending_hashed": pending, "summary": summary},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
