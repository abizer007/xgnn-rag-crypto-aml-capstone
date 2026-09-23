# Responsible use — CETRA-AML

CETRA-AML is a research and investigation-support system. It is not an autonomous
criminality detector, autonomous sanctions engine, legal decision system, replacement
for AML investigators, mechanism for automatic account closure, mechanism for automatic
SAR filing, or proof of money laundering. No model is currently validated for autonomous
operational deployment.

Human review is required for high-risk predictions, low-confidence predictions,
abstentions, report interpretation, regulatory application and case escalation.
Reviewers must independently verify source applicability and preserve uncertainty.

## Interpretation boundaries

- Model score != guilt; calibrated probability != legal probability.
- SHAP != causality; motif != criminal proof.
- Retrieved document != applicability; citation != semantic entailment.
- Historical case candidate != case match.
- Deprioritized != benign; abstention != safe. Unknown labels remain unknown.

## Jurisdiction and evidence

Regulatory/legal sources are jurisdiction- and date-sensitive. FATF global standards
are not automatically domestic law. Enforcement allegations are not convictions.
Structured OFAC records are separate from narrative retrieval. Structured sanctions
matching is not implemented as a live decision service. Frozen snapshots cannot
establish present sanctions status or legal applicability. This is a system-use
boundary, not legal advice or an update of source currentness.

## Scientific limits

Temporal drift, cross-chain shift, new laundering patterns, different exchange behavior,
feature schema changes, label quality and unknown entities can invalidate model behavior.
Graph topology should not be assumed to improve prediction universally: graph utility is
conditional and dataset-dependent. AMLSim provides controlled synthetic evidence, not
real criminal truth, real-world crime prevalence, operational detection accuracy or
regulatory performance. Historical test exposure and mixed CPU/CUDA seed execution
limit interpretation. Anonymous feature semantics must not be replaced with invented
behavioral names. Cross-dataset and Bitcoin-to-Ethereum transfer remain unevaluable.

Human relevance evaluation remains incomplete: no completed qrels or canonical retriever.
Retrieved evidence is not guaranteed complete, exhaustive, legally controlling or
authoritatively applicable. Generated investigation reports are not currently validated
for operational use. Real grounded-report generation and blinded human semantic-support
evaluation remain incomplete; no hallucination-performance claim exists. Provider/resource
failure cannot be replaced with synthetic claims of scientific success.

## Privacy and failure handling

Keep restricted evidence local. Use pseudonymous/checksummed case identifiers, minimize
case-level disclosure, and keep raw wallet addresses, personal information, secrets and
API keys out of publication outputs and logs. Dataset/corpus terms remain binding;
local access does not grant redistribution rights. Do not export partial human annotations.

Fail closed on missing sources, checksum mismatch, unknown semantics, unavailable
explanations, provider failure or insufficient evidence. Quarantine the affected artifact,
retain an auditable failure receipt and require human resolution. Never fill gaps with
guesses or silently map unknown/abstained examples to benign. No automated adverse action
is authorized by a risk score, attribution, motif, retrieved passage or generated report.

See [failure catalogue](failure_case_catalogue.md), [publication inventory](../publication_registry/phase23_publication_manifest.yaml)
and [reproduction requirements](../reproducibility/README.md).
