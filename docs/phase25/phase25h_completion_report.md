# Phase 25H completion report

## Outcome

Phase 25H completes the non-assessment rehabilitation package for the separately
versioned `phase25h_elliptic_retrospective_v2` protocol. Independent validation status is
`PASS`; readiness is `ASSESSMENT_READY_PENDING_OWNER_AUTHORIZATION`.

The final retrospective assessment was **not executed**. No owner authorization receipt
exists, H1–H4 have no final disposition, and Phase 25H preparation did not access the
locked Elliptic steps 42–49. Synthetic outputs are pipeline evidence only and are not
scientific results.

## Repository tree

```text
configs/models/phase25h/
  final_evaluation_protocol.yaml
  gcn_rehabilitation.yaml
  owner_authorization.template.json
docs/phase25/
  phase25h_*.md
evaluation_registry/phase25h/
  freeze_receipt.json
  freeze_receipt_superseded_20261026T032925Z.json
  freeze_receipt_superseded_20261026T033501Z.json
  gcn_runs/*.json
  graphsage_metadata_addendum.json
  hgb_validation_reproduction.json
  historical_gcn_equivalence.json
  quality_gates.json
  verification.json
  verification_superseded_20261026T033837Z.json
scripts/
  audit_phase25h_gcn_equivalence.py
  freeze_phase25h.py
  reproduce_phase25h_hgb.py
  run_phase25h_final_evaluation.py
  run_phase25h_gcn_rehabilitation.py
  run_phase25h_synthetic_rehearsal.py
  validate_phase25h.py
src/cetra_aml/evaluation/
  phase25h.py
  phase25h_data.py
  phase25h_metrics.py
  phase25h_validation.py
src/cetra_aml/schemas/
  phase25h_*.schema.json
tests/
  test_phase25h.py
artifacts/phase25h/
  gcn/<15 experiment directories>/
  hgb_validation_reproduction.npz
  synthetic_rehearsal/
```

## Created and changed files

- Created three Phase 25H configuration/authorization template files, four implementation
  modules, seven command-line entry points, twelve JSON schemas, six audit/protocol reports,
  and `tests/test_phase25h.py`.
- Created 15 corrected GCN registry records and their checkpoint, validation-vector, and
  learning-curve artifacts; created HGB reproduction and historical-equivalence records.
- Created the synthetic rehearsal package under `artifacts/phase25h`, plus the active freeze,
  quality-gate, metadata-addendum, and verification records under
  `evaluation_registry/phase25h`.
- Modified `src/cetra_aml/schema_validation.py` to enforce JSON Schema format validation.
- Preserved the first pre-authorization receipt as
  `freeze_receipt_superseded_20261026T032925Z.json`. It was superseded before any test access
  because the first rehearsal location violated repository binary-artifact hygiene.
- Preserved the next receipt and verification as
  `freeze_receipt_superseded_20261026T033501Z.json` and
  `verification_superseded_20261026T033837Z.json`. They were superseded before authorization
  after a prospective check found that future real prediction arrays would otherwise be
  written under `evaluation_registry`. The active protocol instead writes the complete
  authorized assessment package under `artifacts/phase25h/assessment`. The active receipt is
  the only authorization target.
- Phase 25F and Phase 25G files were not rewritten by Phase 25H. Their validators were run
  against the existing evidence.

## Scientific results produced before the locked assessment

- Deterministic HGB validation reproduction: average precision
  `0.9244146720564912`, ROC AUC `0.9789302022178736`, maximum metric delta `0.0`,
  prediction SHA-256
  `b061a966c88ac9c4eaa314a57af59381916582a8e8e5d3cc73eda766c5c86df6`.
- Corrected strict GCN validation matrix, five seeds per topology:
  real AP `0.6958866324449389 ± 0.019689223268135082`; no-edge AP
  `0.9085856804987966 ± 0.0019207447310870666`; shuffled AP
  `0.5649784690276378 ± 0.015595238752307401` (sample standard deviations).
- The ordering no-edge > real > shuffled is preserved. The changed magnitudes are reported
  without retroactively declaring the historical fitting contract compliant.
- All 15 historical GCN prediction vectors are numerically equivalent under strict
  development inference within the registered `1e-6` tolerance. This equivalence does not
  cure the historical protocol violation.
- The 13-run synthetic rehearsal covered all seven model/topology branches, undefined
  single-class metrics, alert-budget metrics, failure injection, recovery, and idempotent
  commit behavior. It accessed no Elliptic test records.

## Freeze and assessment boundary

The active receipt binds protocol SHA-256
`1f6ae3a1f558cf1f7d7541c843baa5f171a721fa6ab6537cc7d4aa1cbbd0cfbc`,
47 executable dependencies, 31 selected models, all checkpoint/source hashes, the split,
feature view, package versions, graph rules, thresholds, and expected outputs. Its dependency
closure SHA-256 is
`bf1a1847a3d0f94a06a61da80fb9b7d92fcf614f038768b7d4291a02a65f3398`.
The active `freeze_receipt.json` file SHA-256 is
`9b6fac23ad5e13b31c75bb8564e11e456ff48861e770e399fa6193fe9f3c4132`; the active
`verification.json` file SHA-256 is
`e737c50ead0922950746b01b78406a956c1b297130a1f90eb42f413f541c4e06`.

Authorization is a hard pre-loader gate. The current state remains
`FROZEN_AWAITING_PROJECT_OWNER_AUTHORIZATION`; the assessment command must not be run until a
genuine owner-supplied authorization record validates against the frozen protocol hash and
acknowledgments.

## Commands actually run and exact final results

| Command | Result |
| --- | --- |
| `.venv\Scripts\python.exe scripts/reproduce_phase25h_hgb.py` | Exact frozen HGB validation reconstruction; maximum metric delta `0.0`; test partition not accessed. |
| `.venv\Scripts\python.exe scripts/run_phase25h_gcn_rehabilitation.py` | 15 CUDA runs completed: 3 topologies × 5 seeds. |
| `.venv\Scripts\python.exe scripts/audit_phase25h_gcn_equivalence.py` | 15/15 historical vectors within `1e-6`; historical fitting contract remains noncompliant. |
| `.venv\Scripts\python.exe scripts/run_phase25h_synthetic_rehearsal.py` | 13 committed synthetic runs; seven model keys; four paired comparisons; no test access. |
| `.venv\Scripts\python.exe scripts/freeze_phase25h.py --check` | `PASS`; 47 dependencies; 31 models; evaluation steps 42–49 still unopened. |
| `.venv\Scripts\ruff.exe format --check .` | `748 files already formatted`. |
| `.venv\Scripts\ruff.exe check .` | `All checks passed!` |
| `.venv\Scripts\python.exe -m mypy` | `Success: no issues found in 202 source files`. |
| `.venv\Scripts\python.exe -m pytest tests/test_phase25h.py -q` | `24 passed in 7.94s`. |
| `.venv\Scripts\python.exe -m pytest -q` | `792 passed, 5 skipped, 3 warnings in 111.29s`. Skips: two pre-commit release-receipt checks and three optional Plotly dashboard checks; warnings are PyTorch transformer nested-tensor warnings. |
| `.venv\Scripts\python.exe scripts/validate_dataset_registry.py` | 11 sources valid; no acquisition claimed. |
| `.venv\Scripts\python.exe scripts/validate_dataset_cards.py` | 11/11 cards valid. |
| `.venv\Scripts\python.exe scripts/validate_evidence_matrix.py` | P1–P26 and S1 valid; local-source/exclusion/hash policy verified. |
| `.venv\Scripts\python.exe scripts/validate_master_plan.py` | P001–P200 exactly once across 24 phases; references and artifacts resolve. |
| `.venv\Scripts\python.exe -m pytest tests/test_smoke_graph.py -q` | `3 passed in 0.26s` on CPU. |
| `.venv\Scripts\python.exe scripts/validate_phase25f.py` | `PASS_PENDING_OWNER_AUTHORIZATION`; test partition not accessed. |
| `.venv\Scripts\python.exe scripts/validate_phase25g.py` | Historical `PREPARATION_BLOCKED_PROTOCOL_INCONSISTENCY` reproduced without changing Phase 25G. |
| `.venv\Scripts\python.exe scripts/validate_phase25h.py` | `PASS`; `ASSESSMENT_READY_PENDING_OWNER_AUTHORIZATION`; test partition not accessed; final assessment `NOT_EXECUTED`. |
| `git diff --check` | No whitespace errors; only line-ending conversion warnings on pre-existing modified files. |

One earlier full-suite run produced `791 passed, 5 skipped, 1 failed`: the hygiene test
correctly rejected synthetic `.npz` files under `evaluation_registry`. The files were moved
to `artifacts/phase25h/synthetic_rehearsal`, the initial receipt was archived as superseded,
and the complete suite then passed as reported above. A machine-global Python 3.13
`python -m ruff` attempt also failed because Ruff was not installed there; all registered
quality gates used the repository `.venv`.

## P001–P200 coverage and registered datasets

The canonical ledger was not changed. `validate_master_plan.py` confirms P001–P200 occur
exactly once across all 24 phases. Phase 25H adds rehabilitation evidence rather than new
canonical tasks, so `docs/master_execution_plan.md` required no regeneration.

The registry still contains exactly 11 datasets: `amlsim`, `elliptic`,
`elliptic_plus_plus`, `ibm_aml_synthetic`, `elliptic2`, `ethereum_fraud`, `amlworld`,
`ieee_cis`, `paysim`, `yelpchi`, and `amazon_fraud_graph`. Phase 25H used only the lawfully
present Elliptic development material and made no new acquisition claim.

## Unresolved source issues and blockers

- `SRC-026` remains open: the contract names `research_sources/papers/` as primary academic
  evidence, but that directory is absent in this worktree. Local-PDF inspection remains
  `PENDING_VERIFICATION`; no citation or metadata was fabricated.
- Native Elliptic feature semantics remain anonymous/semantically unresolved, so the work
  supports protocol evaluation but not semantic feature interpretation.
- Third-party paper redistribution and raw/proprietary dataset restrictions remain in force.
- The only next-step blocker for the locked retrospective assessment is genuine project-owner
  authorization bound to the active protocol hash. Phase 25H cannot self-authorize it.

## Known limitations

- The final steps 42–49 assessment, final report, and dashboard result views do not exist.
- Historical test exposure is permanent and disclosed in the assessment classification.
- Corrected GCN evidence is development-only; no assessment performance is implied.
- Historical GraphSAGE records were not rewritten. The metadata addendum corrects the root
  transformation wording while preserving historical evidence and its qualifications.
- Shuffled topology can introduce artificial self-edges within time strata; counts are
  registered per seed and the comparison is interpreted accordingly.
- Quality gates ran in the existing CPython 3.12.14 environment while Ruff and mypy target
  Python 3.11 semantics. A separate Python 3.11 runtime is installed but did not contain the
  required scientific dependencies, so an additional native-3.11 execution was not claimed.
- A clean clone cannot reconstruct uncommitted raw data or large ignored checkpoint artifacts
  by itself; those must be lawfully restored and checksum-matched before validation.

## Clean-clone reproduction commands

After cloning the revision containing Phase 25H, lawfully restore the Elliptic raw/prepared
files and frozen checkpoint artifacts referenced by `freeze_receipt.json`, then verify their
hashes through the receipt before doing any assessment work:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,ml,graph]"
.\.venv\Scripts\python.exe scripts/validate_dataset_registry.py
.\.venv\Scripts\python.exe scripts/validate_dataset_cards.py
.\.venv\Scripts\python.exe scripts/validate_evidence_matrix.py
.\.venv\Scripts\python.exe scripts/validate_master_plan.py
.\.venv\Scripts\python.exe scripts/reproduce_phase25h_hgb.py
.\.venv\Scripts\python.exe scripts/run_phase25h_gcn_rehabilitation.py --device cuda:0
.\.venv\Scripts\python.exe scripts/audit_phase25h_gcn_equivalence.py
.\.venv\Scripts\python.exe scripts/run_phase25h_synthetic_rehearsal.py
.\.venv\Scripts\python.exe scripts/freeze_phase25h.py --check
.\.venv\Scripts\ruff.exe format --check .
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\python.exe -m mypy
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/validate_phase25h.py
```

Do not run `run_phase25h_final_evaluation.py` during reproduction unless a genuine,
schema-valid project-owner authorization for the active freeze is supplied. The script's
authorization check must occur before any protected loader.

## Phase 1 boundary restatement

Phase 1 implements contracts only. It implements **no real data integration, training,
retrieval index, generated report, or dashboard**. Phase 25H is later-phase scientific
infrastructure and does not alter that Phase 1 boundary. Phase 25H itself produced
development rehabilitation artifacts and a synthetic rehearsal, but no locked final
assessment, generated final report, or assessment dashboard.

