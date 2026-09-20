"""Generate honest Stage A reports from frozen preparation evidence only."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

import yaml

from cetra_aml.knowledge.human_protocol import GATE, MANIFEST, PROTOCOL, REG
from cetra_aml.knowledge.human_validation import validate
from cetra_aml.knowledge.provenance import ROOT, freeze_json, read


def report(root: Path = ROOT) -> dict[str, Any]:
    """Report preparation without creating agreement, qrels or quality claims."""
    state = validate(root, real_local=True)
    protocol = read(root / PROTOCOL)
    manifest = read(root / MANIFEST)
    secondary = read(root / REG / "phase16_secondary_retrieval.json")
    ledger = yaml.safe_load(
        (root / "planning/master_work_breakdown.yaml").read_text(encoding="utf-8")
    )["tasks"]
    counts = dict(Counter(r["status"] for r in ledger))
    tasks = [r for r in ledger if "P103" <= r["id"] <= "P108"]
    scope = "\n".join(f"- {r['id']} — {r['canonical_title']}: {r['status']}" for r in tasks)
    compute = secondary["compute"]
    evidence = {
        "schema_version": "1.0.0",
        "stage": "ANNOTATION_REQUIRED",
        "decision": GATE,
        "protocol_fingerprint": protocol["fingerprint"],
        "counts": manifest["counts"],
        "per_annotator": manifest["total_items"],
        "two_annotator_total": manifest["two_annotator_total"],
        "judgments_observed": state["annotations_observed"],
        "ledger": counts,
        "task_statuses": state["P103_P108"],
        "phase17_ready": False,
        "compute": compute,
        "quality_claims": "NOT_EVALUATED_HUMAN_REQUIRED",
    }
    freeze_json(root / REG / "phase16_evidence.json", evidence)
    hypotheses = [
        "H16.1 Human assessors can provide reproducible ordinal relevance judgments",
        "H16.2 Hybrid retrieval improves over BM25",
        "H16.3 Reranking improves over hybrid",
        "H16.4 Retrieval is robust to the registered query transformations",
        "H16.5 Results are sensitive to acquired source membership",
        "H16.6 Limited Ethereum explanation text adds value over prediction-only",
    ]
    freeze_json(
        root / REG / "phase16_hypotheses.yaml",
        {
            "schema_version": "1.0.0",
            "records": [
                {"hypothesis": h, "status": "NOT_EVALUATED_HUMAN_REQUIRED"} for h in hypotheses
            ],
        },
    )
    freeze_json(
        root / REG / "research_claims_phase16.yaml",
        {
            "schema_version": "1.0.0",
            "records": [
                {
                    "claim": "Frozen pooled human annotation infrastructure prepared",
                    "status": "SUPPORTED_IMPLEMENTATION",
                    "evidence": MANIFEST,
                },
                {
                    "claim": "Any retrieval method or query family improves human relevance",
                    "status": "NOT_EVALUATED_HUMAN_REQUIRED",
                    "evidence": None,
                },
            ],
            "negative_results_policy": "Report BM25/dense wins, null hybrid benefit, or harmful reranking honestly; no requirement for complex methods to win",
        },
    )
    sections = {
        "Phase status": f"**{GATE}. Stage A: ANNOTATION_REQUIRED.** No scientific task is complete. No human labels have been produced by Codex.",
        "Exact P103-P108 scope": scope,
        "Frozen Phase 14/15 inputs": "Phase15 query fingerprint e27ceaef4cf65d154f7aba6efe7d56ce7878ab7cafda9d1e3377cc0f536f17d7, frozen 2026-09-08T03:05:41.719863+00:00. 48 canonical queries, 18 base cases, 192 primary and 36 secondary saved runs. Phase13 corpus and Phase14 bindings verified unchanged. Historical validators retain LEGACY_PROGRESSION_GUARD_EXPECTED_FAILURE (P094+ progression), as recorded in phase_15_verification.md; no claim that they pass.",
        "Human relevance protocol": f"Protocol fingerprint `{protocol['fingerprint']}`; freeze `{protocol['freeze_timestamp']}`. Two independent humans annotate every item. Human attestation is auditable but cannot prove cognition or identity. All disagreement and X require human adjudication after agreement freezes.",
        "Pool construction": "734 immutable primary query-chunk pairs; 150 unique depth additions on 12 stratified queries; 362 sensitivity query-chunk pairs; 119 corpus-version additions. Total 1,365. Variant query IDs have separate judgments, with no assumed relevance transfer. Canonical/depth/version duplicates are deduplicated within the same query.",
        "Relevance scale": "0 NOT_RELEVANT, 1 RELATED_CONTEXT, 2 RELEVANT, 3 HIGHLY_RELEVANT, X rendering/context failure only. Binary threshold >=2; nDCG gains 0,1,3,7.",
        "Annotator blinding": "A whitelisted local package shows query, evidence, authority/title, date/currentness, procedural status and physical pages/heuristic sections. No method, rank, score, contribution, private chunk ID, ground-truth label, correctness or other annotator judgment. Hash order preserves the existing primary blinded order. Repository access itself is not access control; see guidelines.",
        "Annotation workload": "ANN_A 1,365; ANN_B 1,365; total 2,730. Observed judgments: zero. See phase_16_annotation_guidelines.md for exact launch/resume commands and ignored output paths.",
        "Inter-annotator agreement": "PENDING_HUMAN_JUDGMENTS. Tested synthetic primitives for exact/binary agreement, ordinal Krippendorff alpha with pooled marginal distances, quadratic kappa. The resume path freezes descriptive query-cluster bootstrap intervals and dataset/family confusion matrices before adjudication.",
        "Adjudication": "PENDING_HUMAN_JUDGMENTS. All differences and every X, including X/X, require a human. No machine adjudication. Original files are append-only and preserved; corrected versions require a documented new artifact.",
        "Final qrels": "NOT_CREATED. No empty or synthetic canonical qrels. Human-only freeze supports final ordinal/binary labels and preserved raw provenance; unresolved X blocks freezing.",
        "Pool-depth audit": "12 stable-hash/family-covered queries, four per dataset; ranks 6-10 from all methods, 150 additions. Trigger if >10% of additions are binary relevant OR >=4 audited queries have a new grade-3 chunk. A trigger blocks final P105 and requires full top-10 union deepening plus further human judgments.",
        "BM25 results": "NOT_EVALUATED_HUMAN_REQUIRED.",
        "Dense results": "NOT_EVALUATED_HUMAN_REQUIRED.",
        "Hybrid RRF results": "NOT_EVALUATED_HUMAN_REQUIRED.",
        "Cross-encoder reranked results": "NOT_EVALUATED_HUMAN_REQUIRED.",
        "Recall/Precision/MRR/nDCG": "K=1,3,5; MRR@5. Primary nDCG@5. POOLED_RECALL uses known judged relevant items, never exhaustive corpus recall. Null zero-denominator recall is excluded from macro and counted; zero-IDCG nDCG is 0 and counted. Short-list precision divides by K. Formula authority: phase16_protocol.yaml. Metric fixtures pass; no real effectiveness metrics were computed.",
        "Dataset-stratified results": "PENDING_HUMAN_JUDGMENTS. Separate Ethereum/Elliptic2/AMLSim results are required, with equal-query macro, medians and IQR. No cross-dataset family pairing.",
        "Query-family results": "P094/P095/P097/P098/P099 PENDING_HUMAN_JUDGMENTS. Capability asymmetry is retained.",
        "Query sensitivity": "24 variants of 12 stratified canonical queries: remove only the generic retrieval imperative, or reverse intact sentence clauses without changing decimals. No synonyms, facts or feature semantics added. Four methods, 96 run records. Canonical queries unchanged. P106 remains planned.",
        "Corpus-version sensitivity": "12 queries, 48 run records. Acquired v1 source_checksums, not intended source_ids, prove membership: 11 acquired sources including 2 structured OFAC snapshots; 125 narrative chunks, 118 eligible for the primary route versus 589 current eligible chunks. Canonical vectors reused; analysis-only subset FAISS and BM25 state; frozen parameters and reranker. This is source-membership sensitivity, not historical legal backtesting or model improvement. P107 remains planned.",
        "Limited explanation-conditioned benchmark": "P108: six paired Ethereum cases, P094 versus P097 for each method. LIMITED_COUNT_ONLY_EXPLANATION_BENCHMARK. No named behavioral semantics, no new SHAP, no causal crime claims. Metrics pending humans.",
        "Secondary paired diagnostics": "Predeclared: Ethereum P094/P099; Elliptic2 P094/P095 and P094/P099; AMLSim P095/P098. No cross-dataset comparisons or post-hoc family selection.",
        "Retrieval-quality claims": "None. Hypotheses remain unevaluated. Negative or null results must be reported. Later selection hierarchy: macro nDCG@5, pooled recall@5, MRR@5, then simpler method within preregistered absolute 0.01 effectiveness tolerance. No retriever selected.",
        "Limitations": "Incomplete pooled relevance; 48 small query groups; six-case paired subgroups; human subjectivity; unverified Ethereum feature semantics; synthetic AMLSim lane; heuristic sections and unknown dates; rights and source/DOI audit issues inherited. Stage B resumption code is tested on fixtures only. Final paired robustness tables, depth-expansion workload if triggered, scientific completion review and ledger promotion remain post-human work. Phase17 readiness cannot be granted by preparation code.",
        "Compute": f"30 distinct secondary query encodes; 1,500 reranker pairs; embedding model residency {compute['embedding']['seconds']:.3f}s, reranker {compute['reranker']['seconds']:.3f}s; not CUDA-kernel-only measurements. Peak allocated bytes {compute['reranker']['peak_allocated_bytes']:,}; OOM 0. Predictive inference/training/SHAP/calibration/source acquisition/reparse/downloads/embedding rebuild/canonical index rebuild/canonical reruns/LLM all 0. One analysis-only subset BM25 and FAISS build. Initial preparation completed but activity logging failed on null peak_vram; corrected cached replay passed without new model inference. Initial full-process RAM/runtime not recovered; component measurements are preserved, no invented values.",
        "P103-P108 statuses": "All remain planned. P096 remains partial. No P109+ work executed.",
        "Ledger": f"P001-P200 unchanged: {counts}. Total 200. No ledger or generated-plan edits. Registered predictive datasets unchanged: elliptic, elliptic_plus_plus, amlsim, ibm_aml_synthetic, elliptic2, ethereum_fraud, amlworld, ieee_cis, paysim, yelpchi, amazon_fraud_graph. Human collection is described in phase16_relevance_dataset_card.md.",
        "Phase 17 readiness": "BLOCKED_HUMAN_JUDGMENTS. P109 Open-Source and API-Based LLM Evaluation and later tasks remain unexecuted. Phase 1 itself implements no real data integration, training, retrieval index, generated report or dashboard; this work is separately scoped Phase16 annotation infrastructure.",
    }
    text = "# Phase 16 — human relevance evaluation, Stage A\n\n" + "\n\n".join(
        f"## {i}. {name}\n\n{body}" for i, (name, body) in enumerate(sections.items(), 1)
    )
    text += '\n\n## Verification and reproduction\n\nSee [exact checks](phase_16_verification.md). No full repository suite was run at the human gate.\n\n```powershell\npython -m venv .venv\n.\\.venv\\Scripts\\python.exe -m pip install -e ".[dev,retrieval]"\n.\\.venv\\Scripts\\python.exe -m pytest tests/test_phase16.py -q\n.\\.venv\\Scripts\\python.exe scripts/validate_phase16.py\n# Restore lawful frozen local corpus/models/caches at their checksum-bound paths.\n.\\.venv\\Scripts\\python.exe scripts/run_phase16_evaluation.py --prepare\n.\\.venv\\Scripts\\python.exe scripts/validate_phase16.py --real-local\n```\n\nClean-clone commands are instructions, not an executed clean-clone test. Local package restoration is required once the protocol is frozen; do not overwrite or silently regenerate changed packages. Python 3.12 was used; Python 3.11 remains unverified. Everything remains unstaged/uncommitted.\n'
    (root / "docs/phase_16_report.md").write_text(text, encoding="utf-8")
    card = (
        "# Phase16 relevance collection dataset card\n\nVersion: phase16-primary-judgment-pool-v1; Stage A, unjudged.\n\n"
        + "\n\n".join(
            sections[k]
            for k in (
                "Frozen Phase 14/15 inputs",
                "Pool construction",
                "Annotation workload",
                "Relevance scale",
                "Annotator blinding",
                "Inter-annotator agreement",
                "Adjudication",
                "Recall/Precision/MRR/nDCG",
                "Limited explanation-conditioned benchmark",
                "Limitations",
            )
        )
        + "\n\nRights: no corpus text, private mappings or annotation notes in tracked outputs. All human inputs stay under ignored data/knowledge/phase16_annotations/. No external cloud service. Original text rights and metadata limitations are inherited unchanged. Practice consists of ten explicitly invented fixtures, never canonical qrels.\n"
    )
    (root / "docs/phase16_relevance_dataset_card.md").write_text(card, encoding="utf-8")
    return evidence
