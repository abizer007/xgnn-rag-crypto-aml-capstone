# System Architecture Contract

Version: 1.0.0

## End-to-end flow

```text
Dataset adapter
  -> validated dataset
  -> leakage-safe split
  -> graph and temporal feature construction
  -> tabular/static/temporal/subgraph model
  -> calibrated risk prediction
  -> node/subgraph explanation
  -> laundering-motif interpretation
  -> explanation-conditioned retrieval query
  -> versioned AML evidence retrieval
  -> grounded investigation report
  -> optional investigator dashboard
```

Each arrow is an artifact boundary. Inputs and outputs must validate against
versioned schemas, carry identifiers/checksums, and be registered before a later
component consumes them. The initial LLM is downstream of detection and cannot
change the detector label. The dashboard consumes frozen outputs after core
integration and is not a scientific contribution.

## Typed interface catalogue

The Python protocols in `src/cetra_aml/contracts.py` define cross-phase signatures.
Phase 2 implements the dataset lifecycle and dedicated adapters; all later interfaces
remain contracts only:

1. `DatasetAdapter` - Phase 2 implementation converts one source-specific representation into declared canonical forms without erasing native semantics.
2. `DatasetValidator` - validates schema, labels, timestamps, edges and provenance.
3. `SplitProvider` - produces immutable leakage-safe split manifests.
4. `GraphBuilder` - constructs a directed attributed temporal/heterogeneous graph.
5. `FeatureBuilder` - fits training-only transformations and emits feature manifests.
6. `MotifDetector` - returns rule/model motif candidates with evidence.
7. `AMLModel` - common lifecycle for fit, predict and artifact metadata.
8. `NodeRiskModel` - transaction/entity risk predictions.
9. `SubgraphRiskModel` - suspicious-subgraph predictions.
10. `TypologyModel` - laundering-typology predictions where labels exist.
11. `ImbalanceStrategy` - training-only class/instance/graph imbalance intervention.
12. `GraphAugmentor` - allowable, post-split graph augmentation.
13. `Explainer` - node, edge, feature and subgraph masks.
14. `ExplanationEvaluator` - fidelity, stability, compactness and motif evaluation.
15. `ProbabilityCalibrator` - validation-only probability calibration.
16. `AbstentionPolicy` - declares risk/coverage decisions without changing rankings.
17. `CorpusLoader` - loads versioned corpus sources and provenance.
18. `DocumentParser` - parses PDF, HTML and structured documents.
19. `Chunker` - creates passage units while preserving source locators.
20. `Embedder` - creates versioned embeddings.
21. `Retriever` - lexical, dense or hybrid candidate retrieval.
22. `Reranker` - reorders candidates using a declared model/configuration.
23. `RetrievalEvaluator` - evaluates held-out relevance judgments.
24. `InvestigationContextBuilder` - fuses frozen model and retrieved evidence records.
25. `GroundedReportGenerator` - emits schema-constrained reports from allowed inputs.
26. `CitationVerifier` - verifies citation-to-passage/source correspondence.
27. `UnsupportedClaimDetector` - identifies claims not supported by cited evidence.
28. `DashboardDataProvider` - read-only access to frozen investigation packages.
29. `ExperimentRunner` - executes declared hypotheses/configurations reproducibly.
30. `ArtifactRegistry` - registers checksummed artifacts and their provenance.

## Machine-readable contracts

Schemas in `src/cetra_aml/schemas/` are versioned with `schema_version` and cover:

- prediction output and calibrated prediction;
- explanation mask and motif result;
- structured retrieval query and retrieved passage;
- citation and evidence sufficiency;
- investigation report;
- experiment result and failure record;
- split, graph, feature and leakage-audit manifests.

No schema implies that a dataset, model, corpus, index, report or dashboard exists.
