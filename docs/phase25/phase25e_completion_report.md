# Phase 25E Completion Report

## Status

The final classification is **`CONDITIONAL_RESEARCH_MANUSCRIPT_READY` /
`SCIENTIFICALLY_PARTIAL`**. The software and evidence package is ready for supervisor review;
scientific closure remains blocked by pending matched training and external human evidence.

## Completed implementation

- A source-bound claim-to-evidence matrix covering detection, topology, RARE, explainability,
  calibration, subgraph integrity, retrieval, and generation status.
- Dataset-specific publication tables and dependency-free SVG figures generated from registered
  numerical evidence.
- A reconstructed technical manuscript that separates model implementation from scientific
  validation and preserves negative findings.
- Final detection evidence, reproducibility instructions, and a ten-category independent audit.
- The matched extended CETRA-RARE queue, scheduler hardening, operational-validity consolidation,
  explainability consolidation, and retrieval annotation package are documented by their dedicated
  Phase 25E workstreams.
- A genuine two-epoch RTX 4050 interruption/resume smoke passed; no long scientific training was
  run interactively.

## Scientific conclusions

1. Elliptic feature-only validation AP exceeds the evaluated graph-dependent families. Real edges
   outperform shuffled topology but not the strongest no-edge/feature-only controls.
2. Corrected CETRA-MoTIF is trainable. Extended inverse-frequency training improves mean AP to
   0.711952 but increases seed dispersion.
3. CETRA-RARE's original matched five-seed AP is 0.727044 and exceeds inverse-frequency BCE in every
   original seed. Extended superiority remains inconclusive until its five matched runs complete.
4. Graph explanations measure bounded checkpoint sensitivity, not causal laundering mechanisms.
5. Extremely low aggregate calibrated ECE is majority dominated and must be accompanied by
   positive counts, alert-budget performance, and score-support diagnostics.
6. Near-perfect subgraph results are construction-coupled synthetic evidence with material shortcut
   risk.
7. Retrieval is structurally audited. The sealed 1,365-item pool has ANN_A=281 and ANN_B=0
   validated partial judgments; these are not complete qrels and none were used for metrics.
   Genuine generation and semantic grounding remain blocked by zero real reports.
8. The dashboard may present dataset-specific evidence only; it must not combine Elliptic, AMLSim,
   Ethereum, and literature identities into a fictional case.

## Publication artifacts

```text
docs/phase25/
  phase25e_detection_evidence.md
  phase25e_reproducibility.md
  phase25e_independent_scientific_audit.md
  phase25e_completion_report.md
evaluation_registry/phase25e/
  extended_rare/{queue_state,summary,gpu_smoke,preflight}.json
  explainability_evidence.json
  operational_validity.json
  retrieval_and_grounding.json
  annotation_package_manifest.json
  claim_to_evidence.json
  publication_manifest.json
  verification.json
publication/phase25e/
  tables/dataset_specific_results.md
  figures/*.svg
configs/models/phase25e/extended_rare.yaml
scripts/{build_phase25e_evidence,build_phase25e_publication}.py
scripts/{start_phase25e_rare.ps1,validate_phase25e_rare.py,validate_phase25e.py}
src/cetra_aml/evaluation/{phase25e,phase25e_evidence}.py
src/cetra_aml/schemas/{phase25e_evidence,phase25e_publication}.schema.json
tests/test_phase25e*.py
paper/archive/manuscript_pre_phase25e.md
paper/manuscript.md
```

## Verification record

A check not listed must not be inferred to have passed. Long GPU training is deliberately excluded
from the general quality gates.

| Command | Exact result |
|---|---|
| `build_phase25e_evidence.py` | PASS; three records regenerated; retrieval correctly blocked |
| `build_phase25e_publication.py` | PASS; eight claims, one table, three SVG figures and manifest generated |
| `validate_phase25e_rare.py --write` | PASS; exactly five matched RARE seeds and five extended comparators |
| `validate_phase25e.py` | `PASS_WITH_DISCLOSED_EXTERNAL_BLOCKERS` |
| Phase 25E focused pytest | 7 passed |
| Overnight plus Phase 25E RARE queue pytest | 8 passed |
| `ruff format --check .` | 688 files already formatted |
| `ruff check .` | all checks passed |
| `mypy src` | success; 191 source files |
| full `pytest -q` | 759 passed, 5 skipped, 3 warnings in 33.56 s |
| master plan plus render check | PASS; P001--P200 exactly once; 24 phases; rendered plan current |
| dataset-registry validator | PASS; all 11 sources explicit |
| evidence-matrix validator | PASS; P1--P26 and S1 present |
| Phase 25A validator | PASS; 2 runs |
| Phase 25B validator | PASS; 25 identities, 24 new runs, CUDA smoke PASS |
| Phase 25C validator | PASS; 50 successful records |
| Phase 25D validator | PASS; 10 records, 510 preserved files, 20 explanation cases |
| overnight validator | PASS; 22 eligible, 6 successful, RTX 4050 smoke PASS |
| Phase 15 retrieval validator | READY; 48 queries, 228 runs, no lineage/leakage failure |
| CPU graph smoke | 3 passed |
| dashboard/Phase 25D--E focused pytest | 8 passed, 3 Plotly-dependent skips |
| `git diff --check` | PASS; line-ending conversion warnings only |

The frozen Phase 20 receipt validator produced the expected historical failure
`DASHBOARD_IMPLEMENTATION_CHANGED:.streamlit/config.toml`. It was not rewritten to hide drift.
During integration, publication tests initially exposed an incorrect queue-summary key; the key was
fixed and affected tests passed 4/4 on rerun.

## P001--P200 and registered datasets

Phase 25E does not modify the immutable plan ledger. The last verified coverage is `complete=117`,
`partial=58`, `PARTIAL=4`, `planned=21`, total 200. Registered datasets remain Elliptic, Elliptic++,
Elliptic2, Ethereum Fraud, AMLSim, IBM AML, AMLworld, IEEE-CIS, PaySim, YelpChi, and Amazon Fraud
Graph. No dataset, label, or split is changed by the publication projection.

## Unresolved source issues and blockers

- The original external review artifact is unavailable.
- Python 3.11 execution is unverified; the frozen Phase 25 execution used Python 3.12.14.
- Dataset rights and some anonymous/aggregate feature semantics remain unresolved.
- Historical Elliptic test exposure prevents pristine confirmation.
- The fair extended CETRA-RARE comparison is pending until five real matched runs complete.
- A second independent annotator, adjudication and frozen qrels remain absent. The 281 partial
  ANN_A judgments are progress evidence only and were not used for metrics.
- Real generated reports, semantic grounding assessment and blinded investigator usefulness
  evidence are absent.
- Clean-clone scientific reproduction requires lawful restoration of ignored raw data, predictions,
  checkpoints, and indexes.

## Clean-clone reproduction

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev,phase5,phase7,retrieval,dashboard]"
.venv\Scripts\python.exe scripts\build_phase25e_evidence.py
.venv\Scripts\python.exe scripts\build_phase25e_publication.py
.venv\Scripts\python.exe scripts\validate_phase25e_rare.py --write
.venv\Scripts\python.exe scripts\validate_phase25e.py
.venv\Scripts\python.exe -m pytest
```

Scientific reruns additionally require the lawful, checksum-matching external artifacts enumerated
in `docs/phase25/phase25e_reproducibility.md`.

Phase 1 itself implemented contracts only: no real data integration, training, retrieval index,
generated report, or dashboard. Later phases add bounded implementations and evidence; Phase 25E
does not retroactively change that Phase 1 boundary. Phase 25E itself executed only a two-epoch GPU
smoke, not the pending five-run scientific benchmark.
