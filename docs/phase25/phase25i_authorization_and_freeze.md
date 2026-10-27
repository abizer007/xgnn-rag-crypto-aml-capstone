# Phase 25I authorization and freeze report

## Outcome

The bounded Phase 25I preflight passed on 2026-10-26. The active protocol is
`phase25h_elliptic_retrospective_v2`, and the independently recomputed SHA-256 is
`1f6ae3a1f558cf1f7d7541c843baa5f171a721fa6ab6537cc7d4aa1cbbd0cfbc`.

Project-owner authorization is absent. The frozen retrospective assessment therefore remains
`NOT_EXECUTED`, native Elliptic steps 42--49 remain unopened by Phase 25I, and the readiness
classification remains `ASSESSMENT_READY_PENDING_OWNER_AUTHORIZATION`.

## Freeze verification

| Check | Verified result |
| --- | --- |
| Active protocol | `phase25h_elliptic_retrospective_v2` |
| Protocol SHA-256 | `1f6ae3a1f558cf1f7d7541c843baa5f171a721fa6ab6537cc7d4aa1cbbd0cfbc` |
| Protocol hash versus active receipt | Match |
| Frozen dependency count | 47 |
| Dependency-closure SHA-256 | `bf1a1847a3d0f94a06a61da80fb9b7d92fcf614f038768b7d4291a02a65f3398` |
| Selected model count | 31 |
| Registered model/topology families | 7 |
| Corrected strict-scope GCN runs | 15; five seeds for each of real, no-edge, and shuffled topology |
| HGB validation reproduction | Exact; maximum metric delta `0.0` |
| Historical GCN equivalence | 15/15 within tolerance; historical fitting contract remains noncompliant |
| Synthetic rehearsal | Passed; 13 synthetic runs; no test access |
| Assessment output directory | Absent |
| Final summary and execution manifest | Absent |
| Final assessment status | `NOT_EXECUTED` |
| Phase 25I test-partition access | `false` |

The following mandated commands both passed:

```powershell
.venv\Scripts\python.exe scripts\freeze_phase25h.py --check
.venv\Scripts\python.exe scripts\validate_phase25h.py
```

The freeze check reported 47 matching dependencies, 31 selected models, evaluation steps
42--49, `authorization_present=false`, and `test_partition_accessed=false`. The evidence
validator reported `status=PASS`, `final_assessment_status=NOT_EXECUTED`,
`owner_authorization_present=false`, and
`readiness_classification=ASSESSMENT_READY_PENDING_OWNER_AUTHORIZATION`.

## Authorization boundary

The only authorization-related file present is the deliberately non-authorizing template:

`configs/models/phase25h/owner_authorization.template.json`

No owner authorization receipt exists at
`evaluation_registry/phase25h/owner_authorization.json`, and no alternative owner-created
receipt was found in the Phase 25H configuration, registry, or artifact trees. The template
contains pending placeholders and `authorized_by_project_owner=false`; it cannot authorize
assessment access.

The runner validates the active freeze and then validates the supplied owner receipt before
its first protected-loader call. Phase 25I did not invoke the runner.

## Exact owner handoff

The project owner must personally create a receipt from the template. The receipt must
validate against `src/cetra_aml/schemas/phase25h_authorization.schema.json`, contain no
additional properties, and provide all of the following:

| Field | Required value or rule |
| --- | --- |
| `schema_version` | `2.0.0` |
| `protocol_id` | `phase25h_elliptic_retrospective_v2` |
| `protocol_sha256` | `1f6ae3a1f558cf1f7d7541c843baa5f171a721fa6ab6537cc7d4aa1cbbd0cfbc` |
| `authorized_by_project_owner` | `true` |
| `project_owner_identifier` | Genuine owner identifier of at least three characters; not a pending or unknown placeholder |
| `authorized_at` | Genuine timezone-aware ISO 8601 date-time ending in `Z` or an explicit UTC offset |
| `historical_test_exposure_acknowledgment` | `I AUTHORIZE THE PHASE 25H FROZEN RETROSPECTIVE ASSESSMENT AND ACKNOWLEDGE PERMANENT HISTORICAL TEST EXPOSURE` |
| `assessment_scope` | `ELLIPTIC_NATIVE_STEPS_42_49_FROZEN_RETROSPECTIVE_ASSESSMENT_ONLY` |
| `no_retuning_acknowledgment` | `I ACKNOWLEDGE THAT ASSESSMENT LABELS WILL NOT BE USED FOR RETUNING, MODEL REPLACEMENT, THRESHOLD SELECTION, OR SELECTIVE REPORTING` |

After the owner saves that genuine receipt, the authorized execution command is:

```powershell
.venv\Scripts\python.exe scripts\run_phase25h_final_evaluation.py --authorization-receipt evaluation_registry\phase25h\owner_authorization.json --device cuda:0
```

The receipt path is a command-line input rather than a hard-coded path. The path above is the
repository convention recommended for the owner-created receipt. Before executing, rerun the
two freeze-verification commands in this report. Any protocol, dependency, data, checkpoint,
split, preprocessing, threshold, schema, or evaluator drift requires a new protocol version
and renewed owner authorization; it must not be repaired by changing the active freeze in
place.

## Phase 25I gate state

- I-GATE-01 and I-GATE-02 pass: Phase 25H evidence is preserved and the active freeze verifies.
- I-GATE-04 passes for this preflight: Phase 25I did not access the assessment partition.
- I-GATE-03 and authorization-dependent gates I-GATE-05 through I-GATE-10 and I-GATE-13
  remain pending. They are not classified as passed.
- No assessment predictions, final metrics, temporal results, hypothesis dispositions,
  publication package, claim-to-evidence update, or final-results manuscript was created.

