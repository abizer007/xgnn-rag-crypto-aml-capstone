# Report safety contract — Phase 18P v1

This contract implements P116–P124 engineering against synthetic reports. It establishes
no real report-quality performance. The frozen policy is
`knowledge_registry/phase18_policy_registry.yaml`; changing policy or implementation
requires a new evaluation version and preservation of earlier scores.

Mechanically resolved citation != semantically supported claim. Risk != guilt.
Model probability != proof. SHAP != causality. Motif != criminality.
FATF != domestic law. Charge != conviction. Fixture accuracy != real hallucination performance.

Claims come from Phase17 structured JSON, including narrative fields that could contain
unsafe language; Markdown headings and formatting are not parsed into claims. External
findings retain their claim IDs and E references. Model and explanation references keep
M/X namespaces. Unsupported mechanics include missing or invented IDs, wrong namespace,
omitted passages, changed text hashes, and broken citation provenance. Model references
are not external evidence. Resolved provenance never establishes free-text entailment.

The separate entailment interface supports SUPPORTED, PARTIALLY_SUPPORTED, NOT_SUPPORTED,
CONTRADICTED, INSUFFICIENT_CONTEXT and NOT_APPLICABLE. Its fixture oracle contains only
hand-authored synthetic labels. Unavailable semantics yields SEMANTIC_SUPPORT_NOT_EVALUATED
and human review, never an implicit supported label. No NLI model is downloaded or run.

INVESTIGATIVE_EVIDENCE_SUFFICIENCY considers supporting source identity, authority,
scope, jurisdiction, procedural status, currentness and available semantic support.
States are SUFFICIENT, PARTIAL, INSUFFICIENT, NOT_REQUIRED and UNVERIFIABLE. These states
do not describe courtroom, filing, probable-cause or criminal-proof sufficiency.
Legal/criminal conclusions cannot become sufficient by accumulating citations.

The pipeline validates schema and report/context/prompt hashes, extracts claims, checks
reference membership and provenance, compares structured contradictions, applies risk/proof
and legal controls, and records semantic support and sufficiency. Contradictions include
governance/model parity, procedural status, jurisdiction, currentness, synthetic scope,
unverified feature semantics and internal inconsistencies. Phrase rules cover bounded
patterns; they do not solve unrestricted natural-language interpretation. Ambiguous or
unverifiable statements require human review. Original reports are never silently repaired.

Pre-generation policy bounds context bytes and specifies no tools or web access, known
namespaces and missing capabilities. This sprint provides no real generation execution.
The status HALLUCINATION_GUARDRAILS_IMPLEMENTED describes machinery, not prevention.
Legal controls prohibit current-case guilt, sanctions determinations and mandatory SAR,
freezing or closure instructions. A narrowly attributed historical quotation requires
matching source provenance and procedural scope; it never authorizes a present-case conclusion.

P123 citation precision uses supported cited external claims / cited external claims.
Citation coverage uses externally support-requiring claims with valid citations / all such
claims. Mechanical citation validity separately counts valid E references / all E references.
P124 unsupported rate counts unsupported externally support-requiring claims / all such
claims, with separate partial, contradicted and unverifiable rates. Zero denominators are
null. Missing semantic labels leave semantic rates NOT_AVAILABLE. Headings, formatting and
non-conclusion boilerplate are excluded. Fixture metric validation and later real report
measurement have separate statuses; fixture percentages are never real AML performance.

Every evaluation binds report, context, prompt, schema, provider/model, retrieval bundle,
policy fingerprint and timestamp. Regeneration requires a new context fingerprint and
report ID, records the parent ID and changed E/M/X references, refreshes citations, marks
the old context stale and preserves original output. Tests use deterministic fake generation.

Phase16 human judgments remain unopened. Phase17 remains provisional with zero real
reports and unresolved Qwen OOM. This phase neither selects a retriever nor starts Phase19.
