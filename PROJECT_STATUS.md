# CETRA-AML project status

## Current checkpoint

**Phase 21 — `EVAL-PATH-2 — PARTIAL_PREDICTIVE_EVALUATION_COMPUTE_OR_DATA_BLOCKED`**

Phase 21 replayed 46 checksum-verified prediction/checkpoint pairs, completed seven five-seed studies (28 new fits plus seven reused seed-42 runs), performed five paired statistical comparisons, and evaluated six missing-measurement robustness cells. Full scientific readiness is **false**. P160 and P161 remain dependency-blocked, and no Phase 22 execution is authorized.

Authoritative detail: [Phase 21 report](docs/phase_21_report.md) · [verification](evaluation_registry/phase21_verification.json)

## Ledger coverage

The source of truth is [`planning/master_work_breakdown.yaml`](planning/master_work_breakdown.yaml), with the generated view in [`docs/master_execution_plan.md`](docs/master_execution_plan.md).

| Status | Count |
|---|---:|
| `complete` | 99 |
| `PARTIAL` | 4 |
| `partial` | 44 |
| `planned` | 53 |
| **Total** | **200** |

P151–P153 and P166–P168 have completed evidence. P154–P165 contain partial or dependency-limited lanes. P160 requires a frozen human relevance set and canonical retriever; P161 requires real generated reports and human quality assessment. P169–P200 remain unexecuted.

## Evidence and limitations

- AP is the primary predictive metric; ROC-AUC, minority metrics, MCC, Brier, ECE, prevalence, and positive counts are recorded where defined.
- New neural five-seed results combine historical CPU seed-42 execution with new CUDA runs, so the dispersion is not pure seed uncertainty.
- Inductive, transfer, Bitcoin-to-Ethereum, full-pipeline latency, human usefulness, demographic fairness, and complete RAG/report evaluation are unavailable or not scientifically evaluable.
- Historical test exposure precedes Phase 21; the results are not a pristine confirmatory claim.
- Dataset rights, source conflicts, feature semantics, and local-data licensing remain explicit registry issues.
- Research scores and explanations are not legal, sanctions, ownership, or criminal-conduct determinations.

## Repository and phase report

The repository contains the contracts, registries, validators, phase artifacts, model/evaluation code, knowledge-corpus and retrieval infrastructure, grounded-report contracts, dashboard infrastructure, and Phase 21 evaluation records accumulated through this checkpoint. Phase reports are historical handoffs; the root status and Phase 21 report define the current state.

See the [documentation hub](docs/README.md), [results summary](docs/results_summary.md), [reproducibility guide](docs/reproducibility.md), and [source audit](research_registry/source_audit.yaml).

## Phase 1 contract boundary

Phase 1 defined contracts and registries only. The repository now contains later-phase research infrastructure and evidence, but no claim should be inferred beyond the artifact-backed status recorded in the ledger and phase reports. In particular, absent or blocked evidence must remain absent or blocked; this repository does not silently promote planned work to completed science.
