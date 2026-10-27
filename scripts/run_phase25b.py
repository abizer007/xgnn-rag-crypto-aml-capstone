from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, cast

from cetra_aml.data.local import project_root
from cetra_aml.evaluation.phase25 import (
    LossName,
    Phase25RunRequest,
    Topology,
    run_phase25_experiment,
)

SEEDS = (13, 29, 42, 71, 101)
LOSSES: tuple[LossName, ...] = ("bce", "weighted_bce", "effective_number_bce")
TOPOLOGIES: tuple[Topology, ...] = ("real", "no_edge", "shuffled")
REUSED_PHASE25A_KEY: tuple[int, Topology, LossName] = (13, "real", "weighted_bce")


def _successful_keys(root: Path) -> set[tuple[int, Topology, LossName]]:
    keys: set[tuple[int, Topology, LossName]] = set()
    for path in sorted((root / "evaluation_registry/phase25b/runs").glob("*.json")):
        if path.name.endswith(".failure.json"):
            continue
        record = cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))
        if record.get("status") != "SUCCEEDED":
            continue
        training = cast(dict[str, Any], record["training"])
        model = cast(dict[str, Any], record["model"])
        keys.add(
            (
                int(training["seed"]),
                cast(Topology, model["topology"]),
                cast(LossName, training["loss"]),
            )
        )
    return keys


def _matrix(suite: str) -> list[tuple[int, Topology, LossName]]:
    weighted = [(seed, "real", "weighted_bce") for seed in SEEDS]
    topology = [
        (seed, variant, "weighted_bce") for variant in ("no_edge", "shuffled") for seed in SEEDS
    ]
    remaining_losses = [
        (seed, "real", loss) for loss in ("bce", "effective_number_bce") for seed in SEEDS
    ]
    if suite == "weighted":
        return cast(list[tuple[int, Topology, LossName]], weighted)
    if suite == "topology":
        return cast(list[tuple[int, Topology, LossName]], weighted + topology)
    if suite == "losses":
        return cast(list[tuple[int, Topology, LossName]], weighted + remaining_losses)
    return cast(list[tuple[int, Topology, LossName]], weighted + topology + remaining_losses)


def main() -> int:
    """Execute the resumable Phase 25B CUDA queue without duplicating completed identities."""
    root = project_root()
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--config",
        type=Path,
        default=root / "configs/models/phase25b/gcn_convergence_and_topology.yaml",
    )
    parser.add_argument("--suite", choices=["weighted", "topology", "losses", "all"], default="all")
    parser.add_argument("--seed", type=int, choices=SEEDS)
    parser.add_argument("--topology", choices=TOPOLOGIES)
    parser.add_argument("--loss", choices=LOSSES)
    parser.add_argument("--rerun", action="store_true")
    args = parser.parse_args()

    if args.seed is not None or args.topology is not None or args.loss is not None:
        if args.seed is None or args.topology is None or args.loss is None:
            parser.error(
                "--seed, --topology, and --loss must be supplied together for a single run"
            )
        requests = [
            (
                int(args.seed),
                cast(Topology, args.topology),
                cast(LossName, args.loss),
            )
        ]
    else:
        requests = _matrix(str(args.suite))

    completed = _successful_keys(root)
    emitted: list[dict[str, Any]] = []
    for seed, topology, loss in requests:
        key = (seed, topology, loss)
        if not args.rerun and key == REUSED_PHASE25A_KEY:
            result = {
                "seed": seed,
                "topology": topology,
                "loss": loss,
                "status": "REUSED_PHASE25A_CANONICAL_REPLAY",
            }
            print(json.dumps(result), flush=True)
            emitted.append(result)
            continue
        if not args.rerun and key in completed:
            result = {
                "seed": seed,
                "topology": topology,
                "loss": loss,
                "status": "SKIPPED_EXISTING",
            }
            print(json.dumps(result), flush=True)
            emitted.append(result)
            continue
        record = run_phase25_experiment(
            Phase25RunRequest(
                config_path=args.config.resolve(),
                seed=seed,
                topology=topology,
                loss=loss,
            )
        )
        selection = cast(dict[str, Any], record["selection"])
        training = cast(dict[str, Any], record["training"])
        result = {
            "experiment_id": record["experiment_id"],
            "seed": seed,
            "topology": topology,
            "loss": loss,
            "best_validation_average_precision": selection["best_validation_average_precision"],
            "best_epoch": training["best_epoch"],
            "stopped_epoch": training["stopped_epoch"],
            "status": record["status"],
        }
        print(json.dumps(result), flush=True)
        emitted.append(result)
        completed.add(key)
    print(json.dumps({"status": "QUEUE_COMPLETE", "items": len(emitted)}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
