# Phase 25H post-assessment verification

## Decision

**PASS.** The already committed 31-run assessment is scientifically reproducible from preserved predictions. No inference, training, retuning, checkpoint replacement, or threshold selection was performed.

Permanent classification: `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`.

The historical `scripts/validate_phase25h.py` is a non-assessment validator. Its rejection of a present owner-authorization receipt is expected after assessment and is not used as a post-assessment quality gate.

## Verified boundaries

- `P25H-POST-001` — **PASS**: Protocol and all 47 frozen dependency byte streams match the freeze receipt.
- `P25H-POST-002` — **PASS**: Owner authorization is schema-valid, timezone-aware, scope-bound, and protocol-bound.
- `P25H-POST-003` — **PASS**: Execution manifest is COMMITTED with 31/31 runs, no recovery, genuine data, and authorized test access.
- `P25H-POST-004` — **PASS**: All 31 model identities, thresholds, prediction hashes, completion receipts, schemas, and per-run metrics verify.
- `P25H-POST-005` — **PASS**: All predictions align to the immutable authorized split: 8,841 rows, 408 positives, native steps 42-49.
- `P25H-POST-006` — **PASS**: All aggregate checksums, family summaries, temporal records, rankings, and paired comparisons reproduce.
- `P25H-POST-007` — **PASS**: Six neural families contain all five registered seeds; the HGB result is the one deterministic fixed-threshold run.
- `P25H-POST-008` — **PASS**: Development-to-assessment deltas are source-bound to the Phase 25F development record and verified Phase 25H aggregates.
- `P25H-POST-009` — **PASS**: Alert budgets, class prevalence, threshold reuse, temporal membership, and topology effects were recomputed from preserved predictions.
- `P25H-POST-010` — **PASS**: The historical scripts/validate_phase25h.py remains a non-assessment validator and is intentionally not used for lifecycle closure.

## Evidence totals

- Protocol: `phase25h_elliptic_retrospective_v2`
- Protocol SHA-256: `1f6ae3a1f558cf1f7d7541c843baa5f171a721fa6ab6537cc7d4aa1cbbd0cfbc`
- Committed runs: 31/31
- Assessment rows: 8,841
- Illicit positives: 408 (4.615%)
- Independent recomputation failures: 0
- `UNVERIFIED` calculations: 0

## Lifecycle note

The execution manifest records one `staging_directories_ignored` identifier. The finalizer computed this field while its own aggregate staging directory existed and then atomically promoted that directory; no such incomplete staging directory remains. Recovery count is zero, and this verifier neither deletes nor rewrites staging evidence.
