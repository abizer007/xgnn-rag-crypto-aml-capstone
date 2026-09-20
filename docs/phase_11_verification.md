# Phase 11 verification and reproduction

All commands ran from D:\Capstone using `.\.venv\Scripts\python.exe` (Python 3.12.13). Clean-clone baseline remains Python 3.11.

## Final checks

| Command | Result |
| --- | --- |
| `python -m ruff format --check src tests scripts` | 151 files already formatted |
| `python -m ruff check src tests scripts` | All checks passed! |
| `python -m mypy src` | Success: no issues found in 81 source files |
| `python -m pytest tests/test_phase11.py tests/test_smoke_graph.py -q` | 19 passed in 1.80s |
| `git diff --check` | exit 0; LF/CRLF warnings only |
| `python -m pytest -q` | 296 passed, 4 warnings in 112.86s; driver wall 127.493s |
| `D:\Capstone\.venv\Scripts\python.exe scripts/validate_master_plan.py` | exit 0; Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve. |
| `D:\Capstone\.venv\Scripts\python.exe scripts/render_master_plan.py --check` | exit 0; Generated master documentation matches the YAML ledger. |
| `D:\Capstone\.venv\Scripts\python.exe scripts/validate_dataset_registry.py` | exit 0; Dataset registry valid: all 11 sources, access/licence states, dedicated adapters and cards are explicit; no acquisition is claimed. |
| `D:\Capstone\.venv\Scripts\python.exe scripts/validate_evidence_matrix.py` | exit 0; Evidence matrix valid: P1-P26 and S1 present; third-party PDF exclusion policy verified; local source and duplicate hashes verified where files are lawfully present. |
| `D:\Capstone\.venv\Scripts\python.exe scripts/validate_multi_dataset_activation_d.py` | exit 0; {;   "contracts": {;     "canonical_evidence_results": 8,;     "compute_runs": 11,;     "firewall_methods": 8,;     "graph_controls": 3,;     "required_artifacts": 15;   },;   "mode": "fixture/default",;   "sprint_id": "MULTI_DATASET_ACTIVATION_D",;   "status": "PASS"; } |
| `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase9a.py` | exit 0; Phase 9A valid: P046/P050 complete; 703 privacy-safe explanations; Phase 9 partial. |
| `D:\Capstone\.venv\Scripts\python.exe scripts/validate_mda_e.py` | exit 0; MDA-E validation passed |
| `D:\Capstone\.venv\Scripts\python.exe scripts/validate_mda_f.py` | exit 0; MDA-F complete validation passed |
| `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase11.py` | exit 0; Phase 11 validation PASS (tracked evidence/offline) |
| `scripts/validate_phase11.py` | exit 0; Phase 11 validation PASS (tracked evidence/offline) |
| `scripts/validate_phase11.py --real-local` | exit 0; Phase 11 validation PASS (real-local) |
| `scripts/render_master_plan.py --check` | exit 0; Generated master documentation matches the YAML ledger. |
| `scripts/validate_master_plan.py` | exit 0; Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve. |



## Run accounting

Two full-suite invocations were started. The first process/output became unavailable across user continuation and is not claimed as successful. One rerun saved a durable log and passed. Development targeted runs: 13 passed, then 16 passed; final recovery/governance plus CPU smoke tests: 19 passed. The final report metadata/count additions were followed by targeted tests, format/lint and strict mypy; no third full suite was needed.

Warnings: one Windows physical-core detection fallback and three PyTorch nested-tensor configuration warnings. No test failures in the retained full-suite run.

The first assessment attempt failed before reservation/transformation because YAML interpreted JSON scientific notation as text. Native JSON parsing fixed the check without changing protocol or frozen maps. Report syntax, schema syntax and Wilson floating-boundary verification issues were corrected during development.

Report rendering was run twice after finalization: byte-identical documents, policy/results/evidence and ledger; no refitting. Recovery and assessment stages reuse verified artifacts.

## Scientific boundaries

Base predictive model retraining: 0. New base-model test inference: 0. CUDA scientific runs: 0. Large-data rebuilds: 0. One CPU frozen Ethereum validation inference followed exact preprocessing checksum parity. Thirty tiny calibrator fits were replayed once to export omitted validation curve vectors, reproducing frozen selection; no selection changed.

## Repository tree and new artifacts

```text

src/cetra_aml/

  governance.py

  governance_reporting.py

  schemas/phase11_case.schema.json

  schemas/phase11_evidence.schema.json

scripts/validate_phase11.py

tests/test_phase11.py

evaluation_registry/

  ethereum_validation_prediction_recovery.yaml

  phase11_{artifact_audit,protocol,calibration_firewall,governance_policies,escalation_contract}.yaml

  phase11_{calibration_results,reliability,abstention,alert_capacity,validation_diagnostics,evidence,experiment_records,verification}.json

  phase11_hypotheses.yaml

  research_claims_phase11.yaml

docs/{phase_11_report,phase_11_verification,risk_governance_contract}.md

artifacts/phase11/  # ignored score/state/case files and execution logs

```

Changed current status pages, planning/master_work_breakdown.yaml, generated docs/master_execution_plan.md and research_registry/source_audit.yaml. Pre-existing dirty files were preserved; no staging or commit.

## Clean-clone commands (instructions, not executed here)

```powershell

python -m venv .venv

.\.venv\Scripts\python.exe -m pip install -e ".[dev,phase4,phase5,phase6,phase7,phase8,explainability]"

.\.venv\Scripts\python.exe -m pytest -q

.\.venv\Scripts\python.exe scripts/validate_phase11.py

```

Real-local reproduction additionally requires lawful checksum-matching prepared Ethereum data/splits/checkpoint and all registered saved score artifacts. Then run `python -m cetra_aml.governance recover`, `audit`, `calibrate`, `assess`, `report`, and `python scripts/validate_phase11.py --real-local`. No raw-source/cache rebuilding is authorized.

Not run: clean-clone installation, new predictive science, LLM/RAG, production validation or final Phase 21 bootstrap inference. Eleven registered datasets remain unchanged. Phase 1 itself implemented contracts only, with no real-data integration, training, retrieval index, generated investigation report or dashboard.
