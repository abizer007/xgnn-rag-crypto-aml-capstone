"""Lossless canonical data plus conservative Markdown/CSV/LaTeX renderings."""

from __future__ import annotations

import csv
import io
from typing import Any

from .contracts import Asset, canonical


def display(value: Any, column: str = "") -> str:
    """Format presentation values without changing canonical scientific precision."""
    if value is None:
        return "N/A"
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, float):
        if value != 0 and abs(value) < 0.0001:
            return f"{value:.3e}"
        return f"{value:.3f}" if "seconds" in column else f"{value:.4f}"
    if isinstance(value, (list, dict)):
        return canonical(value).strip().replace("\n", " ")
    return str(value)


def csv_text(rows: list[dict[str, Any]]) -> str:
    """Write canonical full-precision numbers; unavailable values remain explicit N/A."""
    columns = list(dict.fromkeys(k for r in rows for k in r))
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow(
            {
                k: "N/A"
                if v is None
                else canonical(v).strip()
                if isinstance(v, (list, dict))
                else v
                for k, v in row.items()
            }
        )
    return stream.getvalue()


def markdown(asset: Asset, card: bool = False) -> str:
    """Render cards as readable sections and research tables as tabular projections."""
    rows = asset.payload()["rows"]
    text = f"# {asset.title}\n\n{asset.note}\n\n"
    if card:
        text += "Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.\n\n"
        for i, row in enumerate(rows):
            text += f"## Evidence record {i + 1}\n\n"
            for k, v in row.items():
                text += f"**{k.replace('_', ' ')}:** {display(v, k)}\n\n"
        text += "[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)\n"
    else:
        columns = list(dict.fromkeys(k for r in rows for k in r))
        text += "| " + " | ".join(columns) + " |\n|" + "|".join("---" for _ in columns) + "|\n"
        for row in rows:
            text += (
                "| "
                + " | ".join(
                    display(row.get(k), k).replace("|", "\\|").replace("\n", " ") for k in columns
                )
                + " |\n"
            )
    return text


def latex(asset: Asset) -> str:
    """Emit a standalone longtable fragment with escaped source labels and notes."""

    def escape(value: str) -> str:
        mapping = {
            "\\": r"\textbackslash{}",
            "&": r"\&",
            "%": r"\%",
            "$": r"\$",
            "#": r"\#",
            "_": r"\_",
            "{": r"\{",
            "}": r"\}",
            "~": r"\textasciitilde{}",
            "^": r"\textasciicircum{}",
        }
        return "".join(mapping.get(c, c) for c in value)

    rows = asset.payload()["rows"]
    columns = list(dict.fromkeys(k for r in rows for k in r))
    text = "% Requires longtable; full precision in CSV/JSON. Wide tables may need landscape.\n"
    text += "\\begin{longtable}{" + "l" * len(columns) + "}\n"
    text += " & ".join(escape(k) for k in columns) + " \\\\\n\\hline\n\\endhead\n"
    for row in rows:
        text += " & ".join(escape(display(row.get(k), k)) for k in columns) + " \\\\\n"
    return text + "\\end{longtable}\n% " + asset.note + "\n"
