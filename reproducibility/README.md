# Reproducibility package

Metadata-only worktree reproduction contract. PRIVATE_INPUTS_REQUIRED for historical experiments. Publication artifacts regenerate from repository registries without training, inference, downloads or private annotations.

The base commit is recorded in MANIFEST.json. Phase21/22/23 work is intentionally uncommitted: Git HEAD alone does not contain the current project. Preserve the reviewed worktree overlay and match its file hashes. A clean clone of the base commit alone cannot reproduce this state. No clean-environment reproduction audit was performed (Phase24).

See [commands](COMMANDS.md), [environments](ENVIRONMENTS.md), [data](DATA_REQUIREMENTS.md), [private artifacts](ARTIFACT_REQUIREMENTS.md), [expected results](EXPECTED_RESULTS.md) and [blockers](KNOWN_BLOCKERS.md).
