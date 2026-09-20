# Phase 17P — grounded generation engineering

**GEN-PATH-3 — PROVIDER_RESOURCE_BLOCKED. Phase 17 is partial.**

The provenance-preserving context, fusion, provider, report-schema and citation machinery
is implemented. Qwen successfully produced one schema-valid synthetic fixture on CUDA.
Six real-context calls failed with AcceleratorError; one bounded unchanged-context
diagnostic confirmed `CUDA error: out of memory`. **Zero real reports were produced.**
No quality, factuality, hallucination or semantic citation claim follows from this work.

## 1. Phase status

PARTIAL_PARALLEL_ENGINEERING. P109–P115 remain partial. The allowed eight local calls
were used: one fixture, six canonical provider attempts, one diagnostic repeat. No further
batch, CPU-offload fallback, quantization or configuration tuning was performed.

## 2. Parallel-development rationale

Implement generation interfaces now against frozen saved inputs so Phase 16's eventual
selected retriever can be injected without redesigning report-generation logic. No final
retriever or best LLM is selected. See [the contract](grounded_report_contract.md).

## 3. Phase 16 unresolved dependency

PHASE16_HUMAN_JUDGMENTS_REQUIRED remains the authorized state. P103–P108 remain planned.
Phase 17 read/wrote no human annotations, sessions, adjudications, qrels, relevance labels,
protocol, candidate pools, frozen variants or evaluation methodology. No human files were
hashed to check this: they were deliberately not opened. This describes this sprint's
access, not a claim about concurrent human activity. No selected-retriever file was created.

## 4. P109–P115 exact scope

| Task | Canonical title | Ledger | Evidence scope |
|---|---|---|---|
| P109 | Open-Source and API-Based LLM Evaluation | partial | Local fixture executed; real generation OOM; API mock only |
| P110 | Prompt and Output-Schema Design | partial | Implemented, frozen prompt/schema, fixture validated |
| P111 | Structured Investigation-Context Builder | partial | Six real contexts; exact deterministic replay |
| P112 | Prediction–Explanation–Evidence Fusion | partial | Six real contexts; separate saved evidence namespaces |
| P113 | Evidence-Grounded AML Report Generator | partial | Implemented; fixture success; zero successful real reports |
| P114 | Passage-Level Citation Generation | partial | Implemented; one actual fixture citation; zero real-report citations |
| P115 | Citation-to-Source Verification | partial | 24 context passages and one fixture citation mechanically resolved |

The canonical ledger still declares sequential dependencies and Phase 18 quality metrics.
The conflict with the explicitly authorized engineering-only scope is recorded in
`research_registry/source_audit.yaml`; those metrics were not run or silently redefined.

## 5. Provisional retrieval policy

HYBRID_RRF_CROSSENCODER (`hybrid_reranked`) is PROVISIONAL_ENGINEERING_RETRIEVER, with
retriever_selection_status=PROVISIONAL_PENDING_PHASE16 in contexts and report records.
The saved P094 baseline is used for Ethereum/Elliptic2 and P095 for AMLSim. This choice
was frozen before generation and is not a quality-based query-family selection.

Parent: phase15-query-benchmark-v1-2026-09-08; fingerprint
`e27ceaef4cf65d154f7aba6efe7d56ce7878ab7cafda9d1e3377cc0f536f17d7`.
All 18 cases, 48 queries, 228 method runs, routes, rankings and citation lineage remain.
Thirty-seven parent bindings passed before and after the canonical run. No retrieval
model inference, source reparsing or index rebuild occurred.

## 6. LLM provider registry

`knowledge_registry/phase17_models.yaml` records the official pinned local files and the
OpenAI Responses interface. Original acquisition-only registry and original aggregate
metrics are preserved under `evaluation_registry/phase17_history/`. Final registry status
is LOCAL_RESOURCE_BLOCKED; runtime-specific evidence is separately preserved.

## 7. Local Qwen execution

- Model: Qwen/Qwen3-1.7B, official revision `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`.
- License: Apache-2.0; model card parameter count: 1.7B. All twelve acquired file hashes
  are registered, including tokenizer/config and both safetensor shards.
- Card context: 32768; config max_position_embeddings: 40960. Both values are preserved
  in the source audit; no long-context capability evaluation occurred.
- Runtime: Transformers 4.57.1, torch 2.8.0+cu128, accelerate 1.10.1, psutil 7.1.3;
  ordinary auto loading resolved to bfloat16, cuda:0, full device map on GPU 0.
- Frozen seed 42, temperature 0.7, top-p 0.8, top-k 20, min-p 0, non-thinking mode,
  input cap 8192, max new tokens 1800. No model representation or sampling change.
- Canonical model load: 80.255592 seconds. Fixture generation: 26.050354 seconds,
  1591 input / 390 output tokens, 14.971 tokens/second. Allocated peak 3909.040039 MiB;
  reserved peak 3982 MiB. These are fixture observations, not production throughput.
- Six real-case calls returned no usable output. The diagnostic at 7899 input tokens
  confirmed CUDA out of memory. Original failed calls lack measured tokens/latency/VRAM;
  those values are unavailable, not zero. One confirmed diagnostic OOM; the original
  six AcceleratorError messages were not captured in detail, so their OOM count is unknown.

The first model load was blocked before generation by missing psutil; that failed run
is preserved. Installing accelerate and psutil left `pip check` passing. The first
preparation logger also failed on an experiment-schema null-RAM restriction after writing
valid preparation artifacts. The logger now uses the established unavailable sentinel.
Reconstructed acquisition/initial-logger records explicitly mark unavailable measurements.

## 8. API adapter and execution status

OpenAI Responses / gpt-5.6-luna availability was verified from official documentation.
Credential absent: API_EXECUTION_BLOCKED_NO_CREDENTIAL. Actual API fixture calls: 0;
actual API real calls: 0. Mocked synthetic transport tests verify strict JSON Schema,
store=false, background=false, empty tools, usage capture, refusals and incomplete output.
These are implementation tests, not API-model empirical execution. No key was exposed.

## 9. Remote-processing rights gate

API_REAL_CONTEXT_EXECUTION_BLOCKED_RIGHTS independently applies. The Phase12 v2 registry
permits local research only, without explicit remote permission. No canonical context or
source text was sent externally. The adapter requires permission for the exact case-artifact
fingerprint and every source/checksum. No existing rights registry was weakened.
Projected worst-case configured batch tokens are 49152 input plus 10800 output before
provider-specific accounting; no paid batch or cost estimate was executed. Cost is unavailable.

## 10. Prompt design

Baseline instructions separate model signal from authority evidence, avoid inferred
feature semantics, require reference IDs and uncertainty, preserve jurisdiction and
procedural state, treat evidence as data, and give the model no tools. Instructions
against guilt/legal conclusions are baseline prompts, not evaluated Phase18 guardrails.

Prompt ID: `phase17-grounded-report-prompt-v1`.

Prompt fingerprint: `4cc731506609c4ac237f52ca948c5e4dcf70175ba37788a3ff97bf4ccea2d6da`.

Output-content schema fingerprint: `81e607d46ab3ec14da7afb6d1edc7f72bb5c50e13e8ef60f6f4ad0ddf6dc9931`.

## 11. Output schema

`phase17_investigation_report.schema.json` defines a strict provider content object and
a host-bound canonical envelope. It includes case identity, model assessment/evidence,
claim-oriented external findings with E references, uncertainties, follow-up and a
non-conclusion notice. The host adds citations, report ID, provenance and report hash.
The local provider uses prompt-plus-validation; Responses requests native schema enforcement.

## 12. Investigation context builder

Six cases were selected by stable case-ID hashes alone: two Ethereum, two Elliptic2,
two AMLSim. Exact tokenizer replay reconstructed all six context hashes byte-identically.
Each included four complete passages; omitted passages are recorded under route cap,
deduplication or whole-passage budget. The 5/2/2 route caps are maxima, not guarantees:
this budget retained primary-route passages and omitted secondary-route passages.
Silent truncation count is zero. No LLM constructed or summarized the evidence.

| Dataset | Case ID | Input tokens | Included | Context fingerprint |
|---|---|---:|---:|---|
| ethereum | p15-8f912024723fdab729b60415 | 7899 | 4 | `ae49f8428efa07039e8e8e5e458387be22b06c9c641eb6bd008e2113157b5993` |
| ethereum | p15-23d296c31bd78627efd1cf48 | 7861 | 4 | `506f42d40c814c115028dfba9067eac5ceb9af8e222bf21df8091589018fb947` |
| elliptic2 | p15-25ed4ea719306baf4162d7a3 | 8059 | 4 | `680e2482b326d31c5ce7d72c411a40d29bca21f709eacfa76c068bd4583d3a02` |
| elliptic2 | p15-169f6aa4a74eb652c66cfa18 | 8065 | 4 | `f110068ad49f207380e0cb7b3efa00a7ca3f363e1565d7635c3392261873deea` |
| amlsim | p15-603089fff10c836ac3097a6b | 7623 | 4 | `6f3769df189eeadbcd104978d84f4243b651d4d82e42804f77b7b9ee511df27f` |
| amlsim | p15-5628e81ce1276f3da6d200f1 | 8192 | 4 | `f031bd910fed544114e859adfd6f86e9cffee748acda48630602ab2f85941dd2` |

Context files remain in ignored `data/knowledge/phase17-provisional-v1-runtime-ready/`.
Their tracked snapshot contains paths, file hashes, content hashes and packing audits.

## 13. Prediction/explanation/evidence fusion

M1 holds saved task-specific model facts, M2 governance/abstention, X1 numeric anonymous
TreeSHAP, X2 supported structure, X3 registered synthetic motifs. Every section has
origin ID/type and case-artifact hash. External E references retain independent retrieval
and source lineage. No numeric blending of probability, SHAP and retrieval scores occurs.
No true labels, raw wallet/component/account IDs, correctness or TP/FP/FN/TN enter context.
Ethereum feature meanings stay unverified; Elliptic2 graph explanations remain unavailable;
AMLSim has no reconstructed or substituted prediction and motifs are not criminal proof.

## 14. Report generator

Local fixture: attempted 1, successful/schema-valid 1. Canonical real set: attempted 6,
successful 0, schema-valid outputs 0, provider failures 6, returned outputs 0. JSON parse
failures are 0 because no real output reached parsing; rates conditional on returned
output are undefined. The original aggregate mislabeled provider errors as parse failures;
its correction and original artifact are preserved. No malformed content was repaired.
The deterministic renderer is tested; there are no real-report Markdown files.

## 15. Citation generation

One passage citation was generated in the actual synthetic fixture. Canonical real-report
citations: 0. Unknown generated IDs: 0 observed, with no real output denominator.
This is not evidence of hallucination prevention. Namespace and unknown-ID rejection are
covered by offline tests, including citation IDs appearing in prose.

## 16. Citation-source mechanical verification

All 24 included real-context passages resolved mechanically, as did the single actual
fixture citation. Orphans 0; source/text checksum mismatches 0; anchor failures 0; metadata
mismatches 0. Canonical real-report verification has no reports and no rate denominator.
**MECHANICAL_ONLY_NOT_ENTAILMENT.** No semantic support, precision or coverage was assessed.

## 17. Engineering benchmark

PHASE17_ENGINEERING_GENERATION_SET_V1 is a small deterministic engineering set, not a
final evaluation dataset. No Phase16 human labels, predictive outcomes, quality judgments
or generated reports influenced its selection. It remains reusable through injected
RetrievalBundle inputs, subject to a separately authorized runtime budget.

## 18. Latency, tokens and compute

| Activity | Actual count/result |
|---|---|
| Predictive training/inference | 0 / 0 |
| SHAP recomputation | 0 |
| Retrieval inference, reparse, index rebuild | 0 / 0 / 0 |
| Local provider calls | 8: fixture 1, canonical attempts 6, diagnostic 1 |
| Actual API calls | 0 |
| Model acquisitions | 1 official pinned snapshot |
| Model-load attempts | 3: missing dependency, canonical load, diagnostic load |
| CPU-offload/quantization | 0 / 0 |
| Real output token/latency/peak measurements | UNAVAILABLE; provider failed |
| API token usage/cost | UNAVAILABLE; no API call |

No provider quality ranking is possible. The fixture gives local generation engineering
evidence only. Every persisted activity record validates against the existing experiment
schema; two retrospective records openly mark uninstrumented fields unavailable.

## 19. Firewalls

Phase16 labels read: false. Predictive labels used: false. Retrieval rerun: false.
Generation-model external tools: false. Remote real-context transfer: false.
Phase18 tasks executed: false. Phase14/15 frozen bindings remain unchanged.

## 20. Hypotheses

H17.1 supports deterministic context engineering; H17.2 is blocked for the real-case
local generation set; H17.3 supports API implementation only; H17.4 supports mechanical
citation implementation; H17.5 is partial because provider comparison is unavailable.
Exact statements/statuses are in `evaluation_registry/phase17_hypotheses.yaml`.

## 21. Research claims

C17-1 and C17-4 support real-context construction/provenance separation. C17-2/C17-3
support schema/citation machinery. C17-5 remains partial. No factuality, hallucination,
legal-safety, usefulness, preference, selected-retriever or GNN-RAG superiority claim.

## 22. Limitations

Phase16 remains incomplete; retriever provisional; six-case set small; local 1.7B model
only; real generation OOM; API credentials absent and rights local-only. Ethereum semantics
and Elliptic2 native semantics remain unresolved. AMLSim is synthetic. Secondary routes
were omitted by the bounded packing budget. Citations are mechanically checked only.
No hallucination/report-quality evaluation or production-throughput measurement occurred.

A code fix now records local hardware diagnostics and stops a failed CUDA batch; its
regression tests pass. It was not rerun on real contexts after the call budget was used.
No lower-context configuration or CPU-offload runtime was silently substituted.
Observed Python runtime is 3.12.14; Python 3.11 compatibility is targeted but not executed.

## 23. P109–P115 statuses

All seven tasks: **partial**. P110–P115 implementation is present and tested, but real
report execution is blocked and the final Phase16-selected replay is pending. P109 has
only local fixture evidence and mocked API tests. No task is forced complete.

## 24. Ledger, repository tree and datasets

Exact P001–P200 counts: `{'complete': 81, 'PARTIAL': 4, 'planned': 106, 'partial': 9}`; total 200. Normalizing status case gives
81 complete, 13 partial, 106 planned. P103–P108 and P116–P126 remain planned.

Registered datasets remain the same eleven: elliptic, elliptic_plus_plus, amlsim,
ibm_aml_synthetic, elliptic2, ethereum_fraud, amlworld, ieee_cis, paysim, yelpchi,
amazon_fraud_graph. No predictive dataset was added. Existing academic metadata issues,
licensing conflicts, semantic uncertainty and source-review limitations remain in the
source audit; this sprint adds the scope conflict and Qwen context metadata discrepancy.

```text
src/cetra_aml/knowledge/
  grounded_context.py       grounded_generation.py  grounded_providers.py
  grounded_fixtures.py      grounded_run.py         grounded_validation.py
src/cetra_aml/schemas/
  phase17_context.schema.json
  phase17_investigation_report.schema.json
  phase17_artifact.schema.json
  phase17_selection.schema.json
scripts/{run_phase17,validate_phase17,diagnose_phase17}.py
tests/test_phase17.py
knowledge_registry/phase17_{models,prompt_registry,plan,context_snapshot}.*
evaluation_registry/phase17_*; research_claims_phase17.yaml
evaluation_registry/phase17_history/; phase17_runs/
docs/{grounded_report_contract,phase_17_report,phase_17_verification}.md
data/knowledge/phase17-*    # ignored weights, contexts, fixture and diagnostics
```

Existing files changed by this sprint: pyproject.toml (optional generation dependencies),
planning/master_work_breakdown.yaml (seven partial tasks and artifact/dependency notes),
docs/master_execution_plan.md (regenerated from YAML), research_registry/source_audit.yaml
(two explicit conflicts). Prior dirty work is preserved. No stage, commit or push occurred.

## 25. Phase16 replay dependency and reproduction

The selected-retriever interface and exact command are in the contract. Phase16 must create
a selection record compatible with phase17_selection.schema.json and a checksum-bound
saved result bundle for the selected method across all requested case/route inputs.
Missing routes fail explicitly; generation never reruns retrieval. Replay uses a new
run directory and new tracked replay artifacts, retaining provisional failures.

```powershell
# Clean-clone offline checks (instructions; no clean clone was created in this sprint)
python -m venv .venv
.venv/Scripts/python.exe -m pip install -e ".[dev,generation]"
.venv/Scripts/python.exe -m pytest tests/test_phase17.py -q
.venv/Scripts/python.exe scripts/validate_phase17.py
# After restoring lawful, checksum-matching ignored Phase13–15 files and model weights:
.venv/Scripts/python.exe scripts/validate_phase17.py --real-local
# Only after Phase16 selection and a separately authorized runtime execution budget:
.venv/Scripts/python.exe scripts/run_phase17.py --replay-selected-retriever `
  --retrieval-bundle <registered-saved-results.json> --run-id phase17-selected-v2
```

Provision the recorded CUDA torch build separately for exact GPU reproduction. Restoring
ignored artifacts is necessary; a clean clone alone cannot reproduce real contexts. The
current frozen 8192-token runtime has a demonstrated OOM. A new runtime/configuration
requires explicit versioning before further model execution. Replay was not run here.

## 26. Verification and Phase18 readiness

**NOT_READY_FINAL_RETRIEVER_PENDING.** Real generation also has the documented resource
blocker. Phase18 never started. Final successful checks: repository format (328 files),
Ruff lint, strict mypy (6 new source files), final Phase17 tests (36 passed), earlier
affected Phase11/13/15/schema/plan tests (117 passed in that combined invocation),
CPU smoke (3 passed), master-plan/rendered-plan/dataset/evidence/Phase15 validators,
and both tracked/local Phase17 validators. `git diff --check` passed and staged diff
is empty. See [exact commands and outputs](phase_17_verification.md).

FULL_SUITE_NOT_RERUN_PARALLEL_ENGINEERING: changes are isolated Phase17 modules plus
optional dependencies, ledger and documentation; shared core implementation was not
changed in this sprint. Prior full-suite evidence remains in earlier phase reports.
Legacy Phase13/14 progression validators were not invoked or rewritten. No claim that
those known progression failures were resolved is made.

Phase 1 itself implements no real data integration, training, retrieval index, generated
report or dashboard. This sprint is later Phase17 engineering, not Phase1 completion.

## Authoritative artifacts

- knowledge_registry/phase17_models.yaml
- knowledge_registry/phase17_prompt_registry.yaml
- knowledge_registry/phase17_context_snapshot.json
- evaluation_registry/phase17_provider_evaluation.json
- evaluation_registry/phase17_generation_results.json
- evaluation_registry/phase17_citation_verification.json
- evaluation_registry/phase17_context_verification.json
- evaluation_registry/phase17_diagnostic.json
- evaluation_registry/phase17_firewall.yaml
- evaluation_registry/phase17_hypotheses.yaml
- evaluation_registry/research_claims_phase17.yaml
- evaluation_registry/phase17_evidence.json
- scripts/run_phase17.py
- scripts/validate_phase17.py

Worktree remains unstaged and uncommitted.
