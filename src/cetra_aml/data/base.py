"""Common adapter implementation with honest fixture and blocker handling."""

from __future__ import annotations

import csv
import json
import shutil
from collections import Counter
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import ClassVar, cast

import yaml

from cetra_aml.data.fixtures import fixture_for
from cetra_aml.data.integrity import file_manifest, safe_extract, sha256_file, stable_sha256
from cetra_aml.data.models import (
    DatasetDiscoveryState,
    DatasetInspection,
    DatasetLifecycle,
    DatasetSpec,
    JsonRecord,
    JsonValue,
    NotApplicable,
)
from cetra_aml.data.validation import issue, report, validate_files, validate_payload

ADAPTER_VERSION = "2.0.0"
SCHEMA_VERSION = "1.0.0"


class BaseDatasetAdapter:
    """Implement shared local detection, integrity, preparation, and load operations."""

    REQUIRED_COLUMNS: ClassVar[dict[str, frozenset[str]]] = {}
    HEADERLESS_FILES: ClassVar[frozenset[str]] = frozenset()
    ALLOWED_DUPLICATE_COLUMNS: ClassVar[dict[str, frozenset[str]]] = {}
    MAX_EAGER_PREPARE_BYTES: ClassVar[int] = 256 * 1024 * 1024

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
    def dataset_id(self) -> str:
        """Return the stable project-internal dataset identifier."""
        return self.dataset_name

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

    def metadata(self) -> JsonRecord:
        """Return common metadata and source state through the unified interface."""
        return {**self.describe(), "source": self.source_manifest()}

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

    def detect_local_files(self, path: Path | None = None) -> JsonRecord:
        """Report required-file presence without claiming acquisition."""
        directory = path or self.raw_directory
        present = [name for name in self.spec.required_files if (directory / name).is_file()]
        missing = [name for name in self.spec.required_files if name not in present]
        return {
            "dataset_id": self.dataset_name,
            "raw_directory": directory.as_posix(),
            "present": present,
            "missing": missing,
            "complete": not missing,
        }

    def discover(self, path: Path | None = None) -> JsonRecord:
        """Discover an optional raw directory without reading dataset contents."""
        detection = self.detect_local_files(path)
        present = cast(list[str], detection["present"])
        missing = cast(list[str], detection["missing"])
        directory = Path(str(detection["raw_directory"]))
        all_files = (
            sorted(item.name for item in directory.iterdir() if item.is_file())
            if directory.is_dir()
            else []
        )
        provenance_names = {
            "source.txt",
            "readme.txt",
            "readme.md",
            "manifest.txt",
            "metadata.json",
        }
        unexpected = [
            name
            for name in all_files
            if name not in self.spec.required_files and name.lower() not in provenance_names
        ]
        inspected_names = sorted(set(present) | set(unexpected))
        zero_byte = [name for name in inspected_names if (directory / name).stat().st_size == 0]
        if zero_byte:
            state = DatasetDiscoveryState.INVALID
        elif not present and not unexpected:
            state = DatasetDiscoveryState.ABSENT
        elif missing or unexpected:
            state = DatasetDiscoveryState.PARTIAL
        else:
            state = DatasetDiscoveryState.PRESENT
        return {
            **detection,
            "discovery_state": state.value,
            "unexpected_data_files": unexpected,
            "zero_byte": zero_byte,
        }

    def _inspect_file(self, path: Path, *, max_rows: int) -> JsonRecord:
        record: JsonRecord = {
            "path": path.name,
            "bytes": path.stat().st_size,
            "suffix": path.suffix.lower(),
            "zero_byte": path.stat().st_size == 0,
        }
        if path.suffix.lower() not in {".csv", ".tsv", ".txt"} or path.stat().st_size == 0:
            record["sampled_rows"] = 0
            return record
        delimiter = "\t" if path.suffix.lower() == ".tsv" else ","
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, delimiter=delimiter)
            first = next(reader, [])
            headerless = path.name in self.HEADERLESS_FILES
            header = [] if headerless else first
            sampled = 1 if headerless and first else 0
            for _ in reader:
                sampled += 1
                if sampled >= max_rows:
                    break
        duplicates = sorted(name for name, count in Counter(header).items() if count > 1)
        record.update(
            {
                "header": header if header else "SOURCE_HAS_NO_HEADER",
                "column_count": len(first),
                "duplicate_columns": duplicates,
                "sampled_rows": sampled,
                "row_count_complete": False,
            }
        )
        return record

    def inspect(
        self,
        path: Path | None = None,
        *,
        max_rows: int = 5,
        max_files: int = 50,
    ) -> JsonRecord:
        """Inspect file metadata and bounded CSV headers/rows without eager loading."""
        if max_rows <= 0 or max_files <= 0:
            raise ValueError("inspection limits must be positive")
        discovery = self.discover(path)
        directory = Path(str(discovery["raw_directory"]))
        inspection_names = sorted(
            set(cast(list[str], discovery["present"]))
            | set(cast(list[str], discovery["unexpected_data_files"]))
        )
        files = tuple(
            self._inspect_file(directory / name, max_rows=max_rows)
            for name in inspection_names[:max_files]
        )
        return DatasetInspection(
            dataset_id=self.dataset_name,
            discovery_state=DatasetDiscoveryState(str(discovery["discovery_state"])),
            raw_directory=directory.as_posix(),
            required_files=self.spec.required_files,
            present_files=tuple(cast(list[str], discovery["present"])),
            missing_files=tuple(cast(list[str], discovery["missing"])),
            files=files,
            max_rows_per_file=max_rows,
            max_files=max_files,
        ).to_dict()

    def iter_csv_rows(self, filename: str, *, max_rows: int | None = None) -> Iterator[JsonRecord]:
        """Stream a declared CSV table with an optional hard row bound."""
        if filename not in self.required_raw_files():
            raise ValueError(f"undeclared raw table for {self.dataset_name}: {filename}")
        if max_rows is not None and max_rows <= 0:
            raise ValueError("max_rows must be positive when supplied")
        path = self.raw_directory / filename
        if not path.is_file():
            raise FileNotFoundError(path)
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            for index, row in enumerate(csv.DictReader(stream)):
                if max_rows is not None and index >= max_rows:
                    break
                yield {str(key): value for key, value in row.items() if key is not None}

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
            project = Path(__file__).resolve().parents[3]
            central = project / "data_registry/checksums/raw/local_raw_files.jsonl"
            project_data = project / "data"
            try:
                relative_directory = self.raw_directory.resolve().relative_to(
                    project_data.resolve()
                )
            except ValueError:
                relative_directory = None
            if relative_directory is not None and central.is_file():
                entries = [
                    json.loads(line)
                    for line in central.read_text(encoding="utf-8").splitlines()
                    if line
                ]
                by_path = {str(entry.get("relative_path")): entry for entry in entries}
                central_issues: list[JsonRecord] = []
                checked = 0
                for filename in self.spec.required_files:
                    relative = (relative_directory / filename).as_posix()
                    entry = by_path.get(relative)
                    path = self.raw_directory / filename
                    if entry is None:
                        central_issues.append(
                            {
                                "level": "file",
                                "code": "CHECKSUM_ENTRY_MISSING",
                                "message": relative,
                                "severity": "error",
                            }
                        )
                    elif not path.is_file() or sha256_file(path) != entry.get("sha256"):
                        central_issues.append(
                            {
                                "level": "file",
                                "code": "CHECKSUM_MISMATCH",
                                "message": relative,
                                "severity": "error",
                            }
                        )
                    else:
                        checked += 1
                result = report(self.dataset_name, "checksum", central_issues)
                result["checked_file_count"] = checked
                result["manifest"] = central.relative_to(project).as_posix()
                return result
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
        result = self._validate_registered_raw() or validate_files(
            self.raw_root, self.spec, raw_directory=self.raw_directory
        )
        issues = cast(list[JsonRecord], result["issues"])
        if result["valid"] is True:
            inspection = self.inspect(max_rows=1)
            for file_record in cast(list[JsonRecord], inspection["files"]):
                filename = str(file_record["path"])
                duplicates = cast(list[str], file_record.get("duplicate_columns", []))
                allowed = self.ALLOWED_DUPLICATE_COLUMNS.get(filename, frozenset())
                unexpected = sorted(set(duplicates) - allowed)
                if unexpected:
                    issues.append(
                        {
                            "level": "schema",
                            "code": "DUPLICATE_COLUMN_NAME",
                            "message": f"{filename}: {unexpected}",
                            "severity": "error",
                        }
                    )
                for duplicate in sorted(set(duplicates) & allowed):
                    issues.append(
                        {
                            "level": "schema",
                            "code": "KNOWN_DUPLICATE_COLUMN_NAME",
                            "message": f"{filename}: {duplicate}; adapter resolves by source position",
                            "severity": "warning",
                        }
                    )
                header = file_record.get("header")
                required = self.REQUIRED_COLUMNS.get(filename, frozenset())
                if isinstance(header, list):
                    missing = sorted(required - set(str(value) for value in header))
                    if missing:
                        issues.append(
                            {
                                "level": "schema",
                                "code": "MISSING_REQUIRED_COLUMN",
                                "message": f"{filename}: {missing}",
                                "severity": "error",
                            }
                        )
        return report(self.dataset_name, "raw", issues)

    def _validate_registered_raw(self) -> JsonRecord | None:
        """Reuse a fresh local digest only when registered size and mtime still match."""
        root = Path(__file__).resolve().parents[3]
        data_root = (root / "data").resolve()
        try:
            self.raw_directory.resolve().relative_to(data_root)
        except ValueError:
            return None
        registry_path = root / "data_registry/checksums/raw/local_raw_files.jsonl"
        if not registry_path.is_file():
            return None
        records = {
            str(record["relative_path"]): record
            for line in registry_path.read_text(encoding="utf-8").splitlines()
            if line
            for record in [cast(JsonRecord, json.loads(line))]
        }
        issues: list[JsonRecord] = []
        digests: dict[str, str] = {}
        for filename in self.required_raw_files():
            path = self.raw_directory / filename
            if not path.is_file():
                issues.append(issue("file", "MISSING_REQUIRED_FILE", filename))
                continue
            stat = path.stat()
            if stat.st_size == 0:
                issues.append(issue("file", "EMPTY_FILE", filename))
            if path.suffix.lower() not in {
                ".csv",
                ".mat",
                ".json",
                ".txt",
                ".zip",
                ".gz",
                ".tar",
            }:
                issues.append(issue("file", "UNEXPECTED_EXTENSION", filename))
            relative = path.resolve().relative_to(data_root).as_posix()
            record = records.get(relative)
            modified = datetime.fromtimestamp(stat.st_mtime, tz=UTC).isoformat()
            if record is None:
                issues.append(issue("integrity", "CHECKSUM_REGISTRY_ENTRY_MISSING", filename))
                continue
            digest = str(record.get("sha256", ""))
            if (
                record.get("byte_size") != stat.st_size
                or record.get("modified_time") != modified
                or len(digest) != 64
            ):
                issues.append(issue("integrity", "INCREMENTAL_INTEGRITY_MISMATCH", filename))
                continue
            if digest in digests:
                issues.append(
                    issue(
                        "file",
                        "DUPLICATE_FILE_CONTENT",
                        f"{filename} duplicates {digests[digest]}",
                    )
                )
            digests[digest] = filename
        return report(self.dataset_name, "raw_incremental", issues)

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
            required_bytes = sum(
                (self.raw_directory / name).stat().st_size for name in self.spec.required_files
            )
            if required_bytes > self.MAX_EAGER_PREPARE_BYTES:
                return {
                    "schema_version": SCHEMA_VERSION,
                    "dataset_id": self.dataset_name,
                    "status": "BLOCKED_SCALE",
                    "required_bytes": required_bytes,
                    "max_eager_prepare_bytes": self.MAX_EAGER_PREPARE_BYTES,
                    "blocker": "Eager canonical JSON preparation is disabled; use a dataset-specific streaming preparation pipeline.",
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

    def load(self, component: str = "metadata") -> object:
        """Load one canonical handoff component through the unified interface."""
        loaders = {
            "metadata": self.load_metadata,
            "nodes": self.load_nodes,
            "edges": self.load_edges,
            "labels": self.load_labels,
            "subgraphs": self.load_subgraphs,
            "typologies": self.load_typologies,
        }
        try:
            return loaders[component]()
        except KeyError as exc:
            raise ValueError(f"unsupported canonical component: {component}") from exc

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
        registry_fields: JsonRecord = {}
        registry_path = Path(__file__).resolve().parents[3] / "data_registry/datasets.yaml"
        if registry_path.is_file():
            registry = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
            records = registry.get("datasets", []) if isinstance(registry, dict) else []
            record = next(
                (
                    item
                    for item in records
                    if isinstance(item, dict) and item.get("id") == self.dataset_name
                ),
                {},
            )
            for key in (
                "source_status",
                "licence_status",
                "acquisition_status",
                "checksum_status",
                "schema_status",
                "adapter_status",
                "real_data_validation_status",
            ):
                if key in record:
                    registry_fields[key] = record[key]
        return {
            "dataset_id": self.dataset_name,
            "lifecycle": state.value,
            **registry_fields,
            "integration_complete": registry_fields.get("real_data_validation_status")
            == "PASS_LOCAL_EXAMPLE",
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
