# Real Data Preparation

Generated content is written only beneath `data/prepared`; raw files remain unchanged.
AMLSim is fully prepared into typed NumPy arrays preserving all transaction IDs, account
IDs through an explicit index mapping, source/target, transaction type, amount, native
timestamp, fraud flag and alert ID. Account attributes and source alert typologies are
separate artifacts. Its manifest records all required provenance, counts and checksums.

Ethereum preparation failed closed after detecting five duplicate addresses. One address
appears once as illicit and once as licit, so neither row is dropped and no label is
selected. IEEE-CIS remains blocked by incomplete files; Elliptic2 now has a complete
five-table acquisition and a bounded labeled-subgraph prepared view. Large but valid local
datasets without a completed scalable prepared representation remain `PARTIAL`; their
raw checksums and observed schemas are still registered.
