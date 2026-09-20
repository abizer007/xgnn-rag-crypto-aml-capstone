"""Bounded official-source downloads with immutable cache and acquisition checks."""

from __future__ import annotations

import io
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from html import unescape
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from cetra_aml.knowledge.provenance import (
    ROOT,
    file_sha256,
    freeze_json,
    local_path,
    official_url,
    read,
    require,
    validate_source,
)

MAX_BYTES = 64 * 1024 * 1024


class AuthorityRedirect(urllib.request.HTTPRedirectHandler):
    """Reject redirects before contacting a host outside the source authority."""

    def __init__(self, authority: str) -> None:
        self.authority = authority
        super().__init__()

    def redirect_request(
        self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str
    ) -> Any:
        official_url(newurl, self.authority, transport=True)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def inspect_payload(payload: bytes, mime: str, source: dict[str, Any]) -> dict[str, Any]:
    """Check basic parseability and declared identity; do not materialize normalized text."""
    require(0 < len(payload) <= MAX_BYTES, "empty or oversized source")
    require(
        mime == source["mime_type"]
        or (source["mime_type"] == "application/xml" and mime == "text/xml"),
        "MIME mismatch",
    )
    facts: dict[str, Any] = {"parser": "stdlib", "page_count": 0, "list_date": "UNKNOWN"}
    if source["mime_type"] == "application/pdf":
        from pypdf import PdfReader

        require(payload.startswith(b"%PDF-"), "not PDF bytes")
        reader = PdfReader(io.BytesIO(payload))
        require(not reader.is_encrypted and len(reader.pages) > 0, "unreadable PDF")
        # Bounded acquisition identity probe only (at most five pages). Full parsing is P079.
        probe = " ".join(page.extract_text() or "" for page in list(reader.pages)[:5])
        facts.update(parser="pypdf-6.10.0-first-five-pages-only", page_count=len(reader.pages))
    elif source["mime_type"] == "application/xml":
        require(
            b"<!DOCTYPE" not in payload.upper() and b"<!ENTITY" not in payload.upper(),
            "XML entities forbidden",
        )
        tree = ET.fromstring(payload)
        require(tree.tag.rsplit("}", 1)[-1] == "sdnList", "wrong sanctions root")
        entries = [e for e in tree if e.tag.rsplit("}", 1)[-1] == "sdnEntry"]
        require(bool(entries), "empty sanctions list")
        for e in tree.iter():
            if e.tag.rsplit("}", 1)[-1] == "Publish_Date":
                facts["list_date"] = e.text or "UNKNOWN"
        facts["entry_count"] = len(entries)
        return facts
    else:
        markup = payload.decode("utf-8", errors="strict")
        require("<html" in markup.lower() and "</html>" in markup.lower(), "incomplete HTML")
        probe = unescape(re.sub(r"<[^>]+>", " ", markup))
    normalized = " ".join(probe.casefold().split())
    for token in source["identity_tokens"]:
        require(" ".join(token.casefold().split()) in normalized, f"identity token absent: {token}")
    require(len(normalized) > 100, "OCR_REQUIRED or unusable source")
    return facts


def acquire(
    source: dict[str, Any], *, root: Path = ROOT, allow_network: bool = False
) -> tuple[dict[str, Any], str]:
    """Reuse a verified URL/version cache or fetch once; never overwrite a historical copy."""
    validate_source(source, root)
    base = f"data/knowledge/{source['snapshot_id']}/{source['source_id']}"
    receipt_path = local_path(root, base + ".receipt.json")
    raw_path = local_path(root, base + ".raw")
    if receipt_path.exists():
        receipt = read(receipt_path)
        old = receipt["source"]
        validate_source(old, root)
        for field in (
            "source_id",
            "official_url",
            "document_version",
            "snapshot_id",
            "identity_tokens",
        ):
            require(old[field] == source[field], f"cache identity changed: {field}")
        require(
            raw_path.is_file() and file_sha256(raw_path) == old["raw_sha256"],
            "cache checksum mismatch",
        )
        require(raw_path.stat().st_size == old["content_length"], "cache length mismatch")
        if source["raw_sha256"] != "UNKNOWN":
            require(source["raw_sha256"] == old["raw_sha256"], "frozen source version mismatch")
        return old, "REUSED" if old["acquisition_status"] == "ACQUIRED" else "QUARANTINED_SOURCE"
    require(not raw_path.exists(), "orphan raw source requires explicit reconciliation")
    require(allow_network, "source unavailable offline")
    official_url(source["official_url"], source["authority"])
    opener = urllib.request.build_opener(AuthorityRedirect(source["authority"]))
    request = urllib.request.Request(
        source["official_url"],
        headers={"User-Agent": "CETRA-AML-Research/phase12", "Accept-Encoding": "identity"},
    )
    with opener.open(request, timeout=30) as response:
        official_url(response.url, source["authority"], transport=True)
        require(response.status == 200, "unsuccessful HTTP retrieval")
        payload = response.read(MAX_BYTES + 1)
        mime = response.headers.get_content_type()
        error = "NONE"
        try:
            facts = inspect_payload(payload, mime, source)
        except ValueError as exc:
            facts = {}
            error = str(exc)
        parts = urlsplit(response.url)
        final_url = urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))
        http = {
            k: response.headers.get(k, "UNKNOWN")
            for k in ("ETag", "Last-Modified", "Content-Length")
        }
    result = dict(source)
    import hashlib

    checksum = hashlib.sha256(payload).hexdigest()
    if source["raw_sha256"] != "UNKNOWN":
        require(checksum == source["raw_sha256"], "remote version drift; new snapshot required")
    result.update(
        acquisition_status="ACQUIRED",
        raw_sha256=checksum,
        content_length=len(payload),
        retrieved_at=datetime.now(UTC).isoformat(),
        final_url=final_url,
        raw_path=base + ".raw",
        identity_check="PASSED",
        acquisition_error="NONE",
        integrity_facts=facts,
    )
    if error != "NONE":
        result.update(
            acquisition_status="QUARANTINED_SOURCE",
            identity_check="PENDING_VERIFICATION",
            acquisition_error=error,
        )
    validate_source(result, root)
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    with raw_path.open("xb") as stream:
        stream.write(payload)
    freeze_json(receipt_path, {"schema_version": "1.0.0", "source": result, "http": http})
    return result, "DOWNLOADED" if error == "NONE" else "QUARANTINED_SOURCE"
