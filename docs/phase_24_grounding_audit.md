# P195 — RAG Grounding and Citation Audit

The audit resolves the structural lineage of the frozen retrieval and publication records without manufacturing a semantic evaluation. It independently checks source identities, document and page records, chunk and anchor references, query fingerprints, saved result lineage, route/source identity, and publication citation mappings.

## Result

Status: `STRUCTURAL_GROUNDING_AND_CITATION_LINEAGE_AUDITED_SEMANTIC_QUALITY_BLOCKED`. The corpus inventory contains 18 sources, 16 documents, 457 pages, 603 chunks, 3,682 anchors, 48 queries, 228 saved results, and 4,398 citation hits. These are inventory counts, not retrieval-quality or investigator-usefulness scores.

No real report-quality result is asserted. Human qrels are incomplete, real generated reports are absent, and fixture-only routes remain visibly distinct from real evidence. The paper therefore excludes validated RAG effectiveness, report semantic quality, and investigator usefulness.

The machine-readable record is [phase24_p195_grounding_audit.json](/D:/Capstone/evaluation_registry/phase24_p195_grounding_audit.json).
