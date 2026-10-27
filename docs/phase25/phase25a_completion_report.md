# Phase 25A Completion Report

## Outcome

Phase 25A completed the independent evidence audit, activated fail-closed CUDA execution, added a
separately versioned corrective-training framework, executed and reproduced a genuine 125-epoch
Elliptic GCN pilot, and registered the Phase 25 experiment queue. The pilot did not access held-out
test indices or labels.

## Repository tree added

```text
configs/models/phase25a/gpu_convergence_pilot.yaml
docs/phase25/
  README.md
  independent_scientific_audit.md
  gpu_readiness_and_optimization.md
  corrective_training_protocol.md
  gpu_convergence_pilot.md
  phase25a_completion_report.md
evaluation_registry/phase25a/
  execution_registry.yaml
  gpu_readiness.json
  runs/*.json
scripts/run_phase25a.py
scripts/validate_phase25a.py
src/cetra_aml/evaluation/phase25.py
src/cetra_aml/schemas/phase25_experiment.schema.json
tests/test_phase25a.py
```

`research_registry/source_audit.yaml` also gains the unavailable-review evidence boundary. Existing
Phase 1-24 artifacts and the user's unrelated dashboard changes were preserved. The full-suite gate
also required adding `dashboard` to the infrastructure-folder classification in
`src/cetra_aml/data/local.py` and extending its regression test in `tests/test_phase3.py`; no
dashboard data or application files were changed by that fix.

## Commands actually executed and exact results

- `nvidia-smi`: RTX 4050 Laptop GPU, 6,141 MiB, driver 592.82, driver CUDA 13.1.
- `.venv` isolated Torch probe: PyTorch 2.8.0+cu128, CUDA 12.8, CUDA available true.
- `scripts/benchmark_cuda_smoke.py`: exit 0; CPU 0.455063 s, GPU 0.057257 s, 7.9477x engineering speedup.
- Focused `ruff format --check` and `ruff check` over all Phase 25A Python files: passed.
- Repository-wide `ruff format --check`: failed only on pre-existing unformatted dashboard changes in
  `src/cetra_aml/dashboard/app.py`, `src/cetra_aml/dashboard/settings.py`, and
  `tests/test_phase20_app.py`; those unrelated edits were not reformatted.
- Repository-wide `ruff check`: failed only on pre-existing import layout in
  `src/cetra_aml/dashboard/export.py` and an unused loop variable in `tests/test_phase20_app.py`.
- `python -m mypy src`: passed, no issues in 184 source files.
- `python -m pytest tests/test_phase25a.py -q`: 5 passed in 51.11 s.
- Initial `python -m pytest`: 722 passed, 5 skipped, 1 failed because the Phase 3 discovery contract
  misclassified `data/dashboard` as a dataset. After the infrastructure classification repair, the
  full rerun passed: 723 passed, 5 skipped, 0 failed, 3 warnings in 109.03 s.
- `python -m pytest tests/test_smoke_graph.py -q`: 3 passed in 2.89 s.
- Master-plan validation and generated-plan check: passed; P001-P200 occur exactly once.
- Dataset-registry validation: passed for all 11 sources.
- Evidence-matrix validation: passed for P1-P26 and S1 with source/duplicate hashes verified.
- `scripts/validate_phase25a.py` and `--real-local`: both passed; two runs and all artifact hashes
  validated.
- `scripts/run_phase25a.py`: two exits 0. Both stopped at epoch 125, selected epoch 105, validation AP
  0.6826727774560222, and emitted identical checkpoint/prediction hashes.

No check not listed above should be inferred to have run. The repository-wide Ruff failures remain
outside Phase 25A and are not represented as successful checks.

## Scientific findings

- Historical GNN undertraining is confirmed independently of generalization quality.
- The MoTIF relation ablation is not causally clean because inactive channels still influence the
  fusion gate input and gradients.
- RARE's original advantage over inverse-frequency BCE is marginal and single-seed; broader
  superiority is unsupported.
- GUARD does not outperform its feature expert and does not establish graph value.
- Elliptic safeguards are meaningful, but short training, fixed thresholds, historical test exposure,
  and protocol differences prevent broad benchmark conclusions.
- Statistical and multi-seed work exists, but device confounding, missing dependence groups, and
  inconsistent inference signals limit confirmatory use.
- Feature-only TreeSHAP has real evidence; graph explanations and human usefulness do not.
- Retrieval and citation lineage are implemented; semantic retrieval, real report generation, and
  human report-quality evidence remain blocked.

## GPU status

CUDA is operational and preferred. The pilot uses full-graph resident tensors and has large VRAM
headroom. GPU utilization reaches the 85-95% target during compute bursts (92.75% p95, 94% max) but
not as a sustained mean (53.5%) because the current sparse model is small and synchronizes for AP
every epoch. No meaningless workload was added to inflate utilization.

## P001-P200 coverage and registered datasets

Phase 25A does not alter the immutable P001-P200 ledger. Counts remain `complete=117`,
`partial=58`, `PARTIAL=4`, `planned=21`, total 200. Registered datasets remain Elliptic,
Elliptic++, Elliptic2, Ethereum Fraud, AMLSim, IBM AML, AMLworld, IEEE-CIS, PaySim, YelpChi, and
Amazon Fraud Graph. No dataset was added or relabeled.

## Unresolved source issues and blockers

- The independent review artifact itself is unavailable.
- Python 3.11 verification remains unavailable; the active environment is Python 3.12.14.
- Dataset rights, anonymous feature semantics, Elliptic aggregate temporal safety, and several source
  metadata conflicts remain unresolved in `research_registry/source_audit.yaml`.
- MoTIF channel ablations require a code repair before reuse.
- No pristine held-out Elliptic test remains because of historical exposure.
- Valid dependence groups remain unavailable for AMLSim and Elliptic2 prediction-level inference.
- Graph XAI, completed qrels, real generated reports, and blinded human evaluation are absent.
- Clean-clone scientific reproduction still requires lawful ignored data and artifact restoration.

## Phase 25B handoff

Run queue items P25-Q002 and P25-Q003 first: five-seed GCN loss and literal topology controls on the
same Elliptic validation protocol. In parallel, repair the MoTIF inactive-channel gradient path and
write its isolation test. Then adapt the Phase 6 GRU history encoder to the Phase 25 trainer, execute
the CPU HGB comparator, and only then begin matched MoTIF/RARE studies. Do not open the locked test
partition during this handoff.

## Clean-clone commands

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev,phase5]"
.venv\Scripts\python.exe -m pytest tests/test_phase25a.py -q
.venv\Scripts\python.exe scripts/validate_phase25a.py
# Restore lawful checksum-matching ignored Elliptic data/splits before real-local execution.
.venv\Scripts\python.exe scripts/validate_phase25a.py --real-local
.venv\Scripts\python.exe scripts/run_phase25a.py
```

Dependency installation requires an available package source or wheel cache. The repository alone
does not contain raw/proprietary data, checkpoints, or all local result artifacts.

Phase 1 implemented contracts only: no real data integration, training, retrieval index, generated
report, or dashboard. Later phases provide implementations and bounded evidence; Phase 25A does not
retroactively change that Phase 1 boundary.
