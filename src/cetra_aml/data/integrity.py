"""Checksum, fingerprint, manifest, and safe archive helpers."""

from __future__ import annotations

import hashlib
import json
import tarfile
import zipfile
from pathlib import Path

from cetra_aml.data.models import JsonRecord, JsonValue


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    """Hash a file using bounded memory."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def stable_sha256(value: JsonValue) -> str:
    """Hash a JSON value independently of dictionary order or absolute paths."""
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def file_manifest(paths: list[Path], root: Path) -> list[JsonRecord]:
    """Create a stable relative-path checksum manifest."""
    return [
        {
            "path": path.relative_to(root).as_posix(),
            "sha256": sha256_file(path),
            "bytes": path.stat().st_size,
        }
        for path in sorted(paths)
    ]


def _safe_target(root: Path, member_name: str) -> Path:
    target = (root / member_name).resolve()
    resolved_root = root.resolve()
    if target != resolved_root and resolved_root not in target.parents:
        raise ValueError(f"unsafe archive member: {member_name}")
    return target


def safe_extract(archive: Path, destination: Path) -> list[Path]:
    """Extract ZIP or TAR members while rejecting traversal and links."""
    destination.mkdir(parents=True, exist_ok=True)
    extracted: list[Path] = []
    if zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as bundle:
            for info in bundle.infolist():
                target = _safe_target(destination, info.filename)
                if info.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                with bundle.open(info) as source, target.open("wb") as sink:
                    sink.write(source.read())
                extracted.append(target)
        return extracted
    if tarfile.is_tarfile(archive):
        with tarfile.open(archive) as bundle:
            for member in bundle.getmembers():
                if member.issym() or member.islnk():
                    raise ValueError(f"archive links are not permitted: {member.name}")
                _safe_target(destination, member.name)
            bundle.extractall(destination, filter="data")
            extracted = [
                destination / member.name for member in bundle.getmembers() if member.isfile()
            ]
        return extracted
    raise ValueError(f"unsupported archive: {archive.name}")
