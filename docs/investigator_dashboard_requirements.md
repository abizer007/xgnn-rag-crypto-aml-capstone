# Phase20 investigator dashboard requirements

Version: phase20-provisional-v1. Authoritative scope: P138–P150 only.
This is a local engineering prototype, not a scientific evaluation or a crime determination.

## Workflow and personas

Generic personas are AML investigator, review analyst, and supervisory reviewer.
No interviews or actual investigator research have been performed.

Case queue → case overview → risk/governance → transactions/structure → explanation →
retrieved evidence → historical context → report status/review → analyst feedback → export.
The persistent top banner requires human review, explains provisional retrieval, and
states that real report generation remains unavailable. Each panel has an explicit empty state.

## Questions the interface must answer

| Investigator question | Component | Evidence boundary |
|---|---|---|
| What is this case and target? | Queue / overview | Pseudonymous Phase19 case and target unit |
| Why prioritized or deprioritized? | Risk & Confidence | Saved governance tier, reasons, budget and threshold |
| How confident; calibrated; abstained? | Risk & Confidence | Separate saved values; unavailable calibration method remains unavailable |
| What influenced the model? | Explanation | Saved TreeSHAP, structural summary, motif context; no causality claim |
| What graph or transactions exist? | Graph / Transactions | Actual saved payload only; all current real topology/details absent |
| What happened over time? | Timeline | Individual saved events only; source-unit span otherwise |
| What regulatory evidence was retrieved? | Evidence | Frozen passages, source identity, dates, authority, jurisdiction, rights |
| Are there historical candidates? | Historical Cases | Saved route candidates, never validated matches |
| Is a report available? | Report | Actual report only; provider-blocked real state is expected |
| What remains unavailable? | Overview / provenance | Capability reasons and upstream limitations |
| What should a human verify next? | Overview / report / feedback | Verify cited source scope, uncertainty and missing context; no generated advice |

## Functional acceptance matrix

The machine-readable mapping is `evaluation_registry/phase20_requirements.json`.
P138 requires this reproducible specification and evidence mapping.
P139–P142 require bounded graph, selection, saved highlighting, transaction and timeline
components plus honest unavailable states. Fictional UI payloads do not establish real capability.
P143–P146 require distinct saved risk, explanation, source and historical-candidate panels.
P147 requires truthful report absence and local JSON/Markdown export. P148 requires schema-
validated, atomic append-only feedback, restart persistence and scientific isolation.
P149 requires a working Streamlit runtime, fixture and real modes, and validated startup.
P150 requires automated workflow tests and a separate, unexecuted human usability protocol.

## Boundaries and usability

No raw dataset fallback; no scientific recalculation; no Phase16 annotation/qrel reads;
no ground-truth or correctness labels; no model controls; no external network or telemetry.
No sanctions matching: show STRUCTURED_SANCTIONS_LOOKUP_REQUIRED.
Sort by dataset and case ID, never a universal probability ranking. Deprioritized is not cleared;
abstention requires review; AMLSim is synthetic. Feature semantics remain unverified.
Accessible textual states accompany colors, charts have tables, navigation uses native keyboard-
usable controls, and evidence text is rendered literally. No WCAG certification is claimed.
Pan/zoom and chart reset are native Plotly controls; node and edge selectors offer a keyboard
alternative. Layout is a deterministic circular display, not new scientific evidence.

## Current evidence versus implementation

There are 18 checksum-valid local packages (six per lane), zero real reports, and no real
graph/event payloads. Streamlit/Plotly execution requires optional dashboard dependencies.
View-model tests are not evidence of actual UI rendering. Runtime and performance receipts
must distinguish missing dependencies, skipped tests and measured results.

## Runtime closure evidence

Phase20R receipts and the isolated dependency manifest are in
`evaluation_registry/phase20_verification.json` and
`evaluation_registry/phase20_dashboard_environment.json`. Historical missing-dependency
artifacts are preserved under `evaluation_registry/phase20_history/`.
UI runtime acceptance remains distinct from scientific evidence and human usability.
