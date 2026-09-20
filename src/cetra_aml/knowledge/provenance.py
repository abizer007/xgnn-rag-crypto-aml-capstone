"""Phase 12 source integrity contracts; no corpus parsing or retrieval pipeline."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import jsonschema  # type: ignore[import-untyped]

ROOT = Path(__file__).resolve().parents[3]
SCHEMA = "src/cetra_aml/schemas/phase12.schema.json"
HOSTS = {
    "FATF": {"www.fatf-gafi.org", "fatf-gafi.org"},
    "OFAC": {
        "ofac.treasury.gov",
        "sanctionslist.ofac.treas.gov",
        "sanctionslistservice.ofac.treas.gov",
    },
    "FinCEN": {"www.fincen.gov", "fincen.gov"},
    "DOJ": {"www.justice.gov", "justice.gov"},
}


def require(condition: bool, message: str) -> None:
    """Fail closed with a reviewable integrity error."""
    if not condition:
        raise ValueError(message)


def read(path: Path) -> Any:
    """Read a JSON contract without importing model or dataset infrastructure."""
    return json.loads(path.read_text(encoding="utf-8"))


def fingerprint(value: Any) -> str:
    """Hash canonical JSON; excludes nothing implicitly."""
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    """Stream a raw file checksum with bounded memory."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def freeze_json(path: Path, value: Any) -> None:
    """Create an immutable JSON artifact; identical replay is a no-op."""
    if path.exists():
        require(read(path) == value, f"immutable artifact changed: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def official_url(url: str, authority: str, *, transport: bool = False) -> None:
    """Permit HTTPS on exact authority hosts, rejecting credentials and custom ports."""
    parsed = urlsplit(url)
    require(
        parsed.scheme == "https"
        and (
            parsed.hostname in HOSTS.get(authority, set())
            or (
                transport
                and authority == "OFAC"
                and parsed.hostname
                == "wc2h-sls-prod-public-published.s3.us-gov-west-1.amazonaws.com"
            )
        )
        and parsed.username is None
        and parsed.password is None
        and parsed.port in (None, 443),
        f"untrusted authority host: {parsed.hostname}",
    )


def local_path(root: Path, relative: str) -> Path:
    """Resolve only inside the ignored knowledge tree, including symlink checks."""
    path = (root / relative).resolve()
    boundary = (root / "data/knowledge").resolve()
    require(boundary in path.parents, "source path escapes local knowledge tree")
    return path


def validate_schema(value: Any, definition: str, root: Path = ROOT) -> None:
    """Validate a versioned definition with strict date/time format checking."""
    schema = read(root / SCHEMA)
    schema["$ref"] = f"#/$defs/{definition}"
    jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker()).validate(
        value
    )


def validate_source(source: dict[str, Any], root: Path = ROOT) -> None:
    """Validate authority, scope, currentness and safe redistribution of a source."""
    validate_schema(source, "source", root)
    official_url(source["official_url"], source["authority"])
    if source["final_url"] != "UNKNOWN":
        official_url(source["final_url"], source["authority"], transport=True)
    expected_scope = "GLOBAL_STANDARD" if source["authority"] == "FATF" else "US_FEDERAL"
    require(source["jurisdiction"] == expected_scope, "authority/jurisdiction mismatch")
    if source["publication_date"] != "UNKNOWN":
        require(source["publication_date"] <= source["snapshot_date"], "future publication")
    if source["retrieved_at"] != "UNKNOWN":
        stamp = datetime.fromisoformat(source["retrieved_at"].replace("Z", "+00:00"))
        require(stamp.tzinfo is not None, "retrieval timestamp must carry timezone")
        require(
            stamp.date() <= date.fromisoformat(source["snapshot_date"]), "post-snapshot retrieval"
        )
    if source["redistribution_status"] != "PERMITTED":
        require(
            not source["raw_file_commit_allowed"] and not source["normalized_text_commit_allowed"],
            "unsafe redistribution",
        )
    structured = source["source_kind"] == "STRUCTURED_AUTHORITY_RESOURCE"
    require(source["dynamic_source"] == structured, "dynamic/narrative separation")
    if structured:
        require(
            source["authority"] == "OFAC" and source["document_status"] == "SANCTIONS_DATA",
            "structured authority mismatch",
        )
        require(
            source["freshness_class"] == "DYNAMIC_LIST"
            and source["source_list"] != "NOT_APPLICABLE",
            "missing list identity",
        )
        require(
            source["citation_anchor_status"] == "NOT_APPLICABLE_STRUCTURED",
            "structured data cannot be prose anchors",
        )
    else:
        require(source["source_list"] == "NOT_APPLICABLE", "narrative list identity")
    if source["evidence_class"] == "D":
        require(
            source["procedural_status"] not in ("UNKNOWN", "NOT_APPLICABLE"),
            "missing case procedural status",
        )
        require(
            source["procedural_status_scope"] == "AS_REPORTED_ON_PUBLICATION_DATE",
            "case status must be date-scoped",
        )
    if source["historical_domain_guidance"]:
        require(
            bool(source["requires_companion_source"])
            and source["currentness"] == "HISTORICAL_WITH_CONTEXT",
            "historical guidance lacks current companion",
        )
    if source["acquisition_status"] == "ACQUIRED":
        for key in ("raw_sha256", "retrieved_at", "final_url", "raw_path"):
            require(source[key] != "UNKNOWN", f"acquired source missing {key}")
        require(
            source["content_length"] > 0 and source["identity_check"] == "PASSED",
            "source identity not checked",
        )
    require(source["extracted_text_sha256"] == "UNKNOWN", "extraction belongs to P079")
    require(
        not source["canonical_grounding_allowed"], "grounding requires future anchor validation"
    )


def validate_sources(sources: list[dict[str, Any]], root: Path = ROOT) -> None:
    """Validate collection uniqueness and documented companion relationships."""
    ids: set[str] = set()
    hashes: set[str] = set()
    identities: set[tuple[str, str, str]] = set()
    for source in sources:
        validate_source(source, root)
        require(source["source_id"] not in ids, "duplicate source ID")
        ids.add(source["source_id"])
        if source["acquisition_status"] != "ACQUIRED":
            continue
        identity = (
            source["authority"],
            re.sub(r"\W+", "", source["canonical_title"].casefold()),
            source["document_version"],
        )
        require(
            source["raw_sha256"] not in hashes and identity not in identities,
            "duplicate source representation",
        )
        hashes.add(source["raw_sha256"])
        identities.add(identity)
    for source in sources:
        for companion in source["requires_companion_source"]:
            require(
                companion in ids and companion != source["source_id"], "invalid companion reference"
            )


def validate_anchor_contract(
    anchor: dict[str, Any], block: str, raw_sha256: str, root: Path = ROOT
) -> None:
    """Validate a supplied fixture anchor, without extracting or creating corpus anchors."""
    validate_schema(anchor, "anchor", root)
    require(anchor["raw_sha256"] == raw_sha256, "anchor raw lineage mismatch")
    require(
        anchor["block_sha256"] == hashlib.sha256(block.encode()).hexdigest(), "anchor text mismatch"
    )
    expected = f"{anchor['source_id']}:{raw_sha256[:16]}:p{anchor['page']}:b{anchor['block_index']}"
    require(anchor["anchor_id"] == expected, "anchor identity mismatch")
