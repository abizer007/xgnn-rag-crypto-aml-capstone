"""Local dataset discovery, alias resolution, source parsing, and raw integrity."""

from __future__ import annotations

import hashlib
import json
import mimetypes
import os
import re
import tempfile
from collections import defaultdict
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast
from urllib.parse import urlparse

import yaml

from cetra_aml.data.models import JsonRecord

INFRASTRUCTURE_FOLDERS = frozenset(
    {
        "cache",
        "dashboard",
        "downloads",
        "generated",
        "interim",
        "knowledge",
        "investigations",
        "manifests",
        "prepared",
        "processed",
        "raw",
    }
)
URL_RE = re.compile(r"https?://[^\s]+", re.IGNORECASE)


def project_root() -> Path:
    """Return the repository root independent of the current working directory."""
    return Path(__file__).resolve().parents[3]


def atomic_write_text(path: Path, content: str) -> None:
    """Atomically replace a generated text artifact in its destination directory."""
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()


def load_dataset_roles(path: Path | None = None) -> JsonRecord:
    """Load the versioned dataset-role registry."""
    target = path or project_root() / "data_registry" / "dataset_roles.yaml"
    value = yaml.safe_load(target.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("dataset role registry must be a mapping")
    return cast(JsonRecord, value)


def role_records(path: Path | None = None) -> list[dict[str, Any]]:
    """Return validated role mappings in registry order."""
    value = load_dataset_roles(path).get("roles")
    if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
        raise ValueError("dataset role registry requires a roles list")
    return cast(list[dict[str, Any]], value)


def roles_by_folder(path: Path | None = None) -> dict[str, list[dict[str, Any]]]:
    """Map each configured local folder to one or more canonical role records."""
    result: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for role in role_records(path):
        folder = role.get("local_folder")
        if isinstance(folder, str):
            result[folder].append(role)
    return dict(result)


def parse_source_file(path: Path) -> JsonRecord:
    """Parse source URLs and notes while preserving each original non-empty line."""
    lines = [line.strip() for line in path.read_text(encoding="utf-8-sig").splitlines()]
    non_empty = [line for line in lines if line]
    urls: list[str] = []
    notes: list[str] = []
    malformed: list[str] = []
    for line in non_empty:
        match = URL_RE.fullmatch(line)
        if match:
            parsed = urlparse(line)
            if parsed.scheme in {"http", "https"} and parsed.netloc:
                urls.append(line)
            else:
                malformed.append(line)
        elif "://" in line or line.lower().startswith(("www.", "http")):
            malformed.append(line)
        else:
            notes.append(line)
    return {
        "path": path.as_posix(),
        "original_lines": non_empty,
        "urls": urls,
        "notes": notes,
        "malformed": malformed,
        "multiple_urls": len(urls) > 1,
        "valid": not malformed,
    }


def _media_type(path: Path, prefix: bytes) -> str:
    if prefix.lstrip().lower().startswith((b"<!doctype html", b"<html")):
        return "text/html"
    if prefix.startswith(b"MATLAB 5.0 MAT-file"):
        return "application/x-matlab-data"
    if prefix.startswith(b"PK\x03\x04"):
        return "application/zip"
    guessed, _ = mimetypes.guess_type(path.name)
    return guessed or "application/octet-stream"


def _canonical_ids_for_file(
    folder: str, filename: str, folder_roles: dict[str, list[dict[str, Any]]]
) -> list[str]:
    roles = folder_roles.get(folder, [])
    if folder == "CARE-GNN":
        lowered = filename.lower()
        if "yelp" in lowered:
            return ["yelpchi"]
        if "amazon" in lowered:
            return ["amazon_fraud_graph"]
    return sorted(str(role["canonical_identifier"]) for role in roles)


def discover_local_datasets(
    data_root: Path | None = None, roles_path: Path | None = None
) -> JsonRecord:
    """Discover every local top-level folder and verify registry accounting."""
    root = data_root or project_root() / "data"
    configured = roles_by_folder(roles_path)
    local_folders = sorted(path.name for path in root.iterdir() if path.is_dir())
    dataset_folders = [name for name in local_folders if name not in INFRASTRUCTURE_FOLDERS]
    unaccounted = sorted(set(dataset_folders) - set(configured))
    missing = sorted(set(configured) - set(dataset_folders))
    mappings = []
    for folder in dataset_folders:
        mappings.append(
            {
                "local_folder": folder,
                "canonical_identifiers": sorted(
                    str(role["canonical_identifier"]) for role in configured.get(folder, [])
                ),
                "file_count": sum(1 for path in (root / folder).rglob("*") if path.is_file()),
            }
        )
    return {
        "schema_version": "1.0.0",
        "data_root": root.as_posix(),
        "mappings": mappings,
        "infrastructure_folders": sorted(set(local_folders) & INFRASTRUCTURE_FOLDERS),
        "unaccounted_folders": unaccounted,
        "configured_folders_not_local": missing,
        "valid": not unaccounted,
    }


def inspect_sources(data_root: Path | None = None) -> JsonRecord:
    """Inspect all source.txt files without network access."""
    root = data_root or project_root() / "data"
    records = [
        parse_source_file(path)
        for path in sorted(root.rglob("*"))
        if path.is_file() and path.name.lower() == "source.txt"
    ]
    return {
        "schema_version": "1.0.0",
        "source_file_count": len(records),
        "url_count": sum(len(cast(list[object], item["urls"])) for item in records),
        "malformed_count": sum(len(cast(list[object], item["malformed"])) for item in records),
        "sources": records,
        "valid": all(item["valid"] is True for item in records),
    }


def sha256_file(path: Path, chunk_size: int = 8 * 1024 * 1024) -> str:
    """Hash a local file with bounded memory."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def inventory_local_files(
    data_root: Path | None = None,
    roles_path: Path | None = None,
    *,
    checksums: bool = False,
) -> list[JsonRecord]:
    """Inventory local source files, optionally calculating complete SHA-256 digests."""
    root = data_root or project_root() / "data"
    folder_roles = roles_by_folder(roles_path)
    records: list[JsonRecord] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if len(relative.parts) == 1:
            continue
        folder = relative.parts[0]
        if folder in INFRASTRUCTURE_FOLDERS:
            continue
        stat = path.stat()
        with path.open("rb") as stream:
            prefix = stream.read(512)
        canonical_ids = _canonical_ids_for_file(folder, path.name, folder_roles)
        associated_roles = [
            role
            for role in folder_roles.get(folder, [])
            if role["canonical_identifier"] in canonical_ids
        ]
        records.append(
            {
                "canonical_dataset_identifiers": canonical_ids,
                "local_folder": folder,
                "original_filename": path.name,
                "relative_path": relative.as_posix(),
                "byte_size": stat.st_size,
                "sha256": sha256_file(path) if checksums else "NOT_COMPUTED",
                "modified_time": datetime.fromtimestamp(stat.st_mtime, tz=UTC).isoformat(),
                "source_urls": sorted(
                    {
                        str(url)
                        for role in associated_roles
                        for url in cast(list[object], role.get("source_urls", []))
                    }
                ),
                "source_txt_paths": sorted(
                    {
                        str(role["source_txt_path"])
                        for role in associated_roles
                        if isinstance(role.get("source_txt_path"), str)
                    }
                ),
                "acquisition_date": "UNKNOWN",
                "licence_status": {
                    str(role["canonical_identifier"]): str(role["licence_status"])
                    for role in associated_roles
                },
                "detected_media_type": _media_type(path, prefix),
                "zero_byte": stat.st_size == 0,
                "html_disguised_as_data": path.suffix.lower() in {".csv", ".json", ".mat"}
                and _media_type(path, prefix) == "text/html",
                "archive_parent": None,
                "retrieval_method": "manual_local_placement",
                "adapter_version": "3.0.0",
                "raw_schema_version": "1.0.0",
            }
        )
    return records


def write_integrity_registry(
    records: Iterable[JsonRecord], output_root: Path | None = None
) -> JsonRecord:
    """Write compact JSONL raw checksums and a deterministic YAML summary."""
    root = output_root or project_root() / "data_registry" / "checksums" / "raw"
    rows = list(records)
    jsonl_path = root / "local_raw_files.jsonl"
    payload = "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows)
    atomic_write_text(jsonl_path, payload)
    by_dataset: dict[str, dict[str, int]] = defaultdict(lambda: {"file_count": 0, "byte_size": 0})
    for row in rows:
        identifiers = cast(list[str], row["canonical_dataset_identifiers"])
        for identifier in identifiers:
            by_dataset[identifier]["file_count"] += 1
            by_dataset[identifier]["byte_size"] += cast(int, row["byte_size"])
    summary: JsonRecord = {
        "schema_version": "1.0.0",
        "file_count": len(rows),
        "byte_size": sum(cast(int, row["byte_size"]) for row in rows),
        "zero_byte_files": [row["relative_path"] for row in rows if row["zero_byte"]],
        "html_disguised_as_data": [
            row["relative_path"] for row in rows if row["html_disguised_as_data"]
        ],
        "datasets": dict(sorted(by_dataset.items())),
        "records": jsonl_path.relative_to(project_root()).as_posix(),
    }
    summary_path = root / "summary.yaml"
    atomic_write_text(summary_path, yaml.safe_dump(summary, sort_keys=False, allow_unicode=True))
    return summary


def validate_integrity_registry(
    data_root: Path | None = None, registry_path: Path | None = None
) -> JsonRecord:
    """Re-hash all registered raw files and fail on additions, removals, or changes."""
    root = data_root or project_root() / "data"
    target = registry_path or project_root() / "data_registry/checksums/raw/local_raw_files.jsonl"
    expected = {
        str(row["relative_path"]): row
        for row in (
            json.loads(line) for line in target.read_text(encoding="utf-8").splitlines() if line
        )
    }
    actual_paths = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file()
        and len(path.relative_to(root).parts) > 1
        and path.relative_to(root).parts[0] not in INFRASTRUCTURE_FOLDERS
    }
    issues: list[JsonRecord] = []
    for relative, record in expected.items():
        path = root / relative
        if not path.is_file():
            issues.append({"code": "RAW_FILE_MISSING", "path": relative})
            continue
        if path.stat().st_size != record.get("byte_size"):
            issues.append({"code": "RAW_SIZE_MISMATCH", "path": relative})
            continue
        if sha256_file(path) != record.get("sha256"):
            issues.append({"code": "RAW_CHECKSUM_MISMATCH", "path": relative})
    for relative in sorted(actual_paths - set(expected)):
        issues.append({"code": "UNREGISTERED_RAW_FILE", "path": relative})
    return {"valid": not issues, "checked_file_count": len(expected), "issues": issues}
