from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import cast

from cetra_aml.data.local import project_root
from cetra_aml.evaluation.phase25 import (
    LossName,
    ModelName,
    Phase25RunRequest,
    Topology,
    run_phase25_experiment,
)


def main() -> int:
    """Execute one validation-only Phase 25A corrective training run."""
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--config",
        type=Path,
        default=project_root() / "configs/models/phase25a/gpu_convergence_pilot.yaml",
    )
    parser.add_argument("--seed", type=int)
    parser.add_argument(
        "--model", choices=["gcn", "graphsage", "gat", "temporal_gnn", "cetra_motif_elliptic"]
    )
    parser.add_argument("--topology", choices=["real", "no_edge", "shuffled"])
    parser.add_argument("--loss", choices=["bce", "weighted_bce", "effective_number_bce"])
    args = parser.parse_args()
    record = run_phase25_experiment(
        Phase25RunRequest(
            config_path=args.config.resolve(),
            seed=args.seed,
            model_name=cast(ModelName | None, args.model),
            topology=cast(Topology | None, args.topology),
            loss=cast(LossName | None, args.loss),
        )
    )
    print(json.dumps(record, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
