# Report assessment contract — Phase 18P v1

P125 and P126 provide future assessment infrastructure, with zero real human assessments
and zero real comparative results. Fixture labels are SYNTHETIC_TEST_ONLY.

MODEL_ONLY receives saved case/model facts and deterministic rendering, without a
generative model or retrieved narrative evidence. LLM_ONLY receives the same bounded
case/model facts without retrieved evidence, web or tools. MODEL_PLUS_RAG adds only the
declared evidence bundle. HGB/topology-free results must not be called GNN results.
The canonical backlog title remains unchanged.

All conditions share cases, base facts, output schema, maximum output length, assessment
rubric and blinding. The internal condition manifest and identity mapping are separate
from the assessor package. Assessor-visible projections contain case summary, report,
citations and permitted snippets; provider, model, retriever, system/condition identity
and quality/retrieval scores are excluded. Embedded identity tokens cause rejection rather
than silent editing. This does not guarantee that human readers cannot infer a condition
from its content; real packages require an independent leakage review before release.

The ordinal rubric covers evidence consistency, investigative usefulness, clarity,
appropriate uncertainty, citation usefulness, risk/proof distinction and professional tone.
Use at least two independent assessors when feasible. Scores are ordinal 1–5; absent
ratings remain absent. Support annotation separately permits SUPPORTED,
PARTIALLY_SUPPORTED, NOT_SUPPORTED, CONTRADICTED and CANNOT_JUDGE. No model substitutes
for human support or preference judgments. The schema and tooling permit synthetic
ingestion for testing; no real assessment is initiated now.

Future replay uses an explicitly registered successful Phase17 run manifest with hashes,
completed Phase16 status and canonical retriever status. It must verify report/context
provenance before producing unresolved support-review records or assessor packages.
The current scientific gate fails with SCIENTIFIC_EVALUATION_PENDING. Completion requires
Phase16 judgments and selected retriever, successful Phase17 replay, real reports, semantic
support labels and blinded assessment. No Phase19 work begins.
