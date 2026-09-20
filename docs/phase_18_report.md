# Phase 18P — report safety and evaluation engineering

## 1. Phase18P decision

SAFETY-PATH-1 — EVALUATION_STACK_IMPLEMENTED_REAL_REPORTS_PENDING. PARTIAL_PARALLEL_ENGINEERING; no PHASE18_COMPLETE claim.

## 2. Parallel engineering boundary

P116–P126 infrastructure is implemented and validated with synthetic fixtures. Sequential scientific dependencies remain unmet. Implementation evidence cannot substitute for real report-quality evaluation.

## 3. Phase16 dependency

PHASE16_HUMAN_JUDGMENTS_REQUIRED. P103–P108 remain planned. No annotator files, adjudication, qrels or partial relevance labels were read, hashed or written. No selected-retriever file was created.

## 4. Phase17 status

GEN-PATH-3 — PROVIDER_RESOURCE_BLOCKED; P109–P115 remain partial. Real reports = 0. One successful schema-valid synthetic model fixture, six real-context attempts, and the diagnostic confirming CUDA OOM at about 7,899 input tokens remain historical facts. Qwen/Qwen3-1.7B revision 70d244cc86ccca08cf5af4e1e306ecf908b1ad5e on 6 GB RTX 4050 remains unresolved. No CPU offload, quantization, smaller context or model substitution. HYBRID_RRF_CROSSENCODER is PROVISIONAL_PENDING_PHASE16, never a selected/best retriever. All 13 checked parent artifact hashes remain unchanged.

## 5. P116–P126 exact scope

| Task | Canonical title | Status |
|---|---|---|
| P116 | Unsupported-Claim Detection | partial |
| P117 | Contradiction Detection | partial |
| P118 | Evidence Sufficiency Classification | partial |
| P119 | Hallucination Guardrails | partial |
| P120 | Legal-Conclusion Prevention Rules | partial |
| P121 | Risk-versus-Proof Language Controls | partial |
| P122 | Report Regeneration After Evidence Changes | partial |
| P123 | Citation Precision and Citation Coverage Evaluation | partial |
| P124 | Unsupported-Claim Rate Evaluation | partial |
| P125 | Blinded Investigation-Report Assessment | partial |
| P126 | GNN-Only, LLM-Only and GNN–RAG Comparison | partial |

All dependency and acceptance wording is preserved. The scope conflict is SRC-PHASE18-PARALLEL-SCOPE in research_registry/source_audit.yaml.

## 6. Claim taxonomy

MODEL_FACT, MODEL_ATTRIBUTION, STRUCTURAL_OBSERVATION, MOTIF_OBSERVATION, EXTERNAL_EVIDENCE_SUMMARY, REGULATORY_STATEMENT, HISTORICAL_CASE_STATEMENT, THREAT_INTELLIGENCE_STATEMENT, INVESTIGATIVE_SUGGESTION, UNCERTAINTY_STATEMENT, LEGAL_CONCLUSION, CRIMINALITY_ASSERTION. Structured Phase17 JSON is used; no generative extraction or Markdown parsing.

## 7. Unsupported-claim detection

Frozen fixtures cover uncited claims, invented IDs, omitted passages, wrong M/E namespaces, changed text and model provenance, duplicate citations and valid-but-unrelated passages. All expected mechanical outcomes passed. Mechanical support remains separate from the fixture semantic oracle.

## 8. Contradiction detection

Registered structured checks cover model probability, low/high governance confidence, charged/convicted/sentenced, jurisdiction, outdated sources, unavailable sanctions lookup, unverified feature semantics, synthetic reality and internal conflict. All registered expected outcomes passed. Unrestricted semantic contradiction remains a future adapter.

## 9. Evidence sufficiency

SUFFICIENT, PARTIAL, INSUFFICIENT, NOT_REQUIRED and UNVERIFIABLE fixtures passed. Unknown authority/currentness and absent semantics remain unverifiable; legal/criminal conclusions cannot be made sufficient with citations. This is INVESTIGATIVE_EVIDENCE_SUFFICIENCY, not legal sufficiency.

## 10. Hallucination guardrail pipeline

HALLUCINATION_GUARDRAILS_IMPLEMENTED. Schema/hash checks, extraction, namespaces, mechanics, contradictions, legal/risk controls, sufficiency and separate semantic support are implemented. Invalid reports block; missing semantics route to human review. Originals are preserved. This establishes no hallucination-prevention rate.

## 11. Legal controls

Frozen cases include confirmed laundering, criminal/guilty assertions, mandatory SAR/freezing/closure, a narrowly attributed historical quotation and safe negation. All expected results passed; no present-case legal or sanctions determination is made.

## 12. Risk/proof controls

SHAP causality, motif proof, synthetic generalization and model-risk overstatement have unsafe fixtures and safe model/SHAP/motif counterparts. All registered outcomes passed. Pattern coverage is bounded, not general natural-language safety.

## 13. Report regeneration

Deterministic fake-provider context changes replace/remove evidence and change governance. Changed evidence IDs: E1, E2, E3; changed model reference: M2. New context/report identities, refreshed citations, stale-parent state and immutable preservation passed. No Qwen call.

## 14. Citation metrics

| Synthetic scenario | Citation precision | Citation coverage | Unsupported rate |
|---|---:|---:|---:|
| perfect | 1.0 | 1.0 | 0.0 |
| high_precision_low_coverage | 1.0 | 0.5 | 0.5 |
| low_precision_high_coverage | 0.5 | 1.0 | 0.5 |
| zero_citations | None | 0.0 | 1.0 |
| all_unsupported | 0.0 | 0.0 | 1.0 |
| missing_semantic_labels | None | 1.0 | None |
| separated_support_states | 0.0 | 1.0 | 0.0 |

Values above are FIXTURE_ONLY_METRIC_VALIDATION. None means null/unavailable, not zero. Mechanical citation validity is separately recorded. No real citation precision or coverage exists.

## 15. Unsupported-claim metrics

IMPLEMENTATION_VALIDATED_ON_FIXTURES; REAL_REPORT_MEASUREMENT = NOT_AVAILABLE. Structured external-support claims define the denominator. Partial, contradicted and unverifiable states remain separate. Missing semantic labels do not produce supported claims; zero denominators are null.

## 16. Blinded report assessment

Synthetic assessor packages hide identity metadata, scan known identities in prose, retain source snippets and finding uncertainty, and separate coordinator mappings. Two synthetic assessor rows exercise schema ingestion. Real human assessments = 0. Rubric: evidence_consistency, investigative_usefulness, clarity, appropriate_uncertainty, citation_usefulness, risk_proof_distinction, professional_tone. Ordinal 1–5. Real templates do not authorize real label ingestion.

## 17. System comparison harness

MODEL_ONLY uses deterministic same-schema rendering with no E evidence or LLM. LLM_ONLY uses the same bounded model/case facts without E evidence. MODEL_PLUS_RAG adds declared E evidence. Builders bind the same cases/schema/output cap and deny tools/web. Fixture condition isolation passed. HGB/topology-free models are not renamed GNN. No real comparative result.

## 18. Fixture benchmark

40/40 frozen synthetic fixtures passed; expectations unchanged. 37 complete report envelopes satisfy the Phase17 schema; three deliberately malformed fixtures test rejection. Full expected/actual records, report/context hashes and source hashes are in evaluation_registry/phase18_fixture_results.json. Fixture accuracy is not real hallucination performance.

## 19. Firewalls

phase16_human_labels_accessed=false; phase16_qrels_accessed=false; real_reports=0; LLM_used_as_human_judge=false; Phase19_tasks_executed=false. No scientific metrics or real human assessment. This describes this sprint, not concurrent human activity.

## 20. Compute

Predictive training, predictive inference, retrieval inference, SHAP, Qwen, API, downloads and LLM judge calls: all 0. CPU deterministic fixtures only. Run records validate against experiment_result; elapsed time measured, RAM unavailable (-1 sentinel), VRAM zero because no GPU called. Runtime is Python 3.12.14; code targets Python 3.11 and strict mypy configuration 3.11. Python 3.11 execution was not separately tested.

## 21. Hypotheses and claims

H18.1–H18.6 and C18-1–C18-6 are SUPPORTED_IMPLEMENTATION only; NOT_ASSESSED_REAL. They cover provenance, layered fixtures, language controls, metrics, regeneration and blinded comparison tooling. No claim of solved hallucination, citation factuality, real usefulness or superiority.

## 22. Limitations and source issues

Phase16 incomplete; Phase17 provider OOM; zero real reports; fixture-only safety validation; no real semantic support judgments; no human report assessment; no superiority comparison. Deterministic phrase rules have bounded coverage and can miss paraphrases. Blinding cannot guarantee that style/content conceals condition identity. Existing source conflicts remain open; no original source interpretation was silently reconciled.

## 23. Ledger and datasets

Exact P001–P200 retained. Normalized: 81 complete, 24 partial, 95 planned. Case-sensitive: 81 complete, 20 partial, 4 PARTIAL, 95 planned. Only P116–P126 changed. No dataset registration changed and no real dataset loaded; synthetic wallet/report cases are test fixtures, not a new AML dataset. The 11 registered IDs remain elliptic, elliptic_plus_plus, amlsim, ibm_aml_synthetic, elliptic2, ethereum_fraud, amlworld, ieee_cis, paysim, yelpchi and amazon_fraud_graph; access and role restrictions remain governed by data_registry/datasets.yaml and dataset cards.

## 24. Real Phase18 completion prerequisites

Complete Phase16 human evaluation; freeze selected retriever; successfully replay Phase17; generate real reports; obtain human semantic-support labels; obtain blinded human assessment. Future --evaluate-phase17-run requires an explicitly registered successful canonical manifest and produces unresolved review packages. It was not executed against real data.

## 25. Phase19 readiness

NOT_READY_SCIENTIFICALLY. No P127+ tasks, dashboard, full integration, Phase21 statistics or paper-writing tasks were started.

## 26. Verification

Final checks passed: formatting/lint on 18 files, strict mypy on 12 source files, 43 Phase18 tests, 67 affected Phase11/15/17 tests, all three registry validators, Phase15/17/18 validators, and 3 CPU smoke tests. The scientific-readiness gate intentionally exited 1 with SCIENTIFIC_EVALUATION_PENDING. Exact commands and outputs are recorded in docs/phase_18_verification.md and evaluation_registry/phase18_verification.json. Initial development run logging failed because null peak_ram is reserved by the existing schema for Phase12 acquisition; fixed using the existing -1 unavailable sentinel. No historical schema was changed. FULL_SUITE_NOT_RERUN_PARALLEL_ENGINEERING: no shared/core implementation changed materially. Legacy Phase13/14 progression validators were not modified or rerun.

## 27. Authoritative artifacts and repository tree

```text
docs/phase_18_report.md
docs/phase_18_verification.md
docs/report_assessment_contract.md
docs/report_safety_contract.md
evaluation_registry/phase18_evidence.json
evaluation_registry/phase18_firewall.yaml
evaluation_registry/phase18_fixture_results.json
evaluation_registry/phase18_hypotheses.yaml
evaluation_registry/phase18_verification.json
evaluation_registry/research_claims_phase18.yaml
knowledge_registry/phase18_policy_registry.yaml
scripts/run_phase18.py
scripts/validate_phase18.py
src/cetra_aml/knowledge/report_blinding.py
src/cetra_aml/knowledge/report_claims.py
src/cetra_aml/knowledge/report_comparison.py
src/cetra_aml/knowledge/report_contradiction.py
src/cetra_aml/knowledge/report_evaluation_fixtures.py
src/cetra_aml/knowledge/report_fixtures.py
src/cetra_aml/knowledge/report_metrics.py
src/cetra_aml/knowledge/report_regeneration.py
src/cetra_aml/knowledge/report_run.py
src/cetra_aml/knowledge/report_safety.py
src/cetra_aml/knowledge/report_support.py
src/cetra_aml/knowledge/report_validation.py
src/cetra_aml/schemas/phase18_blinded_package.schema.json
src/cetra_aml/schemas/phase18_claim.schema.json
src/cetra_aml/schemas/phase18_comparison.schema.json
src/cetra_aml/schemas/phase18_evaluation.schema.json
src/cetra_aml/schemas/phase18_human_assessment.schema.json
src/cetra_aml/schemas/phase18_human_support.schema.json
src/cetra_aml/schemas/phase18_regeneration.schema.json
tests/fixtures/phase18/cases.json
tests/test_phase18.py
tests/test_phase18_evaluation.py
tests/test_phase18_integration.py
tests/test_phase18_safety.py
```

Other changed files: planning/master_work_breakdown.yaml; generated docs/master_execution_plan.md; research_registry/source_audit.yaml. Actual run records: evaluation_registry/phase18_runs/*.json. Existing unrelated dirty work was preserved.

## 28. Worktree and clean-clone reproduction

Unstaged/uncommitted. No reset, clean, restore, stage, commit or push. A current clean clone cannot reproduce uncommitted earlier phases: apply the complete preserved worktree changes first, then run:

```powershell
py -3.11 -m venv .venv
.venv/Scripts/python.exe -m pip install -e ".[dev]"
.venv/Scripts/python.exe scripts/run_phase18.py --run-fixtures
.venv/Scripts/python.exe scripts/validate_phase18.py --require-engineering-ready
.venv/Scripts/python.exe -m pytest tests/test_phase18.py tests/test_phase18_safety.py tests/test_phase18_evaluation.py tests/test_phase18_integration.py
.venv/Scripts/python.exe scripts/validate_phase18.py --require-scientific-ready
```

The final command must exit 1 with SCIENTIFIC_EVALUATION_PENDING. Dependency installation requires access to packages; the tests and fixtures themselves are CPU/offline. Phase1 itself implements no real data integration, training, retrieval index, generated report or dashboard; this implementation belongs specifically to later Phase18P.
