# Phase 25F reproducibility guide

## Reproduction boundary

The development publication can be rebuilt offline without opening the locked Elliptic partition. Final assessment cannot be reproduced or executed without a project-owner authorization receipt that validates against the frozen protocol hash and historical-exposure acknowledgment.

## Frozen identities

- Protocol: `phase25f_elliptic_frozen_retrospective_v1`
- Assessment class: `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`
- Dataset artifact SHA-256: `7b7fd1864f0f7e948d38ddd06850514ef43382f605dc7367663bb9575265f5f1`
- Split fingerprint: `e74501dfbe7974182a75b2e717757b0b8260500854d60f86ca7b9bbd19610b04`
- Split-index SHA-256: `716e8e4afa45c2f711f08a0fbee08c30689025aedca6f8d5560e6531ee30eee3`
- Preprocessing SHA-256: `3ff4b0f94d68504c075377a6fb05249c273091dc525866cdedfa2ef00e3fef35`
- Frozen model count: 31
- Neural seeds: 13, 29, 42, 71, 101

## Environment

- Python 3.11-compatible project contracts; use the repository virtual environment.
- Default validation and publication commands are CPU-compatible and offline.
- CUDA is needed only if an owner later authorizes the neural final assessment on GPU.
- Raw data and model artifacts must already be present with the registered hashes.

## Clean-clone development reproduction

After cloning, restore only the locally authorized dataset and checkpoint artifacts to their registered paths. Do not commit or redistribute raw datasets or large checkpoints.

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

The publication builder reads frozen development run records and learning curves. It does not import or call the split-index loader. Its manifest fingerprints 66 inputs and 23 publication outputs.

## Full quality checks

```powershell
.venv\Scripts\python.exe -m ruff format --check .
.venv\Scripts\python.exe -m ruff check .
.venv\Scripts\python.exe -m mypy src tests
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe scripts\validate_dataset_registry.py
.venv\Scripts\python.exe scripts\validate_dataset_cards.py
.venv\Scripts\python.exe scripts\validate_evidence_matrix.py
.venv\Scripts\python.exe scripts\validate_master_plan.py
.venv\Scripts\python.exe -m pytest tests\test_smoke_graph.py -q
```

Only commands actually executed in the completion report should be interpreted as verified for the current checkout.

## Authorization workflow

The template at `configs/models/phase25f/owner_authorization.template.json` intentionally does not authorize execution. A valid receipt must:

1. set `authorized_by_project_owner` to true;
2. identify the authorizing project owner;
3. include an authorization timestamp;
4. repeat the exact acknowledgment in the frozen protocol;
5. bind the current protocol SHA-256.

After and only after that receipt exists, the exact command is:

```powershell
.venv\Scripts\python.exe scripts\run_phase25f_final_evaluation.py --authorization-receipt evaluation_registry\phase25f\owner_authorization.json
```

Authorization validation happens before loading test indices. Threshold retuning, model replacement, retraining, and hypothesis changes are forbidden after assessment.

## Expected current result

- Freeze check: pass with 31 models.
- Owner authorization: absent.
- Phase 25F test access: false.
- Development evidence: 31 records and seven aggregate families.
- Final test metrics: unavailable.
- Publication status: supervisor-review draft pending authorization.

## Known non-portable inputs

The repository may omit raw datasets and large checkpoint files. A clean clone without those authorized local artifacts cannot validate the freeze receipt or reproduce figures from source records. That is an artifact-availability limitation, not permission to synthesize replacements.
