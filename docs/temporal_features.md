# Temporal Features

Temporal engineering is causal and dataset-aware. The general contract supports raw and
normalized time, relative time, previous incoming/outgoing intervals, causal counts and
amount summaries, unique counterparties, velocity, fixed-width windows, event-count
windows, and calendar fields only for
timezone-qualified wall-clock timestamps.

AMLSim uses native steps with windows 1, 6, 24, 48 and 168. The full artifact contains
1,323,234 rows and 12 temporal features: previous incoming/outgoing intervals plus
incoming/outgoing rolling counts for each window. At time `t`, later records never
contribute; tied records are ordered by TX_ID. Calendar features are unsupported because
the native step is not a wall-clock timestamp.
