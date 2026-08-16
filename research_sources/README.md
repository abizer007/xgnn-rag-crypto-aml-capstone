# Research Source Policy

The public repository retains original bibliographic metadata, verified DOIs where available,
source references, literature roles, and research-authored evidence notes in
[`../research_registry/evidence_matrix.yaml`](../research_registry/evidence_matrix.yaml).

Third-party publisher PDFs under `research_sources/papers/` are intentionally excluded from the
current Git tree unless redistribution permission is established. Researchers may keep lawfully
obtained personal copies locally; those files are ignored and must not be recommitted. The
evidence matrix's `source_file` fields document the local evidence names used during research and
do not assert that the files are distributed with a clean clone.

The current repository history previously contained paper copies. Removing them from the current
index does not purge historical Git objects. A complete history rewrite would be a separate,
destructive governance operation and was not performed at this checkpoint.

Project-authored planning sources outside `research_sources/papers/` remain governed by their own
provenance and permissions. Source conflicts and unresolved metadata are recorded in
[`../research_registry/source_audit.yaml`](../research_registry/source_audit.yaml).
