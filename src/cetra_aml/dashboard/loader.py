"""Fail-closed local manifest boundary; never follow scientific artifact paths."""

from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from jsonschema.exceptions import ValidationError as ValidationError  # type: ignore[import-untyped]

from cetra_aml.integration.package import validate_package
from cetra_aml.knowledge.provenance import file_sha256, fingerprint, require
from cetra_aml.schema_validation import validate_record

CONFIG = "configs/dashboard/phase20_provisional_v1.yaml"
DENIED = ("annotator", "adjudication", "qrels", "phase16", "human_labels")


def source_metadata(root: Path) -> dict[str, Any]:
    """Read only the pinned source registry; never open its raw document paths."""
    config = configuration(root)
    path = bounded_path(root, config["source_registry"])
    require(file_sha256(path) == config["source_registry_sha256"], "SOURCE_REGISTRY_CHECKSUM")
    return {item["source_id"]: item for item in read_json(path)["sources"]}


def bounded_path(root: Path, relative: str) -> Path:
    """Reject escapes and human-annotation paths before any read, including symlinks."""
    require(not any(s in relative.lower() for s in DENIED), "PHASE16_FIREWALL")
    result = (root / relative).resolve()
    require(root.resolve() in result.parents, "DASHBOARD_PATH_ESCAPE")
    require(not any(s in str(result).lower() for s in DENIED), "PHASE16_FIREWALL")
    return result


def read_json(path: Path) -> dict[str, Any]:
    """Read bounded JSON after callers have authorized the exact path."""
    require(path.stat().st_size <= 16_000_000, "OVERSIZED_DASHBOARD_ARTIFACT")
    return dict(json.loads(path.read_text(encoding="utf-8")))


def configuration(root: Path) -> dict[str, Any]:
    """Validate the frozen display configuration and its fingerprint."""
    config = dict(yaml.safe_load((root / CONFIG).read_text(encoding="utf-8")))
    validate_record(config, "phase20_config")
    require(config["schema_version"] == "1.0.0", "DASHBOARD_VERSION_UNSUPPORTED")
    require(config["dashboard_id"] == "phase20-provisional-v1", "DASHBOARD_VERSION_UNSUPPORTED")
    require(config["offline_only"] and config["telemetry_disabled"], "OFFLINE_POLICY_REQUIRED")
    require(
        config["fingerprint"]
        == fingerprint({k: v for k, v in config.items() if k != "fingerprint"}),
        "DASHBOARD_CONFIG_HASH",
    )
    return config


@dataclass(frozen=True)
class LoadedCases:
    """A valid manifest may quarantine individual corrupt cases without hiding failures."""

    packages: tuple[str, ...]
    errors: tuple[tuple[str, str], ...]
    expected_count: int


def load_cases(root: Path, data_root: Path | None = None, *, strict: bool = True) -> LoadedCases:
    """Validate pinned manifest/config and all identities; read only package.json files."""
    config = configuration(root)
    manifest_path = bounded_path(root, config["phase19_manifest"])
    require(file_sha256(manifest_path) == config["phase19_manifest_sha256"], "MANIFEST_CHECKSUM")
    manifest = read_json(manifest_path)
    integration_path = bounded_path(root, config["integration_config"])
    integration = yaml.safe_load(integration_path.read_text(encoding="utf-8"))
    require(
        fingerprint(integration)
        == manifest["config_fingerprint"]
        == config["integration_fingerprint"],
        "INTEGRATION_CONFIG_FINGERPRINT",
    )
    records = manifest["records"]
    ids = [r["case_id"] for r in records]
    require(len(ids) == len(set(ids)) == config["expected_case_count"], "MANIFEST_CASE_COUNT")
    require(sorted(ids) == sorted(manifest["expected_case_ids"]), "MANIFEST_CASE_MEMBERSHIP")
    require(Counter(r["dataset"] for r in records) == config["dataset_counts"], "MANIFEST_DATASETS")
    require(not manifest["fixture_only"], "FIXTURE_REAL_MODE_MISMATCH")
    base = data_root.resolve() if data_root else bounded_path(root, config["data_root"])
    packages: list[str] = []
    errors: list[tuple[str, str]] = []
    for record in records:
        case_id = record["case_id"]
        require(bool(re.fullmatch(r"p15-[a-f0-9]{24}", case_id)), "CASE_ID_FORMAT")
        try:
            path = bounded_path(base, case_id + "/package.json")
            package = read_json(path)
            validate_package(package)
            content = package["content"]
            require(
                package["content_hash"] == record["package_hash"]
                and package["package_id"] == record["package_id"],
                "MANIFEST_PACKAGE_BINDING",
            )
            require(
                content["case_id"] == case_id and content["dataset"] == record["dataset"],
                "CASE_BINDING",
            )
            require(not content["fixture_only"], "FIXTURE_REAL_MODE_MISMATCH")
            require(
                content["pipeline_status"] in config["allowed_package_statuses"], "PACKAGE_STATUS"
            )
            require(
                content["provenance"]["integration_config_fingerprint"]
                == manifest["config_fingerprint"],
                "PACKAGE_CONFIG_BINDING",
            )
            packages.append(json.dumps(package, sort_keys=True, ensure_ascii=False))
        except (OSError, ValueError, KeyError, TypeError, ValidationError):
            errors.append((case_id, "CASE ARTIFACT VALIDATION FAILED"))
    require(not strict or not errors, "CASE ARTIFACT VALIDATION FAILED:" + str(len(errors)))
    return LoadedCases(tuple(packages), tuple(errors), len(ids))
