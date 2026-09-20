# Phase20P investigator platform engineering handoff

## 1. Decision

RUNTIME_DEPENDENCY_BLOCKED. No ready-path designation is assigned: Streamlit and Plotly are
absent, the brief specifies zero downloads, and download approval has not been received.
The package/provenance boundary works, so DASHBOARD-PATH-3 would falsely describe the issue.
DASHBOARD-PATH-1/2 require demonstrated UI execution; neither is claimed. This scope conflict
is recorded in the source audit. The implementation is reviewable but the phase is incomplete.

## 2. Phase16

PHASE16_HUMAN_JUDGMENTS_REQUIRED. Human relevance evaluation remains pending; no canonical
retriever exists. Annotation, adjudication and qrel files were not accessed. P103–P108 unchanged.

## 3. Phase17

GEN-PATH-3 / PROVIDER_RESOURCE_BLOCKED. Real reports: 0. The existing Qwen3-1.7B real-context
CUDA OOM remains the saved reason. No provider, model inference or generation is run by the dashboard.

## 4. Phase18

SAFETY-PATH-1 / EVALUATION_STACK_IMPLEMENTED_REAL_REPORTS_PENDING. Real report-quality metrics
remain unavailable. Mechanical source linkage is not semantic claim support.

## 5. Phase19 parent

18 packages, all schema/hash valid; six Ethereum, six Elliptic2 and six AMLSim.
All are PARTIAL_PROVIDER_BLOCKED; all real reports unavailable. The pinned replay manifest has
236 audit events, while the original batch manifest has 199. Prior integration timings
133.635017 seconds and 3.097183 seconds are not dashboard measurements. Packages are unchanged.

## 6. P138–P150 scope and status

Only these 13 ledger entries may change. Exact canonical titles and per-task evidence are in
`evaluation_registry/phase20_requirements.json`; status is linked to tests and capability limits.
Until actual Streamlit tests run, only requirements and tested local feedback persistence can
be marked complete. Graph, transaction, highlight, timeline, report and human-usability tasks
remain partial even after future successful runtime tests unless their evidence gaps close.

## 7. Architecture and repository tree

```text
configs/dashboard/phase20_provisional_v1.yaml
.streamlit/config.toml
dashboard/streamlit_app.py
src/cetra_aml/dashboard/
  contracts.py      immutable view contracts and investigator notices
  loader.py         pinned manifest/config/source registry; constrained reads
  view_models.py    deterministic approved projection and queue filters
  app.py            Streamlit navigation, overview and workflow controls
  panels.py         risk, explanation, evidence, history, report and graph panels
  visuals.py        bounded deterministic saved graph/event visualization
  fixtures.py       hand-authored fictional packages; no provider calls
  feedback.py       atomic append-only feedback and local review state
  export.py         redacted JSON and deterministic summary Markdown
  validation.py     artifact, engineering and scientific gates
src/cetra_aml/schemas/phase20_*.schema.json
scripts/run_phase20_dashboard.py
scripts/validate_phase20.py
scripts/report_phase20.py
tests/test_phase20.py
tests/test_phase20_app.py
evaluation_registry/phase20_*.{json,yaml}
evaluation_registry/research_claims_phase20.yaml
```

## 8. Case queue

18 real valid cases. Filters: dataset, pseudonymous ID, governance, pipeline status, supported
capability and local workflow state. Previous/next and selection persist in session state.
Default sorting is dataset then case ID. No global probability ranking is offered.

## 9. Graph viewer

Real supported graph payloads: 0. All real graphs show unavailable. A separate fictional
three-node/two-edge fixture exercises a saved topology contract. Pan/zoom/hover, node/edge
selectors, one-hop inspection and Plotly fit/reset controls are implemented but not runtime-
verified without Plotly/Streamlit. Circular layout is deterministic and visualization-only.

## 10. Wallet/transaction explorer

Real event-detail cases: 0. Structural summaries are shown where saved. No raw dataset is opened
to fill missing data. Fictional events are separate and visibly marked.

## 11. Highlighting

Only saved fictional motif footprint edge IDs are supported by the current graph fixture.
Real AMLSim motif names/hashes are displayed as synthetic structural diagnostics, not invented
paths. No new suspicious-path algorithm or intrinsic mask is created.

## 12. Timeline

Real individual-event cases: 0. AMLSim source-unit spans remain summaries, not invented time
series. Fictional discrete events use SIMULATION STEP. No calendar conversion or interpolation.

## 13. Risk/confidence

Saved prediction/governance are available for six Ethereum and six Elliptic2 cases. AMLSim
prediction/confidence are unavailable, never zero. Base score, calibrated probability,
confidence, entropy, threshold/budget states, governance tier and abstention are separate.
Calibration method remains UNAVAILABLE_IN_PACKAGE when not persisted; IDs remain visible.
Abstention requires human review. Scores are not guilt probabilities or comparable across tasks.

## 14. Explanation

Ethereum: saved anonymous TreeSHAP contributions and provenance; semantics unverified.
Elliptic2: saved component counts and anonymous-field limitation; graph explanation unavailable.
AMLSim: saved structural summary and synthetic motifs; motifs are not proof.
All intrinsic masks remain unavailable. P052–P059 are unchanged.

## 15. Retrieved evidence and citations

Saved passages preserve route order, authority, jurisdiction, publication date, currentness,
procedural status, pages and source hashes. The checksum-bound source registry supplies titles
and rights metadata. Context-local evidence IDs are retained where packed. Unpacked passages
are marked explicitly. Rank is in technical provenance, not a truth score. Text is literal;
no external fetch, remote rendering or sanctions matching occurs.

## 16. Historical cases

Saved HISTORICAL_CASE candidates are shown with procedural status and an explicit statement
that they are potential context, not established matches. No human-validated similarity claim.

## 17. Report review

Real report count: 0. The report panel explains the provider block and N/A safety evaluation.
A hand-authored fictional Phase17-schema/hash-valid report tests future structured rendering.
It is never mixed into the real selector. No real report or safety outcome is fabricated.

## 18. Feedback

Local feedback types are USEFUL, UNCLEAR, MISSING_CONTEXT, VISUALIZATION_ISSUE, EVIDENCE_ISSUE
and OTHER. Optional pseudonym only. Unique schema-valid events are flushed and atomically
published; failed publication preserves existing events. Restart resumes review state.
Ignored fixture and real stores remain separate from packages, training and Phase16 labels.

## 19. Export

JSON exports an approved redacted projection, explicitly not the original Phase19 file.
Markdown formats the same saved fields. Both retain package identity/hash, integration status,
dataset, target, available model/calibration IDs, retrieval snapshot and export time.
The original hash is provenance, not a hash of the redacted export. Every export includes the
prototype/legal/human-review notices and explicit report absence. No LLM prose is produced.

## 20. Streamlit and launch

Optional dependencies are declared in `pyproject.toml`. No download or environment mutation
has occurred. CUDA/Torch are untouched. The launcher binds 127.0.0.1 and disables telemetry.
No indefinite server is left running. Actual UI rendering remains blocked by missing extras.

```powershell
.\.venv\Scripts\python.exe scripts/run_phase20_dashboard.py --real-local --validate
.\.venv\Scripts\python.exe scripts/run_phase20_dashboard.py --fixture --validate
# After dashboard dependencies are available:
.\.venv\Scripts\python.exe scripts/run_phase20_dashboard.py --real-local
.\.venv\Scripts\python.exe scripts/run_phase20_dashboard.py --fixture
.\.venv\Scripts\python.exe scripts/run_phase20_dashboard.py --fixture --smoke
```

## 21. Automated workflow testing

Contract tests exercise real loading, filtering, integrity, unavailable states, label/path
firewalls, source metadata, report validation, exports and feedback. Actual Streamlit AppTest
tests traverse each panel for all three lanes, navigate, export and submit workflow feedback;
they are explicit skips until optional dependencies exist. A recorder test is not a browser test.
Exact command receipts, exit codes and outputs are in `evaluation_registry/phase20_verification.json`.

## 22. Human usability

Participants: 0. NOT_ASSESSED. Protocol prepared in `docs/phase20_usability_protocol.md`.
No claim of investigator usability, reduced time, trust, effectiveness or certification.

## 23. Performance

`evaluation_registry/phase20_performance.json` records measured package loading, view-model
creation, one-case data projection and JSON/Markdown export. Missing graph rendering/startup
measurements are null with a reason, never zero. These are one-run CPU engineering measurements,
not real-time AML or scientific throughput results. The profile run validates against the
repository experiment-result schema and records environment, commit, config and resource scope.

## 24. Privacy and firewall

Dashboard model calls: 0. External network calls: 0. Scientific data modifications: 0.
Phase16 labels accessed: false. Predictive ground truth displayed: false.
No raw-dataset fallback. Read guards and network-blocking contract tests enforce the boundary.
Actual browser networking has not been audited while the runtime is unavailable.

## 25. Research hypotheses

`phase20_hypotheses.yaml` separates implementation support, blocked UI validation and unassessed
human experience. No scientific evaluation hypothesis is claimed proved.

## 26. Claims

`research_claims_phase20.yaml` contains engineering claims only. No production readiness,
regulatory compliance, investigator effectiveness or real-world crime detection claim.

## 27. Limitations and unresolved source issues

Phase16 pending; retrieval provisional; real generation blocked; real Phase18 quality absent;
real graphs/transaction details/event timelines absent; intrinsic masks absent; AMLSim synthetic;
human usability unassessed; optional runtime dependencies missing. Source currentness and
licensing caveats remain visible. No earlier source conflict is silently reconciled.

## 28. Ledger and datasets

P001–P200 are preserved exactly once. No task outside P138–P150 changes relative to the captured
starting ledger. Registered dataset roles remain unchanged; displayed lanes are Ethereum,
Elliptic2 and AMLSim. The master Markdown plan is regenerated from YAML, never edited manually.
Exact final status counts are appended with verification results below.

## 29. Phase21 readiness

DASHBOARD_ENGINEERING_READY = false while actual UI execution is blocked.
SCIENTIFIC_EVALUATION_READY = false. P151+ and all Phase21 work are untouched.
The scientific validator must fail with SCIENTIFIC_DASHBOARD_VALIDATION_PENDING.

## 30. Verification and clean-clone reproduction

Use Python 3.11 and the existing project dev environment. Offline fixture tests require no
local scientific data; real tests require the user's lawfully held frozen packages, which are
not committed. A clean clone cannot reproduce real-case evidence without those inputs.
No dependencies are downloaded automatically. If approved separately, install optional
dashboard extras in an isolated environment before runtime checks.

```powershell
python -m pytest tests/test_phase20.py tests/test_phase20_app.py -q
python scripts/run_phase20_dashboard.py --fixture --validate
python scripts/validate_phase20.py
python scripts/validate_phase20.py --real-local
python scripts/validate_phase20.py --require-engineering-ready
python scripts/validate_phase20.py --require-scientific-ready
```

The last gate must fail for current upstream scientific blockers. The engineering gate must
also fail until actual UI tests pass. FULL_SUITE_NOT_RERUN_PARALLEL_ENGINEERING: no shared
scientific implementation was materially changed; targeted Phase17–19 tests and CPU smoke
are used per the Phase20P brief. Phase1 itself remains contracts-only: it implemented no real
data integration, training, retrieval index, generated report or dashboard.

## 31. Authoritative artifacts and changed files

The config, source modules, schemas, thin entrypoint, launcher, validator, report script,
requirements/contract/usability documents, Phase20 registries and tests are new or updated.
Integration edits are confined to optional dashboard dependencies, ignore rules, Make targets,
README navigation, the authorized ledger entries, generated plan and source-audit observations.
Existing scientific implementation and Phase19 packages remain unchanged.

## 32. Worktree

Work is intentionally uncommitted. Substantial pre-existing Phase11–19 changes were present
before this task and have been preserved. No commit, reset, cleanup or deployment was performed.

## Final recorded results

Phase20 contract tests: **25 passed, 2 skipped** (actual UI tests require missing Plotly/Streamlit).
Targeted Phase17/18/19 and CPU smoke: **112 passed**.
Final format check: **17 files formatted**. Ruff lint: **passed**. Strict mypy: **11 source files passed**.
All three registry validators, generated-plan check, Phase15/17/18/19 validators, and Phase20 default/real-local validation passed.
Engineering gate: **exit 1, missing Streamlit and Plotly**. Scientific gate: **exit 1, expected upstream blockers**.
Fixture UI smoke: **exit 2, Streamlit absent**. Full repository pytest: **NOT RUN**, per scoped Phase20P verification policy.
An intermediate Ruff import-order failure was fixed; the final receipt passes. No failed check is hidden in the command log.

| Task | Exact canonical title | Status |
|---|---|---|
| P138 | Investigator Dashboard Requirements | complete |
| P139 | Interactive Transaction-Graph Viewer | partial |
| P140 | Wallet and Transaction Explorer | partial |
| P141 | Suspicious Path and Subgraph Highlighting | partial |
| P142 | Temporal Fund-Flow Visualization | partial |
| P143 | Model Risk and Confidence Panel | partial |
| P144 | Explanation Panel | partial |
| P145 | Retrieved Evidence and Citation Panel | partial |
| P146 | Similar Historical-Case Panel | partial |
| P147 | Investigation Report Review and Export | partial |
| P148 | Analyst Feedback Capture | complete |
| P149 | Streamlit Dashboard Integration | partial |
| P150 | Dashboard Usability and Workflow Testing | partial |

Normalized P001–P200 ledger: **88 complete / 41 partial / 71 planned**.
Case-sensitive ledger: **88 complete / 37 partial / 4 PARTIAL / 71 planned**.
Registered datasets: **11 sources unchanged**; dashboard lanes: Ethereum, Elliptic2, AMLSim.

### Actual dashboard operation measurements

Recorded: 2026-09-16T03:06:53.648073+00:00. One sample per operation; CPU only.

| Operation | Seconds |
|---|---|
| all_18_package_loading_and_validation | 0.16830929997377098 |
| all_18_view_models | 0.21470379998208955 |
| single_case_view_data_only | 0.010602599999401718 |
| one_case_json_and_markdown_export | 0.006043999979738146 |
| fixture_graph_figure_setup | NOT_MEASURED / unavailable |
| streamlit_browser_startup | NOT_MEASURED / unavailable |
| case_switch_browser_render | NOT_MEASURED / unavailable |

### Commands actually run

Full outputs, durations, historical attempts and exit codes are in `evaluation_registry/phase20_verification.json`.
The latest result per exact command is summarized below. The Python interpreter was `D:\Capstone\.venv\Scripts\python.exe`.

| Command arguments | Exit |
|---|---|
| `-m ruff format --check src/cetra_aml/dashboard tests/test_phase20.py tests/test_phase20_app.py scripts/run_phase20_dashboard.py scripts/validate_phase20.py scripts/report_phase20.py dashboard/streamlit_app.py` | 0 |
| `-m ruff check src/cetra_aml/dashboard tests/test_phase20.py tests/test_phase20_app.py scripts/run_phase20_dashboard.py scripts/validate_phase20.py scripts/report_phase20.py dashboard/streamlit_app.py` | 0 |
| `-m mypy src/cetra_aml/dashboard` | 0 |
| `-m pytest tests/test_phase20.py tests/test_phase20_app.py -q` | 0 |
| `-m pytest tests/test_phase19.py tests/test_phase17.py tests/test_phase18.py tests/test_phase18_evaluation.py tests/test_phase18_integration.py tests/test_phase18_safety.py tests/test_smoke_graph.py -q` | 0 |
| `scripts/run_phase20_dashboard.py --real-local --validate` | 0 |
| `scripts/run_phase20_dashboard.py --fixture --validate` | 0 |
| `scripts/run_phase20_dashboard.py --fixture --smoke` | 2 |
| `scripts/validate_master_plan.py` | 0 |
| `scripts/render_master_plan.py --check` | 0 |
| `scripts/validate_dataset_registry.py` | 0 |
| `scripts/validate_evidence_matrix.py` | 0 |
| `scripts/validate_phase15.py` | 0 |
| `scripts/validate_phase17.py` | 0 |
| `scripts/validate_phase18.py` | 0 |
| `scripts/validate_phase19.py` | 0 |
| `scripts/validate_phase20.py` | 0 |
| `scripts/validate_phase20.py --real-local` | 0 |
| `scripts/validate_phase20.py --require-engineering-ready` | 1 |
| `scripts/validate_phase20.py --require-scientific-ready` | 1 |
| `git diff --check` | 0 |
| `scripts/report_phase20.py` | 0 |
| `scripts/render_master_plan.py` | 0 |
