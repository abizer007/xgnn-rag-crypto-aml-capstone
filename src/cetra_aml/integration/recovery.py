"""Explicit fixture-only simulation of future provider recovery in a new output version."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from cetra_aml.integration.contracts import STAGES
from cetra_aml.integration.sources import input_fingerprint
from cetra_aml.integration.storage import atomic_json
from cetra_aml.knowledge.provenance import fingerprint, read, require


def import_fixture_context(
    old_source: Any, new_source: Any, case: dict[str, Any], old_output: Path, new_output: Path
) -> None:
    """Rebind verified upstream checkpoints for fake-provider recovery, preserving v1."""
    require(old_source.fixture and new_source.fixture, "REAL_PROVIDER_RECOVERY_NOT_AUTHORIZED")
    require(old_source.case_hash == new_source.case_hash, "RECOVERY_CASE_MISMATCH")
    require(
        {k: v for k, v in old_source.config.items() if k != "report_ready"}
        == {k: v for k, v in new_source.config.items() if k != "report_ready"},
        "RECOVERY_PARENT_MISMATCH",
    )
    values: dict[str, Any] = {}
    for stage in STAGES[:7]:
        old = read(old_output / case["case_id"] / (stage + ".checkpoint.json"))
        require(
            old["input_fingerprint"]
            == fingerprint({"input": input_fingerprint(old_source, case), "earlier": values}),
            "RECOVERY_CHECKPOINT_INPUT",
        )
        require(old["output_fingerprint"] == fingerprint(old["result"]), "RECOVERY_CHECKPOINT_HASH")
        path = new_output / case["case_id"] / (stage + ".checkpoint.json")
        require(not path.exists(), "RECOVERY_OUTPUT_EXISTS")
        atomic_json(
            path,
            {
                **old,
                "input_fingerprint": fingerprint(
                    {"input": input_fingerprint(new_source, case), "earlier": values}
                ),
            },
        )
        values[stage] = old["result"]
