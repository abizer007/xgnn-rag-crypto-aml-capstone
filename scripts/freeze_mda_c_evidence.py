from __future__ import annotations

import json

from cetra_aml.evaluation.mda_c import run_mda_c, write_mda_c_evidence


def main() -> int:
    result = run_mda_c(profile="development")
    path = write_mda_c_evidence(result)
    print(
        json.dumps(
            {
                "status": result["status"],
                "path": str(path),
                "research_path_decision": result["research_path_decision"],
                "legacy_steps_42_49_usage": result["legacy_steps_42_49_usage"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
