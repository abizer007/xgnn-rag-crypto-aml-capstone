# Dataset Adapter Design

`DatasetAdapter` exposes identity, source manifest, required-file detection, acquisition,
checksum verification, extraction, raw/prepared validation, preparation, typed loaders,
statistics, lifecycle status, interim cleanup, and fingerprinting. The registry resolves
eleven dedicated classes; it does not select behavior through a generic dataset name at
runtime.

The canonical layer is a family of representations rather than one universal table:
metadata, nodes, edges, transactions, entities, labels, temporal index, subgraph
membership/labels, typologies, relations, feature schema, raw/prepared manifests,
statistics, validation/acquisition reports, licence/source records and fingerprints.
Twenty JSON Schemas package these contracts.

Native absence is represented by `NotApplicable`. IEEE-CIS and PaySim remain tabular;
the selected Ethereum release remains account-level; Elliptic2 exposes labeled subgraphs;
YelpChi/Amazon retain relation types. Original identifiers coexist with internal indices.
Phase 2 performs no normalization, imputation, feature selection, graph feature
engineering, split creation, or model training.

Contract fixtures are deterministic and explicitly identify their provenance. They test
adapters offline but are never evidence that real data was acquired or integrated.
Elliptic++ is independent from Elliptic, and IBM AML-Data is independent from AMLSim.

Source parsers are implemented for the verified CSV contracts of Elliptic, IBM AML-Data,
the selected Ethereum account dataset, IEEE-CIS, and PaySim. They run only after raw-file
and checksum validation. Elliptic++, AMLSim output, Elliptic2, AMLworld, YelpChi and
Amazon fail closed with `BLOCKED_SCHEMA` until their exact local release schema is
verified; their fixtures exercise the canonical semantics without pretending to be raw
source rows.
