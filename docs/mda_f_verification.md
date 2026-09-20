# MDA-F verification and reproduction

Commands below were run from `D:\Capstone` using `.\.venv\Scripts\python.exe` (abbreviated
as PYTHON below). Local runtime: Python 3.12.13; clean-clone baseline remains Python 3.11.

## Research execution

| Command | Observed result |
| --- | --- |
| `nvidia-smi` | RTX 4050 Laptop GPU; driver 592.82; 6141 MiB GPU memory |
| `PYTHON scripts/run_mda_f.py audit-representation` | Passed after repairing a dead-ReLU diagnostic fixture; no experiment or test data involved in that repair |
| `PYTHON scripts/run_mda_f.py audit-provenance` | Passed with unresolved native semantics; 551 model-input fields audited; eight diagnostic views including reused all-feature evidence |
| `PYTHON scripts/run_mda_f.py edge-isolation` | Three CUDA node-only runs; reused three MDA-E node+edge trials; relative materiality gate failed |
| `PYTHON scripts/run_mda_f.py freeze` | Tests and real-local development validator passed; saved checkpoint validation parity passed; F0/F1 frozen at 2026-09-05T04:34:47.527686+00:00 |
| `PYTHON scripts/run_mda_f.py test` | Exactly two canonical evaluations; F0 AP 0.4906545392062183; F1 AP 0.7684957597248665 |
| `PYTHON scripts/report_mda_f.py` | Rendered research handoff from saved evidence |
| `PYTHON scripts/register_mda_f_experiments.py` | 12 experiment records validated against experiment_result schema; no rerun |

The earlier audit implementation assumed 552 retained HGB columns; it was corrected to
the saved processor's 551 retained columns before concentration analysis and test access.
No architecture, scientific hyperparameter, split, or test-selected feature changed.

## Verification commands

| Command | Result |
| --- | --- |
| `PYTHON -m ruff format --check src tests scripts` | PASS; 147 files already formatted in the final formatting check |
| `PYTHON -m ruff check src tests scripts` | PASS |
| `PYTHON -m mypy src` | PASS; 79 source files |
| `PYTHON -m pytest` | Initial complete run: 279 passed, 4 warnings, 129.41 seconds; final run recorded below |
| `PYTHON -m pytest tests/test_mda_f.py -q` | 12 passed before freeze, including CPU/CUDA selected-model checks |
| `PYTHON -m pytest tests/test_mda_f.py tests/test_smoke_graph.py -q` | 8 passed at the earlier five-test MDA-F checkpoint; full-suite CPU smoke also passed |
| `PYTHON scripts/validate_master_plan.py` | PASS; P001-P200 exactly once, 24 phases |
| `PYTHON scripts/render_master_plan.py --check` | PASS; generated Markdown matches YAML |
| `PYTHON scripts/validate_dataset_registry.py` | PASS; 11 sources |
| `PYTHON scripts/validate_evidence_matrix.py` | PASS, including the MDA-F source-interpretation disclosure |
| `PYTHON scripts/validate_phase3.py` | PASS |
| `PYTHON scripts/validate_phase4.py` | PASS |
| `PYTHON scripts/validate_phase5.py` | PASS |
| `PYTHON scripts/validate_phase6.py` | PASS |
| `PYTHON scripts/validate_phase7.py` | PASS |
| `PYTHON scripts/validate_phase8.py` | PASS |
| `PYTHON scripts/validate_multi_dataset_activation_a.py` | PASS |
| `PYTHON scripts/validate_multi_dataset_activation_b.py` | PASS |
| `PYTHON scripts/validate_multi_dataset_activation_c.py` | PASS |
| `PYTHON scripts/validate_multi_dataset_activation_d.py` | PASS |
| `PYTHON scripts/validate_phase9a.py` | PASS |
| `PYTHON scripts/validate_mda_e.py` | PASS |
| `PYTHON scripts/validate_mda_e.py --real-local` | PASS; index and packed lineage retained |
| `PYTHON scripts/validate_mda_f.py --pre-freeze --real-local` | PASS before freeze |
| `PYTHON scripts/validate_mda_f.py` | PASS after confirmation |
| `PYTHON scripts/validate_mda_f.py --real-local` | PASS; prediction/checkpoint checksums and historical MDA-E file hashes verified |
| `PYTHON scripts/benchmark_cuda_smoke.py` | PASS; CPU 0.1732525 s, GPU 0.0431920 s, 4.0112x engineering-fixture speedup; peak allocated 33.699 MiB, reserved 48 MiB |
| `git status`, `git status --short`, `git diff --stat`, `git diff --check` | Worktree audited; no staging/commit/push performed; diff-check returned zero with the Git warning below |

Warnings: joblib cannot obtain physical-core count and uses logical cores; PyTorch warns about
disabled nested tensors for historical transformer fixtures. Git emits a non-monotonic index
diagnostic for `.git/objects/pack/.tmp-27444-pack-40b117bcf065e8e838c4732c5bd71ece690fbce4.idx`,
plus an inaccessible global ignore path and CRLF notices. Git internals were not modified.
Formatting failures seen while editing were corrected before final verification.

Final full suite: **280 passed, 4 warnings in 37.96 seconds**, including 13 MDA-F tests.
The final lint check caught an extra blank line in the new test imports; it was removed and
lint rechecked. This was formatting only and did not alter test behavior.

## Reproduction boundaries

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,phase4,phase5,phase6,phase7,phase8,explainability]"
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts/validate_mda_f.py
```

The installation commands are clean-clone instructions, not commands run during this sprint.
The default validator uses versioned evidence and schemas; real-local mode additionally needs
lawfully obtained sources, split arrays, MDA-E cache and checkpoints, and CUDA. No clean-clone
installation was executed. Massive source indexes are not rebuilt by MDA-F commands.
If the packed cache is absent, current commands fail explicitly; recovery must use the existing
packed-only builder, never the background index builder. No cache recovery was needed here.

New files: MDA-F config; evaluation helper and schema; runner, validator, report and registration
scripts; tests; evidence/audit/firewall/eligibility registries; four research reports/contracts
and this verification log. Existing status surfaces, Makefile and source audit were updated.
Existing MDA-E files and unrelated Gephi work were preserved. Large model and probability
artifacts remain local/ignored; no raw IDs are exported in prediction files.

Registered datasets remain Elliptic, Elliptic++, Elliptic2, Ethereum Fraud, AMLSim, IBM AML,
AMLworld, IEEE-CIS, PaySim, YelpChi and Amazon Fraud. No dataset was added or removed.
Ledger remains 40 complete, 4 partial, 156 planned. No Phase 11 work was executed.
