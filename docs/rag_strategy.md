# RAG Research Contract

Version: 1.0.0
Status: specification only; no corpus or index acquired in Phase 1

## Scientific role

RAG is an independently evaluated research component, not a generic LLM wrapper.
Its hypothesis is that a structured graph explanation is a better retrieval query
source than a predicted label alone or an unconstrained transaction summary.

## Future corpus categories

- FATF recommendations;
- FATF virtual-asset guidance;
- OFAC guidance and sanctions material;
- official red-flag guidance;
- jurisdiction-specific virtual-asset guidance;
- public enforcement actions;
- documented laundering typologies;
- public threat-intelligence reports;
- historical cryptocurrency crime cases; and
- selected peer-reviewed research evidence.

The current source package does not contain this regulatory corpus. Collection,
licensing, versioning and quality review occur in later phases.

## Mandatory document and passage metadata

Every retrievable passage must preserve: document ID, title, publisher,
jurisdiction, publication date, effective date, version, source type, source
location, licence/permitted-use status, checksum, retrieval date, page, section,
and paragraph or passage identifier. Unknown values are explicit and may block
use when required for a query filter or citation.

## Retrieval tracks

The evaluated tracks are BM25 lexical retrieval; dense semantic retrieval; FAISS;
ChromaDB as an alternative; hybrid lexical-semantic retrieval; metadata filtering;
jurisdiction-aware retrieval; date/version-aware retrieval; and cross-encoder
reranking. Index, embedding, parser, chunking, filter and reranker versions are
part of every retrieval run identifier.

## Query tracks

The three mandatory baselines are:

1. prediction-only query;
2. raw transaction-summary query; and
3. explanation-conditioned structured query.

Additional declared tracks are motif-aware, confidence-aware, similar-case,
regulation/typology, and threat-intelligence queries. They may extend the structured
query but cannot replace the three-way baseline comparison.

## Relevance evaluation

Future evaluation requires approximately 200–500 explanation–passage judgments,
at least two annotators on a representative subset, Recall@K, Precision@K, MRR,
nDCG, query-sensitivity testing, corpus-version sensitivity, and inter-annotator
agreement. Judgment guidelines, adjudication policy, annotator independence,
sampling and blinded query labels must be versioned.

Retrieval must be evaluated before generation. Failure to retrieve sufficient or
non-contradictory evidence must propagate as `INSUFFICIENT_EVIDENCE`.

## Detector boundary

The LLM remains downstream of detection in the initial system. It cannot modify
the predicted label, probability, calibrated confidence, explanation, motif result
or abstention decision. Its permitted role is evidence-constrained synthesis.
