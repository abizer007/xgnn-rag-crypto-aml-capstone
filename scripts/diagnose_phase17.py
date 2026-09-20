"""One bounded CUDA diagnostic repeat; preserve the frozen generation configuration."""

import os

# Set before torch import, to make the failing CUDA operation identifiable.
os.environ["CUDA_LAUNCH_BLOCKING"] = "1"

import time
from datetime import UTC, datetime

from cetra_aml.knowledge.grounded_generation import output_schema, validate_content
from cetra_aml.knowledge.grounded_providers import TransformersProvider
from cetra_aml.knowledge.grounded_run import (
    MODEL_PATH,
    PLAN,
    ROOT,
    activity,
    artifact,
)
from cetra_aml.knowledge.provenance import (
    file_sha256,
    fingerprint,
    freeze_json,
    read,
    require,
)


def diagnose() -> dict[str, object]:
    """Repeat only the first saved real context once, with synchronized CUDA errors."""
    import json

    reservation = ROOT / "data/knowledge/phase17-diagnostic-v1"
    reservation.mkdir(exist_ok=False)
    snapshot = read(ROOT / "knowledge_registry/phase17_context_snapshot.json")["payload"]
    row = snapshot["records"][0]
    context = read(ROOT / row["context_path"])
    require(
        file_sha256(ROOT / row["context_path"]) == row["context_file_sha256"], "CONTEXT_CHANGED"
    )
    config = read(ROOT / PLAN)["payload"]["config"]
    audit: dict[str, object] = {
        "diagnostic_repeat_limit": 1,
        "calls": 0,
        "configuration_changed": False,
        "cuda_launch_blocking": True,
        "case_id_hash": row["case_id_hash"],
        "context_fingerprint": fingerprint(context),
        "recorded_at": datetime.now(UTC).isoformat(),
        "config_fingerprint": fingerprint(config),
        "successful": False,
        "failure": None,
    }
    timer = time.perf_counter()
    try:
        provider = TransformersProvider(ROOT / MODEL_PATH, config)
        audit["runtime"] = provider.runtime
        audit["input_tokens"] = provider.count_input(context, output_schema())
        audit["calls"] = 1
        response = provider.generate_structured(context, output_schema())
        audit["usage"] = response.usage
        content = json.loads(response.text)
        validate_content(content, context, output_schema())
        audit["successful"] = True
        # Diagnostic outputs never replace canonical failed attempts.
        freeze_json(reservation / "content.json", content)
    except Exception as exc:
        audit["failure"] = {"type": type(exc).__name__, "message": str(exc)}
    finally:
        audit["elapsed_seconds"] = time.perf_counter() - timer
        freeze_json(reservation / "audit.json", audit)
        artifact(
            ROOT,
            "evaluation_registry/phase17_diagnostic.json",
            "verification",
            {
                "commands": [".venv/Scripts/python.exe scripts/diagnose_phase17.py"],
                "diagnostic": audit,
            },
        )
    return audit


if __name__ == "__main__":
    import json

    print(json.dumps(activity(ROOT, "one_bounded_cuda_diagnostic_repeat", diagnose), indent=2))
