"""Common adapter implementation with honest fixture and blocker handling."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import cast

from cetra_aml.data.fixtures import fixture_for
from cetra_aml.data.integrity import file_manifest, safe_extract, sha256_file, stable_sha256
from cetra_aml.data.models import (
    DatasetLifecycle,
    DatasetSpec,
    JsonRecord,
    JsonValue,
    NotApplicable,
)
from cetra_aml.data.validation import report, validate_files, validate_payload

ADAPTER_VERSION = "2.0.0"
SCHEMA_VERSION = "1.0.0"


class BaseDatasetAdapter:
    """Implement shared local detection, integrity, preparation, and load operations."""

    def __init__(
        self,
        spec: DatasetSpec,
        *,
        raw_root: Path = Path("data/raw"),
        processed_root: Path = Path("data/processed"),
        interim_root: Path = Path("data/interim"),
        manifest_root: Path = Path("data/manifests"),
        raw_directory_override: Path | None = None,
    ) -> None:
        self.spec = spec
        self.raw_root = raw_root
        self.processed_root = processed_root
        self.interim_root = interim_root
        self.manifest_root = manifest_root
        self.raw_directory_override = raw_directory_override

    @property
    def dataset_name(self) -> str:
        """Return the registry identifier."""
        return self.spec.dataset_id

    @property
    def dataset_version(self) -> str:
        """Return the declared source version without inventing a snapshot."""
        return self.spec.version

    @property
    def raw_directory(self) -> Path:
        """Return this dataset's local raw directory."""
        return self.raw_directory_override or self.raw_root / self.dataset_name

    @property
    def processed_directory(self) -> Path:
        """Return this dataset's local prepared directory."""
        return self.processed_root / self.dataset_name

    @property
    def prepared_path(self) -> Path:
        """Return the canonical prepared JSON path."""
        return self.processed_directory / "canonical.json"

    def describe(self) -> JsonRecord:
        """Describe identity, provenance, semantics, capabilities, and blockers."""
        return {
            "schema_version": SCHEMA_VERSION,
            "dataset_id": self.dataset_name,
            "canonical_name": self.spec.canonical_name,
            "dataset_version": self.dataset_version,
            "graph_unit": self.spec.graph_unit,
            "provenance": self.spec.provenance,
            "capabilities": self.spec.capabilities.to_dict(),
            "blocker": self.spec.blocker,
        }

    def source_manifest(self) -> JsonRecord:
        """Return authoritative and alternate sources with access and licence state."""
        return {
            "schema_version": SCHEMA_VERSION,
            "dataset_id": self.dataset_name,
            "source_url": self.spec.source_url,
            "alternate_sources": list(self.spec.alternate_sources),
            "citation": self.spec.citation,
            "source_status": self.spec.source_status,
            "licence_status": self.spec.licence_status,
            "acquisition_mode": self.spec.acquisition_mode,
            "required_files": list(self.spec.required_files),
        }

    def required_raw_files(self) -> tuple[str, ...]:
        """Return source filenames required for the selected dataset track."""
        return self.spec.required_files

    def detect_local_files(self) -> JsonRecord:
        """Report required-file presence without claiming acquisition."""
        present = [
            name for name in self.spec.required_files if (self.raw_directory / name).is_file()
        ]
        missing = [name for name in self.spec.required_files if name not in present]
        return {
            "dataset_id": self.dataset_name,
            "raw_directory": self.raw_directory.as_posix(),
            "present": present,
            "missing": missing,
            "complete": not missing,
        }

    def acquire(self, *, offline: bool = False, dry_run: bool = False) -> JsonRecord:
        """Return an acquisition plan or blocker; never bypass credentials or terms."""
        detection = self.detect_local_files()
        if detection["complete"] is True:
            outcome = "ALREADY_LOCAL"
        elif offline:
            outcome = "BLOCKED_OFFLINE"
        elif self.spec.acquisition_mode in {
            "manual_download",
            "authenticated_download",
            "unavailable",
        }:
            outcome = "ACTION_REQUIRED"
        elif self.spec.acquisition_mode == "generator_execution":
            outcome = "GENERATOR_NOT_INSTALLED"
        else:
            outcome = "PENDING_VERIFICATION"
        return {
            "schema_version": SCHEMA_VERSION,
            "dataset_id": self.dataset_name,
            "mode": self.spec.acquisition_mode,
            "dry_run": dry_run,
            "offline": offline,
            "outcome": outcome,
            "source_url": self.spec.source_url,
            "blocker": self.spec.blocker,
            "credentials_environment_variable": "KAGGLE_CONFIG_DIR"
            if self.spec.acquisition_mode == "authenticated_download"
            else "NOT_APPLICABLE",
        }

    def verify_checksums(self) -> JsonRecord:
        """Verify raw files against a tracked or locally generated manifest."""
        manifest_path = self.manifest_root / f"{self.dataset_name}.raw.json"
        if not manifest_path.is_file():
            return report(
                self.dataset_name,
                "checksum",
                [
                    {
                        "level": "file",
                        "code": "CHECKSUM_MANIFEST_MISSING",
                        "message": manifest_path.as_posix(),
                        "severity": "error",
                    }
                ],
            )
        raw = json.loads(manifest_path.read_text(encoding="utf-8"))
        files = raw.get("files", []) if isinstance(raw, dict) else []
        issues: list[JsonRecord] = []
        for entry in files:
            if not isinstance(entry, dict):
                continue
            relative = str(entry.get("path"))
            path = self.raw_directory / relative
            if not path.is_file() or sha256_file(path) != entry.get("sha256"):
                issues.append(
                    {
                        "level": "file",
                        "code": "CHECKSUM_MISMATCH",
                        "message": relative,
                        "severity": "error",
                    }
                )
        return report(self.dataset_name, "checksum", issues)

    def extract(self, *, force: bool = False) -> JsonRecord:
        """Idempotently and safely extract archives found in the raw directory."""
        destination = self.interim_root / self.dataset_name
        archives = [
            path
            for path in self.raw_directory.glob("*")
            if path.suffix.lower() in {".zip", ".tar", ".gz"}
        ]
        if not archives:
            return NotApplicable("extract", "No local supported archive was detected.").to_dict()
        if destination.exists() and any(destination.iterdir()) and not force:
            return {
                "dataset_id": self.dataset_name,
                "status": "ALREADY_EXTRACTED",
                "path": destination.as_posix(),
            }
        extracted: list[str] = []
        for archive in archives:
            extracted.extend(path.as_posix() for path in safe_extract(archive, destination))
        return {"dataset_id": self.dataset_name, "status": "EXTRACTED", "files": extracted}

    def validate_raw(self) -> JsonRecord:
        """Run file-level validation against the declared source contract."""
        return validate_files(self.raw_root, self.spec, raw_directory=self.raw_directory)

    def prepare(self, *, fixture: bool = False, force: bool = False) -> JsonRecord:
        """Prepare verified local raw files or an explicit deterministic contract fixture."""
        if fixture:
            payload = fixture_for(self.dataset_name)
        else:
            raw_validation = self.validate_raw()
            if raw_validation["valid"] is not True:
                return {
                    "schema_version": SCHEMA_VERSION,
                    "dataset_id": self.dataset_name,
                    "status": "BLOCKED_RAW_DATA",
                    "validation": raw_validation,
                    "blocker": self.spec.blocker,
                }
            checksum_validation = self.verify_checksums()
            if checksum_validation["valid"] is not True:
                return {
                    "schema_version": SCHEMA_VERSION,
                    "dataset_id": self.dataset_name,
                    "status": "BLOCKED_CHECKSUM",
                    "validation": checksum_validation,
                }
            real_payload = self.prepare_real_payload()
            if real_payload is None:
                return {
                    "schema_version": SCHEMA_VERSION,
                    "dataset_id": self.dataset_name,
                    "status": "BLOCKED_SCHEMA",
                    "blocker": "A source-faithful real-data parser cannot be implemented until the pending schema is verified.",
                }
            payload = real_payload
        validation = validate_payload(payload, self.spec)
        if validation["valid"] is not True:
            return {
                "dataset_id": self.dataset_name,
                "status": "BLOCKED_VALIDATION",
                "validation": validation,
            }
        if self.prepared_path.exists() and not force:
            existing = json.loads(self.prepared_path.read_text(encoding="utf-8"))
            if existing == payload:
                return {
                    "dataset_id": self.dataset_name,
                    "status": "UNCHANGED",
                    "path": self.prepared_path.as_posix(),
                    "fixture": fixture,
                }
        self.processed_directory.mkdir(parents=True, exist_ok=True)
        self.prepared_path.write_text(
            json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
        )
        self.manifest_root.mkdir(parents=True, exist_ok=True)
        manifest = self._prepared_manifest(payload, validation, fixture=fixture)
        manifest_path = self.manifest_root / f"{self.dataset_name}.prepared.json"
        manifest_path.write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
        )
        return {
            "dataset_id": self.dataset_name,
            "status": "PREPARED_FIXTURE" if fixture else "PREPARED",
            "path": self.prepared_path.as_posix(),
            "manifest": manifest_path.as_posix(),
            "fixture": fixture,
        }

    def prepare_real_payload(self) -> JsonRecord | None:
        """Return a canonical payload when the dataset-specific raw schema is verified."""
        return None

    def _prepared_manifest(
        self, payload: JsonRecord, validation: JsonRecord, *, fixture: bool
    ) -> JsonRecord:
        stats = self._statistics(payload)
        return {
            "schema_version": SCHEMA_VERSION,
            "dataset_id": self.dataset_name,
            "dataset_version": self.dataset_version,
            "source": self.spec.source_url,
            "acquisition_timestamp": "NOT_AVAILABLE_CONTRACT_FIXTURE"
            if fixture
            else "RECORDED_IN_RAW_MANIFEST",
            "archive_checksum": "NOT_APPLICABLE_CONTRACT_FIXTURE"
            if fixture
            else "SEE_RAW_MANIFEST",
            "file_checksums": []
            if fixture
            else file_manifest(
                [self.raw_directory / name for name in self.spec.required_files],
                self.raw_directory,
            ),
            "extraction_tool_version": "NOT_APPLICABLE_CONTRACT_FIXTURE"
            if fixture
            else "CETRA_SAFE_EXTRACT_1",
            "adapter_version": ADAPTER_VERSION,
            "preparation_configuration_checksum": stable_sha256({"fixture": fixture}),
            "git_commit": "UNCOMMITTED_WORKTREE",
            "output_file_checksums": [{"path": "canonical.json", "sha256": stable_sha256(payload)}],
            "row_counts": stats,
            "validation_status": "PASS" if validation["valid"] is True else "FAIL",
            "warnings": validation["issues"],
            "blocker_state": "REAL_DATA_NOT_ACQUIRED" if fixture else "NONE",
            "fixture": fixture,
        }

    def validate_prepared(self) -> JsonRecord:
        """Validate the locally prepared canonical payload."""
        if not self.prepared_path.is_file():
            return report(
                self.dataset_name,
                "prepared",
                [
                    {
                        "level": "file",
                        "code": "PREPARED_FILE_MISSING",
                        "message": self.prepared_path.as_posix(),
                        "severity": "error",
                    }
                ],
            )
        return validate_payload(self._load_payload(), self.spec)

    def _load_payload(self) -> JsonRecord:
        value = json.loads(self.prepared_path.read_text(encoding="utf-8"))
        return cast(JsonRecord, value)

    def load_metadata(self) -> JsonRecord:
        """Load canonical dataset metadata."""
        value = self._load_payload().get("metadata", {})
        return cast(JsonRecord, value)

    def _load_or_na(self, key: str, capability: bool, reason: str) -> object:
        if not capability:
            return NotApplicable(key, reason)
        return self._load_payload().get(key, [])

    def load_nodes(self) -> object:
        """Load native graph nodes or a typed non-applicable result."""
        return self._load_or_na(
            "nodes",
            self.spec.capabilities.supports_native_graph
            or self.spec.capabilities.supports_node_labels,
            "Dataset has no native node/account table in Phase 2.",
        )

    def load_edges(self) -> object:
        """Load native graph edges or a typed non-applicable result."""
        return self._load_or_na(
            "edges",
            self.spec.capabilities.supports_native_graph,
            "Dataset has no native graph edges in Phase 2.",
        )

    def load_labels(self) -> object:
        """Load the dataset's declared labels."""
        return self._load_payload().get("labels", [])

    def load_subgraphs(self) -> object:
        """Load subgraph membership and labels when natively supplied."""
        if not self.spec.capabilities.supports_subgraph_labels:
            return NotApplicable("subgraphs", "Dataset has no native subgraph labels.")
        payload = self._load_payload()
        return {
            "memberships": payload.get("subgraph_memberships", []),
            "labels": payload.get("subgraph_labels", []),
        }

    def load_typologies(self) -> object:
        """Load source-defined typologies when natively supplied."""
        return self._load_or_na(
            "typologies",
            self.spec.capabilities.supports_typology_labels,
            "Dataset has no verified native typology labels.",
        )

    def statistics(self) -> JsonRecord:
        """Generate leakage-insensitive statistics from a prepared local payload."""
        if not self.prepared_path.is_file():
            return {
                "dataset_id": self.dataset_name,
                "status": "NOT_AVAILABLE",
                "reason": "prepared artifact absent",
            }
        return self._statistics(self._load_payload())

    def _statistics(self, payload: JsonRecord) -> JsonRecord:
        labels = payload.get("labels", [])
        label_values = (
            [str(item.get("label")) for item in labels if isinstance(item, dict)]
            if isinstance(labels, list)
            else []
        )
        keys = (
            "nodes",
            "edges",
            "transactions",
            "entities",
            "subgraph_memberships",
            "subgraph_labels",
            "typologies",
            "relations",
            "feature_schema",
        )
        result: JsonRecord = {
            "dataset_id": self.dataset_name,
            "fixture": bool(
                cast(dict[str, JsonValue], payload.get("metadata", {})).get("fixture", False)
            ),
            "class_distribution": {
                name: label_values.count(name) for name in sorted(set(label_values))
            },
            "unknown_label_count": label_values.count("unknown"),
        }
        for key in keys:
            value = payload.get(key, [])
            result[f"{key}_count"] = len(value) if isinstance(value, list) else "NOT_AVAILABLE"
        return result

    def status(self) -> JsonRecord:
        """Return an evidence-based lifecycle state for local real data."""
        local = self.detect_local_files()
        if local["complete"] is True:
            state = DatasetLifecycle.ACQUIRED
        elif self.spec.acquisition_mode == "authenticated_download":
            state = DatasetLifecycle.CREDENTIALS_REQUIRED
        elif self.spec.acquisition_mode == "manual_download":
            state = DatasetLifecycle.MANUAL_DOWNLOAD_REQUIRED
        elif self.spec.acquisition_mode == "unavailable":
            state = DatasetLifecycle.BLOCKED_ACCESS
        elif self.spec.acquisition_mode == "generator_execution":
            state = DatasetLifecycle.DOWNLOAD_AVAILABLE
        else:
            state = DatasetLifecycle.REFERENCED_NOT_ACQUIRED
        return {
            "dataset_id": self.dataset_name,
            "lifecycle": state.value,
            "real_data_ready": False,
            "local": local,
            "blocker": self.spec.blocker,
        }

    def clean_interim(self) -> JsonRecord:
        """Remove only this adapter's restartable interim outputs."""
        target = (self.interim_root / self.dataset_name).resolve()
        root = self.interim_root.resolve()
        if root not in target.parents:
            raise ValueError("refusing to clean outside interim root")
        if target.exists():
            shutil.rmtree(target)
        return {"dataset_id": self.dataset_name, "status": "CLEAN", "path": target.as_posix()}

    def fingerprint(self) -> JsonRecord:
        """Fingerprint raw content, adapter logic, configuration, and schema version."""
        raw_files = [
            self.raw_directory / name
            for name in self.spec.required_files
            if (self.raw_directory / name).is_file()
        ]
        inputs: JsonRecord = {
            "dataset_id": self.dataset_name,
            "dataset_version": self.dataset_version,
            "raw_files": file_manifest(raw_files, self.raw_directory) if raw_files else [],
            "adapter_version": ADAPTER_VERSION,
            "configuration": {"raw_filenames": list(self.spec.required_files)},
            "schema_version": SCHEMA_VERSION,
        }
        return {
            "schema_version": SCHEMA_VERSION,
            "dataset_id": self.dataset_name,
            "fingerprint": stable_sha256(inputs),
            "inputs": inputs,
        }

    def adapt(self, source: Path, config: dict[str, object]) -> JsonRecord:
        """Compatibility shim for the Phase 1 adapter protocol."""
        return {
            "dataset_id": self.dataset_name,
            "source": source.as_posix(),
            "configuration": config,
            "status": "USE_PHASE2_LIFECYCLE",
        }
