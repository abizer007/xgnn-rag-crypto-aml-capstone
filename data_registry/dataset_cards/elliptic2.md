# Elliptic2 — Dataset Card

- Local status: **BLOCKED_SCHEMA**; the only local file is zero bytes, misnamed relative to the five-table contract, and no `Source.txt` is present.
- Name/aliases: Elliptic2; Elliptic 2.
- Source/citation: **VERIFIED FACT** — `MITIBMxGraph/Elliptic2`; Bellei et al. (2024), arXiv:2404.19109.
- Release/version: 2024 release; exact archive snapshot **PENDING VERIFICATION**.
- Access/licence: manual Elliptic download. Repository is Apache-2.0; dataset terms **PENDING VERIFICATION**.
- Raw files: `background_edges.csv`, `background_nodes.csv`, `connected_components.csv`, `edges.csv`, `nodes.csv`.
- Checksums/local scale: none/no rows. **SOURCE-DERIVED EXPECTATION** — 122K labeled subgraphs, 49M background clusters, 196M edges.
- Graph unit/task/labels: suspicious or licit labeled subgraphs within a directed background graph; labels never inferred onto members. Unknown labels remain unknown.
- Temporal/features: preserve only provided fields; unavailable node/edge features remain unavailable.
- Modes: metadata, tiny fixture, subset, and full. Full mode estimates disk, uses chunks/streaming, and never loads the graph into GPU memory.
- Intended/permitted: scalable subgraph research after later disjoint splits.
- Prohibited: claiming full integration from fixture/metadata, running upstream split-producing preprocessors in Phase 2, or splitting overlaps.
- Limitations/ethics: storage, background leakage, severe imbalance, and commercial source provenance.
- Commands: `python -m cetra_aml.data prepare elliptic2`; `python -m cetra_aml.data validate elliptic2`.
- Artifacts/validation: fixture contains overlapping labeled subgraphs and directed background edges; **REAL DATA NOT VALIDATED**.
