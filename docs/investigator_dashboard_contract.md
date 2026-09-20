# Investigator dashboard contract

Version: phase20-provisional-v1. UI visualization is not new scientific evidence.

## Read boundary and integrity

`loader.py` reads only the configured checksum-pinned Phase19 replay manifest, integration
configuration, source metadata registry, and manifest-listed `case_id/package.json` files.
It never follows package provenance paths into raw data, model weights, tokenizer files,
annotations or qrels. Paths are constrained after symlink resolution, including before reads.
The replay manifest records 236 audit events; the original batch records 199. They are distinct
run envelopes, not conflicting counts. Neither integration latency is a dashboard measurement.

Manifest/config failure stops startup. A case-local error is quarantined and visibly reported;
other validated cases remain selectable. Strict CLI validation fails if any case fails. This
resolves the brief's global startup gate versus individual-corrupt-case recovery requirements.
No scientific cache is used: each load rechecks bytes and hashes. This trades startup speed for
straightforward invalidation. The source registry enriches titles/rights only after registry and
source-document checksum checks. No raw source text is fetched from registry paths.

## Display types

`DashboardCaseView` is a frozen identity plus immutable canonical display JSON. Its accessors
return defensive copies. `DashboardCapability` is a frozen status, reason and JSON value.
GraphView, TransactionView, TimelineView, RiskView, ExplanationView, EvidenceView,
HistoricalCaseView and ReportView are named capability projections, not separate scientific
records or replacement Phase19 schemas.

| Projection | Contract |
|---|---|
| GraphView | Saved nodes/edges, endpoint checks, saved highlight edge IDs; 100 nodes/200 edges maximum |
| TransactionView | Saved pseudonymous event IDs, endpoints, amount, simulator step; 200 maximum |
| TimelineView | Discrete saved events; simulation step stays a simulation step; no interpolation |
| RiskView | Saved detector output, calibrated probability, confidence/entropy, frozen governance fields |
| ExplanationView | Separate saved attribution, structural, motif and missing-mask states |
| EvidenceView | Frozen route order, source identity, authority, dates, jurisdiction, procedural status, passage |
| HistoricalCaseView | HISTORICAL_CASE route; candidate context, not an established match |
| ReportView | Valid Phase17 schema/hash and case binding; no report synthesis; saved safety status |

The optional display payload is currently accepted only in explicitly fictional packages.
No real graph-artifact adapter is claimed. Limits reject oversized data rather than inventing
or silently sampling topology. Selected neighborhoods are display-only subsets of saved edges.
Source passage IDs retain context-local IDs where the passage was packed; other ranked passages
say NOT_PACKED_IN_CONTEXT. Reference existence never becomes semantic support.

## Workflow records and exports

FeedbackRecord and ReviewState share `phase20_feedback.schema.json`: an immutable event with
UUID, package ID/hash, case ID, timestamp, fixture flag, panel, optional pseudonym, feedback
type/rating/comment and workflow action. Files are flushed and atomically published without
overwrite; each event is unique. Fixture and real namespaces are separate under ignored
`data/dashboard/phase20_feedback/`. Events survive restart; they never mutate scientific packages.
Operational audit events include case selection, evidence-panel navigation, export preparation,
feedback and review-state changes. They do not claim that a person read an expanded passage.

ExportArtifact is a clearly labeled approved redacted package projection, plus deterministic
Markdown for a fixed export timestamp. It is not byte-identical Phase19 JSON. Operational paths
and secrets are excluded; source text is literal. The original package hash is provenance, not
a checksum of the redacted export. The report section explicitly states absence when blocked.
Future valid report content and saved safety provenance appear within this export; no new report
is created. Analyst notes are not silently incorporated into scientific exports.

## Runtime and security

Streamlit and Plotly are optional dependencies, with no scientific environment/Torch change.
The launcher binds loopback, disables usage statistics and file watching, and never starts a
server during ordinary tests. No custom JavaScript, remote iframe, external image renderer,
blockchain lookup or external evidence navigation is used. Package text is rendered with literal
text/table controls, never unsafe HTML. The dashboard has no authentication or production claim.

Phase16 labels remain unread. Phase17 generation remains blocked. Phase18 real report-quality
evaluation remains unavailable. No Phase21 task is executed.

## Phase20R runtime amendment — 2026-09-16

The user authorized installation of declared dev/dashboard extras in `.venv-dashboard`
only. The original scientific `.venv` remains isolated. Package-install networking is
separate from scientific/runtime networking. The launcher enforces a process-level
loopback socket/DNS guard and disables telemetry. `--smoke` now starts a bounded local
HTTP server, probes `/_stcore/health`, signals its interpreter through a parent pipe,
and reaps it. UI rendering is verified separately by Streamlit AppTest; the HTTP health
probe alone does not establish rendering. Plotly client-side toolbar interaction is not
browser-automated; AppTest verifies figures and accessible node/edge controls.

The report fixture includes a hand-authored fictional claim and citation to exercise
those display fields. It remains SYNTHETIC_UI_FIXTURE and never enters real mode.
No human usability, scientific readiness, real graph or real timeline claim follows.
