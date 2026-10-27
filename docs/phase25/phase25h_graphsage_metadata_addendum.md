# Phase 25H GraphSAGE metadata addendum

Ten immutable Phase 25C GraphSAGE records copied explanatory wording from the GCN topology audit. The historical records remain immutable; this versioned addendum supersedes only that description.

The actual `SparseSAGELayer` applies an explicit root transformation and a separate mean incoming-neighbor transformation. It does not add GCN-style self-loop edges. Therefore the literal no-edge GraphSAGE control removes every inter-node message while retaining the learned root transform.

Source inspection found no computational checkpoint defect. No checkpoint, prediction, metric, or historical record was changed. The exact ten experiment identities and corrected machine-readable wording are registered in `evaluation_registry/phase25h/graphsage_metadata_addendum.json`.

