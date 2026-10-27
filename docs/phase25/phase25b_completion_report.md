# Phase 25B Completion Report

## Outcome

Phase 25B completed the P0 scientific scope: the five-seed CUDA GCN loss benchmark, literal matched
topology controls, strict native CETRA-MoTIF inactive-channel isolation, artifact recomputation, and
test-firewall verification. It created 24 new Phase 25B CUDA runs and reused one scientifically
identical Phase 25A CUDA replay, yielding 25 unique experiment identities across the two overlapping
matrices. No run failed and no CPU fallback occurred.

The central graph-value finding is unfavorable to the current message-passing model: real edges
outperform degree-preserving shuffled edges but underperform literal no-inter-node-edge operation.
This finding is validation-only and architecture/protocol specific.

## Repository tree created or changed

```text
configs/models/phase25b/
  gcn_convergence_and_topology.yaml
  motif_convergence_protocol.yaml
  rare_matched_loss_protocol.yaml
docs/phase25/
  phase25b_completion_report.md
  phase25b_convergence_benchmark.md
  phase25b_graph_value_study.md
  phase25b_motif_rehabilitation.md
evaluation_registry/phase25b/
  benchmark_summary.json
  execution_registry.yaml
  imported_phase25a_evidence.yaml
  legacy_motif_evidence_limitations.yaml
  motif_cuda_smoke.json
  phase25a_preservation_manifest.json
  runs/*.json
scripts/
  run_phase25b.py
  smoke_phase25b_motif_cuda.py
  summarize_phase25b.py
  validate_phase25b.py
src/cetra_aml/evaluation/phase25.py
src/cetra_aml/models/cetra_motif.py
src/cetra_aml/schemas/
  phase25b_benchmark_summary.schema.json
  phase25b_experiment.schema.json
  phase25b_motif_cuda_smoke.schema.json
tests/test_phase25b.py
```

Large checkpoints, validation predictions, learning curves, and GPU samples remain under ignored
`artifacts/phase25b/`. Phase 25A files, Phase 1-24 evidence, raw data, split assignments, and unrelated
dashboard worktree changes were not overwritten.

## Experimental matrix and findings

- Loss study, real topology: BCE, inverse-frequency weighted BCE, and effective-number BCE; five
  seeds each.
- Topology study, weighted BCE: real, literal no-edge, and time-stratified degree-preserving shuffled;
  five seeds each.
- Weighted-real seed 13 is the checksum-bound Phase 25A canonical replay and is not retrained.

Mean validation AP ± sample SD:

| Arm | AP |
|---|---:|
| BCE + real | 0.697648 ± 0.009928 |
| Weighted BCE + real | 0.709006 ± 0.023931 |
| Effective-number BCE + real | 0.697828 ± 0.020776 |
| Weighted BCE + no-edge | 0.909782 ± 0.002633 |
| Weighted BCE + shuffled | 0.560324 ± 0.016117 |

Paired AP effects:

- Weighted minus BCE: +0.011359; seed-bootstrap 95% interval [0.000036, 0.030758],
  `SUPPORTED_WITH_LIMITATIONS` because one seed is negative and seed 101 dominates the mean.
- Weighted minus effective-number BCE: +0.011178; interval [0.002219, 0.019252],
  `SUPPORTED_WITH_LIMITATIONS` because one seed is negative and all evidence is validation-only.
- Real minus no-edge: -0.200776; interval [-0.217974, -0.179717], so incremental real-edge value
  over root/self-only processing is `NOT_SUPPORTED`.
- Real minus shuffled: +0.148682; interval [0.141907, 0.158095],
  `SUPPORTED_BY_VALIDATION_EVIDENCE` for this narrow comparison.

Best epochs range from 74 to 171 and stopping epochs from 100 to 191. The historical 12-epoch budget
is `NOT_SUPPORTED` as adequate for these configurations. Detailed seed results, ROC-AUC, operating
metrics, telemetry, and limitations are in the convergence and graph-value reports.

## Corrected scientific defects and acceptance gates

| Gate | Status | Evidence |
|---|---|---|
| B-GATE-01 Phase 25A preserved | PASS | ten frozen hashes plus artifact-bound run records |
| B-GATE-02 CUDA-only training | PASS | all 24 new records resolve `cuda:0` on RTX 4050 |
| B-GATE-03 five-seed GCN convergence | PASS | 15 loss identities across five seeds |
| B-GATE-04 literal topology controls | PASS | empty tensor and degree/time-preserving shuffle audits |
| B-GATE-05 matched topology results | PASS | 15 topology identities with paired effects |
| B-GATE-06 inactive MoTIF influence removed | PASS | pre-gate zero isolation and no inactive encoder evaluation |
| B-GATE-07 gradient/output tests | PASS | focused Phase 25B and Phase 7 tests |
| B-GATE-08 decision metrics | PASS | fixed 0.5, selected threshold, F1/F2/confusion, 25/100/500 budgets |
| B-GATE-09 test firewall | PASS | every record and split entry records false |
| B-GATE-10 reproducible artifacts | PASS | schema validation, recomputation, and SHA-256 verification |

## GPU execution efficiency

The 24 new fits consumed 266.183360 seconds of measured training time. Their mean of per-run mean GPU
utilization was 75.18%; the highest run p95 was 88.0%. Peak Torch allocation was 853.533 MiB. The
no-edge runs were faster because they omitted inter-node aggregation. Full-graph tensors remained
resident on GPU; no artificial workload, overclocking, thermal override, AMP, or CPU fallback was
used.

## Code and protocol changes

- The shared trainer now versions output by declared phase, writes Phase 25B-only records, records
  per-epoch ROC-AUC, checks finite outputs/gradients, recomputes both threshold policies, and binds a
  topology audit.
- Shuffling now occurs after approved causal-edge construction and within destination-time strata,
  preserving exact directed degrees, edge count, and temporal visibility.
- CETRA-MoTIF excludes inactive encoders before gate input and motif-conditioned pooling.
- A CUDA engineering smoke verifies five native MoTIF channel configurations with finite
  forward/backward computation, exact zero inactive gate mass, and zero inactive encoder gradients;
  it is not a scientific performance run.
- Resumable runner, prediction recomputation, summary generation, frozen-evidence validation, and
  Phase 25B JSON schemas were added.
- MoTIF and RARE matched protocols are prepared, but their native GPU adapters/runs are not claimed.

## Verification commands and exact results

Commands actually run during implementation include:

```powershell
.venv\Scripts\python.exe scripts\validate_phase25a.py --real-local
.venv\Scripts\python.exe -m pytest tests\test_phase25a.py -q
.venv\Scripts\python.exe -m pytest tests\test_phase25a.py tests\test_phase25b.py tests\test_phase7.py -q
.venv\Scripts\python.exe -m mypy src
.venv\Scripts\python.exe scripts\run_phase25b.py --suite all
.venv\Scripts\python.exe scripts\smoke_phase25b_motif_cuda.py
.venv\Scripts\python.exe scripts\summarize_phase25b.py
```

Observed results: Phase 25A real-local validation PASS with two runs and matching replay hashes;
Phase 25A tests 5 passed; focused Phase 25A/25B/7 tests 40 passed; strict mypy passed across 184
source files; the queue completed 24 new runs plus one reuse with zero failure records; summary
prediction recomputation PASS. The native MoTIF CUDA smoke passed for five channel configurations,
with peak allocation 24.397 MiB and no inactive gate mass or nonzero inactive encoder gradients.
Final repository-wide results were:

- Ruff format check: failed only on the pre-existing unrelated dashboard edits in
  `src/cetra_aml/dashboard/app.py`, `src/cetra_aml/dashboard/settings.py`, and
  `tests/test_phase20_app.py`; Phase 25B scoped format checks passed.
- Ruff lint: failed only on the pre-existing import layout in
  `src/cetra_aml/dashboard/export.py` and unused `case` variable in `tests/test_phase20_app.py`;
  Phase 25B scoped lint passed.
- Strict mypy: passed, no issues in 184 source files.
- Full pytest: 734 passed, 5 skipped, 3 warnings in 56.83 seconds. Three skips are missing optional
  Plotly for unrelated dashboard tests; two are documented pre-commit release receipts.
- Master-plan validator and generated-plan check: passed; P001-P200 occur exactly once.
- Dataset registry: passed for all 11 sources.
- Evidence matrix: passed for P1-P26 and S1, including applicable source/duplicate hashes.
- CPU graph smoke: 3 passed in 0.12 seconds.
- Phase 25A real-local validator: PASS, two runs.
- Phase 25B real-local complete validator: PASS, 25 identities, 24 new runs, zero failures, ten
  preserved Phase 25A files, MoTIF CUDA smoke PASS, and test access false.
- Focused Phase 25B tests: 11 passed in 2.94 seconds.
- The first engineering-smoke invocation stopped before writing evidence because Ruff found one
  unused import and CUDA peak-memory reset was called before device initialization (`Invalid device
  argument`). Both implementation defects were corrected; the versioned rerun passed all five
  variants. This was not a failed scientific experiment and produced no retained run identity.
- `git diff --check`: failed on pre-existing trailing whitespace/CRLF content in the unrelated dirty
  `src/cetra_aml/dashboard/export.py`; Phase 25B scoped files passed Ruff formatting/lint and the
  final Phase 25B validator.

Checks not explicitly listed must not be inferred as run. Unrelated dashboard files were preserved
and were not reformatted or lint-fixed.

## P001-P200 coverage and registered datasets

Phase 25B does not modify the immutable P001-P200 ledger. Coverage remains `complete=117`,
`partial=58`, `PARTIAL=4`, `planned=21`, total 200. Registered datasets remain Elliptic, Elliptic++,
Elliptic2, Ethereum Fraud, AMLSim, IBM AML, AMLworld, IEEE-CIS, PaySim, YelpChi, and Amazon Fraud
Graph. No dataset or split was added, relabeled, or rewritten.

## Unresolved source issues, limitations, and blockers

- The independent review artifact remains unavailable.
- Python 3.11 execution remains unverified; this phase used Python 3.12.14.
- Elliptic local feature semantics and potential indirect structural content remain partly unknown;
  the 72 explicit source-aggregate fields were excluded.
- Historical exposure means the Elliptic test set is not pristine; Phase 25B did not open it.
- The no-edge GCN still applies architecture self-loops/root transforms and is not an identity model.
- Five seeds on one temporal split provide descriptive uncertainty, not independent-node inference.
- Corrected native CETRA-MoTIF convergence was not run; the Phase 25 GPU adapter is pending.
- CETRA-RARE remains protocol-only, and CETRA-GUARD superiority remains unsupported.
- Graph XAI, completed qrels, real report generation, and blinded human assessment remain future work.

## Phase 25C handoff and remaining budget priorities

1. Add the native AMLSim GRU-history/CETRA-MoTIF adapter to the Phase 25 CUDA runner and execute the
   bounded corrected five-seed matrix.
2. Execute the matched CETRA-RARE losses only on the same initialized backbone and protocol.
3. Consolidate dependence-aware statistics without treating graph nodes as independent.
4. Verify Elliptic2 experiment identity and Ethereum prevalence, then select a validated graph
   explainee.
5. Proceed to intrinsic graph XAI and evidence-grounded RAG evaluation; do not expand low-priority
   architectures before these gaps.

## Clean-clone reproduction

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev,phase5,phase7]"
# Restore lawful checksum-matching ignored Elliptic data, split artifacts, and Phase 25A replay.
.venv\Scripts\python.exe scripts\validate_phase25a.py --real-local
.venv\Scripts\python.exe -m pytest tests\test_phase25b.py -q
.venv\Scripts\python.exe scripts\run_phase25b.py --suite all
.venv\Scripts\python.exe scripts\summarize_phase25b.py
.venv\Scripts\python.exe scripts\validate_phase25b.py --real-local --require-complete
```

Dependency installation requires an available package source or wheel cache. Raw/proprietary data and
large checkpoints are intentionally not committed.

Phase 1 implemented contracts only: no real data integration, training, retrieval index, generated
report, or dashboard. Later phases contain bounded implementations and evidence; Phase 25B does not
retroactively change the Phase 1 boundary. Phase 25B itself performs real validation-only training
and does not implement real retrieval, generated reports, or a dashboard.
