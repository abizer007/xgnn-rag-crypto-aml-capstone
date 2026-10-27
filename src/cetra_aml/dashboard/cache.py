"""Content-keyed validated views; workflow writes never invalidate scientific caches."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from cetra_aml.dashboard.contracts import DashboardCaseView
from cetra_aml.dashboard.fixtures import fixture_package
from cetra_aml.dashboard.loader import (
    CONFIG,
    ValidationError,
    bounded_path,
    configuration,
    load_cases,
    read_json,
    source_metadata,
)
from cetra_aml.knowledge.provenance import file_sha256, require


def signature(root: Path, data_root: Path | None) -> tuple[str, ...]:
    """Hash only authorized inputs, detecting edits even with preserved file timestamps."""
    config = configuration(root)
    manifest = bounded_path(root, config["phase19_manifest"])
    require(file_sha256(manifest) == config["phase19_manifest_sha256"], "MANIFEST_CHECKSUM")
    base = data_root.resolve() if data_root else bounded_path(root, config["data_root"])
    paths = [
        root / CONFIG,
        manifest,
        bounded_path(root, config["integration_config"]),
        bounded_path(root, config["source_registry"]),
    ]
    for record in read_json(manifest)["records"]:
        paths.append(bounded_path(base, record["case_id"] + "/package.json"))
    digests = []
    for path in paths:
        try:
            digests.append(file_sha256(path))
        except OSError:
            digests.append("UNAVAILABLE")
    return tuple(digests)


@lru_cache(maxsize=8)
def _real_views(
    root: Path, data_root: Path | None, key: tuple[str, ...]
) -> tuple[tuple[DashboardCaseView, ...], tuple[tuple[str, str], ...]]:
    loaded = load_cases(root, data_root, strict=False)
    sources = source_metadata(root)
    views = []
    errors = list(loaded.errors)
    for payload in loaded.packages:
        package = json.loads(payload)
        try:
            views.append(build_cached_view(payload, json.dumps(sources, sort_keys=True)))
        except (ValueError, KeyError, TypeError, ValidationError):
            errors.append((package["content"]["case_id"], "CASE ARTIFACT VALIDATION FAILED"))
    require(signature(root, data_root) == key, "ARTIFACT_CHANGED_DURING_LOAD")
    return tuple(views), tuple(errors)


@lru_cache(maxsize=64)
def build_cached_view(payload: str, sources: str = "{}") -> DashboardCaseView:
    """Cache by full immutable bytes, including package SHA and registry metadata."""
    from cetra_aml.dashboard.view_models import build_view

    return build_view(json.loads(payload), json.loads(sources))


def load_views(
    root: Path, data_root: Path | None = None, *, fixture: bool = False
) -> tuple[tuple[DashboardCaseView, ...], tuple[tuple[str, str], ...]]:
    """Recheck input content identity on rerun; reuse validation for unchanged bytes."""
    if fixture:
        return tuple(
            build_cached_view(json.dumps(fixture_package(d), sort_keys=True))
            for d in ("ethereum", "elliptic2", "amlsim")
        ), ()
    return _real_views(root, data_root, signature(root, data_root))
