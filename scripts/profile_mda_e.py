"""Profile the existing MDA-E graph training path on a bounded CUDA workload."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np
import torch
from torch.profiler import ProfilerActivity, profile, schedule

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import execute_mda_e as execution  # noqa: E402

from cetra_aml.data.local import atomic_write_text  # noqa: E402
from cetra_aml.data.mda_e_packed import PackedContext  # noqa: E402

PROFILE_PATH = ROOT / "evaluation_registry/mda_e_performance_profile.json"
PACKED_MANIFEST = ROOT / "evaluation_registry/mda_e_packed_cache_manifest.json"


def _stats() -> dict[str, np.ndarray[Any, Any]]:
    payload = json.loads(
        (ROOT / "evaluation_registry/mda_e_preprocessing.json").read_text(encoding="utf-8")
    )
    result: dict[str, np.ndarray[Any, Any]] = {}
    for prefix in ("node", "edge"):
        section = payload[prefix]
        result[f"{prefix}_mean"] = np.asarray(section["means"], dtype=np.float64)
        result[f"{prefix}_scale"] = np.asarray(section["scales"], dtype=np.float64)
        result[f"{prefix}_keep"] = np.asarray(section["keep"], dtype=np.bool_)
        result[f"{prefix}_missing_keep"] = np.asarray(
            section["missing_indicator_keep"], dtype=np.bool_
        )
    return result


def _cuda_environment() -> dict[str, Any]:
    if not torch.cuda.is_available():
        raise RuntimeError("MDA-E neural profiling requires CUDA; CPU fallback is prohibited")
    name = torch.cuda.get_device_name(0)
    if "RTX 4050" not in name:
        raise RuntimeError(f"MDA-E expected RTX 4050 but resolved {name!r}")
    query = subprocess.run(
        [
            "nvidia-smi",
            "--query-gpu=driver_version,temperature.gpu,power.draw",
            "--format=csv,noheader,nounits",
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    driver, temperature, power = [value.strip() for value in query.split(",")]
    return {
        "requested_device": "cuda",
        "resolved_device": "cuda:0",
        "torch_version": torch.__version__,
        "cuda_runtime": torch.version.cuda,
        "gpu_name": name,
        "driver_version": driver,
        "temperature_c_before": float(temperature),
        "power_w_before": float(power),
    }


def _limited(
    batches: Iterator[dict[str, torch.Tensor]], maximum: int
) -> Iterator[dict[str, torch.Tensor]]:
    for index, batch in enumerate(batches):
        if index >= maximum:
            return
        yield batch


def run(args: argparse.Namespace) -> int:
    """Measure baseline stage times and CUDA operators without changing model state evidence."""
    environment = _cuda_environment()
    config = execution._load_config()
    values = config["models"]["node_edge_graphsage"]
    if int(values["batch_size"]) != 1024:
        raise ValueError("canonical MDA-E batch size changed")
    train = execution._split("train")
    labels = execution._partition_labels(train)
    stats = _stats()
    execution._seed(args.seed)
    device = torch.device("cuda:0")
    model = execution._model("node_edge", stats, config).to(device)
    assert all(parameter.device.type == "cuda" for parameter in model.parameters())
    optimizer = torch.optim.Adam(model.parameters(), lr=values["learning_rate"])
    positive_weight = torch.tensor(
        [(labels == 0).sum() / max((labels == 1).sum(), 1)],
        device=device,
        dtype=torch.float32,
    )
    loss_function = torch.nn.BCEWithLogitsLoss(pos_weight=positive_weight)
    integrity_started = time.perf_counter()
    if args.loader == "original":
        execution._shards()
        source = execution._batches(
            train,
            stats,
            batch_size=values["batch_size"],
            seed=args.seed,
            epoch=0,
            control="real",
            partition_labels=labels,
        )
    else:
        manifest = json.loads(PACKED_MANIFEST.read_text(encoding="utf-8"))
        packed = PackedContext.open(ROOT, manifest, verify_checksums=True)
        source = packed.batches(
            train,
            partition_labels=labels,
            batch_size=values["batch_size"],
            seed=args.seed,
            epoch=0,
            control="real",
        )
    integrity_seconds = time.perf_counter() - integrity_started
    cpu_before = time.process_time()
    torch.cuda.reset_peak_memory_stats()
    stage = {
        key: 0.0
        for key in (
            "dataset_fetch_and_collation",
            "host_to_device",
            "forward",
            "loss",
            "backward",
            "optimizer_step",
            "gpu_synchronization",
        )
    }
    subgraphs = 0
    nodes_seen = 0
    edges_seen = 0
    completed_batches = 0
    started = time.perf_counter()
    previous = started
    activities = [ProfilerActivity.CPU, ProfilerActivity.CUDA]
    with profile(
        activities=activities,
        schedule=schedule(wait=1, warmup=1, active=min(3, max(args.batches - 2, 1))),
    ) as profiler:
        for batch in _limited(source, args.batches):
            fetched = time.perf_counter()
            stage["dataset_fetch_and_collation"] += fetched - previous
            h2d_started = time.perf_counter()
            nodes = batch["nodes"].to(device)
            edges = batch["edges"].to(device)
            edge_features = batch["edge_features"].to(device)
            graph_batch = batch["batch"].to(device)
            targets = batch["labels"].to(device)
            torch.cuda.synchronize()
            after_h2d = time.perf_counter()
            stage["host_to_device"] += after_h2d - h2d_started
            assert all(
                tensor.device.type == "cuda"
                for tensor in (nodes, edges, edge_features, graph_batch, targets)
            )
            optimizer.zero_grad(set_to_none=True)
            forward_started = time.perf_counter()
            logits, _ = model(
                nodes,
                edge_features=edge_features,
                edge_index=edges,
                batch=graph_batch,
                graph_count=int(targets.numel()),
            )
            torch.cuda.synchronize()
            after_forward = time.perf_counter()
            stage["forward"] += after_forward - forward_started
            loss_started = time.perf_counter()
            loss = loss_function(logits, targets)
            torch.cuda.synchronize()
            after_loss = time.perf_counter()
            stage["loss"] += after_loss - loss_started
            backward_started = time.perf_counter()
            loss.backward()
            torch.cuda.synchronize()
            after_backward = time.perf_counter()
            stage["backward"] += after_backward - backward_started
            step_started = time.perf_counter()
            optimizer.step()
            torch.cuda.synchronize()
            after_step = time.perf_counter()
            stage["optimizer_step"] += after_step - step_started
            sync_started = time.perf_counter()
            torch.cuda.synchronize()
            after_sync = time.perf_counter()
            stage["gpu_synchronization"] += after_sync - sync_started
            subgraphs += int(targets.numel())
            nodes_seen += int(nodes.shape[0])
            edges_seen += int(edges.shape[1])
            completed_batches += 1
            profiler.step()
            previous = after_sync
    wall = time.perf_counter() - started
    cpu_after = time.process_time()
    measured = sum(stage.values())
    gpu_compute = stage["forward"] + stage["loss"] + stage["backward"] + stage["optimizer_step"]
    operator_table = profiler.key_averages().table(sort_by="self_cuda_time_total", row_limit=20)
    payload = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_E_COMPLETE",
        "profile_kind": "OLD_PIPELINE_BASELINE"
        if args.loader == "original"
        else "OPTIMIZED_PACKED_PIPELINE",
        "loader": args.loader,
        "workload": {
            "control": "real",
            "role": "node_edge",
            "seed": args.seed,
            "epoch": 0,
            "requested_batches": args.batches,
            "completed_batches": completed_batches,
            "subgraphs": subgraphs,
            "nodes": nodes_seen,
            "edges": edges_seen,
        },
        "environment": environment,
        "wall_seconds": wall,
        "startup_integrity_seconds": integrity_seconds,
        "stage_seconds": stage,
        "stage_fraction": {key: value / max(measured, 1e-12) for key, value in stage.items()},
        "baseline_batches_per_second": completed_batches / max(wall, 1e-12),
        "baseline_subgraphs_per_second": subgraphs / max(wall, 1e-12),
        "baseline_edges_per_second": edges_seen / max(wall, 1e-12),
        "data_wait_fraction": stage["dataset_fetch_and_collation"] / max(measured, 1e-12),
        "h2d_fraction": stage["host_to_device"] / max(measured, 1e-12),
        "gpu_compute_fraction": gpu_compute / max(measured, 1e-12),
        "peak_allocated_vram_bytes": int(torch.cuda.max_memory_allocated()),
        "peak_reserved_vram_bytes": int(torch.cuda.max_memory_reserved()),
        "peak_rss_bytes": "NOT_MEASURED_PORTABLY",
        "process_cpu_seconds": cpu_after - cpu_before,
        "major_profiler_operators": operator_table,
    }
    aggregate: dict[str, Any] = {"schema_version": "1.0.0", "sprint_id": "MDA_E_COMPLETE"}
    if PROFILE_PATH.is_file():
        existing = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
        if "profile_kind" in existing:
            aggregate["baseline"] = existing
        else:
            aggregate.update(existing)
    aggregate["baseline" if args.loader == "original" else "optimized"] = payload
    if "baseline" in aggregate and "optimized" in aggregate:
        baseline = aggregate["baseline"]
        optimized = aggregate["optimized"]
        aggregate["comparison"] = {
            "subgraphs_per_second_speedup": optimized["baseline_subgraphs_per_second"]
            / max(baseline["baseline_subgraphs_per_second"], 1e-12),
            "selected_loader": "packed",
            "parity_required": True,
        }
    atomic_write_text(PROFILE_PATH, json.dumps(aggregate, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {key: value for key, value in payload.items() if key != "major_profiler_operators"},
            indent=2,
        )
    )
    print(operator_table)
    return 0


def main() -> int:
    """Parse command-line arguments for the bounded MDA-E profiler."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--batches", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--loader", choices=["original", "packed"], default="original")
    args = parser.parse_args()
    if not 1 <= args.batches <= 300:
        parser.error("--batches must be between 1 and 300")
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
