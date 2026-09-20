"""Offline native parsers. Raw evidence and conservative transforms remain distinct."""

from __future__ import annotations

import json
import re
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

from cetra_aml.knowledge.provenance import require


def normalize(text: str) -> str:
    """Normalize whitespace/NFC without rewriting words or removing genuine hyphens."""
    text = unicodedata.normalize("NFC", text.replace("\r\n", "\n").replace("\r", "\n"))
    text = re.sub(r"\u00ad\s*\n\s*", "", text).replace("\u00ad", "")
    text = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "-", text)
    return " ".join(text.split())


def block(
    raw: str,
    kind: str,
    section: list[str],
    page: int | None = None,
    printed: str | None = None,
    **extra: Any,
) -> dict[str, Any]:
    """Create one raw/normalized pair with explicit location metadata."""
    return {
        "raw_text": raw,
        "text": normalize(raw),
        "block_type": kind,
        "section_path": section.copy(),
        "pdf_page_index": page,
        "printed_page_label": printed,
        "text_origin": "NATIVE_TEXT",
        **extra,
    }


def heading_level(text: str) -> int | None:
    """Recognize explicit heading syntax only; do not infer semantic sections."""
    if len(text.split()) > 22:
        return None
    if re.match(r"^(SECTION|CHAPTER|PART)\s+[A-Z0-9IVX]+\b", text, re.I):
        return 1
    if re.match(r"^(INTERPRETIVE NOTE TO RECOMMENDATION|Recommendation)\s+\d+", text, re.I):
        return 2
    if text.isupper() and len(text) > 5 and any(c.isalpha() for c in text):
        return 2
    if re.match(r"^[A-Z]\.\s+\S", text):
        return 2
    return None


def parse_pages(raw_pages: list[str]) -> dict[str, Any]:
    """Preserve physical pages, conservative structure and audited edge removals."""
    edge_counts: Counter[tuple[str, str]] = Counter()
    for raw in raw_pages:
        lines = [normalize(x) for x in raw.splitlines() if normalize(x)]
        for side, candidates in (("top", lines[:2]), ("bottom", lines[-2:])):
            edge_counts.update((side, line) for line in set(candidates))
    pages: list[dict[str, Any]] = []
    blocks: list[dict[str, Any]] = []
    removed: list[dict[str, Any]] = []
    hierarchy: dict[int, str] = {}
    for number, raw in enumerate(raw_pages, 1):
        lines = raw.splitlines(keepends=True)
        nonempty = [i for i, line in enumerate(lines) if normalize(line)]
        printed = None
        retained = []
        for i, line in enumerate(lines):
            text = normalize(line)
            side = "top" if i in nonempty[:2] else "bottom" if i in nonempty[-2:] else "body"
            numeric = bool(re.fullmatch(r"\d{1,4}|[ivxlcdm]{1,8}", text, re.I))
            if side != "body" and numeric:
                printed = text if side == "bottom" or printed is None else printed
            copyright_line = bool(re.fullmatch(r"[©CopyrightCOPYRIGHT\s].{0,130}", text)) and (
                text.startswith("©") or text.lower().startswith("copyright")
            )
            reason = None
            if side != "body" and numeric:
                reason = "PAGE_NUMBER"
            elif copyright_line and edge_counts[(side, text)] >= 3:
                reason = "REPEATED_FOOTER" if side == "bottom" else "REPEATED_HEADER"
            if reason:
                removed.append(
                    {"pdf_page_index": number, "line_index": i, "raw_text": line, "reason": reason}
                )
                retained.append("\n")
            else:
                retained.append(line)
        cleaned = "".join(retained)
        pages.append(
            {
                "pdf_page_index": number,
                "printed_page_label": printed,
                "raw_text": raw,
                "normalized_text": normalize(cleaned),
                "status": "NATIVE_TEXT" if normalize(raw) else "NATIVE_TEXT_UNAVAILABLE",
                "empty_page_class": None if normalize(raw) else "UNKNOWN_REQUIRES_REVIEW",
            }
        )
        # Layout extraction exposes paragraph gaps; explicit list/clause starts also separate units.
        units = re.split(r"\n\s*\n|\n(?=\s*(?:\d+[.)]\s|[•●▪]\s|SECTION\s|CHAPTER\s))", cleaned)
        for unit in units:
            text = normalize(unit)
            if not text:
                continue
            level = heading_level(text)
            if level is not None:
                hierarchy = {k: v for k, v in hierarchy.items() if k < level}
                hierarchy[level] = text
            kind = "HEADING" if level else "PARAGRAPH"
            if not level and re.match(r"^\d+[.)]\s", text):
                kind = "NUMBERED_PARAGRAPH"
            elif not level and re.match(r"^[•●▪]\s", text):
                kind = "LIST_ITEM"
            elif not level and (re.match(r"^Table\s+\d", text, re.I) or "\t" in unit):
                kind = "TABLE"
            blocks.append(
                block(
                    unit,
                    kind,
                    list(hierarchy.values()),
                    number,
                    printed,
                    table_structure_quality="LIMITED" if kind == "TABLE" else None,
                    raw_locator=f"page:{number}:unit:{len(blocks)}",
                )
            )
    return {
        "pages": pages,
        "blocks": blocks,
        "removed": removed,
        "warnings": [
            "SECTION_STRUCTURE_LIMITED",
            "TABLE_STRUCTURE_LIMITED",
            "FIGURE_SEMANTICS_NOT_EXTRACTED",
        ],
    }


@dataclass
class Node:
    """Small ordered HTML tree retaining source-node identity without browser execution."""

    tag: str
    attrs: dict[str, str]
    ordinal: int
    children: list[Node | str] = field(default_factory=list)

    def text(self) -> str:
        """Return ordered descendant text with block boundaries."""
        return "".join(
            c
            if isinstance(c, str)
            else c.text()
            + (
                "\n"
                if c.tag in {"p", "div", "li", "tr", "br", "h1", "h2", "h3", "td", "th"}
                else ""
            )
            for c in self.children
        )

    def nodes(self) -> list[Node]:
        """Return deterministic preorder descendants including self."""
        return [self] + [n for c in self.children if isinstance(c, Node) for n in c.nodes()]


class TreeParser(HTMLParser):
    """Parse HTML using the standard library without network or active content."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("root", {}, 0)
        self.stack = [self.root]
        self.count = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Append a source node; void elements do not alter the stack."""
        self.count += 1
        node = Node(tag, {k: v or "" for k, v in attrs}, self.count)
        self.stack[-1].children.append(node)
        if tag not in {
            "area",
            "base",
            "br",
            "col",
            "embed",
            "hr",
            "img",
            "input",
            "link",
            "meta",
            "param",
            "source",
            "track",
            "wbr",
        }:
            self.stack.append(node)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Handle XHTML self-closing nodes."""
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        """Close the nearest matching open node, tolerating ordinary HTML omissions."""
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data: str) -> None:
        """Retain literal decoded text in source order."""
        self.stack[-1].children.append(data)


def parse_html(text: str, *, fragment: bool = False) -> dict[str, Any]:
    """Select article/FAQ content and preserve paragraphs, lists and tables."""
    parser = TreeParser()
    parser.feed(text)
    nodes = parser.root.nodes()
    faqs = [n for n in nodes if "ofac-faq-item" in n.attrs.get("class", "").split()]
    removed: list[dict[str, Any]] = []
    roots = faqs
    if not roots:
        articles = [n for n in nodes if n.tag == "article"]
        scope = articles[0].nodes() if articles else nodes
        bodies = [n for n in scope if "field--name-body" in n.attrs.get("class", "").split()]
        roots = bodies if bodies else articles[:1]
        if fragment:
            roots = [parser.root]
        require(len(roots) == 1, "missing or ambiguous article body selector")
    selected = {n.ordinal for root in roots for n in root.nodes()}
    # Audit omitted outer subtrees once; selected descendants remain admitted.
    for node in nodes:
        if (
            node.ordinal not in selected
            and normalize(node.text())
            and not any(n.ordinal in selected for n in node.nodes())
        ):
            if node.tag in {"nav", "header", "footer", "script", "style", "form", "aside"}:
                removed.append(
                    {
                        "raw_locator": f"html-node:{node.ordinal}",
                        "reason": "SCRIPT_STYLE"
                        if node.tag in {"script", "style"}
                        else "HTML_NAVIGATION",
                        "raw_text": node.text(),
                    }
                )
    blocks: list[dict[str, Any]] = []
    hierarchy: dict[int, str] = {}
    ignored = {"script", "style", "nav", "footer", "header", "form", "aside"}

    def walk(node: Node) -> None:
        if node.tag in ignored:
            removed.append(
                {
                    "raw_locator": f"html-node:{node.ordinal}",
                    "reason": "SCRIPT_STYLE"
                    if node.tag in {"script", "style"}
                    else "HTML_NAVIGATION",
                    "raw_text": node.text(),
                }
            )
            return
        raw = node.text()
        if re.fullmatch(r"h[1-6]", node.tag):
            level = int(node.tag[1])
            for key in list(hierarchy):
                if key >= level:
                    del hierarchy[key]
            hierarchy[level] = normalize(raw)
        kind = (
            "HEADING"
            if node.tag.startswith("h") and len(node.tag) == 2
            else {"p": "PARAGRAPH", "li": "LIST_ITEM", "table": "TABLE"}.get(node.tag)
        )
        if (
            node.tag == "p"
            and len(node.children) == 1
            and isinstance(node.children[0], Node)
            and node.children[0].tag in {"strong", "b"}
        ):
            kind = "HEADING"
            hierarchy[2] = normalize(raw)
        if kind and normalize(raw):
            # Do not absorb active/noncontent descendants into an atomic unit.
            if any(n.tag in ignored for n in node.nodes()[1:]):
                for child in node.children:
                    if isinstance(child, Node):
                        walk(child)
                return
            extra: dict[str, Any] = {}
            if kind == "TABLE":
                extra = {
                    "header_cells": [normalize(n.text()) for n in node.nodes() if n.tag == "th"],
                    "row_text": [normalize(n.text()) for n in node.nodes() if n.tag == "tr"],
                    "table_structure_quality": "NATIVE_HTML",
                }
            blocks.append(
                block(
                    raw,
                    kind,
                    list(hierarchy.values()),
                    raw_locator=f"html-node:{node.ordinal}",
                    **extra,
                )
            )
            return
        for child in node.children:
            if isinstance(child, Node):
                walk(child)
            elif normalize(child):
                blocks.append(
                    block(
                        child,
                        "PARAGRAPH",
                        list(hierarchy.values()),
                        raw_locator=f"html-node:{node.ordinal}:text:{len(blocks)}",
                    )
                )

    for root in roots:
        if faqs:
            question = next((normalize(n.text()) for n in root.nodes() if n.tag == "h3"), "")
            number = re.match(r"^(\d+)\.", question)
            if number is None:
                raise ValueError("FAQ identity missing")
            blocks.append(
                block(
                    root.text(),
                    "FAQ_QA",
                    [question],
                    faq_number=number[1],
                    raw_locator=f"html-node:{root.ordinal}",
                )
            )
        else:
            walk(root)
    require(bool(blocks), "empty article")
    return {
        "blocks": blocks,
        "pages": [],
        "removed": removed,
        "warnings": [],
        "html_title": next((normalize(n.text()) for n in nodes if n.tag == "h1"), None),
    }


def parse_narrative(path: Path, source: dict[str, Any]) -> dict[str, Any]:
    """Dispatch only registered native formats and exact saved DOJ API identity."""
    mime = source["mime_type"]
    if mime == "application/pdf":
        from pypdf import PdfReader

        reader = PdfReader(path)
        result = parse_pages(
            [
                page.extract_text(extraction_mode="layout", layout_mode_strip_rotated=False)
                if page.get_contents() is not None
                else ""
                for page in reader.pages
            ]
        )
        result["pdf_embedded_page_labels"] = (
            reader.page_labels if "/PageLabels" in reader.root_object else None
        )
        for index, page in enumerate(reader.pages):
            if page.get_contents() is None:
                result["pages"][index]["empty_page_class"] = "INTENTIONALLY_BLANK_NO_CONTENT_STREAM"
        return result
    if mime == "text/html":
        return parse_html(path.read_text(encoding="utf-8-sig"))
    require(mime == "application/json", "unsupported narrative format")
    from cetra_aml.knowledge.recovery import match_doj

    data = path.read_bytes()
    identity = match_doj(data, source)
    require(identity["uuid"] == source["recovery"]["api_uuid"], "registered UUID mismatch")
    row = next(r for r in json.loads(data)["results"] if r["uuid"] == identity["uuid"])
    result = parse_html(row["body"], fragment=True)
    result["api_identity"] = {**identity, "component": row.get("component")}
    return result


def parse_structured(path: Path, source: dict[str, Any]) -> dict[str, Any]:
    """Normalize frozen OFAC XML without identity resolution or narrative conversion."""
    raw = path.read_bytes()
    require(b"<!DOCTYPE" not in raw and b"<!ENTITY" not in raw, "XML entity declaration rejected")
    root = ET.fromstring(raw)
    for element in root.iter():
        element.tag = element.tag.split("}")[-1]
    stamp = root.findtext("publshInformation/Publish_Date")
    require(bool(stamp), "missing structured snapshot timestamp")
    records = []

    def tree(element: ET.Element) -> dict[str, Any]:
        return {
            "tag": element.tag,
            "text": element.text.strip() if element.text else None,
            "attributes": dict(element.attrib),
            "children": [tree(c) for c in element],
        }

    def fields(element: ET.Element) -> dict[str, str | None]:
        return {c.tag: c.text for c in element}

    for index, entry in enumerate(root.findall("sdnEntry")):
        uid = entry.findtext("uid")
        require(bool(uid), "structured UID missing")
        ids = [fields(e) for e in entry.findall("idList/id")]
        records.append(
            {
                "schema_version": "1.0.0",
                "record_id": f"{source['source_id']}:{uid}",
                "source_id": source["source_id"],
                "entity_record_id": uid,
                "source_sha256": source["raw_sha256"],
                "snapshot_timestamp": stamp,
                "snapshot_date": source["snapshot_date"],
                "list_name": source["source_list"],
                "entity_type": entry.findtext("sdnType"),
                "primary_name": {
                    "first_name": entry.findtext("firstName"),
                    "last_name": entry.findtext("lastName"),
                },
                "aliases": [fields(e) for e in entry.findall("akaList/aka")],
                "programs": [e.text for e in entry.findall("programList/program")],
                "addresses": [fields(e) for e in entry.findall("addressList/address")],
                "identifiers": ids,
                "digital_currency_addresses": [
                    e for e in ids if "digital currency" in (e.get("idType") or "").lower()
                ],
                "remarks": entry.findtext("remarks"),
                "raw_record": tree(entry),
                "raw_locator": f"sdnEntry[{index + 1}]",
            }
        )
    require(
        len(records) == int(root.findtext("publshInformation/Record_Count") or -1),
        "OFAC declared count mismatch",
    )
    require(len({r["record_id"] for r in records}) == len(records), "duplicate OFAC UID")
    return {"records": records, "snapshot_timestamp": stamp}
