# Phase 25D Completion Report

## Outcome

Phase 25D is **PARTIAL / SCIENTIFICALLY BLOCKED**, not complete. Overnight evidence, convergence comparison, bounded graph explanations, chronologically separated calibration, subgraph shortcut diagnostics, retrieval execution audit, preservation, and dashboard scientific-status integration are implemented. Human qrels, matched extended CETRA-RARE runs, and genuine generated reports remain unavailable.

## Acceptance gates

| Gate | Status |
|---|---|
| D-GATE-01 | PASS |
| D-GATE-02 | PASS |
| D-GATE-03 | PASS |
| D-GATE-04 | PASS_WITH_NO_EXTENDED_ABLATIONS |
| D-GATE-05 | BLOCKED_NO_MATCHED_EXTENDED_RARE_RUNS |
| D-GATE-06 | PASS |
| D-GATE-07 | PASS |
| D-GATE-08 | PASS_BOUNDED_OCCLUSION |
| D-GATE-09 | PASS_DEVELOPMENT_ONLY |
| D-GATE-10 | PASS_WITH_MATERIAL_SHORTCUT_RISK |
| D-GATE-11 | BLOCKED_NO_HUMAN_QRELS |
| D-GATE-12 | BLOCKED_NO_OPERATIONAL_AUTHORIZED_PROVIDER |
| D-GATE-13 | PARTIAL_STATUS_SIDECAR_NO_CASE_BINDING |
| D-GATE-14 | PASS |
| D-GATE-15 | PASS |
| D-GATE-16 | PASS_WITH_TRANSPARENT_HISTORICAL_PHASE20_RECEIPT_MISMATCH |

## Scientific findings

- Overnight: 6 complete experiments and 1 interrupted orphan; no failed registered run.
- Extended inverse-frequency CETRA-MoTIF mean AP: 0.711952, change 0.044216; seed variability increased.
- CETRA-RARE: `INCONCLUSIVE_DUE_TO_NO_MATCHED_EXTENDED_CETRA_RARE_RUNS`; historical ranking advantage is not promoted to a matched extended result.
- Graph XAI: 20 checkpoint-bound cases using real edges; attribution is model sensitivity, not causal proof.
- Calibration: RANKING_SUPPORTS_ALERT_PRIORITIZATION_BUT_RAW_PROBABILITIES_ARE_NOT_OPERATIONALLY_RELIABLE; USE_ONLY_FROZEN_CALIBRATED_AND_CAPACITY_POLICIES_WITH_HUMAN_REVIEW.
- Subgraph integrity: `SYNTHETIC_TASK_WITH_LABEL_SEMANTIC_COUPLING_AND_CONSTRUCTION_SHORTCUT_RISK`.
- Retrieval/RAG: `RETRIEVAL_EXECUTED_AND_STRUCTURALLY_AUDITED; EFFECTIVENESS_AND_REAL_GENERATION_BLOCKED`; zero human qrels and zero real generated reports.
- Dashboard: `PARTIAL_STATUS_INTEGRATION` with transparent missing-artifact handling and no fabricated case binding.

## GPU usage

Overnight complete runs recorded 1.947 GPU training hours. Phase 25D reused checkpoints for bounded inference/explanations and launched no new training.

## Verification results

Quality-gate closure: `PASS_WITH_HISTORICAL_PHASE20_RECEIPT_MISMATCH`.

- `.venv/Scripts/python.exe -m ruff format --check .`: PASS_667_FILES
- `.venv/Scripts/python.exe -m ruff check .`: PASS
- `.venv/Scripts/python.exe -m mypy src`: PASS_189_SOURCE_FILES
- `.venv/Scripts/python.exe -m pytest`: PASS_751_PASSED_5_SKIPPED_3_WARNINGS
- `.venv/Scripts/python.exe -m pytest tests/test_phase20_app.py tests/test_dashboard_productization.py tests/test_phase25d.py -q`: PASS_7_PASSED_3_SKIPPED_OPTIONAL_PLOTLY_UNAVAILABLE
- `.venv/Scripts/python.exe -m pytest tests/test_phase25_overnight.py -q`: PASS_6_PASSED_AFTER_FULL_SUITE
- `.venv/Scripts/python.exe -m pytest tests/test_smoke_graph.py -q`: PASS_3_PASSED
- `scripts/validate_master_plan.py; scripts/validate_dataset_registry.py; scripts/validate_evidence_matrix.py`: PASS_ALL_THREE_REGISTRIES
- `scripts/validate_phase15.py --real-local`: PASS_READY_48_QUERIES_228_METHOD_RUNS
- `scripts/validate_phase25_overnight.py --require-cuda --require-smoke`: PASS_22_ELIGIBLE_6_SUCCESSFUL_108_PRESERVED_GPU_SMOKE_PASS
- `scripts/validate_phase25a.py --real-local`: PASS_2_RUNS
- `scripts/validate_phase25b.py --real-local --require-complete`: PASS_25_IDENTITIES_24_NEW_RUNS
- `scripts/validate_phase25c.py --require-complete`: PASS_50_SUCCESSFUL_RECORDS
- `scripts/validate_phase25d.py`: PASS_9_PRIMARY_RECORDS_510_PRESERVED_ENTRIES_20_EXPLANATION_CASES
- `git diff --check`: PASS_WITH_CRLF_CONVERSION_WARNINGS_ONLY

Historical Phase 20 receipt: `EXPECTED_FAIL_DASHBOARD_IMPLEMENTATION_CHANGED:.streamlit/config.toml`. The frozen Phase 20 receipt correctly detects a pre-existing changed dashboard workspace. Historical evidence was not rewritten; Phase 25D is validated by its sidecar schema, adapter tests, full regression suite, and Phase 25D validator.

## Repository tree added

```text
configs/models/phase25/phase25d_evaluation.yaml
docs/phase25/phase25d_*.md
evaluation_registry/phase25d/*.json
artifacts/phase25d/calibration/*.npz
scripts/run_phase25d.py
scripts/validate_phase25d.py
src/cetra_aml/evaluation/phase25d.py
src/cetra_aml/dashboard/phase25d.py
src/cetra_aml/schemas/phase25d_evidence.schema.json
tests/test_phase25d.py
```

## P001-P200 and datasets

The immutable ledger remains `complete=117`, `partial=58`, `PARTIAL=4`, `planned=21`, total 200. Registered datasets remain Elliptic, Elliptic++, Elliptic2, Ethereum Fraud, AMLSim, IBM AML, AMLworld, IEEE-CIS, PaySim, YelpChi, and Amazon Fraud Graph. No dataset, label, or split was changed.

## Remaining scientific weaknesses and Phase 25E handoff

1. Preserve the incomplete extended queue; resume only outside Codex if matched loss-arm convergence becomes publication-critical.
2. Report extended CETRA-RARE superiority as inconclusive unless its matched runs complete.
3. Treat the AMLSim subgraph benchmark as synthetic and construction-coupled; do not claim real-world laundering performance.
4. Obtain genuine blinded relevance judgments before reporting retrieval effectiveness.
5. Use an authorized operational provider before claiming generated reports or semantic grounding.
6. Reconstruct the manuscript from the frozen registries, including negative and blocked results.

## Clean-clone reproduction

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev,phase5,phase7,retrieval,dashboard]"
# Restore lawful checksum-matching ignored data and Phase 25 artifacts.
.venv\Scripts\python.exe scripts\run_phase25d.py
.venv\Scripts\python.exe scripts\validate_phase25d.py
.venv\Scripts\python.exe -m pytest tests\test_phase25d.py -q
```

No check not listed in the machine-readable verification record should be inferred to have run. Phase 1 itself implemented no real data integration, training, retrieval index, generated report, or dashboard; later phases add bounded implementations and evidence without changing that Phase 1 boundary.
