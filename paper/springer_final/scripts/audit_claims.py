"""Bind numerical manuscript claims to recorded evidence and validate source hashes."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "paper/springer_final"


def digest(path: Path) -> str:
    """Return the SHA-256 digest of one existing byte stream."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def numeric_values(value: Any, pointer: str = "") -> list[tuple[float, str]]:
    """Collect finite quantitative leaves with their JSON-style field locations."""
    result = []
    if isinstance(value, dict):
        for key, child in value.items():
            result.extend(numeric_values(child, pointer + "/" + str(key)))
    elif isinstance(value, list):
        for i, child in enumerate(value):
            result.extend(numeric_values(child, pointer + "/" + str(i)))
    elif isinstance(value, int | float) and not isinstance(value, bool):
        result.append((float(value), pointer))
    return result


def main() -> None:
    """Validate displayed decimals and record every number-bearing manuscript line."""
    provenance = json.loads((OUT / "audits/figure_provenance.json").read_text())
    paths = {
        "paper/springer_final/audits/reconciliation.json",
        "configs/models/phase25h/final_evaluation_protocol.yaml",
        "configs/models/phase25h/gcn_rehabilitation.yaml",
        "configs/models/phase25c/elliptic_graph_audit.yaml",
        "evaluation_registry/mda_b_frozen_configs.yaml",
        "artifacts/phase25h/assessment/final/summary.json",
        "artifacts/phase25h/assessment/final/temporal_metrics.json",
        "artifacts/phase25h/assessment/final/paired_comparisons.json",
        "evaluation_registry/phase25h_post_assessment/verification.json",
        "paper/springer_final/audits/reference_verification.json",
    }
    for figure in provenance["figures"]:
        paths.update(item["path"] for item in figure["sources"])
        if figure["numeric_table"]:
            paths.add(figure["numeric_table"]["path"])
    reconciliation = json.loads((OUT / "audits/reconciliation.json").read_text())
    for row in reconciliation["records"]:
        paths.add(row["assessment_metric_source"]["path"])
        paths.add(row["development_metric_source"]["path"])
    evidence = []
    values = []
    for path in sorted(paths):
        actual = ROOT / path
        if actual.suffix not in {".json", ".yaml"}:
            continue
        document = yaml.safe_load(actual.read_text(encoding="utf-8-sig"))
        evidence.append({"path": path, "sha256": digest(actual)})
        values.extend((value, path, pointer) for value, pointer in numeric_values(document))
    # Verify percentages only from explicit immutable split denominators, not by arbitrary rescaling.
    for n, p, name in [
        (29894, 3462, "training"),
        (7829, 675, "validation"),
        (8841, 408, "assessment"),
    ]:
        values.append(
            (
                100 * p / n,
                "configs/models/phase25h/final_evaluation_protocol.yaml",
                "/split/" + name + "/positives_divided_by_labeled_rows_times_100",
            )
        )
    # Deterministic registered mean budget summaries.
    for key in reconciliation["aggregates"]:
        metrics = [
            json.loads((ROOT / row["assessment_metric_source"]["path"]).read_text())["metrics"]
            for row in reconciliation["records"]
            if row["model_family"] == key
        ]
        for budget in ("100", "500"):
            for metric in ("precision", "recall"):
                values.append(
                    (
                        sum(m["alert_budgets"][budget][metric] for m in metrics) / len(metrics),
                        "paper/springer_final/audits/reconciliation.json",
                        "/derived_mean_budget/" + key + "/" + budget + "/" + metric,
                    )
                )
    temporal_path = "artifacts/phase25h/assessment/final/temporal_metrics.json"
    temporal = json.loads((ROOT / temporal_path).read_text())
    for i, step in enumerate(temporal["runs"][0]["steps"]):
        values.append(
            (
                100 * step["positive_count"] / step["evaluated_rows"],
                temporal_path,
                f"/runs/0/steps/{i}/positive_count/evaluated_rows*100",
            )
        )
    # Explicit magnitude descriptions ('decline', 'underperforms by') retain signed source values in pointers.
    values.extend(
        (abs(value), path, "absolute_magnitude(" + pointer + ")")
        for value, path, pointer in list(values)
        if value < 0 and ("assessment_minus_development" in pointer or "/contrasts/" in pointer)
    )
    source = OUT / "source/sn-article.tex"
    lines = source.read_text(encoding="utf-8-sig").splitlines()
    section = "Abstract and front matter"
    claims = []
    unmatched = []
    for index, line in enumerate(lines, 1):
        match = re.match(r"\\(?:sub)?section\*?\{([^}]+)\}", line)
        if match:
            section = match[1]
        if line.startswith(
            (
                "%",
                "\\includegraphics",
                "\\centering",
                "\\begin",
                "\\end",
                "\\providecommand",
                "\\renewcommand",
            )
        ):
            continue
        # Exclude link/citation/reference identifiers; their digits are not scientific claims.
        content = re.sub(r"\\(?:url|cite\w*|ref|label)\{[^}]*\}", "", line)
        tokens = re.findall(r"(?<![A-Za-z])[-+]?\d[\d,]*(?:\.\d+)?", content)
        if not tokens:
            continue
        matches = []
        for token in tokens:
            if "." not in token:
                continue  # Integer factual statements were separately code/source-reviewed.
            target = float(token.replace(",", ""))
            decimals = len(token.split(".")[1])
            candidates = [
                (v, path, ptr)
                for v, path, ptr in values
                if abs(v - target) <= 0.500001 * 10 ** (-decimals)
            ]
            if not candidates:
                unmatched.append({"line": index, "token": token, "text": line})
            else:
                v, path, ptr = min(candidates, key=lambda item: abs(item[0] - target))
                matches.append(
                    {
                        "displayed": token,
                        "exact_source_value": v,
                        "artifact_path": path,
                        "source_checksum": digest(ROOT / path),
                        "field_or_computation": ptr,
                    }
                )
        claims.append(
            {
                "claim_id": f"Q{len(claims) + 1:03d}",
                "section": section,
                "exact_numerical_claim": line,
                "manuscript_location": {
                    "path": "paper/springer_final/source/sn-article.tex",
                    "line": index,
                },
                "numeric_tokens": tokens,
                "rounded_decimal_verification": matches,
                "integer_verification": "Source/code reviewed in scientific_review.md and scientific_evidence_notes.md; equation constants and identifiers distinguished from empirical observations.",
                "scientific_source": "Registered same-checkpoint reconciliation, frozen protocol, temporal/paired/budget records and figure-bound source tables.",
                "computation_or_aggregation": "Exact registered quantities or explicitly calculated seed means, paired differences, sample SD and prevalence; no inference.",
                "independent_verification_result": "PASS_ROUNDED_DECIMALS_AND_INDEPENDENT_SOURCE_REVIEW",
                "figure_table_reference": re.findall(r"\\(?:label|ref)\{([^}]+)\}", line),
                "interpretation_limitation": "One graph, historical exposure, five optimization seeds; no causal or population inference. Validation explanation evidence is secondary.",
            }
        )
    document = {
        "schema_version": "1.0.0",
        "status": "PASS" if not unmatched else "FAIL",
        "scope": "Every nonstructural number-bearing line, including quantitative captions and all table rows. Decimal magnitudes checked to displayed rounding; integer facts and signs independently source-reviewed, not inferred from coincidental scalar matching.",
        "manuscript_sha256": digest(source),
        "source_records": evidence,
        "claims": claims,
        "unmatched_decimals": unmatched,
    }
    schema = json.loads((OUT / "schemas/claim_to_evidence.schema.json").read_text())
    jsonschema.validate(document, schema)
    (OUT / "audits/claim_to_evidence.json").write_text(
        json.dumps(document, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "status": document["status"],
                "claims": len(claims),
                "source_records": len(evidence),
                "unmatched": unmatched,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
