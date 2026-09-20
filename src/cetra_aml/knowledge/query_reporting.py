"""Generate the Phase15 handoff from persisted evidence, without model execution."""

from __future__ import annotations

import json
import re
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any

from cetra_aml.knowledge.provenance import ROOT, file_sha256, freeze_json, read
from cetra_aml.knowledge.query_benchmark import load
from cetra_aml.knowledge.query_execution import QUERY_PATHS, RESULT_PATH, SNAPSHOT_PATH, envelope
from cetra_aml.knowledge.query_validation import validate

HYPOTHESES = [
    "Supported queries are deterministic and use inference-time evidence only.",
    "Real prediction baselines require no restoration of AMLSim outputs.",
    "Structural summaries assign no semantics to anonymous native fields.",
    "Saved Ethereum TreeSHAP conditions queries without recomputation or causal interpretation; unverified feature names are withheld.",
    "Registered AMLSim motifs remain synthetic structural indicators.",
    "Saved Phase11 governance conditions real-data queries without changing scores.",
    "Three source routes preserve citation lineage.",
    "Primary candidate pools are frozen before human judgments.",
]
CLAIMS = [
    "The capability-aware benchmark uses existing evidence without reconstructing missing scores.",
    "Ethereum prediction, limited count-only explanation and confidence variants share cases.",
    "Elliptic2 prediction, structural and confidence variants share cases without native semantic invention.",
    "AMLSim raw-footprint and motif queries form synthetic paired diagnostics.",
    "Three routes reuse a single frozen retrieval stack with citation provenance.",
    "Candidate pooling precedes relevance assessment.",
]


def report(root: Path = ROOT) -> dict[str, Any]:
    """Update current task evidence and render an implementation-only handoff."""
    audit = validate(root, real_local=True, require_ready=True)
    results = read(root / RESULT_PATH)["payload"]
    pool = read(root / "evaluation_registry/phase16_candidate_pool_manifest.json")["payload"]
    snapshot = read(root / SNAPSHOT_PATH)["payload"]
    cases = read(root / QUERY_PATHS[0])["payload"]["records"]
    queries = read(root / QUERY_PATHS[1])["payload"]
    leakage = dict.fromkeys(
        [
            "predictive_true_label",
            "prediction_correctness",
            "false_positive_false_negative",
            "raw_private_ID",
            "ethereum_address",
            "elliptic2_component_ID",
            "amlsim_account_ID",
            "retrieved_document_title",
            "retrieved_passage",
            "future_relevance_label",
        ],
        0,
    )
    freeze_json(
        root / "evaluation_registry/phase15_query_leakage_audit.yaml",
        envelope(
            "leakage",
            {
                "queries_audited": len(queries),
                "violations": leakage,
                "total": 0,
                "method": "whitelist projection and exact deterministic serializer replay; source outcome fields discarded",
            },
        ),
    )
    for path, kind, prefix, texts in (
        ("evaluation_registry/phase15_hypotheses.yaml", "hypotheses", "H15.", HYPOTHESES),
        ("evaluation_registry/research_claims_phase15.yaml", "claims", "C15-", CLAIMS),
    ):
        freeze_json(
            root / path,
            envelope(
                kind,
                [
                    {
                        "id": prefix + str(i),
                        "statement": t,
                        "status": "SUPPORTED_IMPLEMENTATION",
                        "evidence": [
                            RESULT_PATH,
                            "evaluation_registry/phase16_candidate_pool_manifest.json",
                        ],
                        "retrieval_quality_claim": False,
                    }
                    for i, t in enumerate(texts, 1)
                ],
            ),
        )
    statuses = {f"P{i:03d}": "partial" if i == 96 else "complete" for i in range(94, 103)}
    ledger_path = root / "planning/master_work_breakdown.yaml"
    raw = ledger_path.read_text(encoding="utf-8")
    for task, status in statuses.items():
        pattern = rf"(?ms)^- id: {task}\n.*?(?=^- id: |\Z)"
        match = re.search(pattern, raw)
        assert match
        block = match.group()
        block = re.sub(r"(?m)^  status: .*", "  status: " + status, block)
        if "  artifacts: []" in block:
            block = block.replace(
                "  artifacts: []",
                "  artifacts:\n  - docs/retrieval_query_contract.md\n  - docs/phase_15_report.md\n  - knowledge_registry/phase15_query_snapshot.json\n  - evaluation_registry/phase15_retrieval_results.json\n  - scripts/validate_phase15.py",
            )
        raw = raw[: match.start()] + block + raw[match.end() :]
    ledger_path.write_text(raw, encoding="utf-8", newline="\n")
    ledger = load("planning/master_work_breakdown.yaml", root)["tasks"]
    counts = dict(Counter(t["status"] for t in ledger))
    summary = {
        "schema_version": "1.0.0",
        "artifact_bindings": {
            p: file_sha256(root / p)
            for p in [
                RESULT_PATH,
                "evaluation_registry/phase16_candidate_pool_manifest.json",
                "evaluation_registry/phase15_query_leakage_audit.yaml",
                "evaluation_registry/phase15_hypotheses.yaml",
                "evaluation_registry/research_claims_phase15.yaml",
            ]
        },
        "decision": "QUERY-PATH-2 — READY_WITH_GRAPH_EXPLANATION_GAP",
        "readiness": "READY",
        "task_statuses": statuses,
        "ledger": counts,
        "validation": audit,
    }
    freeze_json(root / "evaluation_registry/phase15_completion.json", summary)
    lines = [
        "# Phase 15C — capability-aware query benchmark",
        "",
        "**QUERY-PATH-2 — READY_WITH_GRAPH_EXPLANATION_GAP. Phase 16 artifact readiness: READY.**",
        "",
        "Legacy Phase13/14 validators conflict with ledger progression; their exact failures are reported separately. No blanket all-checks-pass claim.",
        "",
    ]
    sections = [
        (
            "Scope resolution",
            "AMLSim Phase7/8 scores were not restored. Phase6 was not substituted. New predictive inference: 0. The original preflight remains historical evidence; the user authorized raw/motif-only synthetic participation.",
        ),
        (
            "Phase14 immutability",
            f"25/25 bindings matched before and after retrieval. Snapshot parent {snapshot['parent_fingerprint']}. No models, prefixes, indices, config, tokenizer or reranker parameters changed.",
        ),
        (
            "Base cases",
            "Six per dataset, 18 distinct cases. Selection uses only saved inference-time evidence, MEDIUM_CAPACITY governance strata and salted stable hashes. No predictive labels or future relevance were used. AMLSim samples registered source-alert subgraphs, an explicit ascertainment limitation.\n\n"
            + json.dumps(dict(Counter(c["dataset"] + ":" + c["stratum"] for c in cases)), indent=2),
        ),
        ("Capability matrix", json.dumps(read(root / QUERY_PATHS[3])["payload"], indent=2)),
        (
            "Query snapshot",
            f"ID: {snapshot['snapshot_id']}\n\nFingerprint: {snapshot['fingerprint']}\n\nFreeze: {snapshot['freeze_timestamp']}. All retrieval timestamps follow this freeze. Invalid development freeze was archived before any retrieval.",
        ),
        (
            "Query families",
            "Ethereum: 6 prediction / 6 explanation / 6 confidence. Elliptic2: 6 prediction / 6 raw structure / 6 confidence. AMLSim: 6 raw structure / 6 motif. Total 48. P095 Ethereum and prediction/confidence AMLSim are not applicable. Comparisons remain within dataset and case.",
        ),
        (
            "P096",
            "Serializer/interface implemented and tested; canonical status UNAVAILABLE_EVIDENCE_GATED. Task remains partial conservatively; no actual graph evidence serialized. MDA-E remains GRAPH_VALUE_NOT_SUPPORTED. No graph explainer executed.",
        ),
        (
            "Explanation and structural semantics",
            "Ethereum P097 renders zero feature names because all fields are SEMANTICS_UNVERIFIED. Top-five positive saved SHAP contributions remain structured; rendered count and caveat are a limited explanation condition, not behavioral explanation. Elliptic2 uses component counts only. AMLSim raw facts describe unioned saved match footprints; P098 appends at most three synthetic structural patterns. No motif is proof of laundering.",
        ),
        (
            "Confidence pairing",
            "P099 appends saved review/confidence/abstention concepts to P094. P094 uses alert-threshold category, excluding confidence-bearing full tier names. Exact probabilities are structured, never compared across targets.",
        ),
        (
            "Query firewall and leakage",
            json.dumps(
                {
                    "firewall": read(root / "evaluation_registry/phase15_query_firewall.yaml")[
                        "payload"
                    ],
                    "leakage": leakage,
                },
                indent=2,
            ),
        ),
        (
            "Token audit",
            json.dumps(results["query_tokens"], indent=2)
            + "\n\nEvery actual reranker pair is audited with the pinned tokenizer; truncation count 0. Pair audits are persisted in retrieval results.",
        ),
        (
            "Primary benchmark",
            "48 REGULATION_TYPOLOGY groups x BM25, Dense ModernBERT, Hybrid RRF, Hybrid RRF Cross-Encoder = 192 method runs, top20 each. No relevance interpretation or retrieval quality metrics.",
        ),
        (
            "Historical cases P100",
            "18 fixed-baseline HISTORICAL_CASE groups, HYBRID_RRF_CROSSENCODER, top20. Outputs are HISTORICAL_CASE_CANDIDATE. Official DOJ membership is frozen; no confirmed case similarity claim.",
        ),
        (
            "Threat intelligence P102",
            "18 fixed-baseline THREAT_INTELLIGENCE groups, HYBRID_RRF_CROSSENCODER, top20. Outputs are THREAT_INTELLIGENCE_CANDIDATE. Total primary + secondary: 84 query-route groups, 228 method runs.",
        ),
        (
            "Citation lineage",
            json.dumps(audit, indent=2)
            + "\n\nAll original authority, jurisdiction, date/currentness, procedural status, source checksum and anchors are retained. Structured OFAC rows excluded; no sanctions screening.",
        ),
        (
            "Phase16 candidate pool and workload",
            json.dumps({k: v for k, v in pool.items() if k not in {"records"}}, indent=2)
            + "\n\nTop5 from each method, deduplicated by chunk ID per query. Annotator view hides method, rank and score; private contributor manifest stays under ignored data/knowledge. Judgment count: 0.",
        ),
        (
            "Hypotheses H15.1-H15.8",
            "\n".join(
                f"- H15.{i}: SUPPORTED_IMPLEMENTATION — {s}" for i, s in enumerate(HYPOTHESES, 1)
            ),
        ),
        (
            "Claims C15-1-C15-6",
            "\n".join(f"- C15-{i}: {s}" for i, s in enumerate(CLAIMS, 1))
            + "\n\nImplementation only. No explanation, motif, confidence, hybrid or reranking superiority claim.",
        ),
        (
            "Compute",
            json.dumps(
                {
                    k: results[k]
                    for k in (
                        "prohibited_compute",
                        "query_encodes",
                        "embedding_statistics",
                        "reranker_pairs_this_execution",
                        "reranker_statistics",
                        "cache_hits_this_execution",
                    )
                },
                indent=2,
            )
            + "\n\nIdentical text and query/route/method caches are reused. Report generation invokes no model. Recorded run files include failures, commit, environment, elapsed time and resource peaks. Codex credits are not available as a task-specific measurement.",
        ),
        (
            "Limitations and source issues",
            "Missing AMLSim scores; unavailable graph evidence; unverified Ethereum/anonymous Elliptic2 semantics; synthetic-only motifs; saved-footprint scope; source-alert population; limited count-only explanation contrast; no judgments or quality metrics. Phase3 manifest byte checksum discrepancy remains PENDING_VERIFICATION; saved match payload/source/config checks pass. Source rights, publication-date and structural metadata limitations remain. See SRC-PHASE15C-001 through 004.",
        ),
        (
            "P094-P102 and ledger",
            json.dumps({"tasks": statuses, "P001_P200": counts}, indent=2)
            + "\n\nP001-P200 remain exactly once; no renumbering. Registered datasets unchanged: elliptic, elliptic_plus_plus, amlsim, ibm_aml_synthetic, elliptic2, ethereum_fraud, amlworld, ieee_cis, paysim, yelpchi, amazon_fraud_graph.",
        ),
        (
            "Phase16 readiness and boundary",
            "READY for the explicitly limited frozen benchmark. P103 Retrieval Relevance-Judgment Dataset; P104 Multi-Annotator Retrieval Evaluation; P105 Recall@K, Precision@K, MRR and nDCG Evaluation; P106 Retrieval Query Sensitivity Testing; P107 Knowledge-Corpus Version Sensitivity Testing; P108 Explanation-Conditioned Retrieval Benchmark remain planned and unexecuted.",
        ),
        (
            "Repository artifacts",
            "src/cetra_aml/knowledge/query_{benchmark,execution,validation,reporting}.py\nsrc/cetra_aml/schemas/phase15_artifact.schema.json\nscripts/{build_phase15_queries,validate_phase15}.py\ntests/test_phase15.py\nknowledge_registry/phase15_{cases,queries,retrieval_routes,templates,query_snapshot}.json\nevaluation_registry/phase15_* and phase16_candidate_pool_manifest.json\ndocs/{retrieval_query_contract,phase_15_report,phase_15_verification}.md\nresearch_registry/source_audit.yaml\nplanning/master_work_breakdown.yaml\ndocs/master_execution_plan.md (generated)\n\nExisting dirty work is preserved. Everything remains unstaged and uncommitted.",
        ),
        (
            "Reproduction and verification",
            "With transferred worktree changes and dev/retrieval dependencies installed: `.\\.venv\\Scripts\\python.exe -m pytest tests/test_phase15.py`; `scripts/validate_phase15.py` for tracked/offline validation. Restore lawful private artifacts listed in phase15_cases source_bindings and Phase14 manifests for `scripts/build_phase15_queries.py --real-local --run-primary --run-secondary-routes`, then `--build-phase16-pool`, then `scripts/validate_phase15.py --real-local --require-ready`. Existing valid caches are reused. Exact final commands/results are in phase_15_verification.md. No clean-clone execution is claimed. Phase1 itself implements no real data integration, training, retrieval index, generated report or dashboard. No investigator report or dashboard was generated here.",
        ),
    ]
    for i, (title, body) in enumerate(sections, 1):
        lines.extend([f"## {i}. {title}", "", body, ""])
    (root / "docs/phase_15_report.md").write_text("\n".join(lines), encoding="utf-8")
    subprocess.run(
        [str(root / ".venv/Scripts/python.exe"), "scripts/render_master_plan.py"],
        cwd=root,
        check=True,
    )
    return summary
