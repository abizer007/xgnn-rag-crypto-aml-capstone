"""Deterministic final manuscripts projected from audited claims and publication data."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any

from .contracts import read, require_writing, sha, write

TABLES = {
    "dataset_summary": (
        "dataset_matrix",
        ["dataset", "evidence_class", "prediction_unit", "rights"],
    ),
    "elliptic_seed": ("five_seed", ["model", "mean_AP", "SD", "minimum", "maximum"]),
    "graph_controls": ("graph_utility", ["comparison", "mean", "minimum", "maximum"]),
    "component_summary": (
        "component_value",
        ["task", "variant", "AP_delta", "SD", "classification"],
    ),
}
TEXT = {
    "C21-1": "The registered feature baseline exceeds the registered GCN in mean AP on the registered temporal Elliptic comparison.",
    "C21-2": "Some registered neural models show between-run variation on temporal Elliptic; seed and execution device are not fully separated.",
    "C21-3": "The available matched controls do not establish universal incremental topology value. Graph utility remains specific to the evaluated setting.",
    "C21-4": "Final retrieval and real generated-report quality remain blocked: human qrels are incomplete and real generated reports are absent.",
    "C21-5": "Bitcoin-to-Ethereum predictive transfer is not scientifically evaluable under the available feature and target contracts.",
    "C22-P173-weighted_bce": "A positive weighted BCE component effect is observed in controlled synthetic AMLSim; the claim remains descriptive under the frozen shared backbone.",
    "C22-P171-pretrained": "The frozen AMLSim comparison does not establish a reliable benefit from contrastive encoder initialization.",
    "C22-P170-no_temporal_channel": "The direct temporal fusion-channel ablation remains inconclusive and retains indirect causal context.",
}


def fmt(value: Any) -> str:
    """Render values consistently; retain tiny nonzero values and missingness."""
    if value is None:
        return "N/A"
    if isinstance(value, float):
        return f"{value:.3e}" if 0 < abs(value) < 0.0001 else f"{value:.6f}"
    if isinstance(value, list):
        return "; ".join(map(str, value))
    return str(value).replace("|", "/")


def table_payload(root: Path, name: str) -> dict[str, Any]:
    """Select cells without changing their values or upstream identities."""
    source, columns = TABLES[name]
    payload = read(root, f"publication/data/{source}.json")
    indices = []
    for index, row in enumerate(payload["rows"]):
        if name == "dataset_summary" and row["dataset"] not in {
            "elliptic",
            "elliptic_plus_plus",
            "elliptic2",
            "ethereum_fraud",
            "amlsim",
        }:
            continue
        if name == "elliptic_seed" and row["dataset"] != "elliptic":
            continue
        if name == "component_summary" and row["task"] not in {"P170", "P171", "P173"}:
            continue
        indices.append(index)
    return {
        "schema_version": "1.0.0",
        "id": name,
        "source": f"publication/data/{source}.json",
        "source_sha256": sha(root / f"publication/data/{source}.json"),
        "columns": columns,
        "source_rows": indices,
        "rows": [{k: payload["rows"][i][k] for k in columns} for i in indices],
        "bindings": [{k: payload["bindings"][i][k] for k in columns} for i in indices],
        "note": payload["note"],
    }


def markdown_table(payload: dict[str, Any]) -> str:
    """Render a compact generated table with explicit source and scope."""
    columns = payload["columns"]
    lines = ["| " + " | ".join(columns) + " |", "| " + " | ".join("---" for _ in columns) + " |"]
    lines += ["| " + " | ".join(fmt(row[k]) for k in columns) + " |" for row in payload["rows"]]
    return (
        "\n".join(lines) + "\n\nSource: `" + str(payload["source"]) + "`. " + str(payload["note"])
    )


def claim_text(claim: dict[str, Any]) -> str:
    """Attach explicit frozen status to each authored empirical conclusion."""
    identifier = claim["id"]
    original = claim["claim"]
    wording = TEXT.get(
        identifier, original.get("claim", original.get("component", "Registered comparison"))
    )
    return f"**[{identifier}; {original['status']}]** {wording}"


def tex_escape(text: str) -> str:
    """Escape plain prose for a venue-neutral LaTeX draft."""
    text = text.replace("\\", r"\textbackslash{}")
    return re.sub(r"([%&#_$])", r"\\\1", text)


def tex_document(markdown: str) -> str:
    """Produce readable article source; data tables remain generated input fragments."""
    lines = [
        r"\documentclass[11pt]{article}",
        r"\usepackage[margin=1in]{geometry}",
        r"\usepackage{graphicx,booktabs,longtable,hyperref}",
        r"\begin{document}",
    ]
    in_table = False
    for line in markdown.splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(set(c) <= {"-", ":", " "} for c in cells):
                continue
            if not in_table:
                width = 6.0 / len(cells)
                lines.append(
                    r"\begin{longtable}{" + "".join(f"p{{{width:.2f}in}}" for _ in cells) + "}"
                )
            lines.append(" & ".join(tex_escape(c) for c in cells) + r" \\")
            in_table = True
            continue
        if in_table:
            lines.append(r"\end{longtable}")
        in_table = False
        if line.startswith("# "):
            lines += [
                r"\title{" + tex_escape(line[2:]) + "}",
                r"\author{CETRA-AML Research Project}",
                r"\date{}\maketitle",
            ]
        elif line.startswith("## "):
            lines.append(r"\section*{" + tex_escape(line[3:]) + "}")
        elif line.startswith("!["):
            match = re.search(r"\]\(([^)]+)\)", line)
            if match:
                lines += [
                    r"\begin{figure}[ht]\centering",
                    r"\includegraphics[width=\linewidth]{" + match[1] + "}",
                    r"\end{figure}",
                ]
        else:
            clean = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line).replace("**", "").replace("`", "")
            lines.append(tex_escape(clean))
    lines.append(r"\end{document}")
    return "\n".join(lines) + "\n"


def build(root: Path) -> dict[str, str]:
    """Build paper and report only after a formally bound audit-scope decision."""
    scope = require_writing(root)
    claims = {
        c["id"]: c for c in read(root, "publication_registry/phase24_audited_claims.yaml")["claims"]
    }
    refs = read(root, "publication_registry/phase24_reference_audit.json")["references"]
    reference_text = "\n\n".join(
        f"[{r['key']}] {r['authors']}. *{r['title']}*. {r['venue']}, {r['year']}. DOI: {r['doi']}."
        for r in refs
    )
    tasks = read(root, "planning/master_work_breakdown.yaml")["tasks"]
    coverage = ["| Phase | Task states | Interpretation |", "| --- | --- | --- |"]
    for phase in range(1, 25):
        rows = [t for t in tasks if t["phase"] == phase]
        counts = dict(Counter(t["status"] for t in rows))
        coverage.append(
            f"| {phase} | {counts} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |"
        )
    counts = dict(Counter(t["status"] for t in tasks))
    corpus = read(root, "evaluation_registry/phase24_p195_grounding_audit.json")
    outputs: dict[str, str] = {}
    bindings = {name: table_payload(root, name) for name in TABLES}
    for folder, template, filename in [
        ("paper", "manuscript", "manuscript"),
        ("capstone_report", "report", "report"),
    ]:
        template_text = (Path(__file__).parent / "templates" / f"{template}.md.in").read_text(
            encoding="utf-8-sig"
        )
        text = template_text.replace("{{title}}", scope["title"]).replace(
            "{{references}}", reference_text
        )
        text = text.replace("{{phase_coverage}}", "\n".join(coverage))
        text = text.replace(
            "{{readiness}}",
            f"Ledger at generation: `{counts}`. Audit gate: AUDIT-GATE-2. Full scientific readiness: false. Delivery acceptance is reported in the Phase 24 readiness record.",
        )
        text = text.replace(
            "{{corpus_summary}}",
            f"The structural audit resolves {corpus['source_count']} sources, {corpus['pages']} pages, {corpus['chunks']} chunks and {corpus['anchors']} anchors. These are corpus inventory counts, not quality scores. Source: `evaluation_registry/phase24_p195_grounding_audit.json`.",
        )
        used: list[str] = []

        def replace_claim(match: re.Match[str], used: list[str] = used) -> str:
            identifier = match[1]
            used.append(identifier)
            return claim_text(claims[identifier])

        text = re.sub(r"\{\{claim:([^}]+)\}\}", replace_claim, text)
        for name, payload in bindings.items():
            text = text.replace("{{table:" + name + "}}", markdown_table(payload))
        figures = re.findall(r"\{\{figure:([^}]+)\}\}", text)
        for figure in figures:
            text = text.replace(
                "{{figure:" + figure + "}}",
                f"![{figure}](../publication/figures/{figure}.png)\n\nGenerated Phase 23 figure; scope and provenance: `publication/provenance/{figure}.json`.",
            )
        outputs[f"{folder}/{filename}.md"] = text
        outputs[f"{folder}/{filename}.tex"] = tex_document(text)
        outputs[f"{folder}/README.md"] = (
            f"# {folder}\n\nThe Markdown draft is the authoritative content. LaTeX is venue neutral. LATEX_COMPILER_NOT_AVAILABLE in the audited local environment. Figures and table projections are generated from frozen publication assets. Audit coverage and reproduction limitations remain explicit. No submission or acceptance claim.\n"
        )
        ledger = {
            "schema_version": "1.0.0",
            "claims": [
                {
                    "id": identifier,
                    "status": claims[identifier]["claim"]["status"],
                    "source": claims[identifier]["source"],
                    "support": claims[identifier]["support_hashes"],
                    "artifacts": claims[identifier]["artifacts"],
                    "limitations": claims[identifier]["claim"].get("limitations", []),
                    "surface": f"{folder}/{filename}.md",
                }
                for identifier in used
            ],
        }
        import json

        outputs[
            f"{folder}/"
            + ("audited_claim_ledger.json" if folder == "paper" else "claim_ledger.json")
        ] = json.dumps(ledger, indent=2, sort_keys=True) + "\n"
        outputs[
            f"{folder}/" + ("table_figure_map.yaml" if folder == "paper" else "asset_map.yaml")
        ] = (
            json.dumps(
                {"schema_version": "1.0.0", "tables": bindings, "figures": figures},
                indent=2,
                sort_keys=True,
            )
            + "\n"
        )
    outputs["paper/venue_adaptation_notes.md"] = (
        "# Venue adaptation\n\nNo venue or institutional template was found. Choose a venue before adjusting length, anonymization, bibliography style and author details. This is an unsubmitted technical draft. The original review manuscript is untouched. Preserve claim statuses and prominent limitations when shortening. LaTeX compilation was not possible because no local compiler was found.\n"
    )
    outputs["capstone_report/appendices/task_ledger.md"] = (
        "# Final task ledger\n\n| ID | Title | Status | Evidence |\n| --- | --- | --- | --- |\n"
        + "\n".join(
            f"| {t['id']} | {t['canonical_title']} | {t['status']} | {'; '.join(t['artifacts']) or 'UNAVAILABLE'} |"
            for t in tasks
        )
        + "\n"
    )
    datasets = read(root, "data_registry/datasets.yaml")["datasets"]
    outputs["capstone_report/appendices/dataset_rights.md"] = (
        "# Dataset rights\n\nSource: data_registry/datasets.yaml. These are registry states, not a new legal opinion or redistribution grant.\n\n| Dataset | Licence status |\n| --- | --- |\n"
        + "\n".join(f"| {d['id']} | {d['licence_status']} |" for d in datasets)
        + "\n"
    )
    return outputs


def generate(root: Path) -> dict[str, str]:
    """Write deterministic drafts and their exact output hashes."""
    outputs = build(root)
    for path, content in outputs.items():
        write(root, path, content)
    hashes = {path: sha(root / path) for path in outputs}
    write(
        root,
        "publication_registry/phase24_document_manifest.json",
        {"schema_version": "1.0.0", "files": hashes},
    )
    return hashes
