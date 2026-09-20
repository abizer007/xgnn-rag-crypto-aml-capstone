# Phase16 artifact inventory

Created in this change (directories list generated children):

```text
docs/phase16_relevance_dataset_card.md
docs/phase16_synthetic_practice.md
docs/phase_16_annotation_guidelines.md
docs/phase_16_report.md
docs/phase_16_verification.md
evaluation_registry/phase16_analysis_plan.json
evaluation_registry/phase16_annotation_manifest.json
evaluation_registry/phase16_evidence.json
evaluation_registry/phase16_firewall.yaml
evaluation_registry/phase16_hypotheses.yaml
evaluation_registry/phase16_protocol.yaml
evaluation_registry/phase16_runs
evaluation_registry/phase16_secondary_retrieval.json
evaluation_registry/phase16_verification.json
evaluation_registry/research_claims_phase16.yaml
scripts/annotate_phase16.py
scripts/run_phase16_evaluation.py
scripts/validate_phase16.py
src/cetra_aml/knowledge/human_annotation.py
src/cetra_aml/knowledge/human_evaluation.py
src/cetra_aml/knowledge/human_metrics.py
src/cetra_aml/knowledge/human_protocol.py
src/cetra_aml/knowledge/human_reporting.py
src/cetra_aml/knowledge/human_retrieval.py
src/cetra_aml/knowledge/human_validation.py
src/cetra_aml/schemas/phase16.schema.json
tests/test_phase16.py
```

Changed existing file: `research_registry/source_audit.yaml` (one appended acquired-membership interpretation record).
The pre-existing `evaluation_registry/phase16_candidate_pool_manifest.json` remains unchanged.
No changes to the immutable ledger, generated master plan, Phase13 corpus or Phase14/15 snapshots.

Private ignored tree:

```text
data/knowledge/phase16_analysis_v1/
  encoding.json, queries.npy, results/*.json
data/knowledge/phase16_annotations/
  package.json                 # blinded local text
  evaluator_mapping.json       # private lineage
  annotator_a.jsonl            # NOT CREATED; human input
  annotator_b.jsonl            # NOT CREATED; human input
  adjudication.jsonl           # NOT CREATED; later human input
```

Git check-ignore confirms the package, mapping and query cache are ignored. Git's staged diff is empty.
The original large dirty worktree is preserved. No stage, commit or push was performed.
