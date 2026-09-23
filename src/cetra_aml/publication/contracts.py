"""Versioned, field-addressable publication provenance contracts."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

VERSION = "1.0.0"
ROOT = Path(__file__).resolve().parents[3]
EVIDENCE_CLASSES = frozenset(
    {
        "REAL_BITCOIN",
        "REAL_ETHEREUM",
        "CONTROLLED_SYNTHETIC",
        "HISTORICAL_DEVELOPMENT",
        "ENGINEERING_ONLY",
        "FIXTURE_ONLY",
        "BLOCKED_UPSTREAM",
        "NOT_EVALUABLE",
    }
)


def canonical(value: Any) -> str:
    """Serialize scientific content without rounding or wall-clock metadata."""
    return json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False) + "\n"


def sha(path: Path) -> str:
    """Hash exact file bytes without loading scientific arrays."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def digest(value: Any) -> str:
    """Hash canonical structured content."""
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def resolve(value: Any, pointer: str) -> Any:
    """Resolve an RFC6901 JSON pointer, preserving null values."""
    if not pointer:
        return value
    for token in pointer.lstrip("/").split("/"):
        token = token.replace("~1", "/").replace("~0", "~")
        value = value[int(token)] if isinstance(value, list) else value[token]
    return value


@dataclass
class Sources:
    """Read only explicit registry paths, never private annotations or raw datasets."""

    root: Path = ROOT
    cache: dict[str, Any] = field(default_factory=dict)

    def read(self, path: str) -> Any:
        """Load a machine-readable registry from the approved directory set."""
        p = Path(path)
        if (
            p.is_absolute()
            or ".." in p.parts
            or p.parts[0]
            not in {
                "evaluation_registry",
                "knowledge_registry",
                "data_registry",
                "research_registry",
                "publication_registry",
                "planning",
                "configs",
            }
        ):
            raise ValueError(f"Not a publication source: {path}")
        if "phase16" in path.lower() or p.suffix not in {".yaml", ".json"}:
            raise ValueError(f"Private/unsupported source: {path}")
        if path not in self.cache:
            text = (self.root / p).read_text(encoding="utf-8")
            self.cache[path] = (
                json.loads(text) if text.lstrip().startswith(("{", "[")) else yaml.safe_load(text)
            )
        return self.cache[path]

    def cell(self, path: str, pointer: str) -> dict[str, Any]:
        """Bind an exact source field to a cell, including unavailable nulls."""
        return {
            "value": resolve(self.read(path), pointer),
            "source": path,
            "pointer": pointer,
            "operation": "identity",
        }


def literal(value: str) -> dict[str, Any]:
    """Author a label only; numerical evidence must use Sources.cell."""
    if not isinstance(value, str):
        raise TypeError("Publication labels must be strings")
    return {"value": value, "operation": "label"}


def evidence_class(dataset: str, origin: str = "") -> str:
    """Keep real chains, simulations and unevaluated auxiliary domains separate."""
    if dataset in {"elliptic", "elliptic2", "elliptic_plus_plus"}:
        return "REAL_BITCOIN"
    if dataset == "ethereum_fraud":
        return "REAL_ETHEREUM"
    if dataset in {"amlsim", "ibm_aml_synthetic", "amlworld", "paysim"} or origin == "synthetic":
        return "CONTROLLED_SYNTHETIC"
    return "NOT_EVALUABLE"


@dataclass
class Asset:
    """Publication table with one evidence binding for each non-editorial cell."""

    id: str
    title: str
    rows: list[dict[str, dict[str, Any]]]
    note: str
    task: str = "P186"

    def payload(self) -> dict[str, Any]:
        """Export both lossless scientific values and independently checkable bindings."""
        return {
            "schema_version": VERSION,
            "id": self.id,
            "title": self.title,
            "task": self.task,
            "note": self.note,
            "rows": [{k: v["value"] for k, v in row.items()} for row in self.rows],
            "bindings": self.rows,
        }
