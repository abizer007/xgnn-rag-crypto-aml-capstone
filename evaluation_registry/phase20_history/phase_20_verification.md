# Phase20 verification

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
