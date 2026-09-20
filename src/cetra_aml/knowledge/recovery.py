"""Phase 12 recovery: bounded identity checks, official API matching and v2 integrity."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import UTC, date, datetime
from html import unescape
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from uuid import UUID

import jsonschema  # type: ignore[import-untyped]
import yaml

from cetra_aml.knowledge.provenance import (
    ROOT,
    file_sha256,
    fingerprint,
    local_path,
    official_url,
    read,
    require,
)

V1 = "phase12-corpus-v1-2026-09-05"
V1_FINGERPRINT = "817b31d6847ba371de6411e3642b3ab92c955530f258e357d1d9d67e984ab0f2"
V2 = "phase12-corpus-v2-2026-09-06"
REGISTRY = "knowledge_registry/phase12_v2_sources.json"
SNAPSHOT = "knowledge_registry/phase12_v2_snapshot.json"
EVIDENCE = "evaluation_registry/phase12_recovery_evidence.json"
SCHEMA = "src/cetra_aml/schemas/phase12_recovery.schema.json"
FATF_RULES = {
    "FATF_REC_2026": (
        "international standards on combating money laundering",
        "updated june 2026",
        "FATF (2012-2026)",
    ),
    "FATF_VASP_2021": ("updated guidance for a risk based approach", "october 2021", "FATF (2021)"),
    "FATF_UPDATE_2026": ("targeted update on implementation", "july 2026", "FATF (2026)"),
    "FATF_DEFI_2026": ("targeted report on regulatory challenges", "july 2026", "FATF (2026)"),
}
TOPIC_TERMS = {
    "AML": ["money laundering"],
    "CFT": ["terrorist financing", "financing of terrorism"],
    "RISK_BASED_APPROACH": ["risk based approach"],
    "TRAVEL_RULE": ["travel rule"],
    "REGULATORY_SUPERVISION": ["supervision", "supervisory"],
    "VIRTUAL_ASSET": ["virtual assets"],
    "VASP": ["virtual asset service providers", "vasps"],
    "P2P": ["peer to peer"],
    "DEFI": ["decentralised finance"],
    "RANSOMWARE": ["ransomware"],
    "LAUNDERING_SERVICE": ["money laundering networks", "money laundering services"],
}
DOJ_IDS = {"DOJ_AUDIA6_2026", "DOJ_SCAM_FORFEITURE_2026", "DOJ_FORCE_2015"}


def normalized_identity(value: str) -> str:
    """Normalize only HTML entities and whitespace; preserve title wording and punctuation."""
    return " ".join(unescape(value).split())


def words(value: str) -> str:
    """Normalize punctuation for bounded PDF identity-token checks, not source text."""
    return " ".join(re.sub(r"[^a-z0-9]+", " ", value.casefold()).split())


def identify_fatf_pages(pages: list[str]) -> dict[str, Any]:
    """Identify one of four predeclared FATF publications from cover/imprint text."""
    require(bool(pages) and len(pages) <= 8, "identity probe exceeds eight pages")
    cover = words(pages[0])
    imprint = words(" ".join(pages[:3]))
    require("financial action task force" in imprint and "fatf" in imprint, "not FATF identity")
    matches = [
        sid
        for sid, (title, version, cite) in FATF_RULES.items()
        if words(title) in cover and words(version) in cover and words(cite) in imprint
    ]
    require(len(matches) == 1, "wrong, ambiguous or stale FATF publication/version")
    sid = matches[0]
    require("citing reference" in imprint, "FATF citing reference absent")
    topics = {}
    for tag, terms in TOPIC_TERMS.items():
        for i, page in enumerate(pages, 1):
            if any(words(term) in words(page) for term in terms):
                topics[tag] = i
                break
    return {
        "source_id": sid,
        "document_version_observed": FATF_RULES[sid][1],
        "citing_reference": FATF_RULES[sid][2],
        "native_text_available": True,
        "identity_result": "PASSED",
        "identity_pages": [1, 2],
        "probe_page_count": len(pages),
        "topic_pages": topics,
        "embedded_rights_notice": "ALL_RIGHTS_RESERVED"
        if "all rights reserved" in imprint
        else "UNKNOWN",
    }


def inspect_manual_pdf(path: Path) -> dict[str, Any]:
    """Verify PDF bytes and bounded native identity text; never extract a full corpus."""
    from pypdf import PdfReader

    require(path.stat().st_size > 0, "empty manual PDF")
    with path.open("rb") as stream:
        require(stream.read(5) == b"%PDF-", "wrong PDF magic")
    reader = PdfReader(path)
    require(not reader.is_encrypted and len(reader.pages) > 0, "unreadable PDF")
    pages = [reader.pages[i].extract_text() or "" for i in range(min(8, len(reader.pages)))]
    result = identify_fatf_pages(pages)
    result.update(
        filename=path.name,
        content_length=path.stat().st_size,
        page_count=len(reader.pages),
        raw_sha256=file_sha256(path),
    )
    return result


def inspect_manual_inputs(paths: list[Path]) -> list[dict[str, Any]]:
    """Inspect each unique checksum once; retain duplicate names without deleting files."""
    seen: dict[str, dict[str, Any]] = {}
    result = []
    for path in sorted(paths):
        checksum = file_sha256(path)
        if checksum in seen:
            item = dict(
                seen[checksum],
                filename=path.name,
                manual_input_path=path.as_posix(),
                input_status="DUPLICATE_IDENTICAL_MANUAL_INPUT",
            )
        else:
            item = dict(
                inspect_manual_pdf(path),
                manual_input_path=path.as_posix(),
                input_status="VALIDATED_MANUAL_INPUT",
            )
            seen[checksum] = item
        result.append(item)
    return result


def canonical_doj_url(url: str) -> str:
    """Normalize the official www host alias only; never accept a different article path."""
    official_url(url, "DOJ")
    parsed = urlsplit(url)
    require(not parsed.query and not parsed.fragment, "unexpected DOJ article URL query")
    return "https://www.justice.gov" + parsed.path.rstrip("/")


def match_doj(payload: bytes, expected: dict[str, Any]) -> dict[str, Any]:
    """Select exactly one API record by full title, UTC date, canonical URL and UUID."""
    require(len(payload) <= 8 * 1024 * 1024, "oversized DOJ response")
    data = json.loads(payload)
    require(
        isinstance(data, dict)
        and data.get("metadata", {}).get("responseInfo", {}).get("status") == 200,
        "DOJ API failure",
    )
    rows = data.get("results")
    require(isinstance(rows, list) and len(rows) <= 5, "unbounded or malformed API results")
    matches = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        if normalized_identity(str(row.get("title", ""))) != normalized_identity(
            expected["canonical_title"]
        ):
            continue
        if canonical_doj_url(str(row.get("url", ""))) != canonical_doj_url(
            expected["official_url"]
        ):
            continue
        published = datetime.fromtimestamp(int(row["date"]), UTC).date().isoformat()
        if published != expected["publication_date"]:
            continue
        identifier = str(UUID(row["uuid"]))
        body = row.get("body")
        if not isinstance(body, str):
            raise ValueError("missing DOJ article body")
        require(isinstance(body, str) and len(body.strip()) > 200, "missing DOJ article body")
        require(
            "bm-verify" not in body.casefold() and "bot verification" not in body.casefold(),
            "bot HTML is not evidence",
        )
        required = {
            "DOJ_AUDIA6_2026": ["alleg", "charged"],
            "DOJ_SCAM_FORFEITURE_2026": ["civil forfeiture"],
            "DOJ_FORCE_2015": ["sentenced"],
        }
        require(
            all(term in body.casefold() for term in required[expected["source_id"]]),
            "procedural language absent",
        )
        matches.append(
            {
                "uuid": identifier,
                "canonical_url": row["url"],
                "title": row["title"],
                "publication_date": published,
                "body_chars": len(body),
                "body_sha256": hashlib.sha256(body.encode()).hexdigest(),
                "procedural_status": expected["procedural_status"],
            }
        )
    require(len(matches) == 1, "DOJ title/date/URL match missing or ambiguous")
    return matches[0]


def schema_validate(value: Any, definition: str, root: Path = ROOT) -> None:
    """Validate a recovery artifact with the independently versioned v2 schema."""
    schema = read(root / SCHEMA)
    schema["$ref"] = "#/$defs/" + definition
    jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker()).validate(
        value
    )


def validate_recovery(
    root: Path = ROOT, *, real_local: bool = False, require_ready: bool = False
) -> None:
    """Verify historical immutability, all source gates and source-only Phase 13 readiness."""
    snapshot = read(root / SNAPSHOT)
    registry = read(root / REGISTRY)
    evidence = read(root / EVIDENCE)
    for record, definition in [
        (snapshot, "snapshot"),
        (registry, "registry"),
        (evidence, "evidence"),
    ]:
        schema_validate(record, definition, root)
    require(
        snapshot["fingerprint"]
        == fingerprint({k: v for k, v in snapshot.items() if k != "fingerprint"}),
        "v2 fingerprint mismatch",
    )
    require(
        read(root / "knowledge_registry/phase12_snapshot.json")["fingerprint"] == V1_FINGERPRINT,
        "v1 fingerprint changed",
    )
    for path, checksum in snapshot["preserved_v1_artifacts"].items():
        require(file_sha256(root / path) == checksum, "historical artifact changed: " + path)
    require(snapshot["registry_sha256"] == file_sha256(root / REGISTRY), "v2 registry changed")
    require(
        snapshot["audit_sha256"]
        == file_sha256(root / "evaluation_registry/phase12_recovery_audit.json"),
        "recovery audit changed",
    )
    require(
        snapshot["coverage_sha256"]
        == file_sha256(root / "knowledge_registry/phase12_v2_coverage.json"),
        "coverage changed",
    )
    require(
        snapshot["experiment_records_sha256"]
        == file_sha256(root / "evaluation_registry/phase12_recovery_experiment_records.json"),
        "activity records changed",
    )
    require(
        evidence["snapshot_fingerprint"] == snapshot["fingerprint"], "evidence/snapshot mismatch"
    )
    for path, checksum in evidence["artifacts"].items():
        historical = {
            "src/cetra_aml/knowledge/recovery.py": "knowledge_registry/history/phase12r_recovery.py.txt",
            "scripts/validate_phase12.py": "knowledge_registry/history/phase12r_validator.py.txt",
        }.get(path, path)
        require(
            file_sha256(root / historical) == checksum, "recovery implementation changed: " + path
        )
    old_sources = read(root / "knowledge_registry/phase12_sources.json")["sources"]
    old = {s["source_id"]: s for s in old_sources}
    sources = registry["sources"]
    require([s["source_id"] for s in sources] == list(old), "source expansion or missing identity")
    checksums = set()
    topics = read(root / "knowledge_registry/phase12_taxonomy.json")["topics"]
    for s in sources:
        schema_validate(s, "source", root)
        require(
            s["snapshot_id"] == V2 and s["snapshot_date"] == "2026-09-06", "wrong source snapshot"
        )
        require(s["raw_sha256"] not in checksums, "duplicate canonical publication")
        checksums.add(s["raw_sha256"])
        official_url(s["official_url"], s["authority"])
        require(s["authority"] == old[s["source_id"]]["authority"], "authority changed")
        require(s["jurisdiction"] == old[s["source_id"]]["jurisdiction"], "jurisdiction changed")
        require(
            s["procedural_status"] == old[s["source_id"]]["procedural_status"],
            "procedural status changed",
        )
        require(
            s["document_status"] == old[s["source_id"]]["document_status"], "source role changed"
        )
        require(
            not s["raw_file_commit_allowed"] and not s["normalized_text_commit_allowed"],
            "unsafe redistribution",
        )
        require(
            not s["canonical_grounding_allowed"] and s["extracted_text_sha256"] == "UNKNOWN",
            "Phase 13 execution",
        )
        require(
            s["acquisition_status"] == "ACQUIRED" and s["identity_check"] == "PASSED",
            "source acquisition incomplete",
        )
        require(set(s["topic_tags"]) <= set(topics), "uncontrolled topic")
        r = s["recovery"]
        require(
            r["lawful_local_processing_status"] == "PERMITTED_LOCAL_RESEARCH_ONLY",
            "local processing unresolved",
        )
        stamp = datetime.fromisoformat(r["ingested_at"])
        require(
            stamp.tzinfo is not None and stamp.date() <= date(2026, 9, 6), "invalid ingestion date"
        )
        if r["method"] == "REUSE_V1_BY_CHECKSUM":
            require(
                old[s["source_id"]]["acquisition_status"] == "ACQUIRED", "reused invalid v1 source"
            )
            unchanged = {
                k: v
                for k, v in s.items()
                if k not in ("schema_version", "snapshot_id", "snapshot_date", "recovery")
            }
            require(
                unchanged
                == {
                    k: v
                    for k, v in old[s["source_id"]].items()
                    if k not in ("schema_version", "snapshot_id", "snapshot_date")
                },
                "reused source metadata changed",
            )
        elif r["method"] == "MANUAL_OFFICIAL_BROWSER_DOWNLOAD":
            require(
                s["source_id"] in FATF_RULES
                and r["manual_acquisition"]
                and s["retrieved_at"] == "UNKNOWN",
                "manual provenance misrepresented",
            )
            require(
                r["identity"]["source_id"] == s["source_id"]
                and r["identity"]["raw_sha256"] == s["raw_sha256"],
                "manual identity mismatch",
            )
            require(
                r["identity"]["document_version_observed"] == FATF_RULES[s["source_id"]][1],
                "wrong FATF version",
            )
            require(
                set(s["topic_tags"]) <= set(r["identity"]["topic_pages"]), "unsupported FATF topic"
            )
        else:
            require(
                s["source_id"] in DOJ_IDS and s["mime_type"] == "application/json",
                "wrong API source",
            )
            official_url(r["api_url"], "DOJ")
            require(
                urlsplit(r["api_url"]).path == "/api/v1/press_releases.json",
                "unexpected API endpoint",
            )
            require(
                r["identity"]["publication_date"] == s["publication_date"]
                and r["identity"]["procedural_status"] == s["procedural_status"],
                "DOJ date/status mismatch",
            )
            require(
                canonical_doj_url(r["identity"]["canonical_url"])
                == canonical_doj_url(s["official_url"]),
                "DOJ URL mismatch",
            )
            require(
                normalized_identity(r["identity"]["title"])
                == normalized_identity(s["canonical_title"]),
                "DOJ title mismatch",
            )
            require(
                r["api_uuid"] == r["identity"]["uuid"] and bool(UUID(r["api_uuid"])),
                "DOJ record identity mismatch",
            )
        if s["source_id"] == "FATF_VASP_2021":
            require(
                s["currentness"] == "HISTORICAL_WITH_CONTEXT"
                and s["requires_companion_source"] == ["FATF_REC_2026"],
                "historical companion lost",
            )
        if real_local:
            path = local_path(root, s["raw_path"])
            require(
                file_sha256(path) == s["raw_sha256"] and path.stat().st_size == s["content_length"],
                "raw checksum mismatch",
            )
            if r["method"] == "MANUAL_OFFICIAL_BROWSER_DOWNLOAD":
                observed = inspect_manual_pdf(path)
                for key in (
                    "source_id",
                    "raw_sha256",
                    "page_count",
                    "document_version_observed",
                    "topic_pages",
                ):
                    require(observed[key] == r["identity"][key], "manual probe changed: " + key)
            if r["method"] == "OFFICIAL_DOJ_NEWS_API":
                require(
                    match_doj(path.read_bytes(), old[s["source_id"]]) == r["identity"],
                    "API identity not reproducible",
                )
    require(
        snapshot["source_checksums"] == {s["source_id"]: s["raw_sha256"] for s in sources},
        "v2 membership mismatch",
    )
    coverage = read(root / "knowledge_registry/phase12_v2_coverage.json")
    require(set(coverage["topics"]) == set(topics), "topic taxonomy changed")
    for tag, ids in coverage["topics"].items():
        require(
            ids == [s["source_id"] for s in sources if tag in s["topic_tags"]],
            "coverage unsupported",
        )
    tasks = yaml.safe_load(
        (root / "planning/master_work_breakdown.yaml").read_text(encoding="utf-8")
    )["tasks"]
    require(
        {t["id"]: t["status"] for t in tasks if t["phase"] == 12} == evidence["task_statuses"],
        "ledger mismatch",
    )
    phase13 = root / "evaluation_registry/phase13_evidence.json"
    if phase13.exists():
        require(
            {t["id"]: t["status"] for t in tasks if t["phase"] == 13}
            == read(phase13)["task_statuses"],
            "Phase 13 ledger lacks matching evidence",
        )
    else:
        require(
            all(t["status"] == "planned" for t in tasks if t["phase"] == 13),
            "Phase 13 started without evidence",
        )
    require(
        all(
            evidence["compute"][k] == 0
            for k in (
                "llm_calls",
                "embeddings",
                "gpu_runs",
                "predictive_models",
                "fatf_downloads",
                "valid_v1_redownloads",
            )
        ),
        "forbidden work",
    )
    require(
        sum(s["recovery"]["method"] == "REUSE_V1_BY_CHECKSUM" for s in sources) == 11,
        "reuse count mismatch",
    )
    require(sum(s["dynamic_source"] for s in sources) == 2, "structured resources changed")
    require(all(coverage["topics"].values()), "source topic gap")
    audit = read(root / "evaluation_registry/phase12_recovery_audit.json")
    schema_validate(audit, "audit", root)
    require(
        {r["source_id"] for r in audit["quarantine_replacements"]} == DOJ_IDS,
        "replacement identities missing",
    )
    for replacement in audit["quarantine_replacements"]:
        previous = old[replacement["source_id"]]
        current = next(s for s in sources if s["source_id"] == replacement["source_id"])
        require(
            replacement["old_raw_path"] == previous["raw_path"]
            and replacement["old_sha256"] == previous["raw_sha256"],
            "quarantine history changed",
        )
        require(
            replacement["new_sha256"] == current["raw_sha256"]
            and replacement["api_uuid"] == current["recovery"]["api_uuid"],
            "replacement mismatch",
        )
    for attempt in audit["api_attempts"]:
        official_url(attempt["official_api_url"], "DOJ")
        if real_local:
            require(
                file_sha256(local_path(root, attempt["raw_path"])) == attempt["raw_sha256"],
                "API attempt bytes changed",
            )
    for item in audit["manual_inputs"]:
        if real_local:
            require(
                file_sha256(local_path(root, item["manual_input_path"])) == item["raw_sha256"],
                "manual original changed",
            )
    for record in read(root / "evaluation_registry/phase12_recovery_experiment_records.json")[
        "records"
    ]:
        jsonschema.validate(
            record, read(root / "src/cetra_aml/schemas/experiment_result.schema.json")
        )
    require(
        snapshot["source_foundation_ready"] and not snapshot["grounding_ready"],
        "readiness boundaries invalid",
    )
    if require_ready:
        require(len(sources) == 18, "required source set incomplete")
    print(
        "Phase 12R PASS: SOURCE_FOUNDATION_READY; 18 sources; v1 preserved; historical acquisition-only snapshot; later corpus readiness is validated separately."
    )
