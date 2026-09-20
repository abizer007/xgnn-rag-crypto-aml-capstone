# CETRA-AML provisional integration contract, version 1

Phase19 consumes frozen evidence. It performs no training, new prediction, SHAP,
calibration fitting, retrieval inference, LLM generation, downloads or API calls.
The authoritative configuration is `configs/integration/phase19_provisional_v1.yaml`.
The case set is `PHASE19_PROVISIONAL_INTEGRATION_SET_V1`: all 18 existing Phase15 IDs,
six each from Ethereum, Elliptic2 and AMLSim. No labels or quality measurements select cases.

## Contracts and stage flow

`CaseInput` binds a pseudonymous ID, dataset and case-artifact fingerprint.
`DetectionEvidence` retains target unit, prediction task, model family/identity, raw
score, calibration ID, prediction scope and artifact fingerprint. A
`DetectionProvider` consumes saved evidence. `GovernanceEvidence` is an Evidence
envelope around the exact schema-validated Phase11 case and saved policy, including
probability, confidence, budget, tier, alert, abstention and review state. No field
is refitted or retuned. Abstention requires review; deprioritization is not clearance.

`ExplanationEvidence` is a typed Evidence envelope for FEATURE_ATTRIBUTION,
STRUCTURAL_SUMMARY or MOTIF_CONTEXT, carrying method, target, model, semantics,
causality scope and artifact fingerprint. GRAPH_MASK and intrinsic-mask fields
remain explicit UNAVAILABLE_EVIDENCE_GATED. P052–P059 are planned, with no registered
intrinsic-mask evidence. SHAP, motifs and attention are not substitutes.

`RetrievalAlignment` points to exact Phase15 query IDs and text hashes:

| Dataset | Permitted frozen families | Preserved interpretation |
|---|---|---|
| Ethereum | P094, P097, P099 | prediction; limited TreeSHAP; confidence |
| Elliptic2 | P094, P095, P099 | prediction; structural summary; confidence |
| AMLSim | P095, P098 | raw structural summary; synthetic motif |

Query text is never regenerated. Alignment lists permitted families; it does not
select a family by quality. `RetrievalBundle` reuses Phase17's dataclass and saved
Phase15 hybrid_reranked results. Phase17's frozen baseline/route selection remains
P094 for Ethereum/Elliptic2 and P095 for AMLSim. Retrieval selection remains
PROVISIONAL_PENDING_PHASE16. Mechanical source resolution is not semantic support.

The stage flow is:

`artifact_loading → prediction → governance → explanation → query_alignment →
retrieval → investigation_context → report → report_safety → package_serialization`.

`InvestigationContext` reuses Phase17's schema and builder. The pinned local Qwen
tokenizer applies the unchanged prompt, schema, non-thinking chat template, whole
passage packing, route caps and 8192-token budget. No weights load. Six historical
Phase17 contexts must replay exactly; the other twelve use the same contract.

`ReportEnvelope` is UNAVAILABLE_PROVIDER_RESOURCE_BLOCKED, value null, reason
phase17_qwen_cuda_oom. `SafetyEvaluation` is NOT_APPLICABLE with reason
NOT_APPLICABLE_NO_REPORT and null value. No real safety PASS is possible. Fictional
fixture sources alone can use the fake-provider report path, which invokes the
existing Phase17 schema/citation and Phase18 safety checks without semantic labels.

`InvestigationPackage` is validated by
`src/cetra_aml/schemas/phase19_investigation_package.schema.json`. Its content
contains evidence envelopes, structure/motifs, context, report, safety, limitations,
lineage and references to separate runtime/audit authorities. Citations are null
when no report exists. Dataset labels, confusion outcomes and correctness never
enter investigator content. Full text remains in ignored local storage.

`PipelineRun` is a per-attempt manifest plus experiment-result-schema record. It
records configuration/case fingerprints, Git commit, seed, environment, hardware,
artifact paths, elapsed time, process resources, failures and per-case status.
`AuditEvent` is a hash-chained, ordered, append-only structured event with unique ID,
run/case/stage, timestamp, input/output fingerprints, status, duration, error code,
software identity and prior-event hash. Resumed stages reference the original run.

## Capabilities and evidence boundaries

Supported status requires actual nonempty evidence. All other statuses require a
reason and null content. Status vocabulary: SUPPORTED, NOT_APPLICABLE,
UNAVAILABLE_EVIDENCE_GATED, UNAVAILABLE_ARTIFACT_NOT_PERSISTED,
UNAVAILABLE_PROVIDER_RESOURCE_BLOCKED, BLOCKED_RIGHTS, FAILED, SKIPPED_DEPENDENCY.

Ethereum uses the saved HGB account detector with TreeSHAP model attribution;
feature meanings remain SEMANTICS_UNVERIFIED and attribution is not causality.
Elliptic2 uses the topology-free native-context component model with structural
counts and anonymous/unverified native features. AMLSim's Phase15 lane has only
raw structure and synthetic motifs; it has no restored Phase6/7/8 predictions or
confidence. Heterogeneous probabilities are NOT_CROSS_DATASET_COMPARABLE.
Motifs are not criminal proof; model risk is not guilt. Graph explainers are not reactivated.

The separate Phase6 adapter projects registered P028 contrastive-temporal metadata
and accepts checksum-bound per-target prediction artifacts through a strict
PHASE6_ADAPTER_ONLY interface. Two real historical metadata records and fictional
per-target predictions test this contract. No persisted individual Phase6 score is
claimed or substituted into Phase15. No universal or best detector is selected.

## Determinism, recovery and failures

Canonical JSON content determines the content SHA256 and `p19-<24 hex>` ID.
Clocks, run IDs and resource values live outside scientific content. Identical
inputs give identical package bytes and hashes. Successful packages are validated
and reused without rewriting. Changed input fingerprints, parent checksums or
checkpoint hashes fail closed. No automatic replacement model or retrieval exists.

Each stage writes an atomically replaced, fsynced checkpoint with input/dependency
and output fingerprints. Resume walks valid checkpoints in stage order. Missing
optional evidence does not invalidate supported stages. An interruption retains
earlier checkpoint evidence and appends a failure event. Each case is isolated;
other cases continue. Audit history is never rewritten. Partial/corrupt audit
tails fail closed and need explicit repair rather than silent truncation.

Fresh provisional v1 packages use `data/investigations/phase19-provisional-v1-locked/`.
The initial failed development attempt remains under
`data/investigations/phase19-provisional-v1/`, with its run and failures preserved. The intermediate verified batch also remains
under `data/investigations/phase19-provisional-v1-verified/`.
Fictional packages occupy a separate fixture directory and cannot become real outputs.

Provider recovery and selected-retriever replay require a new configuration/output
version. A fixture-only migration verifies and rebinds upstream checkpoints through
CONTEXT_BUILT; fake report/safety stages then execute without rerunning upstream
operations. Real recovery remains gated on separately verified Phase17 runtime
recovery and authorization. The current CLI does not authorize real LLM execution.

## Profiling and readiness

Executed stages have wall and CPU duration, timestamps, input/output digests and
dependency state. Blocked report and inapplicable safety stages have null timing.
RAM is the OS-reported process-lifetime peak working set, not an isolated stage
increment; unavailable measurements remain null. CUDA fields are null because
the provider did not execute. The experiment schema's process GPU-use field is
zero for this CPU-only orchestration; this is not generation VRAM.

Measurements are PARTIAL_END_TO_END_LATENCY_TO_PROVIDER_GATE. Case totals include
checkpoint serialization/verification overhead. Source-object initialization is
outside the per-case stage timings. P95 is withheld below 20 samples. Cache runs
have separate timings and do not overwrite fresh-stage measurements. No historical
Phase17 OOM timing is added, and no real-time or production throughput claim follows.

Default validation is offline/tracked. `--real-local` checks lawful private parents,
packages and audit integrity. Engineering readiness is a separate gate from
`--require-scientific-ready`, which must fail while Phase16 relevance evaluation,
canonical retriever selection, real Phase17 reports and real Phase18 assessment
remain absent. Dashboard engineering may consume provisional packages in a later,
separately authorized phase. No Phase20 work is implemented here.

An OS advisory batch lock excludes competing processes and releases on process exit.
The damaged overlapping development attempt remains under phase19-provisional-v1-final.
