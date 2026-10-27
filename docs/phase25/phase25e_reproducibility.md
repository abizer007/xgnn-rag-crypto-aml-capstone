# Phase 25E Reproducibility Package

## What can be reproduced

The repository contains versioned configurations, split identifiers, run records, validators,
claim bindings, and publication projections. Large checkpoints, prediction arrays, vector indexes,
and raw or restricted data are intentionally not committed. A clean clone therefore reproduces
contract and registry checks immediately, while scientific reruns require lawful restoration of
the checksum-matching local artifacts referenced by each run.

## Recorded environment

- Project contract: Python 3.11.
- Phase 25A--25D execution environment: Python 3.12.14 (a disclosed contract mismatch).
- GPU evidence: NVIDIA RTX 4050 Laptop GPU; CUDA execution is fail closed for Phase 25 training.
- PyTorch observed in Phase 25A: 2.8.0+cu128 with CUDA 12.8.
- Seeds: 13, 29, 42, 71, and 101.
- Primary model-selection metric: validation average precision.
- New Phase 25A--25D experiments record `test_partition_accessed=false`.

Exact package versions and host metadata remain in the environment/run artifacts referenced by the
registries. CUDA runs are seed controlled, not claimed bitwise deterministic.

## Data and rights boundaries

Registered datasets remain Elliptic, Elliptic++, Elliptic2, Ethereum Fraud, AMLSim, IBM AML,
AMLworld, IEEE-CIS, PaySim, YelpChi, and Amazon Fraud Graph. No Phase 25E publication projection
adds or relabels a dataset. Dataset terms marked `PENDING_VERIFICATION` do not authorize raw-data
redistribution. AMLSim is controlled synthetic evidence; its alerts are not adjudicated criminal
cases. Unknown labels are never converted to benign labels.

## Split and model-selection policy

Split identities and checksums are immutable. Preprocessing is fit on permitted training data only.
Validation AP selects checkpoints; test data must not influence training, preprocessing, threshold
selection, calibration, or model selection. Calibration mappings are model/checkpoint specific and
must not be transferred to newly selected extended models. Historical exposed test evidence is not
described as pristine confirmation.

## Publication regeneration

The publication projection performs no fitting, inference, retrieval, calibration, or test access:

```powershell
.venv\Scripts\python.exe scripts\build_phase25e_publication.py
.venv\Scripts\python.exe -m pytest tests\test_phase25e_publication.py -q
```

It regenerates:

- `evaluation_registry/phase25e/claim_to_evidence.json`
- `evaluation_registry/phase25e/publication_manifest.json`
- `paper/tables/phase25e/dataset_specific_results.md`
- three source-bound SVG figures in `paper/figures/phase25e/`

The manifest records SHA-256 and byte size for every input and output. A changed source changes the
manifest rather than silently preserving a stale numerical claim.

## Scientific reproduction commands

After restoring legally obtained data and ignored artifacts to their recorded paths:

```powershell
.venv\Scripts\python.exe scripts\validate_phase25a.py --real-local
.venv\Scripts\python.exe scripts\validate_phase25b.py --real-local --require-complete
.venv\Scripts\python.exe scripts\validate_phase25c.py --require-complete
.venv\Scripts\python.exe scripts\validate_phase25_overnight.py --require-cuda --require-smoke
.venv\Scripts\python.exe scripts\validate_phase25d.py
.venv\Scripts\python.exe scripts\validate_master_plan.py
.venv\Scripts\python.exe scripts\validate_dataset_registry.py
.venv\Scripts\python.exe scripts\validate_evidence_matrix.py
```

The standalone extended CETRA-RARE command is documented by the Phase 25E scheduler workstream. It
requires the GPU and is not part of general software-quality checks.

## Reproduction limitations

- Raw/proprietary inputs and large scientific artifacts are external to Git.
- Python 3.11 execution is not verified by the frozen Phase 25 records.
- Historical Phase 20 detects a genuine frozen-receipt mismatch caused by later dashboard changes;
  the receipt must not be rewritten.
- Human retrieval judgments and real generated reports cannot be reproduced because they do not
  yet exist in the frozen evidence.
- The Phase 25C/D results are development/validation evidence, not an untouched final assessment.
