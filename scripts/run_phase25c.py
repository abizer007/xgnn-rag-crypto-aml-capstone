from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, cast

import yaml

from cetra_aml.data.local import project_root
from cetra_aml.evaluation.phase25c import (
    MOTIF_VARIANTS,
    GraphArchitecture,
    GraphControlRequest,
    GraphTopology,
    LossArm,
    MotifVariant,
    NativeRunRequest,
    prepare_development_data,
    run_native_experiment,
)
from cetra_aml.evaluation.phase25c_graph import run_graph_control

SEEDS = (13, 29, 42, 71, 101)


def _completed(root: Path) -> set[tuple[str, str, str, int]]:
    keys: set[tuple[str, str, str, int]] = set()
    for path in sorted((root / "evaluation_registry/phase25c/runs").glob("*.json")):
        if path.name.endswith(".failure.json"):
            continue
        record = cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))
        if record.get("status") != "SUCCEEDED":
            continue
        training = cast(dict[str, Any], record["training"])
        model = cast(dict[str, Any], record["model"])
        if record["experiment_kind"] == "native_motif":
            keys.add(
                (
                    str(training["comparison"]),
                    str(model["variant"]),
                    str(training["loss"]),
                    int(training["seed"]),
                )
            )
        else:
            keys.add(
                (
                    "graph_control",
                    str(model["name"]),
                    str(model["topology"]),
                    int(training["seed"]),
                )
            )
    return keys


def _emit(record: dict[str, Any]) -> None:
    training = cast(dict[str, Any], record["training"])
    selection = cast(dict[str, Any], record["selection"])
    print(
        json.dumps(
            {
                "experiment_id": record["experiment_id"],
                "kind": record["experiment_kind"],
                "seed": training["seed"],
                "loss": training["loss"],
                "best_epoch": training["best_epoch"],
                "stopped_epoch": training["stopped_epoch"],
                "best_validation_average_precision": selection["best_validation_average_precision"],
                "status": record["status"],
            }
        ),
        flush=True,
    )


def main() -> int:
    """Execute the resumable Phase 25C queue in scientific-priority order."""
    root = project_root()
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--suite",
        choices=["prepare", "pilot", "motif-primary", "motif-all", "rare", "graph", "all"],
        default="all",
    )
    parser.add_argument("--seed", type=int, choices=SEEDS)
    parser.add_argument("--variant", choices=MOTIF_VARIANTS)
    parser.add_argument("--loss", choices=("bce", "inverse_frequency_bce", "cetra_rare"))
    parser.add_argument("--architecture", choices=("feature_mlp", "graphsage"))
    parser.add_argument("--topology", choices=("none", "real", "no_edge"))
    parser.add_argument("--rerun", action="store_true")
    parser.add_argument("--rebuild-cache", action="store_true")
    args = parser.parse_args()
    native_config = root / "configs/models/phase25c/native_motif_and_rare.yaml"
    graph_config = root / "configs/models/phase25c/elliptic_graph_audit.yaml"
    if args.suite == "prepare":
        data = prepare_development_data(
            cast(
                dict[str, Any],
                yaml.safe_load(native_config.read_text(encoding="utf-8")),
            ),
            root,
            rebuild=bool(args.rebuild_cache),
        )
        print(json.dumps(dict(data.metadata), indent=2, sort_keys=True))
        return 0

    completed = _completed(root)
    native_requests: list[NativeRunRequest] = []
    graph_requests: list[GraphControlRequest] = []
    if args.seed is not None or args.variant or args.loss or args.architecture or args.topology:
        if args.architecture:
            if args.seed is None or args.topology is None:
                parser.error(
                    "graph single-run mode requires --seed, --architecture, and --topology"
                )
            graph_requests.append(
                GraphControlRequest(
                    graph_config,
                    args.seed,
                    cast(GraphArchitecture, args.architecture),
                    cast(GraphTopology, args.topology),
                )
            )
        else:
            if args.seed is None or args.variant is None or args.loss is None:
                parser.error("native single-run mode requires --seed, --variant, and --loss")
            comparison = (
                "rare_benchmark" if args.loss != "inverse_frequency_bce" else "motif_ablation"
            )
            native_requests.append(
                NativeRunRequest(
                    native_config,
                    args.seed,
                    cast(MotifVariant, args.variant),
                    cast(LossArm, args.loss),
                    cast(Any, comparison),
                )
            )
    else:
        if args.suite in {"pilot", "all"}:
            native_requests.append(
                NativeRunRequest(
                    native_config, 42, "full", "inverse_frequency_bce", "motif_ablation"
                )
            )
        variants: tuple[MotifVariant, ...]
        if args.suite in {"motif-primary", "all"}:
            variants = ("full", "without_relation", "temporal_only")
        elif args.suite == "motif-all":
            variants = MOTIF_VARIANTS
        else:
            variants = ()
        for variant in variants:
            for seed in SEEDS:
                native_requests.append(
                    NativeRunRequest(
                        native_config,
                        seed,
                        variant,
                        "inverse_frequency_bce",
                        "motif_ablation",
                    )
                )
        if args.suite in {"rare", "all"}:
            # The full-model inverse-frequency arm is already the canonical MoTIF full arm.
            # Reuse that scientifically identical five-seed evidence instead of retraining a
            # duplicate distinguished only by a reporting label.
            for loss in ("bce", "cetra_rare"):
                for seed in SEEDS:
                    native_requests.append(
                        NativeRunRequest(
                            native_config,
                            seed,
                            "full",
                            cast(LossArm, loss),
                            "rare_benchmark",
                        )
                    )
        if args.suite in {"graph", "all"}:
            for seed in SEEDS:
                graph_requests.append(
                    GraphControlRequest(graph_config, seed, "feature_mlp", "none")
                )
                for topology in ("real", "no_edge"):
                    graph_requests.append(
                        GraphControlRequest(
                            graph_config, seed, "graphsage", cast(GraphTopology, topology)
                        )
                    )

    seen_native: set[tuple[str, str, str, int]] = set()
    for request in native_requests:
        key = (request.comparison, request.variant, request.loss, request.seed)
        if key in seen_native:
            continue
        seen_native.add(key)
        if not args.rerun and key in completed:
            print(json.dumps({"status": "SKIPPED_EXISTING", "key": key}), flush=True)
            continue
        _emit(run_native_experiment(request, root))
        completed.add(key)
    for request in graph_requests:
        key = ("graph_control", request.architecture, request.topology, request.seed)
        if not args.rerun and key in completed:
            print(json.dumps({"status": "SKIPPED_EXISTING", "key": key}), flush=True)
            continue
        _emit(run_graph_control(request, root))
        completed.add(key)
    print(
        json.dumps(
            {
                "status": "QUEUE_COMPLETE",
                "native_requests": len(seen_native),
                "graph_requests": len(graph_requests),
            }
        ),
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
