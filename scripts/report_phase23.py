"""Render Phase23 handoff and append-only verification receipts, not a manuscript."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def read(path: str) -> dict:
    """Read small generated registry documents."""
    return yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))


def main() -> None:
    """Generate the engineering handoff from current inventories and actual receipts."""
    e = read("evaluation_registry/phase23_evidence.json")
    manifest = read("publication_registry/phase23_publication_manifest.yaml")
    ledger = read("planning/master_work_breakdown.yaml")["tasks"]
    cards = [a for a in manifest["artifacts"] if a["kind"] == "card"]
    receipt_path = ROOT / "evaluation_registry/phase23_verification.json"
    receipts = json.loads(receipt_path.read_text()) if receipt_path.exists() else {"commands": []}
    text = "# Phase 23 — Publication artifacts and reproduction handoff\n\n"
    text += f"## 1. Phase23 decision\n\n{e['decision']} — {e['decision_name']}. Readiness is conditional on the final strict validators recorded below. This is a phase engineering report, not a paper or final capstone manuscript.\n\n"
    text += "## 2. Scientific/publication boundary\n\nCORE_RESEARCH_RESULTS_READY_FOR_PUBLICATION_ARTIFACTS = true. PUBLICATION_ARTIFACTS_READY = true after successful validation. FULL_PROJECT_SCIENTIFIC_READY = false. FULL_SCIENTIFIC_EVIDENCE_COMPLETE = false. Phase1 itself implemented no real data integration, training, retrieval index, generated report or dashboard; later authorized phases supplied frozen evidence. Phase23 adds publication projections only.\n\n"
    text += "## 3. Upstream blockers\n\nPhase16: incomplete human relevance judgments, no completed qrels/canonical retriever. Phase17: Qwen real-context resource failure, no real grounded reports. Phase18: no real semantic-support labels or blinded human report assessment. Phase21: inductive, cross-dataset, Bitcoin-to-Ethereum and RAG/report evaluation unavailable. Phase22: absent P172/P176/P177 components, unresolved P178 contract and P180-P184 upstream blockers. P170 removes only direct temporal fusion; P174 masks relation values; P175 removes only subgraph BCE.\n\n"
    text += "## 4. P186-P193 exact scope and acceptance\n\n"
    for t in ledger:
        if "P186" <= t["id"] <= "P193":
            text += (
                f"- **{t['id']} — {t['canonical_title']}**: {t['status']}. "
                + " ".join(t["acceptance_criteria"])
                + "\n"
            )
    text += f"\n## 5. Publication manifest\n\n[Manifest](../publication_registry/phase23_publication_manifest.yaml): {e['table_count']} tables, {e['figure_count']} figures, {e['model_card_count']} model/configuration/split cards, {e['dataset_card_count']} dataset cards, {e['corpus_card_count']} corpus card, plus failure catalogue, responsible-use documentation and metadata-only reproduction package. Model cards are configuration/task-specific; no universal CETRA model is claimed.\n\n"
    for number, kind, heading in [
        (6, "table", "Automatic tables"),
        (7, "figure", "Automatic figures"),
    ]:
        text += f"## {number}. {heading}\n\n| Artifact | Sources | Formats | Status |\n|---|---|---|---|\n"
        for a in manifest["artifacts"]:
            if a["kind"] == kind:
                formats = sorted({Path(p).suffix for p in a["outputs"]})
                text += (
                    f"| [{a['artifact_id']}](../{a['data']}) | "
                    + "; ".join(f"`{p}`" for p in a["sources"])
                    + " | "
                    + ", ".join(formats)
                    + f" | {a['status']} |\n"
                )
        text += "\n"
    text += (
        "## 8. Table/figure provenance\n\nAll scientific numeric cells are identity projections from registered machine-readable fields. Manual numeric values: "
        + str(e["manual_numeric_values"])
        + ". Each JSON companion retains source path and JSON pointer for every field; sidecars bind exact source hashes, protocol, row/series bindings, generator version/configuration, claim IDs and output SHA256. CSV/JSON keep full precision. Rendered tiny nonzero values use scientific notation. Null/blocked cells remain N/A. No Markdown metric extraction, population pooling, metric fitting, bootstrap or significance test is performed.\n\n"
    )
    text += (
        "## 9. Failure-case catalogue\n\n[Catalogue](failure_case_catalogue.md). Counts by record kind: `"
        + json.dumps(e["failure_kinds"], sort_keys=True)
        + "`. Counts are records, not unique causal mechanisms. Scientific observations, engineering blockers and positive context are separated. Threshold-collapse populations remain phase-specific. No private case content or causal guesses.\n\n"
    )
    text += (
        "## 10. Model cards\n\n| Card | Evidence identity | Fingerprint binding |\n|---|---|---|\n"
    )
    for a in cards:
        if a["task"] == "P189":
            path = next(p for p in a["outputs"] if p.endswith(".md"))
            text += f"| [{a['title']}](../{path}) | `{a['artifact_id']}` | card/content `{a['fingerprint']}`; exact model/checkpoint hashes in card |\n"
    text += "\nCards retain frozen model/configuration, dataset, split, seed, threshold, metric and resource fields. Fingerprint-matched calibration is explicit; unsupported intrinsic/causal explanations are not claimed. Synthetic cards are labeled CONTROLLED_SYNTHETIC_EVIDENCE.\n\n"
    text += "## 11. Dataset cards\n\n"
    datasets = read("data_registry/datasets.yaml")["datasets"]
    unresolved = [
        d
        for d in datasets
        if d["licence_status"] in {"UNKNOWN", "UNRESOLVED", "PENDING_VERIFICATION"}
    ]
    text += f"{len(datasets)} registered datasets documented; {len(unresolved)} have explicitly unresolved/pending licence status. Other limited-local-use rights are preserved, not treated as redistribution permission.\n\n"
    text += (
        ", ".join(f"[{d['id']}](../publication/cards/dataset_{d['id']}.md)" for d in datasets)
        + ".\n\n"
    )
    corpus = read("knowledge_registry/phase13_normalized_snapshot.json")
    text += f"## 12. Knowledge-corpus card\n\n[Corpus card](cards/knowledge_corpus_card.md): `{corpus['snapshot_id']}`, fingerprint `{corpus['fingerprint']}`. Registered counts: sources {corpus['source_count']}, pages {corpus['quality']['pages_processed']}, chunks {corpus['chunk_count']}, anchors {corpus['anchor_count']}, OCR pages {corpus['quality']['ocr_pages']}. Rights: `{corpus['rights']}`. Structured OFAC is separate from narrative retrieval. Human relevance evaluation remains incomplete; no retriever superiority or live sanctions claim.\n\n"
    text += "## 13. Responsible-use documentation\n\n[Responsible use](responsible_use.md) requires human review and forbids autonomous criminality/legal/sanctions decisions, account closure and SAR filing. Risk is not guilt; SHAP is not causality; motifs are not proof; citations are not entailment; abstention is not safe; deprioritization is not benign. Jurisdiction/date/procedural status and restricted evidence must be preserved. Fail closed on missing or mismatched evidence.\n\n"
    text += "## 14. Reproducibility package\n\n[Package](../reproducibility/README.md) includes environment snapshots, source/code/output hashes, external-data requirements, private checkpoint/prediction restoration references and regeneration commands. Publication projection is REPRODUCIBLE_FROM_REPOSITORY with the complete reviewed worktree overlay. Scientific reruns require lawful external data/private local artifacts; historical development remains HISTORICAL_ONLY; human/provider lanes remain BLOCKED_UPSTREAM/RESOURCE_BLOCKED. Python 3.12 was observed; Python 3.11 verification is not claimed. CUDA is seed-controlled, not bitwise guaranteed. Base e56f40a alone is insufficient because current Phase21/22/23 work is intentionally uncommitted.\n\n"
    text += "## 15. Rights/privacy exclusions\n\nNo raw datasets, partial Phase16 annotations, restricted corpus copies, model weights or secrets are intentionally packaged. An exact metadata allowlist, source restrictions and secret-pattern checks enforce the package boundary; validation receipts below determine the verified state. Unknown licences remain unknown. Official/registered lawful acquisition only.\n\n"
    text += "## 16. Determinism\n\nThe targeted regression suite regenerates into two separate temporary directories and compares every output byte, including table JSON/CSV, figure data, SVG, PNG and provenance. Stable sorting/axis ordering and first-generation timestamp remove wall-clock drift. See actual test receipts; no CUDA scientific bitwise claim follows from publication determinism.\n\n"
    text += f"## 17. Publication claim mapping\n\n[Claim map](../publication_registry/claim_map.yaml): {e['claim_count']} existing claims, {e['mapped_claims']} mapped, {len(e['unmapped_claims'])} unmapped. No new empirical scientific claim. Captions retain source caveats.\n\n"
    text += "## 18. Negative findings coverage\n\nThe component table retains negative/unstable contrastive pretraining, weak/unstable architecture and auxiliary effects, scoped weighted-BCE evidence and blocked rows. Graph controls retain the negative real-minus-no-edge development finding. Calibration preserves ranking changes independently of Brier/ECE. Temporal populations differ. Statistical tables display effect, CI and raw/Holm p together; MIXED_STATISTICAL_EVIDENCE is preserved.\n\n"
    text += "## 19. Validation\n\n[Exact command receipts](phase_23_verification.md) and [machine-readable log](../evaluation_registry/phase23_verification.json). Failed attempts are retained. Checks not recorded as executed are not claimed. Scientific training/inference/SHAP/retrieval/LLM/bootstrap/statistical testing and Phase24 tasks were not run. Offline fixture unit/smoke checks do not create new scientific evidence.\n\n"
    text += "## 20. Limitations and source issues\n\nRights, anonymous semantics, historical test exposure, device/seed confounding and upstream scientific blockers remain. Source aliases are documented in `SRC-PHASE23-PUBLICATION-BOUNDARY`; per-task Phase22 JSON replaces nonexistent example paths. SVG/PNG are provided; PDF export is unavailable without a new dependency. LaTeX fragments require longtable and wide tables may need landscape/selection in Phase24; no TeX compiler verification was performed. No clean-clone experiment reproduction or independent Phase24 audit occurred. Schema validation and deterministic regeneration verify engineering provenance, not scientific validity beyond the frozen record.\n\n"
    text += (
        "## 21. P186-P193 statuses\n\n"
        + ", ".join(f"{t['id']}={t['status']}" for t in ledger if "P186" <= t["id"] <= "P193")
        + ".\n\n"
    )
    text += (
        "## 22. Ledger, tree and changed files\n\nP001-P200 coverage: "
        + json.dumps(dict(Counter(t["status"] for t in ledger)), sort_keys=True)
        + f"; total {len(ledger)}. Only P186-P193 were authorized to change. [Exact file manifest](../evaluation_registry/phase23_file_manifest.json).\n\n```text\nsrc/cetra_aml/publication/       generation, tables, figures, cards, provenance, validation\nsrc/cetra_aml/schemas/          publication contract\npublication_registry/          inventories, claim map, immutable entry baseline\npublication/{{data,tables,figures,cards,provenance}}/\nreproducibility/                metadata-only restoration/validation package\nevaluation_registry/phase23_*   evidence, firewall, failures, receipts, file inventory\ndocs/phase_23*                  engineering handoff and verification\nscripts/*phase23*               build, check, receipts and report commands\ntests/test_phase23.py           offline integrity regression tests\n```\n\nShared edits: source-audit conflict record; P186-P193 ledger entries; master execution plan regenerated from YAML. Existing Phase21/22 dirty work preserved, no stage/commit/reset/restore/clean/rebase/push.\n\n"
    )
    text += "## 23. Phase24 readiness and reproduction handoff\n\nPublication artifacts may support independent audits over the honest partial evidence state. Full scientific evidence is incomplete. Paper, final report, presentation and demonstration are not prepared or audited here; P194-P200 remain planned. Phase24 may proceed only as a subsequent explicitly scoped phase.\n\nClean-copy reproduction commands and restoration prerequisites are in [COMMANDS.md](../reproducibility/COMMANDS.md). Run `python scripts/run_phase23.py --all`, `python scripts/run_phase23.py --check`, and `python scripts/validate_reproducibility.py` in the recorded environment after restoring the complete reviewed worktree overlay. Component CLI modes regenerate the full dependency closure to avoid stale cross-artifact provenance.\n"
    (ROOT / "docs/phase_23_report.md").write_text(text, encoding="utf-8", newline="\n")
    verify = "# Phase23 verification — actual execution receipts\n\nFailed attempts are retained. Durations are measured wall-clock seconds; NOT_RECORDED means unavailable, not zero. Historical expected-failure classifications require exact error confirmation. No Phase24 audit was run.\n\n"
    for i, r in enumerate(receipts["commands"]):
        verify += f"## Receipt {i + 1}\n\nCommand: `{r['command']}`\n\nExit: `{r['exit_code']}`; duration: `{r['duration_seconds']}`; classification: `{r.get('classification', 'ACTUAL_RESULT')}`.\n\n```text\n{r['output'].strip()}\n```\n\n"
    verify += "## Final status\n\nSee the latest receipt for each command; earlier failures remain part of the verification history. Checks absent from these receipts are not represented as passing.\n"
    (ROOT / "docs/phase_23_verification.md").write_text(verify, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
