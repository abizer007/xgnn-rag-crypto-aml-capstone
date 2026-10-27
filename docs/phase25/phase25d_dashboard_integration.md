# Phase 25D Dashboard Integration

Integration mode: `READ_ONLY_PHASE25D_SCIENTIFIC_STATUS_SIDECAR`; status: `PARTIAL_STATUS_INTEGRATION`.

The dashboard scientific-status adapter reads only schema-valid Phase 25D registry records and verifies the preservation/model/explanation/calibration/retrieval status. It exposes model identity, validation-only provenance, calibration status, graph explanation method/quality summaries, retrieval snapshot identity, and explicit missing-report reasons.

Phase 25D validation cases are not silently mapped onto Phase 19 case identities. Accordingly, per-case binding is not performed. Missing calibrated scores, explanations, qrels, or generated reports render as unavailable; synthetic placeholders are prohibited.

Case binding status: `NOT_PERFORMED_PHASE25D_RESULTS_ARE_VALIDATION_COHORT_EVIDENCE_NOT_PHASE19_CASE_IDENTITIES`.
