# Phase 17 grounded report contract — parallel engineering v1

P109–P115 implement provisional generation engineering. Phase 16 remains
PHASE16_HUMAN_JUDGMENTS_REQUIRED. No annotation, adjudication, qrel or Phase 16 metric
file is read by this workflow. P116–P126 are not implemented or evaluated here.

The frozen Phase 15 parent is `phase15-query-benchmark-v1-2026-09-08`, fingerprint
`e27ceaef4cf65d154f7aba6efe7d56ce7878ab7cafda9d1e3377cc0f536f17d7`.
The engineering input is HYBRID_RRF_CROSSENCODER (`hybrid_reranked` in saved results),
registered as PROVISIONAL_ENGINEERING_RETRIEVER / PROVISIONAL_PENDING_PHASE16.
It is neither a selected nor a best retriever. Phase 14/15 rankings are unchanged.

## Records and deterministic fusion

- **RetrievalBundle** injects saved ranked passages, a parent fingerprint, result-artifact
  fingerprint and selection status. Generator logic has no retrieval-method branch.
- **InvestigationContext** follows `phase17_context.schema.json`. CASE, MODEL_RISK,
  GOVERNANCE, MODEL_EXPLANATION, STRUCTURAL_CONTEXT, MOTIF_CONTEXT and LIMITATIONS
  carry origin type, origin ID, artifact fingerprint and value. RETRIEVED_EVIDENCE and
  PROVENANCE bind the evidence input separately.
- **ModelReference** uses M1 for saved model facts and M2 for saved governance facts.
- **ExplanationReference** uses X1 for explanation, X2 for structure, X3 for motifs.
  Missing capabilities remain explicit; no missing scores or explanations are reconstructed.
- **EvidencePassage** is complete saved text with E identifier, original chunk/source/hash,
  anchors, physical pages and authority/jurisdiction/date/currentness/procedural metadata.
  HTML anchors legitimately have no physical page. Rank and original query/artifact lineage
  are retained; retrieval scores are omitted. Paragraph/section detail remains available
  through the checksum-bound chunk manifest rather than reinterpreted by the LLM.
- **EvidenceReference** is an E identifier in the current context only.
- **GroundedFinding** contains a statement, claim ID, route scope, uncertainty and at least
  one E reference. Model-evidence statements use M/X reference IDs instead.
- **Citation** is host-generated from finding references in numeric E order; model-generated
  URLs are rejected. Source display URLs may only come from the frozen registry.
- **InvestigationReport** follows `phase17_investigation_report.schema.json`. Its `content`
  object is the common provider-output contract. The host adds report ID, citations,
  retrieval status, provenance and report hash after validation. These additions contain
  no new generated claims. Provenance binds provider/model/revision/config/time,
  independently hashed context, static prompt and output schema, and saved case lineage.

Ethereum uses saved numeric TreeSHAP attributions for at most five features; feature IDs
are pseudonymized and names withheld because all 34 semantics remain unverified.
Elliptic2 uses the saved topology-free prediction/governance and structural counts;
43/95 anonymous native fields acquire no new interpretation. Graph explanation remains
GRAPH_EXPLANATION_UNAVAILABLE_EVIDENCE_GATED. AMLSim is SYNTHETIC_STRUCTURAL_DIAGNOSTIC,
with saved source-match footprint counts and at most three motifs; it has no substituted
Phase 6/7/8 score. Phase 11 confidence and abstention remain separate from probability.

The independent selection set PHASE17_ENGINEERING_GENERATION_SET_V1 contains the first
two cases per dataset under SHA256(case-set-ID + case-ID), with no label or quality input.
Baseline query choice is frozen before generation: P094 for Ethereum/Elliptic2, P095 for
AMLSim, consistently across routes. No claim that this is the best query family is made.

## Packing, prompt and provider execution

The registered packing order is REGULATION_TYPOLOGY (at most 5), HISTORICAL_CASE (2),
THREAT_INTELLIGENCE (2), in saved rank order. Deduplicate chunk IDs. Include an entire
passage only if the exact tokenizer count of policy, schema, case, evidence and chat
special tokens fits 8,192. Record route-cap, deduplication and budget omissions.
No passage truncation or LLM evidence summary occurs; fail if no primary passage fits.

Prompt `phase17-grounded-report-prompt-v1` separates static instructions/schema from
dynamic context. It describes evidence as data, disables generation tools, requires
namespace separation and uncertainty, and prohibits invented semantics, sources,
transaction facts, sanctions matches and legal conclusions as baseline instructions.
These instructions are not evaluated guardrails. No effectiveness claim is made.

The official Qwen/Qwen3-1.7B revision is
`70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`; local file checksums are registered.
The card documents 32768 context tokens; config.json declares 40960 positions.
Both are preserved in the source audit; neither larger limit is tested here.
Use Transformers 4.57.1, accelerate 1.10.1 and psutil 7.1.3, ordinary `torch_dtype="auto"`,
`device_map="auto"`, seed 42, temperature 0.7, top-p 0.8, top-k 20, min-p 0,
`enable_thinking=False`, maximum 1,800 new tokens. These sampling values follow the
[official non-thinking recommendation](https://huggingface.co/Qwen/Qwen3-1.7B).
No quantization, larger model, fine-tuning or configuration tuning from outputs occurs.
Local output has no native schema constraint; the exact schema is supplied in the prompt,
then JSON is parsed and validated. Thinking output is rejected without retaining its text.

The provider-agnostic `LLMProvider.generate_structured` interface also supports the
OpenAI Responses adapter, requesting strict JSON Schema, `store=false`, `background=false`,
empty tools, bounded output, no files or hosted retrieval. API availability was checked
against [the official Luna page](https://developers.openai.com/api/docs/models/gpt-5.6-luna);
request shape follows [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs).
No key is logged. A real-context call requires permission keyed to the exact case-artifact
fingerprint and every source/checksum: REMOTE_PROCESSING_ALLOWED. The existing
PERMITTED_LOCAL_RESEARCH_ONLY registry does not pass. A fixture exception is bound to an
exact synthetic context fingerprint; it is not a real-context permission. Mock transport
tests do not count as actual API execution. Errors/refusals/incomplete responses fail closed.
Future real API batches also require current pricing and token-cost preflight; this sprint
has no API credential, no remote rights grant, and zero API calls.

## Mechanical verification and scientific boundary

P115 checks citation membership in context, chunk/source resolution, exact source and
text hashes, anchor identity, physical-page consistency and original metadata. Context
construction additionally verifies local normalized-file and original raw-source hashes.
Unknown or omitted E IDs fail closed. This is MECHANICAL_ONLY_NOT_ENTAILMENT.

Retrieval score != evidence truth. Model risk != guilt. SHAP != causality.
Motif != criminal proof. Citation resolution != semantic entailment.
Probabilities are NOT_CROSS_DATASET_COMPARABLE. No shared guilt score is calculated.
FATF remains GLOBAL_STANDARD; CHARGED and SENTENCED are not conflated.
Structured OFAC matching is unavailable: STRUCTURED_SANCTIONS_LOOKUP_REQUIRED.

Engineering measurements cover attempts, parse/schema validity, required fields,
reference syntax, mechanical resolution, tokens, latency, CUDA allocation/reservation,
and failures. No hallucination, unsupported-claim, factuality, semantic citation quality,
legal-safety, usefulness, preference or superiority evaluation occurs. No model winner
is selected. Deterministic context diffing identifies changed reference IDs and sections;
it does not run evidence-change report regeneration experiments.

## Storage and replay

Full contexts and reports remain under ignored `data/knowledge/phase17-*`; tracked
registries contain fingerprints, settings, metadata and measurements, not source text.
Each run has an exclusive output directory; reusing it fails rather than rerunning the
batch. Default tests are CPU/offline and use clearly fictional cases and evidence.

After Phase 16 completes, it must create a selected-retriever artifact that validates
against `phase17_selection.schema.json`, or a reviewed compatibility migration is needed.
Required keys: schema_version, status=CANONICAL_SELECTED, phase16_status=COMPLETE,
phase15_snapshot_fingerprint, retrieval_method, retrieval_bundle_path and
retrieval_bundle_sha256. Its registered result bundle uses the Phase 15 payload shape
and must contain saved results for every requested case/route/method. Missing secondary
results stop the case; no mixed-method fallback or new retrieval is hidden in generation.

```powershell
.venv/Scripts/python.exe scripts/run_phase17.py --replay-selected-retriever `
  --retrieval-bundle <registered-saved-results.json> --run-id phase17-selected-v2
```

Replay validates only the selection contract, never Phase 16 judgments; it writes a new
local directory and `evaluation_registry/phase17_replays/<new-run-id>/` artifacts,
preserving provisional reports. This command is not executed now. Phase 18 remains
NOT_READY_FINAL_RETRIEVER_PENDING. P109–P115 remain partial because canonical sequential
dependencies and quality-evaluation semantics are not silently redefined.

Phase 1 itself implements no real data integration, training, retrieval index, generated
report or dashboard; this generation implementation is explicitly a later Phase 17 artifact.

## Observed execution boundary

The real local fixture passed (1591 input tokens, 390 output tokens). Six real-context
provider calls returned AcceleratorError before output. One unchanged-context diagnostic
with CUDA_LAUNCH_BLOCKING=1 confirmed CUDA out of memory at 7899 input tokens. The total
is eight calls: one fixture, six canonical attempts, one diagnostic. No further model
execution, CPU offload, quantization or lower-context run was performed. GEN-PATH-3
therefore remains the sprint decision. A future runtime change needs a separately frozen
configuration and a newly authorized compute budget; provisional failed artifacts remain.

Final code captures local hardware errors and available timing/input counts, then disables
the failed CUDA provider and stops the batch. This logging/circuit-breaker fix was tested
offline after the failed run; it was not retroactively used for the original six attempts.
The original errors lack per-call usage and RAM/VRAM measurements; unavailable is not zero.
API byte-budget rejection is deliberately conservative without an exact API tokenizer;
no reduced or different API case context was constructed to bypass that limitation.
