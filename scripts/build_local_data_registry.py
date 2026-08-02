"""Build the complete local raw-file SHA-256 registry without changing source files."""

from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cetra_aml.data.local import (  # noqa: E402
    atomic_write_text,
    inventory_local_files,
    sha256_file,
    write_integrity_registry,
)


def main() -> int:
    """Hash every discovered local raw file and write compact registry artifacts."""
    records = inventory_local_files(ROOT / "data", checksums=False)
    partial_path = ROOT / "data_registry" / "checksums" / "raw" / ".local_raw_files.partial.json"
    final_path = ROOT / "data_registry" / "checksums" / "raw" / "local_raw_files.jsonl"
    cached: dict[str, dict[str, object]] = {}
    if partial_path.is_file():
        cached = {
            str(item["relative_path"]): item
            for item in json.loads(partial_path.read_text(encoding="utf-8"))
        }
    elif final_path.is_file():
        cached = {
            str(item["relative_path"]): item
            for line in final_path.read_text(encoding="utf-8").splitlines()
            if line
            for item in [json.loads(line)]
        }
    pending: list[dict[str, object]] = []
    completed: dict[str, dict[str, object]] = {}
    for record in records:
        relative = str(record["relative_path"])
        prior = cached.get(relative)
        if (
            prior
            and prior.get("byte_size") == record["byte_size"]
            and prior.get("modified_time") == record["modified_time"]
            and isinstance(prior.get("sha256"), str)
            and prior["sha256"] != "NOT_COMPUTED"
        ):
            current = dict(record)
            current["sha256"] = prior["sha256"]
            completed[relative] = current
        else:
            pending.append(record)
    print(f"resuming with {len(completed)} cached and {len(pending)} pending files", flush=True)

    def hash_record(record: dict[str, object]) -> dict[str, object]:
        selected = dict(record)
        selected["sha256"] = sha256_file(ROOT / "data" / str(record["relative_path"]))
        return selected

    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {executor.submit(hash_record, record): record for record in pending}
        for index, future in enumerate(as_completed(futures), start=1):
            record = future.result()
            relative = str(record["relative_path"])
            completed[relative] = record
            ordered = [completed[key] for key in sorted(completed)]
            atomic_write_text(partial_path, json.dumps(ordered, indent=2, sort_keys=True) + "\n")
            print(
                f"hashed {index}/{len(pending)} pending: {relative} ({record['byte_size']} bytes)",
                flush=True,
            )
    records = [completed[key] for key in sorted(completed)]
    summary = write_integrity_registry(records)
    partial_path.unlink(missing_ok=True)
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
