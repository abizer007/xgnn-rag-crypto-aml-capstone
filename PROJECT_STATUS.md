# CETRA-AML project status

## Current checkpoint

**Phase 25H post-assessment verification complete; publication package requires human review.**

The final focused Elliptic assessment contains 31 frozen runs over seven model families, 8,841 labeled transactions, 408 illicit positives, and native steps 42–49. Independent recomputation from preserved predictions passed with zero unverified calculations.

Permanent classification: `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`.

The strongest pooled assessment AP is HGB at 0.536940. Real-edge GCN is below no-edge GCN by 0.130358 AP but above the registered shuffled-edge GCN by 0.213953 AP. Real-edge GraphSAGE is above no-edge GraphSAGE by 0.014068 AP, reversing its development direction.

Authoritative detail: [research results](docs/research/RESEARCH_RESULTS.md), [post-assessment verification](docs/phase25/phase25h_post_assessment_verification.md), and [publication readiness](publication/phase25h/publication_readiness.md).

## Canonical P001–P200 coverage

The immutable source is [`planning/master_work_breakdown.yaml`](planning/master_work_breakdown.yaml); [`docs/master_execution_plan.md`](docs/master_execution_plan.md) is generated from it.

| Status | Count |
|---|---:|
| `complete` | 117 |
| `PARTIAL` | 4 |
| `partial` | 58 |
| `planned` | 21 |
| **Total** | **200** |

Phase 25 is a later corrective/publication program outside the original 200-task numbering. It does not rewrite historical task states.

## Component status

- Dataset registry: 11 sources with explicit access, licence, preparation, and evidence states.
- CETRA-MoTIF: corrected five-seed synthetic development evidence complete.
- CETRA-RARE: original matched study complete; extended comparison inconclusive.
- CETRA-GUARD: implemented candidate; superiority unsupported.
- Elliptic final study: frozen retrospective assessment complete and independently verified.
- Explainability: feature evidence plus bounded graph sensitivity; semantic/causal claims unsupported.
- Retrieval: infrastructure and provenance complete; human relevance evaluation incomplete.
- Generated reports: zero real outputs; semantic grounding evaluation blocked.
- Dashboard: local research interface implemented; scientific-status integration partial and operational validation incomplete.
- Technical manuscript: compiled; author/venue/submission review required.

## Publication and privacy boundary

Public source, tests, schemas, aggregate evidence, figures, manuscript source/PDF, report source, and presentation source are suitable for release. Raw datasets, checkpoints, private predictions, vector indexes, raw authorization records, student-ID/signature documents, third-party source PDFs, caches, and duplicate archives remain excluded.

## Scientific limitations

- Historical test exposure is permanent.
- One graph, one retrospective interval, and five neural seeds limit inference.
- Low-support time steps are unstable.
- The shuffled topology control is imperfect.
- Results across incompatible prediction units are not pooled.
- No causal, calibrated, operational-deployment, universal-GNN, or legal-determination claim is supported.

## Historical Phase 1 boundary

Phase 1 implemented contracts only: no real data integration, training, retrieval index, generated report, or dashboard. Later phases added those implementation paths and evidence; they do not retroactively change the Phase 1 completion claim.
