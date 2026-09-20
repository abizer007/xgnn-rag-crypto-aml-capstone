# Phase20R verification receipts

Original Phase20 verification remains in `evaluation_registry/phase20_history/phase_20_verification.md`. Full historical and current outputs remain in `evaluation_registry/phase20_verification.json`.

The expected scientific-readiness exit 1 is a successful negative gate, not an engineering failure. Earlier AppTest and profiling failures were corrected; no failed receipt was removed. The first temporary profiling attempt also rejected null peak RAM under the existing experiment schema; the final run measures actual Windows peak working set.

| Command actually run | Exit | Seconds |
|---|---:|---:|
| `.venv/Scripts/python.exe -m pytest tests/test_phase19.py tests/test_phase20.py tests/test_smoke_graph.py -q` | 0 | 30.209783600002993 |
| `.venv/Scripts/python.exe scripts/validate_master_plan.py` | 0 | 1.585841799969785 |
| `.venv/Scripts/python.exe scripts/validate_dataset_registry.py` | 0 | 0.46028180001303554 |
| `.venv/Scripts/python.exe scripts/validate_evidence_matrix.py` | 0 | 0.3483187000383623 |
| `.venv/Scripts/python.exe scripts/validate_phase19.py` | 0 | 5.882640399970114 |
| `.venv-dashboard/Scripts/python.exe -c import platform, streamlit, plotly, pandas, cetra_aml.dashboard; print(platform.python_version(), streamlit.__version__, plotly.__version__, pandas.__version__)` | 0 | 5.263338899996597 |
| `.venv-dashboard/Scripts/python.exe -m pytest tests/test_phase20.py -q` | 0 | 5.331439100031275 |
| `.venv-dashboard/Scripts/python.exe -m pytest tests/test_phase20_app.py -q --junitxml=tmp/phase20r/app.xml` | 1 | 4.199177399976179 |
| `.venv-dashboard/Scripts/python.exe -m pytest tests/test_phase20_app.py -q --junitxml=tmp/phase20r/app.xml` | 1 | 7.9057125999825075 |
| `.venv-dashboard/Scripts/python.exe -m pytest tests/test_phase20_app.py -q --junitxml=tmp/phase20r/app.xml` | 1 | 7.095316499995533 |
| `.venv-dashboard/Scripts/python.exe -m pytest tests/test_phase20_app.py -q --tb=short --junitxml=tmp/phase20r/app.xml` | 1 | 32.459991300012916 |
| `.venv-dashboard/Scripts/python.exe -m pytest tests/test_phase20.py tests/test_phase20_app.py -q --tb=short --junitxml=tmp/phase20r/app.xml` | 0 | 48.48203279997688 |
| `.venv-dashboard/Scripts/python.exe scripts/run_phase20_dashboard.py --fixture --validate` | 0 | 1.4971503000124358 |
| `.venv-dashboard/Scripts/python.exe scripts/run_phase20_dashboard.py --real-local --validate` | 0 | 0.811764599988237 |
| `.venv-dashboard/Scripts/python.exe scripts/run_phase20_dashboard.py --fixture --smoke` | 0 | 8.907844199973624 |
| `.venv-dashboard/Scripts/python.exe scripts/run_phase20_dashboard.py --real-local --smoke` | 0 | 3.655197199957911 |
| `.venv-dashboard/Scripts/python.exe -m ruff format --check src/cetra_aml/dashboard tests/test_phase20.py tests/test_phase20_app.py scripts/run_phase20_dashboard.py scripts/validate_phase20.py scripts/report_phase20.py dashboard/streamlit_app.py` | 0 | 1.111080599999923 |
| `.venv-dashboard/Scripts/python.exe -m ruff check src/cetra_aml/dashboard tests/test_phase20.py tests/test_phase20_app.py scripts/run_phase20_dashboard.py scripts/validate_phase20.py scripts/report_phase20.py dashboard/streamlit_app.py` | 0 | 0.7419701999999688 |
| `.venv-dashboard/Scripts/python.exe -m mypy src/cetra_aml/dashboard` | 0 | 5.749355600000172 |
| `.venv-dashboard/Scripts/python.exe -m pytest tests/test_phase20.py tests/test_phase20_app.py -q --junitxml=tmp/phase20r/final.xml` | 0 | 106.5137274000001 |
| `.venv/Scripts/python.exe scripts/render_master_plan.py` | 0 | 0.5459402999999838 |
| `.venv-dashboard/Scripts/python.exe scripts/validate_phase20.py --real-local` | 0 | 0.9877667000000656 |
| `.venv-dashboard/Scripts/python.exe scripts/validate_phase20.py --require-engineering-ready` | 0 | 0.9559398999999758 |
| `.venv-dashboard/Scripts/python.exe scripts/validate_phase20.py --require-scientific-ready` | 1 | 0.5836715000000368 |
| `.venv-dashboard/Scripts/python.exe tmp/phase20r/finalize.py` | 1 | 0.7430405000000064 |
| `.venv-dashboard/Scripts/python.exe tmp/phase20r/finalize.py` | 0 | 1.1082042000000456 |
| `.venv/Scripts/python.exe scripts/validate_master_plan.py` | 0 | 0.5157919000000675 |
| `.venv/Scripts/python.exe scripts/render_master_plan.py --check` | 0 | 0.39619119999997565 |
| `.venv/Scripts/python.exe scripts/validate_evidence_matrix.py` | 0 | 0.1814084999998613 |
| `.venv/Scripts/python.exe -m pytest tests/test_smoke_graph.py -q` | 0 | 3.877713999999969 |
| `.venv/Scripts/python.exe -m pytest tests/test_phase19.py tests/test_phase20.py -q` | 0 | 7.405799200000047 |
| `.venv-dashboard/Scripts/python.exe scripts/validate_phase20.py --real-local` | 0 | 2.7544310999999198 |
| `.venv-dashboard/Scripts/python.exe scripts/validate_phase20.py --require-engineering-ready` | 0 | 0.9034120000001167 |
| `.venv-dashboard/Scripts/python.exe scripts/validate_phase20.py --require-scientific-ready` | 1 | 0.5270998000000873 |
| `.venv-dashboard/Scripts/python.exe tmp/phase20r/environment.py` | 0 | 4.831589399999984 |
| `.venv/Scripts/python.exe scripts/validate_dataset_registry.py` | 0 | 0.2550134999999045 |
| `.venv/Scripts/python.exe scripts/validate_phase19.py` | 0 | 1.7142099000000144 |
| `git diff --check` | 0 | 0.10548659999994925 |
| `.venv-dashboard/Scripts/python.exe tmp/phase20r/final_state.py` | 0 | 0.17595180000012078 |

FULL_SUITE_NOT_RERUN_RUNTIME_CLOSURE. Targeted Phase19/20 contracts and CPU smoke only; no shared scientific dependency mutation. Runtime network assertions exclude loopback. Native browser chart interactions and browser-network capture were not run.

Generated from receipts at 2026-09-20T04:45:49.104472+00:00.
