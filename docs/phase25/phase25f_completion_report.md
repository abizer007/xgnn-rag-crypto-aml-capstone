# Phase 25F completion report

## Decision

**Phase 25F development and publication package: COMPLETE. Final frozen assessment: PENDING PROJECT OWNER AUTHORIZATION.**

The focused paper, scientific review, novelty assessment, reproducibility guide, schemas, freeze receipt, publication registry, figures, tables, and regression tests are present. The Phase 25F code has not opened the locked Elliptic steps 42–49 partition. No Phase 25F test predictions or metrics exist.

If later authorized, the assessment is permanently classified as `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`.

## Repository tree

Relevant additions and replacements:

```text
D:\Capstone
├── configs\models\phase25f
│   ├── final_evaluation_protocol.yaml
│   └── owner_authorization.template.json
├── docs\phase25
│   ├── phase25f_completion_report.md
│   ├── phase25f_novelty_assessment.md
│   ├── phase25f_reproducibility.md
│   └── phase25f_scientific_review.md
├── evaluation_registry\phase25f
│   ├── bibliography.json
│   ├── claim_to_evidence.json
│   ├── development_evidence.json
│   ├── freeze_receipt.json
│   └── publication_manifest.json
├── paper
│   ├── archive\manuscript_pre_phase25f.md
│   └── manuscript.md
├── publication\phase25f
│   ├── README.md
│   ├── figures\figure1_framework.{svg,png}
│   ├── figures\figure2_convergence_curves.{svg,png}
│   ├── figures\figure3_validation_model_comparison.{svg,png}
│   ├── figures\figure4_paired_topology_effects.{svg,png}
│   ├── figures\figure5_temporal_scope_pending.{svg,png}
│   ├── figures\figure6_explanation_sensitivity.{svg,png}
│   └── tables\table{1..5}_*.md
├── scripts
│   ├── build_phase25f_publication.py
│   ├── freeze_phase25f.py
│   ├── run_phase25f_final_evaluation.py
│   └── validate_phase25f.py
├── src\cetra_aml
│   ├── evaluation\phase25f.py
│   ├── evaluation\phase25f_validation.py
│   └── schemas\phase25f_*.schema.json
└── tests\test_phase25f.py
```

## Created and changed files

### Created

- Phase 25F protocol and deliberately non-authorizing receipt template.
- Authorization, freeze-receipt, assessment, development-evidence, claims, and publication-manifest schemas.
- Frozen receipt binding one HGB checkpoint and 30 neural checkpoints.
- Fail-closed assessment implementation and command-line entry points.
- Development-evidence builder, cross-artifact validator, and four regression tests.
- Machine-readable evidence, claim ledger, bibliography, and publication manifest.
- Six figures in SVG and PNG formats and five publication tables.
- Focused manuscript, scientific review, novelty assessment, reproducibility guide, and this report.

### Changed

- `paper/manuscript.md` was replaced by the focused Phase 25F draft.
- The previous Phase 25E manuscript was preserved verbatim at `paper/archive/manuscript_pre_phase25f.md`.
- The historical Phase 25E quality-gate fingerprint now points to that byte-identical archive rather than the replaced live manuscript path.
- `research_registry/source_audit.yaml` gained the explicit graph-framing versus controlled-validation conflict and historical-exposure resolution.
- `pyproject.toml` now packages `py.typed`, and `src/cetra_aml/py.typed` declares the type-checked package so the configured strict mypy command works on the editable installation.

No canonical P001–P200 task, dataset registry entry, metric definition, or master-plan ledger entry was changed. Accordingly, `docs/master_execution_plan.md` was not manually edited or regenerated.

## Experimental inventory and results

### Frozen inventory

- 1 deterministic HGB checkpoint.
- 5 feature-MLP checkpoints.
- 5 each for GCN real, GCN no-edge, GCN shuffled, GraphSAGE real, and GraphSAGE no-edge.
- Total: 31 checkpoints.
- Matched neural seeds: 13, 29, 42, 71, 101.

### Development validation

| Family | Mean AP | Sample SD |
|---|---:|---:|
| HGB deterministic | 0.924415 | not applicable |
| GCN no-edge | 0.909782 | 0.002633 |
| Feature MLP | 0.909190 | 0.001874 |
| GraphSAGE no-edge | 0.908956 | 0.003317 |
| GraphSAGE real | 0.834790 | 0.016811 |
| GCN real | 0.709006 | 0.023931 |
| GCN shuffled | 0.560324 | 0.016117 |

Matched mean AP differences are −0.200776 for GCN real minus no-edge, +0.148682 for GCN real minus shuffled, −0.074166 for GraphSAGE real minus no-edge, and −0.074399 for GraphSAGE real minus feature MLP.

### Interpretation

Real edge identity is informative relative to a controlled shuffle, but the evaluated message-passing operators have negative net utility relative to node-local controls. This is an architecture- and protocol-specific validation result, not a universal claim about graphs or GNNs.

### Explanations

The 20-case GraphSAGE study has mean deletion advantage 0.013947 over random deletion, positive advantage in 2/20 cases, and zero in 18/20. It is model-sensitivity evidence, not a causal laundering explanation.

## Commands actually run and exact results

The following commands were run in this checkout during Phase 25F implementation.

```powershell
.venv\Scripts\python.exe scripts\freeze_phase25f.py --check
```

Result: **PASS**; 31 selected models; evaluation steps 42–49; authorization present `false`; test partition accessed `false`.

```powershell
.venv\Scripts\python.exe -m ruff check scripts\build_phase25f_publication.py
.venv\Scripts\python.exe scripts\build_phase25f_publication.py
```

Result: **PASS**; 23 fingerprinted publication outputs; test partition accessed `false`.

```powershell
.venv\Scripts\python.exe -m ruff check scripts\build_phase25f_publication.py scripts\validate_phase25f.py scripts\freeze_phase25f.py scripts\run_phase25f_final_evaluation.py src\cetra_aml\evaluation\phase25f.py src\cetra_aml\evaluation\phase25f_validation.py tests\test_phase25f.py
```

Result: **PASS** after correcting import ordering and a test exception type.

```powershell
.venv\Scripts\python.exe -m pytest tests\test_phase25f.py -q
```

Initial result: **3 passed, 1 failed** because this completion-report file had not yet been created. The file was then added. The final result is recorded in the verification section below.

## Verification status

### Successful final checks

```powershell
.venv\Scripts\python.exe -m ruff format --check .
```

Final result: **PASS — 707 files already formatted**.

```powershell
.venv\Scripts\python.exe -m ruff check .
```

Result: **PASS — all checks passed**.

```powershell
.venv\Scripts\python.exe -m mypy
```

Initial result: **FAIL** because the editable package lacked a `py.typed` marker. After adding and packaging the marker, final result: **PASS — no issues found in 196 source files**. A direct `mypy src` diagnostic also passed on 193 source files before the marker change.

```powershell
.venv\Scripts\python.exe -m pytest -q
```

Initial full-suite result after replacing the manuscript: **761 passed, 2 failed, 5 skipped**. Both failures were legacy Phase 25E manuscript-boundary checks. The exact disclosures were restored in Appendix C, and the Phase 25E quality fingerprint was redirected to the byte-identical archived manuscript. Final post-supplement result: **763 passed, 5 skipped, 3 warnings in 55.41 seconds**. The skips are two pre-commit final-release receipts and three missing-Plotly dashboard tests. The warnings are existing PyTorch transformer nested-tensor warnings.

```powershell
.venv\Scripts\python.exe scripts\validate_dataset_registry.py
.venv\Scripts\python.exe scripts\validate_dataset_cards.py
.venv\Scripts\python.exe scripts\validate_evidence_matrix.py
```

Results: **PASS** for all three registry validators. The dataset registry validates all 11 sources; all 11 cards contain required provenance and responsible-use fields; the evidence matrix validates P1–P26 and S1 plus local hashes where sources are present.

```powershell
.venv\Scripts\python.exe scripts\validate_master_plan.py
```

Result: **PASS — P001–P200 exactly once, 24 phases, and all references and artifacts resolve**.

```powershell
.venv\Scripts\python.exe -m pytest tests\test_smoke_graph.py -q
```

Result: **PASS — 3 passed in 0.62 seconds**.

```powershell
.venv\Scripts\python.exe -m pytest tests\test_phase25f.py -q
.venv\Scripts\python.exe scripts\freeze_phase25f.py --check
.venv\Scripts\python.exe scripts\validate_phase25f.py
```

Results: **PASS — 4 tests passed in 4.06 seconds; freeze receipt binds 31 models and reports no authorization or test access; cross-artifact validation returns `PASS_PENDING_OWNER_AUTHORIZATION` with six claims, 23 publication outputs, and six vector figures**.

```powershell
git diff --check
```

Result: **PASS** with Windows line-ending conversion warnings only; no whitespace errors.

Checks not explicitly listed as successful must be treated as not run or failed, not inferred to pass.

## P001–P200 coverage

The canonical 200-task ledger remains unchanged:

- `complete`: 117
- `PARTIAL`: 62
- `planned`: 21
- total: 200

Phase 25F creates a post-ledger research confirmation package; it does not relabel canonical task completion. A planning task is not promoted without its required artifact evidence.

## Registered datasets

The dataset registry still contains 11 targets:

1. `elliptic` — raw files and checksums present; transaction view technically model-ready; terms pending.
2. `elliptic_plus_plus` — transaction view technically model-ready; address/bipartite audits and terms pending.
3. `amlsim` — local example prepared; official simulator execution and generated-data terms pending.
4. `ibm_aml_synthetic` — six raw variants present and profiled; scalable preparation partial.
5. `elliptic2` — full five-table acquisition present; subgraph view ready; high compute and terms blockers remain.
6. `ethereum_fraud` — model-ready after registered source-conflict quarantine; terms and authoritative duplicate resolution pending.
7. `amlworld` — blocked access.
8. `ieee_cis` — registry target; local readiness remains as recorded in the dataset registry.
9. `paysim` — registry target; local readiness remains as recorded in the dataset registry.
10. `yelpchi` — registry target with registered split artifacts; source-specific limitations remain.
11. `amazon_fraud_graph` — registry target with registered split artifacts; source-specific limitations remain.

Phase 25F uses only `elliptic` as primary experimental evidence. Elliptic2 is historical supporting context and is not pooled with transaction-node results.

## Unresolved source issues

- Elliptic publication/redistribution terms remain pending verification.
- Source-provided Elliptic aggregate-neighbor temporal safety remains unverified; those features are excluded here.
- The exact external Phase 25A independent-review document remains unavailable.
- Wider-project historical Elliptic test exposure prevents a pristine prospective claim.
- Elliptic2 historical experiments are not matched to this task’s prediction unit, split, feature view, or budget.
- A systematic venue-level novelty search remains desirable before submission.
- No project-owner authorization receipt exists for steps 42–49.

## Next-phase blockers

1. Project owner must decide whether to authorize the exact frozen retrospective assessment.
2. Any authorization must bind the current protocol hash and acknowledge historical exposure.
3. A second independently prepared transaction graph is needed for dataset-level replication.
4. Longer matched training, if desired, requires a new preregistered study and cannot replace the current frozen matrix after final assessment.
5. Investigator relevance judgments are needed before explanation claims can move beyond model sensitivity.
6. Operational calibration, review capacity, fairness, privacy, and redress remain unvalidated.

## Known limitations

- One graph, one temporal split, and five non-independent seeds.
- Architecture scope limited to the registered HGB, MLP, GCN, and GraphSAGE families.
- Several neural best epochs occur near the common ceiling.
- Validation is used for checkpoint and threshold selection.
- Historical test exposure is irreversible.
- Explanation cases are selected and graph-context dependent.
- No real deployment, prospective monitoring, or investigator outcome study is performed.

## Clean-clone reproduction

After restoring legally authorized raw data and checkpoint artifacts to their registered paths:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev]"
.venv\Scripts\python.exe scripts\validate_dataset_registry.py
.venv\Scripts\python.exe scripts\validate_dataset_cards.py
.venv\Scripts\python.exe scripts\validate_evidence_matrix.py
.venv\Scripts\python.exe scripts\freeze_phase25f.py --check
.venv\Scripts\python.exe scripts\build_phase25f_publication.py
.venv\Scripts\python.exe -m pytest tests\test_phase25f.py -q
.venv\Scripts\python.exe scripts\validate_phase25f.py
```

The final assessment command is documented but must not be run without owner authorization:

```powershell
.venv\Scripts\python.exe scripts\run_phase25f_final_evaluation.py --authorization-receipt evaluation_registry\phase25f\owner_authorization.json
```

## Phase 1 scope restatement

Phase 1 implements no real data integration, training, retrieval index, generated report, or dashboard. Later repository phases contain bounded implementations and evidence, but this statement about the Phase 1 contract remains unchanged. Phase 25F itself adds no new real-data integration, training run, retrieval index, generated investigative report, or dashboard; it freezes existing checkpoints, projects registered validation evidence, and prepares an authorization-gated assessment.
