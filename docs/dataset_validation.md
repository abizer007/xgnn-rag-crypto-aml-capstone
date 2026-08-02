# Dataset Validation

Validation has four independent levels:

1. File: required files, extension, non-zero size, duplicate content, archive safety and SHA-256.
2. Schema: required fields, identifiers, dtypes/nullability contracts, label domains, timestamps and relations.
3. Semantic: edge/label/membership references, directedness, feature alignment, unknown labels and source typologies.
4. Research integrity: provenance, no unknown-to-benign mapping, no silent row loss or source overwrite, and no real/synthetic/cross-domain mischaracterization.

Reports validate against `dataset_validation_report.schema.json`. Errors return non-zero
CLI status; warnings (for example, the YelpChi/Amazon cross-domain warning) remain visible.
Fixture validation is part of default offline CI. Dataset-specific integration tests use
the actual local directories when present and assert the declared complete/partial/blocked
state. `scripts/validate_phase3.py` checks the role schema, inventory totals, all prepared
AMLSim checksums, splits, graph/features, and motif library without weakening blocked states.

Statistics are computed from the actual payload being inspected and carry a fixture flag.
Absent real files produce `NOT_AVAILABLE`; registry/source-paper numbers are documented as
source-derived expectations, never local observations.
