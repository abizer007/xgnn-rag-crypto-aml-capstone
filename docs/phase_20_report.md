# Phase20R dashboard runtime closure

DASHBOARD-PATH-1 — PROVISIONAL_INVESTIGATOR_DASHBOARD_READY

Runtime checks began on 2026-09-16; final closure continued on 2026-09-20. This is an engineering closure, not a new scientific phase.

## 1. Decision

PHASE20_ENGINEERING_CLOSED. DASHBOARD_ENGINEERING_READY = true; SCIENTIFIC_EVALUATION_READY = false. Original RUNTIME_DEPENDENCY_BLOCKED evidence is preserved under `evaluation_registry/phase20_history/`; failed and skipped command receipts remain in `phase20_verification.json`.

## 2. Dependency environment

`D:\Capstone\.venv-dashboard`; Python 3.12.14; Streamlit 1.64.0; Plotly 6.9.0; Pandas 3.0.5. `py -3.11 --version` could not run because the launcher was unavailable; no Python 3.11 verification is claimed.

Installation was explicitly user-authorized on 2026-09-16 for the declared dev/dashboard extras only. No optional scientific extras were installed. No Torch is present in the dashboard environment. The `nodeenv` Python package is a transitive dependency of the already-declared pre-commit dev extra; no Node runtime/npm package was installed. Pyproject version bounds remain unchanged.

```powershell
.\.venv-dashboard\Scripts\python.exe -m pip install -e ".[dev,dashboard]" --report tmp/phase20r/install_report.json
```

Installation completed: 2026-09-16T03:19:48+00:00. Full package versions and installation log: `evaluation_registry/phase20_dashboard_environment.json`.

## 3. Original scientific environment

No packages were installed into or removed from `.venv`; Torch, Transformers and CUDA were not upgraded. Before/after installed-package inventories match. Scientific CPU smoke: 3 passed. Targeted Phase19/20 scientific-environment tests are recorded separately; no expensive scientific experiment ran.

## 4. UI tests

Final dashboard suite: 30 passed, 0 failed, 0 skipped (27 contracts, 2 full Streamlit AppTest workflows, 1 Plotly fixture test). Strict mypy: 12 source files passed; Ruff format: 18 files; Ruff lint passed. Earlier failures exposed a Windows localhost socket guard issue, assertions over truncated table representations, and an empty report fixture. Their receipts remain preserved. Queue confidence/abstention columns now use explicit text to avoid mixed Arrow types; feature-semantics warning uses the explicit SEMANTICS_UNVERIFIED label.

## 5–6. Streamlit server runtime

| Mode | Valid packages | Startup to HTTP health (seconds) | Probe | Shutdown |
|---|---:|---:|---|---|
| --fixture | 3 | 8.630030500004068 | HTTP 200 / ok | TERMINATED_AND_REAPED |
| --real-local | 18 | 1.1497453000047244 | HTTP 200 / ok | TERMINATED_AND_REAPED |

Both servers bound only 127.0.0.1:8501. No server remains running. The parent shutdown pipe signals the actual interpreter behind the Windows venv launcher. HTTP health probes prove serving/startup only; the separate AppTest runs prove application rendering.

## 7. Ethereum runtime

Real saved prediction, governance, confidence, TreeSHAP, SEMANTICS_UNVERIFIED notice, retrieved evidence, historical candidates, graph-unavailable and report-blocked panels rendered. No ground truth was displayed.

## 8. Elliptic2 runtime

Component/subgraph target, saved prediction/governance, structural counts, anonymous-feature limitations, graph explanation unavailable, evidence and blocked report rendered. No topology reconstruction.

## 9. AMLSim runtime

SYNTHETIC CASE banner, structural summary, motifs and motif-not-proof notice rendered. Prediction and confidence remain unavailable, never zero. Evidence and blocked report rendered.

## 10. Graph fixture

FIXTURE_ONLY_GRAPH_RUNTIME. Real Plotly figure construction and Streamlit chart serialization passed: 3 nodes, 2 edges, deterministic layout, hover payload, legend, selected node/edge and motif highlighting, one-hop selection. Native fit/reset toolbar is configured; mouse hover/pan/zoom/reset are not independently browser-automated. Real supported graph payloads remain 0.

## 11. Timeline fixture

FIXTURE_ONLY_TIMELINE_RUNTIME. Discrete fictional events rendered with SIMULATION STEP, not calendar time. Real event-level timelines remain 0.

## 12. Report fixture

SYNTHETIC_UI_FIXTURE only: report sections, fictional claim ID, E1 citation, uncertainty, non-conclusion notice and fictional safety status rendered. The formerly empty fixture claim/citation lists were populated with hand-authored fictional content to exercise the requested path. All 18 real packages still show REPORT UNAVAILABLE / LOCAL GENERATION PROVIDER RESOURCE BLOCKED; saved safety remains NOT_APPLICABLE_NO_REPORT (shown as N/A — NO REPORT). Fixtures never enter the real selector.

## 13. Feedback

Actual AppTest submission persisted schema-valid local workflow feedback in temporary test stores. Repeated submission preserves prior bytes; contract tests verify atomic append-only publication and failed-publication recovery. Package bytes are unchanged. Ignored production stores remain separate; no real user feedback was removed. Workflow feedback never becomes a scientific label.

## 14. Export

Actual UI prepares schema-valid redacted JSON and Markdown and exposes both download controls. Assertions check package hash, legal/human-review notices, real report absence, and absence of ground truth, qrels, API keys and environment-variable fields. Native browser download clicks were not automated.

## 15. Network

Package-install network: used under the explicit amendment. Runtime scientific network: 0 observed remote attempts in AppTest and the bounded server smoke. Remote connections/DNS are rejected by the test guard; the launcher installs a process-lifetime socket audit guard. Telemetry remains disabled in `.streamlit/config.toml` and CLI flags. Browser-side network traffic was not captured; no browser network audit is claimed. No model, data, source, API, LLM or retrieval downloads/calls occurred.

## 16. Performance

Original Phase20 measurements are preserved unchanged; new runtime measurements are separate, one-sample CPU engineering timings. They are not real-time AML results.

| Operation | Seconds |
|---|---:|
| Original: all_18_package_loading_and_validation | 0.16830929997377098 |
| Original: all_18_view_models | 0.21470379998208955 |
| Original: single_case_view_data_only | 0.010602599999401718 |
| Original: one_case_json_and_markdown_export | 0.006043999979738146 |
| Original: fixture_graph_figure_setup | NOT_MEASURED |
| Original: streamlit_browser_startup | NOT_MEASURED |
| Original: case_switch_browser_render | NOT_MEASURED |
| Phase20R: fixture_graph_figure_construction_seconds | 0.0976336999999603 |
| Phase20R: fixture_server_startup_seconds | 8.630030500004068 |
| Phase20R: real_local_server_startup_seconds | 1.1497453000047244 |
| Phase20R: single_case_browser_render_seconds | NOT_MEASURED |

Startup measures process creation through successful health probe, not browser render. Case-switch/browser render latency is not measured. The graph profiling run records the Windows process-lifetime peak working set, not peaks of the separately launched servers. `phase20_runtime_run.json` validates against the experiment-result schema; earlier failed profiling attempts are disclosed in verification.

## 17. P138–P150 exact statuses

| Task | Status | Rationale |
|---|---|---|
| P138 — Investigator Dashboard Requirements | complete | Versioned requirements and runtime amendment linked to evidence; retained complete. |
| P139 — Interactive Transaction-Graph Viewer | partial | UI_RUNTIME_VERIFIED_FIXTURE; REAL_CASE_GRAPH_EVIDENCE_UNAVAILABLE (0 real graphs). |
| P140 — Wallet and Transaction Explorer | partial | Fixture transaction UI works; zero real transaction-detail cases; retained partial. |
| P141 — Suspicious Path and Subgraph Highlighting | partial | Fixture saved edge and motif highlighting works; no real path payload; retained partial. |
| P142 — Temporal Fund-Flow Visualization | partial | FIXTURE_ONLY_TIMELINE_RUNTIME; zero real event-level timelines; retained partial. |
| P143 — Model Risk and Confidence Panel | complete | Real Ethereum/Elliptic2 risk and governance rendered; AMLSim unavailable handled explicitly; engineering acceptance met. |
| P144 — Explanation Panel | complete | Real saved TreeSHAP, anonymous structure and synthetic motifs rendered; unavailable intrinsic/graph masks explicit; capability-aware engineering acceptance met. |
| P145 — Retrieved Evidence and Citation Panel | complete | Saved real evidence and source provenance rendered; semantic support still unassessed; display engineering acceptance met. |
| P146 — Similar Historical-Case Panel | complete | Real saved historical candidates rendered as candidate context, never validated similarity; display engineering acceptance met. |
| P147 — Investigation Report Review and Export | partial | Real reports remain 0; exports and fictional report runtime pass; retained partial. |
| P148 — Analyst Feedback Capture | complete | Schema-valid append-only atomic workflow feedback and runtime persistence tested; retained complete. |
| P149 — Streamlit Dashboard Integration | complete | Isolated dependencies, AppTest in three lanes, fixture and real-local HTTP smoke passed; engineering acceptance met. |
| P150 — Dashboard Usability and Workflow Testing | partial | AUTOMATED_WORKFLOW_RUNTIME_VALIDATED; HUMAN_USABILITY_NOT_ASSESSED; participants 0; retained partial. |

The authoritative YAML deliverables require reproducible, versioned, reviewed artifact evidence and truthful claims. These are engineering completions under the explicit runtime amendment; canonical sequential scientific dependencies remain unchanged, as recorded in source audit SRC-PHASE20R-RUNTIME-AMENDMENT.

## 18–19. Readiness

DASHBOARD_ENGINEERING_READY: true. SCIENTIFIC_EVALUATION_READY: false. `--require-engineering-ready` exits 0; `--require-scientific-ready` exits 1 with SCIENTIFIC_DASHBOARD_VALIDATION_PENDING.

## 20. Ledger and datasets

P001–P200 occur exactly once: 93 complete / 36 partial / 71 planned. Case-sensitive counts: 93 complete / 32 partial / 4 PARTIAL / 71 planned. All tasks outside P138–P150 match the captured Phase20 ledger baseline. All 11 registered dataset sources retain their existing roles; dashboard lanes remain Ethereum, Elliptic2 and AMLSim (six frozen real packages each).

## 21. Phase21 boundary and unresolved issues

PHASE20_ENGINEERING_CLOSED; PHASE21_SCIENTIFIC_DEPENDENCIES_STILL_INCLUDE_PHASE16-18. No P151–P168 or other Phase21 work ran. Phase16 human evaluation and final retriever selection remain incomplete; Phase17 provider resource/OOM block remains; Phase18 real-report evaluation remains absent; Phase19 scientific gate remains pending. Existing source/licensing/currentness caveats remain visible. No scientific source conflict was silently reconciled. Human participants remain 0.

## 22. Verification and reproduction

Exact command strings, exits, durations and complete outputs (including original missing dependencies, intermediate failed tests and final passes) are in `evaluation_registry/phase20_verification.json`. A compact receipt table is in `docs/phase_20_verification.md`. FULL_SUITE_NOT_RERUN_RUNTIME_CLOSURE: only isolated optional dependencies, dashboard implementation/tests, schemas and evidence changed; no shared scientific module was materially changed. The explicit Phase20R targeted-suite policy was followed.

Clean-clone fixture reproduction (use a locally available supported Python; package installation requires the stated authorization):

```powershell
python -m venv .venv-dashboard
.\.venv-dashboard\Scripts\python.exe -m pip install -e ".[dev,dashboard]"
.\.venv-dashboard\Scripts\python.exe -m pytest tests/test_phase20.py tests/test_phase20_app.py -q
.\.venv-dashboard\Scripts\python.exe scripts/run_phase20_dashboard.py --fixture --validate
.\.venv-dashboard\Scripts\python.exe scripts/run_phase20_dashboard.py --fixture --smoke
```

Exact resolved versions are recorded in the environment manifest; unpinned installation may resolve newer compatible versions. Real-local reproduction additionally requires the lawful frozen Phase19 packages and pinned local sources; these are not committed. Clean-clone tests explicitly skip real-package checks if those private inputs are absent. For the validated local checkout, use `--real-local --validate`, `--real-local --smoke`, and the three Phase20 validator gates. Scientific checks use `.venv`, not `.venv-dashboard`. Phase1 itself remains contracts-only: no real data integration, training, retrieval index, generated report or dashboard was implemented by Phase1.

## 23. Updated authoritative artifacts and repository tree

```text
src/cetra_aml/dashboard/
  app.py, panels.py, fixtures.py, validation.py   runtime compatibility and validation
  runtime.py                                   loopback network/server boundary
src/cetra_aml/schemas/
  phase20_environment.schema.json
  phase20_firewall.schema.json
scripts/run_phase20_dashboard.py
tests/test_phase20.py
tests/test_phase20_app.py
tests/fixtures/phase20/{ethereum,elliptic2,amlsim}.json
evaluation_registry/
  phase20_dashboard_environment.json
  phase20_evidence.json, phase20_requirements.json
  phase20_performance.json, phase20_usability.json, phase20_verification.json
  phase20_runtime_run.json
  phase20_firewall.yaml, phase20_hypotheses.yaml, research_claims_phase20.yaml
  phase20_history/                              preserved prior artifacts/reports
docs/
  investigator_dashboard_contract.md, investigator_dashboard_requirements.md
  phase_20_report.md, phase_20_verification.md, master_execution_plan.md
planning/master_work_breakdown.yaml
research_registry/source_audit.yaml
```

`.gitignore`, `.streamlit/config.toml`, pyproject extras and scientific source modules required no change during Phase20R. `tmp/phase20r/` contains ignored orchestration and raw temporary outputs; `.venv-dashboard/` is ignored. The master plan was regenerated from YAML, never hand-edited.

## 24. Worktree

All work remains unstaged and uncommitted. Existing dirty work is preserved. No reset, clean, restore, staging, commit or push occurred. No package, annotation file or real feedback was deleted.
