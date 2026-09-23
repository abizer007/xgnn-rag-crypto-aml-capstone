"""Independent file, provenance, and publication-gate contracts."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[4]
VERSION = "1.0.0"


def safe_path(root: Path, path: str, *, package: bool = False) -> Path:
    """Resolve explicit inputs and deny private annotation access before opening."""
    normalized = path.replace("\\", "/")
    parts = normalized.lower().split("/")
    if (
        Path(normalized).is_absolute()
        or ":" in normalized
        or ".." in parts
        or any("phase16" in part or "annotat" in part for part in parts)
        or any(part in {".git", ".venv", ".venv-dashboard", ".env", "secrets"} for part in parts)
        or (
            package
            and (parts[0] in {"data", "artifacts"} or Path(path).suffix in {".npz", ".pt", ".pkl"})
        )
    ):
        raise ValueError(f"Disallowed audit path: {path}")
    result = (root / normalized).resolve()
    if not result.is_relative_to(root.resolve()):
        raise ValueError(f"Audit path escapes root: {path}")
    return result


def read(root: Path, path: str) -> Any:
    """Load an explicitly named JSON/YAML record, never traverse private trees."""
    text = safe_path(root, path).read_text(encoding="utf-8")
    return json.loads(text) if text.lstrip().startswith(("{", "[")) else yaml.safe_load(text)


def sha(path: Path) -> str:
    """Stream an exact SHA256 without deserializing weights or executing objects."""
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def write(root: Path, path: str, value: Any) -> None:
    """Write a versioned final-audit record or text artifact deterministically."""
    target = safe_path(root, path)
    target.parent.mkdir(parents=True, exist_ok=True)
    text = (
        value
        if isinstance(value, str)
        else json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )
    target.write_text(text, encoding="utf-8", newline="\n")


def pointer(value: Any, address: str) -> Any:
    """Resolve JSON pointers independently of publication-generation code."""
    if address == "":
        return value
    if not address.startswith("/"):
        raise ValueError("Invalid JSON pointer")
    for part in address[1:].split("/"):
        key = part.replace("~1", "/").replace("~0", "~")
        value = value[int(key)] if isinstance(value, list) else value[key]
    return value


def gate(critical: list[str], infrastructure: list[str], reproduction: str) -> str:
    """Critical evidence findings always take precedence over deliverable requests."""
    if critical:
        return "AUDIT-GATE-3"
    if infrastructure:
        return "AUDIT-GATE-4"
    if reproduction != "CLEAN_PUBLICATION_REPRODUCTION_VERIFIED":
        return "AUDIT-GATE-2"
    return "AUDIT-GATE-1"


def require_writing(root: Path) -> dict[str, Any]:
    """Reject document generation until a fresh verified scope is explicitly frozen."""
    decision: dict[str, Any] = read(root, "evaluation_registry/phase24_evidence.json")
    if decision["audit_gate"] not in {"AUDIT-GATE-1", "AUDIT-GATE-2"}:
        raise ValueError("Final writing prohibited by independent audit gate")
    scope: dict[str, Any] = read(root, "publication_registry/phase24_manuscript_scope.yaml")
    if scope["audit_evidence_sha256"] != sha(root / "evaluation_registry/phase24_evidence.json"):
        raise ValueError("Stale manuscript scope")
    return scope
