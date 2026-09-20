# Phase 19P — capability-aware CETRA-AML integration

## 1. Decision

INTEGRATION-PATH-1 — PROVISIONAL_CORE_PIPELINE_READY_REPORT_BLOCKED.
Backend engineering is implemented and exercised on all 18 frozen Phase15 cases.
No full scientific end-to-end completion, production readiness or real-time claim is made.

## 2. Upstream scientific blockers

Phase16 remains PHASE16_HUMAN_JUDGMENTS_REQUIRED. P103–P108 remain planned.
No annotator_a.jsonl, annotator_b.jsonl, adjudication, qrels or partial human labels
were opened, hashed, written or used. No canonical retriever was selected.
Phase17 remains GEN-PATH-3 with zero real reports; its one real-model synthetic
fixture, six real-context attempts and diagnostic CUDA OOM at approximately 7,899
input tokens are inherited evidence. Qwen/Qwen3-1.7B revision
70d244cc86ccca08cf5af4e1e306ecf908b1ad5e remains unchanged. No offload,
quantization, smaller context, provider replacement or new generation occurred.
Phase18 remains SAFETY-PATH-1; all real report-quality and semantic support metrics
are unavailable. P109–P126 statuses remain unchanged.

## 3. Exact P127–P137 scope and acceptance

| Task | Canonical YAML title | Status | Evidence and boundary |
|---|---|---|---|
| P127 | Contrastive Temporal GNN Integration | partial | Registered Phase6 metadata adapter and per-target synthetic adapter test; no persisted individual Phase6 scores consumed. |
| P128 | Node and Subgraph Detection Integration | complete | Twelve saved account/component detector outputs bound without cross-task comparison; six AMLSim prediction absences preserved. |
| P129 | Intrinsic Explanation-Mask Integration | partial | Interface complete; P052-P059 planned and no canonical intrinsic mask exists. |
| P130 | Calibrated Confidence Integration | complete | Exact saved Phase11 calibration identity, probabilities, confidence, budget, review and abstention bound for twelve cases. |
| P131 | Explanation-to-Retrieval Alignment | partial | All 48 frozen query mappings integrated; final retriever/alignment evidence pending Phase16. |
| P132 | Retrieval-to-Report Integration | partial | Saved retrieval and Phase17 contexts integrated; zero real reports, provider blocked. |
| P133 | End-to-End CETRA-AML Inference Pipeline | partial | All cases reach provider gate and partial packages; full real inference pipeline remains blocked. |
| P134 | Machine-Readable Investigation Package Generation | complete | Eighteen provisional machine packages schema validated with deterministic identities and explicit absence. |
| P135 | Batch Case-Processing Pipeline | complete | Eighteen cases processed sequentially; second batch reuses all valid outputs. |
| P136 | Failure Recovery and Audit Logging | complete | Checkpoint recovery, failure isolation, stale rejection and atomic writes verified on fixtures; real append-only audit chain verified. |
| P137 | End-to-End Latency and Resource Profiling | partial | Executed integration stages profiled; full real end-to-end latency unavailable while report generation is blocked. |

Scientific dependency wording is preserved. The explicit engineering-only
completion exception for five deliverables is recorded in
research_registry/source_audit.yaml, SRC-PHASE19-PROVISIONAL-INTEGRATION.
No upstream scientific gate is discharged by those five completions.

## 4. Integration architecture

artifact_loading → prediction → governance → explanation → query_alignment →
retrieval → investigation_context → report → report_safety → package_serialization.
Stage contracts and typed evidence are defined in docs/cetra_aml_integration_contract.md.
The runtime consumes saved evidence, validates identity and lineage, retains optional
absence, and builds a renderer-independent machine package. There is no dashboard.

## 5. Dataset capability matrix

Ethereum: saved account HGB prediction; exact Phase11 governance; TreeSHAP attribution;
SEMANTICS_UNVERIFIED; graph/intrinsic masks unavailable; motifs not established.
Elliptic2: saved topology-free native-context component prediction; exact Phase11
governance; structural counts; anonymous/unverified feature semantics; no graph mask.
AMLSim: raw structure and synthetic motifs only; no saved prediction or confidence
in this Phase15 lane. All have saved provisional retrieval and blocked real reports.

## 6. Contrastive temporal integration

The independent adapter consumes the two registered Phase6 contrastive-temporal
metadata records and validates synthetic per-target prediction artifacts with exact
model, dataset, split, checkpoint and target identities. No persisted individual
Phase6 predictions were found/consumed for this integration, and no score is
substituted into AMLSim Phase15. It is historical research, not a universal,
canonical production or best model. See phase19_contrastive_adapter.json.

## 7. Detection integration

Twelve genuine saved prediction/governance rows were bound: six account_address
Ethereum cases and six connected_component_subgraph Elliptic2 cases. The original
saved prediction files are also hash-checked through the Phase11 audit registry.
Six AMLSim predictions remain null. Probabilities are NOT_CROSS_DATASET_COMPARABLE.

## 8. Explanation integration

Six saved TreeSHAP feature-attribution sets preserve model attribution, anonymous
feature IDs and unverified semantics. Six Elliptic2 structural summaries and six
AMLSim structural/motif records are supported. All 18 graph/intrinsic mask fields
are explicitly evidence-gated. P052–P059 remain planned with no registered intrinsic
mask artifact. SHAP is not causality; motifs are not criminal proof.

## 9. Calibration and governance integration

The full exact Phase11 case schema is reused, including calibrated probability,
confidence, normalized entropy, alert tier, alert-budget status, capacity rank,
abstention, escalation and review obligations. The frozen policy and calibration
fingerprints are separate from base score. No fitting or threshold tuning occurred.
Abstained cases require review; deprioritized cases are never declared benign.

## 10. Explanation-to-retrieval alignment

Exactly 48 frozen query IDs are mapped. Ethereum: P094 prediction, P097 limited
TreeSHAP, P099 confidence. Elliptic2: P094 prediction, P095 structure, P099 confidence.
AMLSim: P095 raw structure and P098 synthetic motifs. No query text or query family
was regenerated or chosen using labels or quality. Final alignment remains provisional.

## 11. Retrieval-to-report integration

Saved hybrid_reranked results feed Phase17 RetrievalBundle and InvestigationContext.
The inherited P094/P095 baseline and three route policies remain frozen, with
PROVISIONAL_PENDING_PHASE16. Source, text, metadata and anchor hashes resolve through
the existing SavedEvidenceStore. No retrieval or reranker model was called.
The pinned local tokenizer applies the unchanged 8192-token budget and whole-passage
packing. All six inherited Phase17 contexts replay exactly; twelve additional frozen
Phase15 cases use the same context contract. No successful real report is fabricated.

## 12. Pipeline state machine

All canonical cases end PARTIAL_PROVIDER_BLOCKED. Report status is
UNAVAILABLE_PROVIDER_RESOURCE_BLOCKED with null content and phase17_qwen_cuda_oom.
Safety status is NOT_APPLICABLE with reason NOT_APPLICABLE_NO_REPORT and null content.
Upstream evidence survives this gate. Failure and optional-capability absence are distinct.

## 13. Investigation packages

18 generated; 18 partial; 0 failed; 18 schema-valid. Stable SHA256 content hashes and
package IDs are independent of clocks, audit run IDs and measurements. Labels, TP/FP/FN/TN,
correctness and human judgments are excluded. Full passage content stays under ignored
data/investigations/phase19-provisional-v1-locked/. Tracked manifests contain metadata, hashes, statuses and measurements only.

## 14. Batch processing

Final original run: phase19-90c90dabd9ea48a6a76c06b7c2b63b5b; sequential, deterministic ordering, 18 cases,
18 finalized partial packages, zero failures. Subsequent resume: phase19-261a5866a68b4b9dba4fa8e6f71c4136;
18 cache hits, zero failures, unchanged package IDs/content hashes and no rewrites.
The OS-level batch lock rejects concurrent writers before audit access and is released
by the OS on termination. Earlier development outputs remain separate and unchanged.

## 15. Recovery and development failures

Offline tests cover interruption after governance, retrieval and context; resumed
upstream stages are reused and package content matches uninterrupted execution.
Fixture-only future provider recovery reuses verified context in a new output version,
then runs fake report and Phase18 safety, preserving the blocked original.
Missing/hash-mismatched parents, unavailable explanations, missing retrieval, bad
citation lineage, invalid report schema, provider unavailability, disk interruption,
stale packages/checkpoints and competing writers have registered fail-closed outcomes.

The initial query-code mapping error produced six partial and twelve failed cases;
corrected mapping was independently checked against all 48 frozen IDs. A later
accidental overlap of two development batch invocations caused AUDIT_CHAIN rejection.
Both damaged history and console failures remain preserved under the earlier final
attempt directory. The exclusive lock fixes this defect. Those two historical
batch-finalization exceptions did not create complete experiment-schema records;
the new outer failure wrapper records such failures in future attempts. No historical
success or timing has been invented to hide this limitation.

## 16. Audit logging

Original final run: 199 events. After cache verification:
236 ordered, unique, hash-chained events. The final audit lives
at data/investigations/phase19-provisional-v1-locked/audit.jsonl. Events contain pseudonymous IDs, references and hashes,
not wallet IDs, source passages, complete prompts or secrets. Failed fixture events
remain after resume. Corrupt tails/interleaving are rejected, never truncated silently.

## 17. Profiling

Measurement scope: PARTIAL_END_TO_END_LATENCY_TO_PROVIDER_GATE.
Original final batch elapsed 133.635017 seconds, corresponding to
8.081714 cases/minute for executed
integration only. Cache batch elapsed 3.097183 seconds.
Package bytes: 5419921. Process-lifetime peak RAM:
994619392 bytes. This is not isolated stage RAM.
CUDA allocated/reserved and generation timing are null; no GPU generation executed.
P95 is withheld because each executed-stage sample count is 18. Source-object
initialization is outside per-case timings; first-case tokenizer initialization
is included in context construction. No historical Phase17 timings are added.

| Stage | n executed | Mean seconds | Median seconds |
|---|---:|---:|---:|
| artifact_loading | 18 | 0.03849853334314604 | 0.01775174998329021 |
| explanation | 18 | 0.00011772778493145274 | 0.00011180000728927553 |
| governance | 18 | 0.1640819611105447 | 0.019993699999758974 |
| investigation_context | 18 | 5.0836634555501705 | 0.6519502499722876 |
| package_serialization | 18 | 0.09064306109859091 | 0.08630574998096563 |
| prediction | 18 | 0.1543486833203739 | 0.01859634998254478 |
| query_alignment | 18 | 7.429444101742572e-05 | 7.224996807053685e-05 |
| report | 0 | None | None |
| report_safety | 0 | None | None |
| retrieval | 18 | 0.05538763332555795 | 0.0040140500059351325 |

No full end-to-end latency, production throughput, exchange-scale scalability or
real-time capability has been established.

## 18. Dataset-specific outcomes

Ethereum 6/6 partial with prediction/governance/TreeSHAP; Elliptic2 6/6 partial with
component prediction/governance/structure; AMLSim 6/6 partial with structure/motifs
and unavailable prediction/confidence. Every case reaches retrieval/context before
the report-provider gate. AMLSim is not complete predictive inference.

## 19. Integration case results

| Frozen case ID | Dataset | Outcome | Package SHA256 |
|---|---|---|---|
| p15-169f6aa4a74eb652c66cfa18 | elliptic2 | PARTIAL_PROVIDER_BLOCKED | d0a0b0fe87e37e9ede8bad74a05f2c2b5be18db8d805e7a186c929c3bf5e7345 |
| p15-23d296c31bd78627efd1cf48 | ethereum | PARTIAL_PROVIDER_BLOCKED | 300fe2e8c63ce10bf1eae1f63f87419f4357f7b824492c8ce3abd8b6c17e0d72 |
| p15-25ed4ea719306baf4162d7a3 | elliptic2 | PARTIAL_PROVIDER_BLOCKED | f5b5da746433bc8e083a7fb909690e3166a20366347495627ebdc7d558e5b700 |
| p15-2c2968e36fda3a690839f8ab | ethereum | PARTIAL_PROVIDER_BLOCKED | 2500e630fe9a55c7be497b55ba0abbc4a558faa70bb14be07ffc52d3861d852e |
| p15-3368337da0f8f6eb3ab11668 | ethereum | PARTIAL_PROVIDER_BLOCKED | a3e6695dbea85f9c346428f2088f0703ceb4ebd9bd572735cb131f57330ae4c1 |
| p15-48b60a4bce37d7c027914883 | ethereum | PARTIAL_PROVIDER_BLOCKED | 3f61206cda0137942835730346bb702f85ec833b15f00e0bfcfa7494685e11f2 |
| p15-53dc16809749d6c2c17619cc | ethereum | PARTIAL_PROVIDER_BLOCKED | 069b9bdcd74448dcc5d3e93e3ad6e7c6b28e63869f4d577b4212671169bcce3d |
| p15-5628e81ce1276f3da6d200f1 | amlsim | PARTIAL_PROVIDER_BLOCKED | 8a4dfac263a080909c56fa70392bfc7e255835d333169ffbe0cf00054b26b67c |
| p15-58e9bae77946665f85e341d3 | elliptic2 | PARTIAL_PROVIDER_BLOCKED | 8c5d65a6d7b2ddb5b9ea377361a4b98e53bac7ca580436be40c440ef442387e2 |
| p15-603089fff10c836ac3097a6b | amlsim | PARTIAL_PROVIDER_BLOCKED | f2d8e22e3a07b303f5d30ef1477570c596665abd53c751926dd00a0b6890f57f |
| p15-622416b04c925d086cb70785 | elliptic2 | PARTIAL_PROVIDER_BLOCKED | 87b12c0239738cc6442e6747cb921d11c023c981a30e18df8870d2f73c3b9724 |
| p15-772f2f693a81583f38fe9e5a | amlsim | PARTIAL_PROVIDER_BLOCKED | 0bd22e9b6a58abfa155f26956059adf25e1736052c81f7f1aa4c7f58060de6e3 |
| p15-7c3394e0389b5f8a26c8adc3 | elliptic2 | PARTIAL_PROVIDER_BLOCKED | 51c312260821e85a71de3a4379f3a7e19a52b2ddb45edf5f759d796196aaf921 |
| p15-8c88a2da2c1ba5b7a87e636d | amlsim | PARTIAL_PROVIDER_BLOCKED | 7cabe65fec689ed4b57c24d247e2910fb9b17c2b150b021e581c652c053397b3 |
| p15-8f912024723fdab729b60415 | ethereum | PARTIAL_PROVIDER_BLOCKED | bc4d5a377f53318606bfc60806b02263da405583bbcfbcdd8d26e55e01a799a0 |
| p15-bfe50473abf52819ebc96beb | amlsim | PARTIAL_PROVIDER_BLOCKED | 003f4b3940208e0d67b24afb31e6b93eb0fa5eb671461ec3c1c2c292ab3deb5e |
| p15-d33ba5c661f3a21165f549f8 | amlsim | PARTIAL_PROVIDER_BLOCKED | 65de019bdf0d6e715ff7c860ea72bc15089e1afbe5cbc906ad902fa751286def |
| p15-fdd52edd924573624b74dd98 | elliptic2 | PARTIAL_PROVIDER_BLOCKED | 0712936a8ebdf10d6f3140bc4eb5524f1abb9b54026cf7d5a16ffc9afbb2f632 |

## 20. Firewalls

Predictive training 0; new predictive inference 0; SHAP 0; calibration fitting 0;
retrieval inference 0; real LLM calls 0; API calls 0; downloads 0. Phase16 labels and
qrels accessed false; final retriever selected false; Phase18 real metrics used false;
Phase20 tasks executed false. CPU tokenization is not model inference. Parent byte
fingerprints and earlier task statuses remain unchanged within this sprint.

## 21. Research hypotheses

H19.1–H19.3 and H19.5–H19.6 have saved-artifact integration evidence; H19.4 has
implementation recovery evidence. All remain NOT_ASSESSED_SCIENTIFICALLY.
See evaluation_registry/phase19_hypotheses.yaml for exact scope and references.

## 22. Claims

C19-1–C19-6 are implementation/integration claims only: heterogeneous evidence
composition, distinct governance, honest capability absence, deterministic packages,
recovery/audit and stage profiling. No retrieval-quality, hallucination-prevention,
scientific superiority or successful real-report claim is made.

## 23. Limitations and source issues

Phase16 human evaluation incomplete; final retriever unknown; Phase17 Qwen OOM and
zero real reports; Phase18 real semantic/report-quality metrics absent; intrinsic
mask absent; AMLSim Phase15 prediction absent; heterogeneous target probabilities;
unverified Ethereum/anonymous Elliptic2 semantics; synthetic motif scope; bounded
local batch only; process-lifetime RAM; no P95; no final operational evaluation.
Local artifacts and restricted corpus are required for reproduction. Existing
Phase3 checksum/provenance questions, source rights/currentness limitations and
missing primary evidence remain as documented in source_audit.yaml. No historical
source conflict is silently reconciled. The two development audit-finalization
exceptions lack full experiment-schema records, as noted above.

## 24. P127–P137 status rationale

Complete engineering deliverables: P128, P130, P134, P135, P136.
Partial: P127, P129, P131, P132, P133, P137. Exact titles and acceptance rationale
are in section 3. These engineering completions do not imply upstream scientific
completion, full inference, intrinsic masks or real report generation.

## 25. Ledger, repository and reproduction

P001–P200 remain exactly once, with original numbering. Normalized totals:
86 complete, 30 partial, 84 planned = 200. Case-sensitive totals: {'complete': 86, 'PARTIAL': 4, 'planned': 84, 'partial': 26}.
Only P127–P137 task blocks were changed; historical PARTIAL spelling is preserved.
docs/master_execution_plan.md was regenerated from YAML, never edited manually.
Registered datasets remain all eleven: Elliptic, Elliptic++, AMLSim, IBM AML,
Elliptic2, Ethereum Fraud, AMLworld, IEEE-CIS, PaySim, YelpChi and Amazon Fraud Graph.

Changed existing files: .gitignore (local investigations), planning/master_work_breakdown.yaml,
docs/master_execution_plan.md (generated), research_registry/source_audit.yaml (appended scope issue).
Created tree:

```text
configs/integration/phase19_provisional_v1.yaml
src/cetra_aml/integration/
  contracts.py adapters.py sources.py pipeline.py package.py
  batch.py storage.py recovery.py fixtures.py reporting.py __init__.py
src/cetra_aml/schemas/phase19_{investigation_package,artifact}.schema.json
scripts/run_phase19.py
scripts/validate_phase19.py
tests/test_phase19.py
evaluation_registry/phase19_*.json and phase19_*.yaml
  evidence, batch/resume manifests, profiling, firewall, hypotheses,
  fixture results, failure catalogue, contrastive adapter, verification, runs
 evaluation_registry/research_claims_phase19.yaml
docs/cetra_aml_integration_contract.md
docs/phase_19_report.md
docs/phase_19_verification.md
```

Clean clone alone cannot reproduce ignored datasets, corpus, contexts or checkpoints,
and the present work remains unstaged/uncommitted. After transferring these changes,
install Python 3.11 and the existing dev/generation dependencies, then run:

```powershell
python -m pip install -e ".[dev,generation]"
python -m pytest tests/test_phase19.py -q
python scripts/validate_phase19.py
python scripts/validate_phase19.py --require-engineering-ready
# Restore lawful checksum-matching private parents before local commands.
python scripts/run_phase19.py --audit
python scripts/run_phase19.py --batch --resume --profile
python scripts/validate_phase19.py --real-local
python scripts/validate_phase19.py --require-scientific-ready
```

The final command intentionally exits nonzero. No model download is part of these
commands. Exact executed commands/results and earlier resolved failures are in
phase_19_verification.md. FULL_SUITE_NOT_RERUN_PARALLEL_ENGINEERING: shared/core
implementation did not change materially. Targeted affected-phase and CPU smoke
tests were run. Phase13/14 legacy validators were not rerun or rewritten;
LEGACY_PROGRESSION_GUARD_EXPECTED_FAILURE remains a known historical boundary.
Phase1 itself implements no real data integration, training, retrieval index,
generated report or dashboard. This is later-phase backend integration only.

## 26. Phase20 readiness

BACKEND_ENGINEERING_READY_FOR_DASHBOARD_PROTOTYPE with provisional capability-aware
packages, if separately authorized. SCIENTIFIC_SYSTEM_READY is false. The scientific
validator must fail with SCIENTIFIC_INTEGRATION_PENDING. No P138+, dashboard,
Streamlit, Phase20/21/22 evaluation, ablation or publication work was begun.
Everything remains unstaged/uncommitted; pre-existing dirty work is preserved.
