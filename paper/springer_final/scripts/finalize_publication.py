"""Generate source-bound tables and audit the single-file Springer manuscript."""

from __future__ import annotations

import hashlib
import json
import re
import statistics
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "paper/springer_final"
NAMES = {
    "histogram_gradient_boosting_none": "HGB",
    "feature_mlp_none": "Feature MLP",
    "gcn_no_edge": "GCN no-edge",
    "gcn_real": "GCN real",
    "gcn_shuffled": "GCN shuffled",
    "graphsage_no_edge": "GraphSAGE no-edge",
    "graphsage_real": "GraphSAGE real",
}


def read(path: Path) -> Any:
    """Read a UTF-8 JSON record."""
    return json.loads(path.read_text(encoding="utf-8-sig"))


def bound(path: str) -> dict[str, str]:
    """Bind a repository-relative evidence path to its byte checksum."""
    return {"path": path, "sha256": hashlib.sha256((ROOT / path).read_bytes()).hexdigest()}


def table(caption: str, label: str, columns: str, header: str, rows: list[str]) -> str:
    """Render a semantic booktabs table with official class dimensions."""
    return (
        "\\begin{table}[t]\n\\caption{"
        + caption
        + "}\\label{"
        + label
        + "}\n\\centering\\small\\begin{tabular}{"
        + columns
        + "}\n\\toprule\n"
        + header
        + "\\\\\n\\midrule\n"
        + "\\\\\n".join(rows)
        + "\\\\\n\\bottomrule\n\\end{tabular}\n\\end{table}"
    )


def generate_tables(reconciliation: dict[str, Any]) -> dict[str, str]:
    """Calculate all primary comparison cells from reconciled records."""
    aggregates = reconciliation["aggregates"]
    rows = []
    for key, name in NAMES.items():
        item = aggregates[key]
        dev_sd = "---" if item["development_sd"] is None else f"{item['development_sd']:.6f}"
        ass_sd = "---" if item["assessment_sd"] is None else f"{item['assessment_sd']:.6f}"
        rows.append(
            f"{name} & {item['development_mean']:.6f} & {dev_sd} & "
            f"{item['assessment_mean']:.6f} & {ass_sd} & "
            f"{item['assessment_minus_development']:+.6f}"
        )
    performance = table(
        "Corrected development and frozen assessment AP. SD is sample standard deviation over five optimization seeds; HGB has one observation and no estimated SD. Delta is assessment minus development for the same registered checkpoint generation.",
        "tab:performance",
        "lrrrrr",
        "Family & Dev. AP & Dev. SD & Assess. AP & Assess. SD & Delta",
        rows,
    )
    rows = []
    for item in reconciliation["contrasts"]:
        left, right = NAMES[item["left"]], NAMES[item["right"]]
        rows.append(
            f"{left} $-$ {right} & {item['development']['mean']:+.6f} & "
            f"{item['development']['sample_sd']:.6f} & "
            f"{item['assessment']['mean']:+.6f} & {item['assessment']['sample_sd']:.6f}"
        )
    contrasts = table(
        "Matched-seed AP differences. All development contrasts are negative in five seeds except GCN real minus shuffled, which is positive in five. Assessment retains these directions except GraphSAGE real minus no-edge, positive in all five. SD measures optimization variability only.",
        "tab:contrasts",
        "p{0.39\\textwidth}rrrr",
        "Contrast & Dev. mean & SD & Assess. mean & SD",
        rows,
    )
    rows = []
    for key in [
        "histogram_gradient_boosting_none",
        "feature_mlp_none",
        "graphsage_no_edge",
        "graphsage_real",
    ]:
        metrics = [
            read(ROOT / item["assessment_metric_source"]["path"])["metrics"]
            for item in reconciliation["records"]
            if item["model_family"] == key
        ]
        vals = [
            statistics.mean(float(m["alert_budgets"][budget][metric]) for m in metrics)
            for budget, metric in [
                ("100", "precision"),
                ("100", "recall"),
                ("500", "precision"),
                ("500", "recall"),
            ]
        ]
        rows.append(NAMES[key] + " & " + " & ".join(f"{v:.4f}" for v in vals))
    budgets = table(
        "Pooled assessment precision (P) and recall (R) at fixed review budgets. Neural entries are five-seed means. Each run has 408 positives. Ranking budgets are distinct from frozen decision thresholds.",
        "tab:budgets",
        "lrrrr",
        "Family & P@100 & R@100 & P@500 & R@500",
        rows,
    )
    return {"PERFORMANCE": performance, "CONTRAST": contrasts, "BUDGET": budgets}


def clean_words(text: str) -> list[str]:
    """Count prose lexical words, excluding tables, displayed math and captions."""
    text = re.sub(r"(?m)^%.*$", "", text)
    text = re.sub(r"\\begin\{(table|figure|equation|align)\}.*?\\end\{\1\}", " ", text, flags=re.S)
    text = re.sub(r"\$.*?\$", " ", text, flags=re.S)
    text = re.sub(r"\\(?:cite|ref|label|url)\{[^}]*\}", " ", text)
    text = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^]]*\])?", " ", text)
    return re.findall(r"[A-Za-z]+(?:[-'][A-Za-z]+)*", text)


def audit_manuscript(tex: str) -> dict[str, Any]:
    """Verify citation, cross-reference, figure and single-source portability contracts."""
    cited = set()
    for keys in re.findall(r"\\cite\w*\{([^}]+)\}", tex):
        cited.update(keys.split(","))
    bib = set(
        re.findall(r"@\w+\{([^,]+),", (OUT / "source/references.bib").read_text(encoding="utf-8"))
    )
    labels = re.findall(r"\\label\{([^}]+)\}", tex)
    refs = re.findall(r"\\ref\{([^}]+)\}", tex)
    figures = re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", tex)
    failures = []
    if cited != bib:
        failures.append({"citation_missing": sorted(cited - bib), "uncited": sorted(bib - cited)})
    if len(labels) != len(set(labels)) or set(refs) - set(labels):
        failures.append({"missing_refs": sorted(set(refs) - set(labels))})
    if any(not (OUT / "source" / name).is_file() for name in figures):
        failures.append(
            {"missing_figure": [name for name in figures if not (OUT / "source" / name).is_file()]}
        )
    if (
        re.search(r"\\(?:input|include)\{", tex)
        or "\\documentclass[pdflatex,sn-mathphys-num]{sn-jnl}" not in tex
    ):
        failures.append({"single_file_or_class": False})
    if re.search(r"(?<![A-Za-z])[A-Za-z]:[\\/]", tex):
        failures.append({"absolute_path": True})
    main = tex.split("\\maketitle", 1)[1].split("\\backmatter", 1)[0]
    abstract = tex.split("\\abstract{", 1)[1].split("\n\\keywords", 1)[0]
    return {
        "schema_version": "1.0.0",
        "status": "PASS" if not failures else "FAIL",
        "failures": failures,
        "verified_citation_count": len(cited),
        "figure_count": len(figures),
        "table_count": len(re.findall(r"\\begin\{table\}", tex)),
        "abstract_word_count": len(clean_words(abstract)),
        "main_prose_word_count": len(clean_words(main)),
        "word_count_method": "Lexical alphabetic words in main body, excluding tables, figure environments, displayed math, inline math and citation/ref identifiers; includes headings.",
        "figure_paths": figures,
    }


def main() -> None:
    """Populate generated tables and record manuscript structural checks."""
    reconciliation = read(OUT / "audits/reconciliation.json")
    source = OUT / "source/sn-article.tex"
    tex = source.read_text(encoding="utf-8-sig")
    for key, content in generate_tables(reconciliation).items():
        tex = re.sub(
            r"% BEGIN GENERATED " + key + r" TABLE.*?% END GENERATED " + key + r" TABLE",
            lambda _, key=key, content=content: (
                "% BEGIN GENERATED "
                + key
                + " TABLE\n"
                + content
                + "\n% END GENERATED "
                + key
                + " TABLE"
            ),
            tex,
            flags=re.S,
        )
    tex = tex.replace(
        "Thus the previous manuscript's statement that every decline was at least 0.331 is not retained. ",
        "",
    )
    tex = tex.replace("A fitted model produces $p_i=", "A fitted neural model produces $p_i=")
    tex = tex.replace(
        "Feature-only methods ignore $E$.",
        "Feature-only methods ignore $E$; HGB supplies its positive-class probability directly rather than using a neural sigmoid head.",
    )
    tex = tex.replace("directed causal graph", "directed temporally ordered graph").replace(
        "causal, visible endpoints", "temporally ordered, visible endpoints"
    )
    if "first 34 steps" not in tex:
        tex = tex.replace(
            "Their work establishes both",
            "They evaluate the first 34 steps for training and the final 15 for testing, and report a strong Random Forest reference. Their work establishes both",
        )
    tex = re.sub(
        r"(\\caption\{)(.*?)(\}\\label\{fig:)",
        lambda m: (
            m[1]
            + m[2]
            + (
                " AI-assisted figure preparation is disclosed in Declarations."
                if "AI-assisted figure" not in m[2]
                else ""
            )
            + m[3]
        ),
        tex,
        flags=re.S,
    )
    source.write_text(tex, encoding="utf-8")
    result = audit_manuscript(tex)
    result["manuscript"] = bound("paper/springer_final/source/sn-article.tex")
    (OUT / "audits/manuscript_structure.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
