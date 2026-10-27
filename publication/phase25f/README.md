# Phase 25F focused-paper package

This directory contains the publication projection for the focused study **When Graph Message Passing Helps—and Hurts—Cryptocurrency AML Ranking**.

The package is development-validation only. It contains six source-bound figures in SVG and PNG form and five Markdown tables. The locked Elliptic steps 42–49 partition was not accessed by the Phase 25F builder. Figure 5 therefore shows scope and registered aggregate counts, not final performance.

## Build

```powershell
.venv\Scripts\python.exe scripts\build_phase25f_publication.py
.venv\Scripts\python.exe scripts\validate_phase25f.py
```

The input and output checksums are recorded in `evaluation_registry/phase25f/publication_manifest.json`. The machine-readable development results and claim ledger are in the same registry directory.

## Contents

- `figures/figure1_framework.*`: split, model, intervention, evidence, and authorization flow.
- `figures/figure2_convergence_curves.*`: registered seed-42 validation AP curves.
- `figures/figure3_validation_model_comparison.*`: family-level validation AP.
- `figures/figure4_paired_topology_effects.*`: matched real/no-edge/shuffled effects.
- `figures/figure5_temporal_scope_pending.*`: frozen temporal scope with final results pending.
- `figures/figure6_explanation_sensitivity.*`: bounded 20-case occlusion evidence.
- `tables/`: protocol, validation results, interventions, convergence, and final-status tables.
- `references.bib`: focused BibTeX bibliography.
- `supplement.md`: model inventory, per-seed effects, controls, and explanation details.

## Authorization boundary

No file in this publication directory authorizes test access. The exact assessment classification, if execution is later authorized, is `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`.
