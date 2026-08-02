# Split Methodology

P015 implements seeded stratified random, timestamp-group-preserving temporal,
entity-component-disjoint inductive, group-aware, rolling temporal and source-native
split contracts. P016 adds connected-component and source-typology holdout machinery.
Identifiers are unique across partitions, unknown labels are counted separately, and
transformations are not fitted before splitting.

AMLSim's full 1,323,234-row indices are stored compactly in NPZ rather than YAML. The
random split contains 926,263 train, 198,484 validation and 198,487 test transactions.
The temporal split contains 923,579 / 199,537 / 200,118 and spans native steps 0–139,
140–169 and 170–199. Source alert types provide the typology holdout; no motif detector
output is reused as a typology label. A useful fully inductive split is blocked because
the account graph's connectivity does not yield three independent entity partitions.
