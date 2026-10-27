# Phase 25G completion report

## Outcome

Phase 25G is complete as a preparation-only independent assessment and publication addendum. It did not execute the locked retrospective assessment. Status: `PREPARATION_BLOCKED_PROTOCOL_INCONSISTENCY`. Final readiness: `NOT_READY_FOR_SUBMISSION`.

No owner authorization receipt exists. No steps 42-49 labels or feature arrays were decoded, no final predictions were generated, and no final-assessment record was created. The immutable Phase 25F evidence was preserved, including a byte-identical pre-Phase25G manuscript archive.

## Repository tree for this change

```text
docs/phase25/
  phase25g_completion_report.md
  phase25g_freeze_integrity.md
  phase25g_independent_review.md
  phase25g_temporal_robustness.md
  phase25g_topology_conclusions.md
evaluation_registry/phase25g/
  preparation_status.json
  publication_manifest.json
paper/
  archive/manuscript_pre_phase25g.md
  manuscript.md
publication/phase25g/
  README.md
  supplement.md
  tables/table1_dataset_and_split.md
  tables/table2_model_configurations.md
  tables/table3_convergence.md
  tables/table4_validation_results.md
  tables/table5_paired_topology.md
  tables/table6_final_assessment_status.md
  tables/table7_temporal_robustness_status.md
  tables/table8_operational_decision_status.md
  tables/table9_explanation_diagnostics.md
scripts/
  build_phase25g_publication.py
  prepare_phase25g.py
  validate_phase25g.py
src/cetra_aml/evaluation/
  phase25g.py
  phase25g_validation.py
src/cetra_aml/schemas/
  phase25g_preparation.schema.json
  phase25g_publication_manifest.schema.json
tests/
  test_phase25g.py
```

## Created or changed files

All files in the tree above are new except `paper/manuscript.md`, which was updated to incorporate the independent audit and keep final results explicitly unexecuted. `paper/archive/manuscript_pre_phase25g.md` is byte-identical to the pre-edit manuscript at SHA-256 `20f79ae53ed3ea549c12b20836a978e88bab1ad9a67b54a9fab8adca63a91902`.

The repository already contained unrelated and preceding Phase 25 work in the dirty worktree. It was preserved and not reset.

## Evidence and acceptance-gate result

- Frozen receipt, protocol, raw source hashes, prepared dataset, preprocessing artifact, split artifact, and split fingerprint: PASS.
- Checkpoint hashes and CPU restoration: 31/31 PASS.
- Neural stored-validation reproduction: 30/30 PASS.
- HGB independent validation reproduction: `UNAVAILABLE` because its validation vector was not preserved.
- Authorization firewall: PASS; locked partition not opened.
- Model/seed/topology matrix: PASS.
- Temporal graph ordering and functional path audit: PASS with strict scope conflict.
- Complete frozen dependency closure: FAIL.
- Assessment output contract: FAIL.
- Schema enforcement: FAIL.
- Transactional/resumable recovery: FAIL.
- H1-H4 final assessment: `NOT_EXECUTED`.
- Submission readiness: `NOT_READY_FOR_SUBMISSION`.

The detailed eight-finding disposition is in `phase25g_freeze_integrity.md` and the machine-readable preparation record.

## Commands actually run and exact results

- `.venv\Scripts\python.exe scripts\prepare_phase25g.py`: PASS; wrote a schema-valid preparation record; 31/31 checkpoint hashes and CPU restores passed; 30/30 preserved neural validation records reproduced; HGB validation vector `UNAVAILABLE`; assessment `NOT_EXECUTED`; locked partition not accessed.
- `.venv\Scripts\python.exe scripts\build_phase25g_publication.py`: PASS; created 11 publication outputs and a schema-valid manifest referencing 12 immutable Phase 25F figure files.
- `.venv\Scripts\python.exe scripts\validate_phase25g.py`: PASS; status `PREPARATION_BLOCKED_PROTOCOL_INCONSISTENCY`, 31 restores, 30 prediction reproductions, 8 findings, no authorization, no test access, readiness `NOT_READY_FOR_SUBMISSION`.
- `.venv\Scripts\python.exe -m pytest tests\test_phase25g.py tests\test_phase25f.py -q`: PASS, 9 passed. The initial run reported one Python invalid-escape warning in the publication builder; the escape was corrected before final verification.
- `.venv\Scripts\python.exe -m ruff format --check .`: PASS, 730 files already formatted.
- `.venv\Scripts\python.exe -m ruff check .`: PASS, all checks passed.
- `.venv\Scripts\python.exe -m mypy`: initial run found one redundant cast in `phase25g.py`; after correction, PASS with no issues in 198 source files.
- `.venv\Scripts\python.exe scripts\validate_dataset_registry.py`: PASS, all 11 sources have explicit access/licence states, adapters, and cards; no acquisition claimed.
- `.venv\Scripts\python.exe scripts\validate_dataset_cards.py`: PASS, 11/11 cards contain the required provenance, lifecycle, semantics, leakage, validation, checksum, and responsible-use fields.
- `.venv\Scripts\python.exe scripts\validate_evidence_matrix.py`: PASS, P1-P26 and S1 present; third-party PDF exclusion and available local hashes verified.
- `.venv\Scripts\python.exe scripts\validate_master_plan.py`: PASS, P001-P200 exactly once across 24 phases; references and artifacts resolve.
- `.venv\Scripts\python.exe -m pytest tests\test_smoke_graph.py -q`: PASS, 3 passed in 3.89 seconds.
- `.venv\Scripts\python.exe -m pytest -q`: PASS, 768 passed and 5 skipped in 189.39 seconds. The three warnings are existing PyTorch nested-tensor warnings. Two release-receipt checks are intentionally skipped for the pre-commit worktree receipt; three Phase 20 tests are skipped because optional Plotly is not installed.
- `git diff --check`: PASS after the final generated package was rebuilt.

## P001-P200 coverage

Coverage is 200/200 canonical identifiers: P001-P200 each appear exactly once across 24 phases, and every registered reference and artifact path resolves. The ledger and generated master execution plan were not edited by Phase 25G. Phase 25G adds an independent gate over the Phase 25F frozen assessment; it does not declare any planning task complete without artifact evidence.

## Registered datasets

No dataset was added, removed, or reclassified. The Phase 25G audit uses the existing registered Elliptic prepared artifact `elliptic_bitcoin_v1` / split `elliptic_temporal_v1` and verifies registered raw, prepared, preprocessing, split, and fingerprint hashes. Unknown labels remain context-only and are never mapped to benign.

## Unresolved source issues

`research_sources/papers/` is absent from this checkout, as already recorded in `research_registry/source_audit.yaml` under `SRC-026`. Local primary-PDF verification is therefore unavailable. The live bibliography recheck was partial. No conflict was silently reconciled: the frozen strict-access rule and the Phase 25A/B full-tensor scope are recorded as a blocking inconsistency in the machine preparation record and Phase 25G reports.

## Next-phase blockers

- Resolve the GCN tensor-scope/protocol conflict in a new protocol version.
- Freeze every transitive evaluator dependency and a reproducible repository state.
- Strengthen and enforce authorization/assessment schemas.
- Complete the prescribed temporal and paired output contract.
- Add atomic assessment staging or validated resume behavior.
- Refreeze and independently validate before seeking owner authorization.

## Known limitations

- One graph and one chronological split do not establish cross-dataset generalization.
- Five matched seeds describe optimization variation, not independent graph replication.
- The HGB validation vector is unavailable for independent reproduction.
- The registered shuffle introduces artificial self-edges.
- GraphSAGE audit wording is inaccurate in ten metadata records, although checkpoint computation is unaffected.
- Temporal performance, operational alert-budget behavior, and final hypotheses remain unmeasured.
- Citation verification is constrained by the absent local paper bundle and partially inaccessible live sources.

## Clean-clone reproduction commands

The following commands reproduce Phase 25G only after the repository's already-required environment and noncommitted frozen artifacts are restored at their registered paths:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev]"
.venv\Scripts\python.exe scripts\prepare_phase25g.py
.venv\Scripts\python.exe scripts\build_phase25g_publication.py
.venv\Scripts\python.exe scripts\validate_phase25g.py
.venv\Scripts\python.exe -m pytest tests/test_phase25g.py -q
```

A Git clean clone at the receipt's recorded commit is not by itself sufficient to reproduce the frozen Phase 25F evaluator because the current receipt omits transitive dependency state. That is a confirmed blocker, not an omitted setup step.

## Phase 1 scope restatement

Phase 1 implements contracts only. It implements no real data integration, training, retrieval index, generated report, or dashboard. The current Phase 25G work audits later-phase frozen evidence and publication contracts; it does not retroactively change that Phase 1 boundary.
