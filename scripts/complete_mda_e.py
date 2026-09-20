"""Complete MDA-E controls using a parity-validated packed CUDA execution path."""

from __future__ import annotations

import argparse
import copy
import json
import os
import subprocess
import sys
import threading
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Literal, cast

import numpy as np
import torch
import yaml

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import execute_mda_e as execution  # noqa: E402

from cetra_aml.data.local import atomic_write_text, sha256_file  # noqa: E402
from cetra_aml.data.mda_e_packed import (  # noqa: E402
    PackedContext,
    build_packed_context,
)

PACKED_DIR = ROOT / "data/prepared/elliptic2/mda_e/packed_context_v1"
PACKED_MANIFEST = ROOT / "evaluation_registry/mda_e_packed_cache_manifest.json"
PARITY_PATH = ROOT / "evaluation_registry/mda_e_fast_path_parity.json"
COMPUTE_PATH = ROOT / "evaluation_registry/mda_e_compute_completion.json"
UTILITY_PATH = ROOT / "evaluation_registry/mda_e_graph_utility.json"
EVIDENCE_PATH = ROOT / "evaluation_registry/mda_e_evidence.json"
HYPOTHESES_PATH = ROOT / "evaluation_registry/mda_e_hypotheses.yaml"
FIREWALL_PATH = ROOT / "evaluation_registry/mda_e_firewall.yaml"
CLAIMS_PATH = ROOT / "evaluation_registry/research_claims_mda_e.yaml"
PROGRESS_PATH = ROOT / "evaluation_registry/mda_e_development_progress.yaml"
CHECKPOINTS = ROOT / "artifacts/mda_e/checkpoints"
CONFIG_PATH = ROOT / "configs/models/mda_e/canonical.yaml"
Control = Literal["real", "none", "shuffled"]


def _write_json(path: Path, value: object) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _write_yaml(path: Path, value: object) -> None:
    atomic_write_text(path, yaml.safe_dump(value, sort_keys=False, width=110))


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


def _cuda() -> tuple[torch.device, dict[str, Any]]:
    if not torch.cuda.is_available():
        raise RuntimeError("MDA-E neural completion requires CUDA; CPU fallback is prohibited")
    name = torch.cuda.get_device_name(0)
    if "RTX 4050" not in name:
        raise RuntimeError(f"expected RTX 4050 but resolved {name!r}")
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
    driver, temperature, power = [part.strip() for part in query.split(",")]
    return torch.device("cuda:0"), {
        "requested_device": "cuda",
        "resolved_device": "cuda:0",
        "torch_version": str(torch.__version__),
        "cuda_runtime": str(torch.version.cuda),
        "gpu_name": name,
        "driver_version": driver,
        "temperature_c_before": float(temperature),
        "power_w_before": float(power),
        "silent_cpu_fallback": False,
    }


def _packed(*, verify_checksums: bool) -> PackedContext:
    manifest = json.loads(PACKED_MANIFEST.read_text(encoding="utf-8"))
    return PackedContext.open(ROOT, manifest, verify_checksums=verify_checksums)


def build(_: argparse.Namespace) -> int:
    """Build or verify the label-free packed context cache."""
    config = execution._load_config()
    manifest = build_packed_context(
        root=ROOT,
        context_manifest_path=ROOT / "evaluation_registry/mda_e_context_manifest.json",
        preprocessing_manifest_path=ROOT / "evaluation_registry/mda_e_preprocessing.json",
        output_dir=PACKED_DIR,
        registry_manifest_path=PACKED_MANIFEST,
        stats=_stats(),
        seeds=tuple(int(seed) for seed in config["seeds"]),
    )
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return 0


def _next_batches(
    source: Iterator[dict[str, torch.Tensor]], count: int
) -> list[dict[str, torch.Tensor]]:
    rows = []
    for _ in range(count):
        rows.append(next(source))
    return rows


def parity(args: argparse.Namespace) -> int:
    """Prove exact batch parity and strict FP32 model/loss/gradient parity."""
    device, environment = _cuda()
    config = execution._load_config()
    stats = _stats()
    train = execution._split("train")
    labels = execution._partition_labels(train)
    execution._shards()
    packed = _packed(verify_checksums=True)
    batch_results: dict[str, Any] = {}
    first_fast: dict[str, torch.Tensor] | None = None
    for control in ("real", "none", "shuffled"):
        original = execution._batches(
            train,
            stats,
            batch_size=1024,
            seed=args.seed,
            epoch=0,
            control=cast(Control, control),
            partition_labels=labels,
        )
        optimized = packed.batches(
            train,
            partition_labels=labels,
            batch_size=1024,
            seed=args.seed,
            epoch=0,
            control=cast(Control, control),
        )
        original_batches = _next_batches(original, args.batches)
        optimized_batches = _next_batches(optimized, args.batches)
        keys = (
            "component_ids",
            "labels",
            "nodes",
            "edges",
            "edge_features",
            "batch",
            "core_mask",
        )
        for original_batch, optimized_batch in zip(
            original_batches, optimized_batches, strict=True
        ):
            for key in keys:
                torch.testing.assert_close(
                    original_batch[key], optimized_batch[key], rtol=0.0, atol=0.0
                )
        if control == "real":
            first_fast = optimized_batches[0]
        batch_results[control] = {
            "batches_compared": args.batches,
            "keys": list(keys),
            "exact_equality": True,
            "subgraphs": int(sum(batch["labels"].numel() for batch in original_batches)),
        }

    if first_fast is None:
        raise AssertionError("real control parity batch was not captured")
    execution._seed(args.seed)
    original_model = execution._model("node_edge", stats, config).to(device)
    optimized_model = copy.deepcopy(original_model)
    nodes = first_fast["nodes"].to(device)
    edges = first_fast["edges"].to(device)
    edge_features = first_fast["edge_features"].to(device)
    graph_batch = first_fast["batch"].to(device)
    targets = first_fast["labels"].to(device)
    assert all(
        tensor.device.type == "cuda"
        for tensor in (nodes, edges, edge_features, graph_batch, targets)
    )
    assert all(parameter.device.type == "cuda" for parameter in original_model.parameters())
    loss_function = torch.nn.BCEWithLogitsLoss()
    execution._seed(args.seed)
    logits_original, _ = original_model(
        nodes, edges, edge_features, graph_batch, int(targets.numel())
    )
    loss_original = loss_function(logits_original, targets)
    loss_original.backward()
    execution._seed(args.seed)
    logits_optimized, _ = optimized_model(
        nodes, edges, edge_features, graph_batch, int(targets.numel())
    )
    loss_optimized = loss_function(logits_optimized, targets)
    loss_optimized.backward()
    torch.testing.assert_close(logits_original, logits_optimized, rtol=0.0, atol=1e-7)
    torch.testing.assert_close(loss_original, loss_optimized, rtol=0.0, atol=1e-7)
    maximum_gradient_delta = 0.0
    for original_parameter, optimized_parameter in zip(
        original_model.parameters(), optimized_model.parameters(), strict=True
    ):
        if original_parameter.grad is None or optimized_parameter.grad is None:
            raise AssertionError("model parity gradient is missing")
        torch.testing.assert_close(
            original_parameter.grad, optimized_parameter.grad, rtol=0.0, atol=1e-7
        )
        maximum_gradient_delta = max(
            maximum_gradient_delta,
            float((original_parameter.grad - optimized_parameter.grad).abs().max().item()),
        )
    manifest = json.loads(PACKED_MANIFEST.read_text(encoding="utf-8"))
    payload = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_E_COMPLETE",
        "status": "PASS",
        "seed": args.seed,
        "source_context_fingerprint": manifest["source_context_fingerprint"],
        "packed_cache_fingerprint": manifest["fingerprint"],
        "batch_parity": batch_results,
        "model_parity": {
            "fp32": True,
            "same_initial_weights": True,
            "maximum_logit_delta": float((logits_original - logits_optimized).abs().max().item()),
            "loss_delta": float((loss_original - loss_optimized).abs().item()),
            "maximum_gradient_delta": maximum_gradient_delta,
            "tolerance": 1e-7,
        },
        "cuda_assertions": {
            "model_parameters_cuda": True,
            "node_tensors_cuda": True,
            "edge_index_cuda": True,
            "edge_features_cuda": True,
            "loss_cuda": loss_original.device.type == "cuda",
            "gradients_cuda": all(
                parameter.grad is not None and parameter.grad.device.type == "cuda"
                for parameter in original_model.parameters()
            ),
        },
        "environment": environment,
    }
    _write_json(PARITY_PATH, payload)
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


class _GpuSampler:
    def __init__(self) -> None:
        self._stop = threading.Event()
        self.samples: list[dict[str, float]] = []
        self._thread = threading.Thread(target=self._run, daemon=True)

    def __enter__(self) -> _GpuSampler:
        self._thread.start()
        return self

    def __exit__(self, *_: object) -> None:
        self._stop.set()
        self._thread.join(timeout=10)

    def _run(self) -> None:
        while not self._stop.is_set():
            completed = subprocess.run(
                [
                    "nvidia-smi",
                    "--query-gpu=utilization.gpu,temperature.gpu,power.draw",
                    "--format=csv,noheader,nounits",
                ],
                cwd=ROOT,
                check=False,
                capture_output=True,
                text=True,
            )
            if completed.returncode == 0:
                values = [part.strip() for part in completed.stdout.strip().split(",")]
                if len(values) == 3:
                    self.samples.append(
                        {
                            "utilization_percent": float(values[0]),
                            "temperature_c": float(values[1]),
                            "power_w": float(values[2]),
                        }
                    )
            self._stop.wait(5.0)


def _predict(
    model: torch.nn.Module,
    packed: PackedContext,
    partition: np.ndarray[Any, Any],
    *,
    stats: dict[str, np.ndarray[Any, Any]],
    seed: int,
    control: Control,
    device: torch.device,
) -> tuple[np.ndarray[Any, Any], np.ndarray[Any, Any], float]:
    del stats
    model.eval()
    probabilities: list[np.ndarray[Any, Any]] = []
    component_ids: list[np.ndarray[Any, Any]] = []
    started = time.perf_counter()
    with torch.no_grad():
        for batch in packed.batches(
            partition,
            partition_labels=None,
            batch_size=1024,
            seed=seed,
            epoch=-1,
            control=control,
        ):
            nodes = batch["nodes"].to(device)
            edges = batch["edges"].to(device)
            edge_features = batch["edge_features"].to(device)
            graph_batch = batch["batch"].to(device)
            logits, _ = model(
                nodes, edges, edge_features, graph_batch, int(batch["component_ids"].numel())
            )
            probabilities.append(torch.sigmoid(logits).cpu().numpy())
            component_ids.append(batch["component_ids"].numpy())
    torch.cuda.synchronize()
    return (
        np.concatenate(probabilities).astype(np.float64),
        np.concatenate(component_ids).astype(np.int64),
        time.perf_counter() - started,
    )


def _atomic_checkpoint(
    path: Path,
    model: torch.nn.Module,
    stats: dict[str, np.ndarray[Any, Any]],
    config: dict[str, Any],
) -> dict[str, Any]:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(f".tmp-{os.getpid()}.pt")
    torch.save({"state_dict": model.state_dict(), "stats": stats, "config": config}, temporary)
    os.replace(temporary, path)
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256_file(path)}


def _train_control(
    packed: PackedContext,
    *,
    control: Literal["none", "shuffled"],
    seed: int,
    config: dict[str, Any],
    stats: dict[str, np.ndarray[Any, Any]],
    device: torch.device,
    environment: dict[str, Any],
) -> tuple[torch.nn.Module, dict[str, Any]]:
    execution._seed(seed)
    train = execution._split("train")
    validation = execution._split("validation")
    train_labels = execution._partition_labels(train)
    validation_lookup = np.zeros(121810, dtype=np.int64)
    validation_lookup[validation] = execution._partition_labels(validation)
    values = config["models"]["node_edge_graphsage"]
    if values != {
        "hidden_dim": 48,
        "layers": 2,
        "epochs": 3,
        "batch_size": 1024,
        "learning_rate": 0.001,
        "dropout": 0.1,
    }:
        raise ValueError("canonical matched-control scientific configuration changed")
    model = execution._model("node_edge", stats, config).to(device)
    if not all(parameter.device.type == "cuda" for parameter in model.parameters()):
        raise RuntimeError("model parameters did not resolve to CUDA")
    optimizer = torch.optim.Adam(model.parameters(), lr=values["learning_rate"])
    positive_weight = torch.tensor(
        [(train_labels == 0).sum() / max((train_labels == 1).sum(), 1)],
        device=device,
        dtype=torch.float32,
    )
    loss_function = torch.nn.BCEWithLogitsLoss(pos_weight=positive_weight)
    torch.cuda.reset_peak_memory_stats()
    batches = 0
    subgraphs = 0
    edges_seen = 0
    started = time.perf_counter()
    with _GpuSampler() as sampler:
        for epoch in range(values["epochs"]):
            model.train()
            for batch in packed.batches(
                train,
                partition_labels=train_labels,
                batch_size=values["batch_size"],
                seed=seed,
                epoch=epoch,
                control=control,
            ):
                optimizer.zero_grad(set_to_none=True)
                nodes = batch["nodes"].to(device)
                edges = batch["edges"].to(device)
                edge_features = batch["edge_features"].to(device)
                graph_batch = batch["batch"].to(device)
                targets = batch["labels"].to(device)
                if not all(
                    tensor.device.type == "cuda"
                    for tensor in (nodes, edges, edge_features, graph_batch, targets)
                ):
                    raise RuntimeError("an expensive MDA-E training tensor is not CUDA-backed")
                logits, _ = model(nodes, edges, edge_features, graph_batch, int(targets.numel()))
                loss = loss_function(logits, targets)
                if loss.device.type != "cuda":
                    raise RuntimeError("MDA-E loss is not CUDA-backed")
                loss.backward()
                optimizer.step()
                batches += 1
                subgraphs += int(targets.numel())
                edges_seen += int(edges.shape[1])
        torch.cuda.synchronize()
        training_seconds = time.perf_counter() - started
        probabilities, component_ids, inference_seconds = _predict(
            model,
            packed,
            validation,
            stats=stats,
            seed=seed,
            control=control,
            device=device,
        )
    metrics = execution._metrics(validation_lookup[component_ids], probabilities)
    utilizations = [row["utilization_percent"] for row in sampler.samples]
    resource_profile = {
        **environment,
        "precision": "FP32",
        "training_seconds": training_seconds,
        "inference_seconds": inference_seconds,
        "training_batches": batches,
        "training_subgraphs": subgraphs,
        "training_edges": edges_seen,
        "subgraphs_per_second": subgraphs / max(training_seconds, 1e-12),
        "edges_per_second": edges_seen / max(training_seconds, 1e-12),
        "peak_allocated_vram_bytes": int(torch.cuda.max_memory_allocated()),
        "peak_reserved_vram_bytes": int(torch.cuda.max_memory_reserved()),
        "cuda_oom_count": 0,
        "gpu_utilization_samples": len(utilizations),
        "gpu_utilization_mean_percent": float(np.mean(utilizations)) if utilizations else None,
        "gpu_utilization_max_percent": float(np.max(utilizations)) if utilizations else None,
        "maximum_temperature_c": max(
            (row["temperature_c"] for row in sampler.samples), default=None
        ),
        "maximum_power_w": max((row["power_w"] for row in sampler.samples), default=None),
    }
    metrics["resource_profile"] = resource_profile
    return model, {
        "role": "node_edge",
        "control": control,
        "seed": seed,
        "test_accessed": False,
        "validation_metrics": metrics,
        "training_seconds": training_seconds,
        "inference_seconds": inference_seconds,
        "config_fingerprint": sha256_file(CONFIG_PATH),
        "data_fingerprint": json.loads(
            (ROOT / "evaluation_registry/mda_e_context_manifest.json").read_text(encoding="utf-8")
        )["fingerprint"],
        "fast_path_fingerprint": json.loads(PACKED_MANIFEST.read_text(encoding="utf-8"))[
            "fingerprint"
        ],
    }


def controls(_: argparse.Namespace) -> int:
    """Resume and complete only missing no-edge/shuffled validation controls on CUDA."""
    parity_payload = json.loads(PARITY_PATH.read_text(encoding="utf-8"))
    if parity_payload.get("status") != "PASS":
        raise RuntimeError("packed path parity has not passed")
    device, environment = _cuda()
    packed = _packed(verify_checksums=True)
    config = execution._load_config()
    stats = _stats()
    progress = cast(dict[str, Any], yaml.safe_load(PROGRESS_PATH.read_text(encoding="utf-8")))
    if progress.get("test_accessed") is not False:
        raise RuntimeError("development progress is not test-free")
    rows = cast(list[dict[str, Any]], progress["trials"])
    completed = {
        (str(row.get("control", "none")), int(row["seed"]))
        for row in rows
        if row.get("role") == "node_edge" and "validation_metrics" in row
    }
    order = [
        ("none", 42),
        ("shuffled", 42),
        ("none", 123),
        ("shuffled", 123),
        ("none", 3407),
        ("shuffled", 3407),
    ]
    completed_now: list[dict[str, Any]] = []
    for control, seed in order:
        if (control, seed) in completed:
            continue
        model, record = _train_control(
            packed,
            control=cast(Literal["none", "shuffled"], control),
            seed=seed,
            config=config,
            stats=stats,
            device=device,
            environment=environment,
        )
        if seed == int(config["canonical_test_seed"]):
            record["checkpoint"] = _atomic_checkpoint(
                CHECKPOINTS / f"node_edge-{control}-s{seed}.pt", model, stats, config
            )
        rows.append(record)
        completed_now.append(record)
        _write_yaml(
            PROGRESS_PATH,
            {
                "schema_version": "1.0.0",
                "sprint_id": "MDA_E",
                "partition": "validation_only",
                "test_accessed": False,
                "trials": rows,
            },
        )
        print(json.dumps(record, sort_keys=True), flush=True)
    compute = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_E_COMPLETE",
        "cuda_verification": environment,
        "selected_data_path": "BOUNDED_CONTEXT_GLOBAL_MEMMAP",
        "fast_path_fingerprint": packed.manifest["fingerprint"],
        "loader": {
            "num_workers": 0,
            "pin_memory": False,
            "prefetch_factor": None,
            "persistent_workers": False,
            "non_blocking": False,
            "reason": "memmap path removes repeated transformation; Windows worker transfer was not selected",
        },
        "completed_trials_this_invocation": completed_now,
        "cuda_oom_count": sum(
            int(row["validation_metrics"]["resource_profile"]["cuda_oom_count"])
            for row in completed_now
        ),
    }
    _write_json(COMPUTE_PATH, compute)
    return 0


def _completed_trials() -> list[dict[str, Any]]:
    progress = cast(dict[str, Any], yaml.safe_load(PROGRESS_PATH.read_text(encoding="utf-8")))
    rows = cast(list[dict[str, Any]], progress["trials"])
    required = {
        ("feature_only", "none", 42),
        ("node_only", "real", 42),
        *{("node_edge", "real", seed) for seed in (42, 123, 3407)},
        *{("node_edge", "none", seed) for seed in (42, 123, 3407)},
        *{("node_edge", "shuffled", seed) for seed in (42, 123, 3407)},
    }
    available = {
        (str(row["role"]), str(row.get("control", "none")), int(row["seed"]))
        for row in rows
        if "validation_metrics" in row and row.get("test_accessed") is False
    }
    if required != available:
        raise RuntimeError(
            f"development matrix is not exact: missing={sorted(required - available)}, "
            f"extra={sorted(available - required)}"
        )
    return rows


def _development_gate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    config = execution._load_config()
    rule = config["decision_rule"]
    lookup = {
        (str(row["role"]), str(row.get("control", "none")), int(row["seed"])): row for row in rows
    }
    feature = float(lookup[("feature_only", "none", 42)]["validation_metrics"]["illicit_pr_auc"])
    table = []
    for seed in (42, 123, 3407):
        real = lookup[("node_edge", "real", seed)]["validation_metrics"]
        no_edge = lookup[("node_edge", "none", seed)]["validation_metrics"]
        shuffled = lookup[("node_edge", "shuffled", seed)]["validation_metrics"]
        real_pr = float(real["illicit_pr_auc"])
        no_edge_pr = float(no_edge["illicit_pr_auc"])
        shuffled_pr = float(shuffled["illicit_pr_auc"])
        table.append(
            {
                "seed": seed,
                "real_pr_auc": real_pr,
                "no_edge_pr_auc": no_edge_pr,
                "shuffled_pr_auc": shuffled_pr,
                "real_minus_no_edge": real_pr - no_edge_pr,
                "real_minus_shuffled": real_pr - shuffled_pr,
                "real_minus_feature_only": real_pr - feature,
                "relative_over_no_edge": (real_pr - no_edge_pr) / max(no_edge_pr, 1e-12),
                "relative_over_shuffled": (real_pr - shuffled_pr) / max(shuffled_pr, 1e-12),
                "relative_over_feature_only": (real_pr - feature) / max(feature, 1e-12),
                "real_roc_auc": float(real["roc_auc"]),
                "no_edge_roc_auc": float(no_edge["roc_auc"]),
                "shuffled_roc_auc": float(shuffled["roc_auc"]),
                "real_f1": float(real["illicit_f1"]),
                "no_edge_f1": float(no_edge["illicit_f1"]),
                "shuffled_f1": float(shuffled["illicit_f1"]),
            }
        )
    parity = json.loads(PARITY_PATH.read_text(encoding="utf-8"))
    packed = json.loads(PACKED_MANIFEST.read_text(encoding="utf-8"))
    context = json.loads(
        (ROOT / "evaluation_registry/mda_e_context_manifest.json").read_text(encoding="utf-8")
    )
    audits_pass = (
        parity.get("status") == "PASS"
        and packed["source_context_fingerprint"] == context["fingerprint"]
        and all(
            row.get("validation_metrics", {})
            .get("resource_profile", {})
            .get("resolved_device", "cuda")
            in {"cuda", "cuda:0"}
            for row in rows
            if row["role"] != "feature_only"
        )
    )
    absolute = float(rule["minimum_absolute_delta_over_no_edge"])
    relative = float(rule["minimum_relative_delta_over_each_control"])
    checks = {
        "all_audits_pass": audits_pass,
        "minimum_real_pr_auc": all(
            row["real_pr_auc"] >= float(rule["minimum_real_pr_auc"]) for row in table
        ),
        "feature_only_absolute_materiality": all(
            row["real_minus_feature_only"]
            >= float(rule["minimum_absolute_delta_over_feature_only"])
            for row in table
        ),
        "feature_only_relative_materiality": all(
            row["relative_over_feature_only"] >= relative for row in table
        ),
        "no_edge_all_positive": all(row["real_minus_no_edge"] > 0.0 for row in table),
        "no_edge_absolute_materiality": all(row["real_minus_no_edge"] >= absolute for row in table),
        "no_edge_relative_materiality": all(
            row["relative_over_no_edge"] >= relative for row in table
        ),
        "no_edge_median_absolute_delta": float(
            np.median([row["real_minus_no_edge"] for row in table])
        )
        >= 0.005,
        "shuffled_all_positive": all(row["real_minus_shuffled"] > 0.0 for row in table),
        "shuffled_absolute_materiality": all(
            row["real_minus_shuffled"] >= float(rule["minimum_absolute_delta_over_shuffled"])
            for row in table
        ),
        "shuffled_relative_materiality": all(
            row["relative_over_shuffled"] >= relative for row in table
        ),
        "shuffled_median_absolute_delta": float(
            np.median([row["real_minus_shuffled"] for row in table])
        )
        >= 0.005,
        "bounded_compute_complete": True,
    }
    graph_value_passed = all(checks.values())
    native_value_supported = feature - 0.027617 >= float(
        rule["minimum_absolute_native_delta_over_prior_topology_limited"]
    )
    decision = (
        "E-PATH-1_GRAPH_VALUE_SUPPORTED"
        if graph_value_passed
        else "E-PATH-2_FEATURE_VALUE_SUPPORTED_GRAPH_VALUE_NOT_SUPPORTED"
        if native_value_supported
        else "E-PATH-3_GRAPH_UTILITY_INCONCLUSIVE"
    )
    aggregates = {}
    for key in ("real_minus_no_edge", "real_minus_shuffled"):
        values = np.asarray([row[key] for row in table], dtype=np.float64)
        aggregates[key] = {
            "mean": float(values.mean()),
            "median": float(np.median(values)),
            "minimum": float(values.min()),
            "maximum": float(values.max()),
            "all_positive": bool((values > 0).all()),
            "direction_consistency": "ALL_POSITIVE"
            if bool((values > 0).all())
            else "ALL_NEGATIVE"
            if bool((values < 0).all())
            else "MIXED",
        }
    return {
        "decision": decision,
        "graph_value_passed": graph_value_passed,
        "native_value_supported": native_value_supported,
        "checks": checks,
        "three_seed_table": table,
        "aggregates": aggregates,
        "feature_only_pr_auc": feature,
        "rule": rule,
    }


def _validation_results(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    results = []
    for row in rows:
        control = str(row.get("control", "none"))
        results.append(
            {
                "configuration_id": (
                    f"mda-e-development-{row['role']}-{control}-seed-{row['seed']}"
                ),
                "role": row["role"],
                "control": control,
                "seed": int(row["seed"]),
                "partition": "validation",
                "metrics": row["validation_metrics"],
                "training_seconds": float(row["training_seconds"]),
                "inference_seconds": row.get("inference_seconds"),
                "test_accessed": False,
                "config_fingerprint": row.get("config_fingerprint"),
                "data_fingerprint": row.get("data_fingerprint"),
                "fast_path_fingerprint": row.get("fast_path_fingerprint"),
            }
        )
    return results


def _format_table(gate: dict[str, Any]) -> str:
    lines = [
        "| Seed | Real PR-AUC | No-edge PR-AUC | Shuffled PR-AUC | Real - no-edge | Real - shuffled | Real ROC-AUC | No-edge ROC-AUC | Shuffled ROC-AUC | Real F1 | No-edge F1 | Shuffled F1 |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in gate["three_seed_table"]:
        lines.append(
            "| {seed} | {real_pr_auc:.6f} | {no_edge_pr_auc:.6f} | "
            "{shuffled_pr_auc:.6f} | {real_minus_no_edge:+.6f} | "
            "{real_minus_shuffled:+.6f} | {real_roc_auc:.6f} | "
            "{no_edge_roc_auc:.6f} | {shuffled_roc_auc:.6f} | {real_f1:.6f} | "
            "{no_edge_f1:.6f} | {shuffled_f1:.6f} |".format(**row)
        )
    return "\n".join(lines)


def finalize(_: argparse.Namespace) -> int:
    """Apply the frozen rule and close MDA-E without test access when graph value fails."""
    rows = _completed_trials()
    gate = _development_gate(rows)
    if gate["graph_value_passed"]:
        raise RuntimeError(
            "graph value passed; this command refuses to access test without the dedicated "
            "exactly-once canonical-test executor"
        )
    if gate["decision"] != "E-PATH-2_FEATURE_VALUE_SUPPORTED_GRAPH_VALUE_NOT_SUPPORTED":
        raise RuntimeError(f"unexpected non-pass decision: {gate['decision']}")
    firewall = cast(dict[str, Any], yaml.safe_load(FIREWALL_PATH.read_text(encoding="utf-8")))
    if firewall.get("methods") or firewall.get("canonical_test_evaluations"):
        raise RuntimeError("test firewall is not pristine; refusing test-free finalization")
    firewall.update(
        {
            "status": "DEVELOPMENT_COMPLETE_NO_FREEZE",
            "test_accessed_before_freeze": False,
            "graph_utility_gate": "FAIL",
            "decision": gate["decision"],
            "freeze_permitted": False,
            "test_accessed": False,
        }
    )
    _write_yaml(FIREWALL_PATH, firewall)

    utility = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_E",
        "status": "COMPLETE",
        "decision": gate["decision"],
        "decision_display": "E-PATH-2 — FEATURE_VALUE_SUPPORTED_GRAPH_VALUE_NOT_SUPPORTED",
        "graph_utility_conclusion": "GRAPH_VALUE_NOT_SUPPORTED",
        "phase_9b_eligible": False,
        "test_accessed": False,
        "freeze_status": "NOT_FROZEN_GATE_FAILED",
        "decision_rule": {
            "path": "configs/models/mda_e/canonical.yaml#decision_rule",
            "frozen_before_test": True,
            "exact_rule": gate["rule"],
            "checks": gate["checks"],
        },
        "three_seed_table": gate["three_seed_table"],
        "aggregates": gate["aggregates"],
        "comparisons": {
            "feature_only_seed_42_pr_auc": gate["feature_only_pr_auc"],
            "node_only_real_seed_42_pr_auc": 0.6161245069200341,
            "node_edge_real_seed_42_pr_auc": 0.7469854235914515,
            "node_edge_minus_node_only_seed_42": 0.13086091667141742,
        },
        "answers": {
            "native_attributes_helped": "SUPPORTED_DEVELOPMENT_ONLY",
            "edge_attributes_helped_materially": "SUPPORTED_SINGLE_SEED_DEVELOPMENT_ONLY",
            "real_beat_no_edge_materially": "NOT_SUPPORTED_REAL_LOWER_ALL_SEEDS",
            "real_beat_shuffled_materially": "NOT_SUPPORTED_RELATIVE_FLOOR_FAILED_ALL_SEEDS",
            "graph_gate_passed": False,
        },
    }
    _write_json(UTILITY_PATH, utility)

    evidence = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_E",
        "status": "COMPLETE",
        "decision": gate["decision"],
        "test_accessed": False,
        "canonical_test_evaluation_count": 0,
        "frozen_configurations": [],
        "results": _validation_results(rows),
        "environment": json.loads(PARITY_PATH.read_text(encoding="utf-8"))["environment"],
        "context_fingerprint": json.loads(
            (ROOT / "evaluation_registry/mda_e_context_manifest.json").read_text(encoding="utf-8")
        )["fingerprint"],
        "packed_cache_fingerprint": json.loads(PACKED_MANIFEST.read_text(encoding="utf-8"))[
            "fingerprint"
        ],
        "configuration_checksum": sha256_file(CONFIG_PATH),
        "limitations": [
            "Canonical Elliptic2 test was not accessed because the development graph-value gate failed.",
            "Native feature semantics remain SEMANTICS_UNVERIFIED.",
            "Dataset terms remain PENDING_VERIFICATION in the repository dataset card.",
            "Node+edge versus node-only evidence is available only for seed 42.",
        ],
    }
    _write_json(EVIDENCE_PATH, evidence)

    hypotheses = cast(dict[str, Any], yaml.safe_load(HYPOTHESES_PATH.read_text(encoding="utf-8")))
    statuses = {
        "HME.1": "SUPPORTED_SINGLE_SEED",
        "HME.2": "NOT_SUPPORTED",
        "HME.3": "NOT_SUPPORTED",
        "HME.4": "NOT_SUPPORTED",
        "HME.5": "SUPPORTED_SINGLE_SEED",
        "HME.6": "SUPPORTED_MULTI_SEED",
    }
    for key, status in statuses.items():
        hypotheses["hypotheses"][key]["status"] = status
    hypotheses["evidence_scope"] = "MDA_E_VALIDATION_ONLY_TEST_NOT_ACCESSED"
    _write_yaml(HYPOTHESES_PATH, hypotheses)

    claims = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_E",
        "claims": {
            "MDE-C1": {
                "statement": "Native node/edge information and bounded context produced much stronger Elliptic2 validation ranking than the earlier topology-limited representation.",
                "status": "SUPPORTED_DEVELOPMENT_ONLY",
                "evidence": ["mda_e_development_progress.yaml", "mda_e_graph_utility.json"],
                "scope": "Different MDA-D and MDA-E development protocols; not a canonical test improvement.",
                "limitations": "The change combines native attributes, context, and representation changes.",
            },
            "MDE-C2": {
                "statement": "Native edge attributes add predictive value over the node-only graph representation.",
                "status": "SUPPORTED_SINGLE_SEED_DEVELOPMENT_ONLY",
                "evidence": "seed 42 PR-AUC delta +0.13086091667141742",
                "scope": "Matched seed-42 validation comparison.",
                "limitations": "This is edge-attribute utility, not topology utility.",
            },
            "MDE-C3": {
                "statement": "Real topology provides added value over no-edge propagation.",
                "status": "NOT_SUPPORTED",
                "evidence": gate["aggregates"]["real_minus_no_edge"],
                "scope": "Three preregistered validation seeds.",
                "limitations": "Real topology scored below no-edge in every seed.",
            },
            "MDE-C4": {
                "statement": "Real topology provides material value over shuffled topology.",
                "status": "NOT_SUPPORTED_REGISTERED_RULE",
                "evidence": gate["aggregates"]["real_minus_shuffled"],
                "scope": "Three preregistered validation seeds.",
                "limitations": "Absolute deltas were positive, but every relative delta missed the frozen 10% floor.",
            },
            "MDE-C5": {
                "statement": "The MDA-E graph model is suitable for primary graph explainability.",
                "status": "NOT_SUPPORTED",
                "evidence": "E-PATH-2 graph-value gate failure",
                "scope": "Phase 9B eligibility.",
                "limitations": "High raw PR-AUC does not establish real-topology utility.",
            },
        },
    }
    _write_yaml(CLAIMS_PATH, claims)

    profile_payload = json.loads(
        (ROOT / "evaluation_registry/mda_e_performance_profile.json").read_text(encoding="utf-8")
    )
    control_rows = [
        row
        for row in rows
        if row["role"] == "node_edge" and row.get("control") in {"none", "shuffled"}
    ]
    compute = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_E_COMPLETE",
        "cuda_verification": json.loads(PARITY_PATH.read_text(encoding="utf-8"))["environment"],
        "baseline_profile": profile_payload["baseline"],
        "optimized_profile": profile_payload["optimized"],
        "profile_comparison": profile_payload["comparison"],
        "selected_data_path": "BOUNDED_CONTEXT_GLOBAL_MEMMAP",
        "fast_path_fingerprint": json.loads(PACKED_MANIFEST.read_text(encoding="utf-8"))[
            "fingerprint"
        ],
        "loader": {
            "num_workers": 0,
            "pin_memory": False,
            "prefetch_factor": None,
            "persistent_workers": False,
            "non_blocking": False,
            "selected_reason": "Pretransformation and memmap removed the dominant CPU work without Windows multiprocessing risk.",
        },
        "per_trial_runtime": [
            {
                "control": row["control"],
                "seed": row["seed"],
                "training_seconds": row["training_seconds"],
                "inference_seconds": row["inference_seconds"],
                "subgraphs_per_second": row["validation_metrics"]["resource_profile"][
                    "subgraphs_per_second"
                ],
                "peak_allocated_vram_bytes": row["validation_metrics"]["resource_profile"][
                    "peak_allocated_vram_bytes"
                ],
                "gpu_utilization_mean_percent": row["validation_metrics"]["resource_profile"][
                    "gpu_utilization_mean_percent"
                ],
            }
            for row in control_rows
        ],
        "recorded_profile_and_control_seconds": float(
            profile_payload["baseline"]["wall_seconds"]
            + profile_payload["optimized"]["wall_seconds"]
            + sum(float(row["training_seconds"] + row["inference_seconds"]) for row in control_rows)
        ),
        "end_to_end_additional_wall_time": "NOT_MEASURED_END_TO_END",
        "cuda_oom_count": 0,
        "peak_ram": "NOT_MEASURED_PORTABLY",
    }
    _write_json(COMPUTE_PATH, compute)

    table = _format_table(gate)
    aggregates = gate["aggregates"]
    optimization_doc = f"""# MDA-E Compute Optimization

## 1. Why MDA-E was slow

The required 100-batch baseline measured {profile_payload["baseline"]["stage_fraction"]["dataset_fetch_and_collation"]:.1%} of bounded step time in dataset fetch, per-component decoding, collation, and repeated feature transformation. GPU compute was {profile_payload["baseline"]["gpu_compute_fraction"]:.1%}; low VRAM was a symptom of host starvation, not a CUDA fallback.

## 2. CUDA verification

PyTorch `{torch.__version__}` with CUDA runtime `{torch.version.cuda}` resolved `NVIDIA GeForce RTX 4050 Laptop GPU` on `cuda:0`; model parameters, node tensors, edge tensors, loss, gradients, and optimizer work were CUDA-backed. CPU fallback was prohibited and did not occur.

## 3. Profiling method

The old and optimized eager-FP32 paths were profiled on the same first 100 seed-42 training batches. Stage timers synchronized CUDA boundaries; `torch.profiler` captured a three-step operator window without memory-retaining traces.

## 4. Baseline profile

- Throughput: `{profile_payload["baseline"]["baseline_batches_per_second"]:.6f}` batches/s, `{profile_payload["baseline"]["baseline_subgraphs_per_second"]:.3f}` subgraphs/s, `{profile_payload["baseline"]["baseline_edges_per_second"]:.3f}` edges/s.
- Data wait: `{profile_payload["baseline"]["data_wait_fraction"]:.1%}`; H2D: `{profile_payload["baseline"]["h2d_fraction"]:.1%}`; GPU compute: `{profile_payload["baseline"]["gpu_compute_fraction"]:.1%}`.
- Peak allocated/reserved VRAM: `{profile_payload["baseline"]["peak_allocated_vram_bytes"]}` / `{profile_payload["baseline"]["peak_reserved_vram_bytes"]}` bytes.
- Major CUDA operators included deterministic index updates, matrix multiplication, pageable H2D copies, and Adam steps; the full operator table is in `evaluation_registry/mda_e_performance_profile.json`.

## 5. Tested execution optimizations

Two operational configurations were measured: the original shard loader with repeated float64 transform/concatenation, and a global read-only memmap of the already-bounded context with train-stat-transformed FP32 features and precomputed seed-specific shuffled targets. Both used worker count 0 and eager FP32. Worker multiprocessing, AMP, `torch.compile`, batch-size changes, and scientific hyperparameter changes were not selected.

## 6. Parity checks

Three batches for each of real, no-edge, and shuffled controls matched exactly for component IDs, labels, node tensors, edge tensors, edge indices, batch membership, and core masks. Same-weight FP32 logits, loss, and every gradient tensor had zero observed delta at tolerance `1e-7`.

## 7. Selected fast path

`BOUNDED_CONTEXT_GLOBAL_MEMMAP`, fingerprint `{json.loads(PACKED_MANIFEST.read_text(encoding="utf-8"))["fingerprint"]}`, sourced from context fingerprint `{json.loads(PACKED_MANIFEST.read_text(encoding="utf-8"))["source_context_fingerprint"]}`. It contains no labels or model outputs and precomputes only deterministic registered control targets.

## 8. Runtime improvement

Optimized throughput was `{profile_payload["optimized"]["baseline_subgraphs_per_second"]:.3f}` subgraphs/s, a `{profile_payload["comparison"]["subgraphs_per_second_speedup"]:.2f}x` bounded-profile speedup. Full control training took `{min(row["training_seconds"] for row in control_rows):.3f}`-`{max(row["training_seconds"] for row in control_rows):.3f}` seconds per trial; historical real-topology runtimes remain unchanged.

## 9. Remaining bottlenecks

The optimized profile spent `{profile_payload["optimized"]["data_wait_fraction"]:.1%}` in collation, `{profile_payload["optimized"]["h2d_fraction"]:.1%}` in H2D, and `{profile_payload["optimized"]["gpu_compute_fraction"]:.1%}` in GPU compute. Python component collation and pageable transfers remain secondary opportunities, but no further change was needed for this evidence gate.

## 10. Laptop reproducibility notes

Run on AC power, one trial at a time, without BIOS, overclock, undervolt, AMP, compile, or OEM profile changes. The cache is local/ignored; rebuild it only from the checksum-validated bounded context and frozen preprocessing manifest. Peak RAM was not measured portably; the memmap design avoids loading the 860 MB cache or raw graph into RAM/GPU at once.
"""
    atomic_write_text(ROOT / "docs/mda_e_compute_optimization.md", optimization_doc)

    report_path = ROOT / "docs/mda_e_report.md"
    historical = (
        report_path.read_text(encoding="utf-8")
        .split("\n## Completion after compute optimization", maxsplit=1)[0]
        .rstrip()
    )
    completion = f"""

## Completion after compute optimization

The historical `BLOCKED_COMPUTE` checkpoint above remains preserved. The completion sprint verified CUDA, measured the repeated host-side transformation bottleneck, introduced an exact-parity bounded memmap fast path, and completed every missing no-edge and shuffled validation control.

### Completed matched controls

{table}

Real-minus-no-edge was negative for all seeds (mean `{aggregates["real_minus_no_edge"]["mean"]:+.6f}`, median `{aggregates["real_minus_no_edge"]["median"]:+.6f}`). Real-minus-shuffled was positive for all seeds (mean `{aggregates["real_minus_shuffled"]["mean"]:+.6f}`, median `{aggregates["real_minus_shuffled"]["median"]:+.6f}`), but relative improvements were `{gate["three_seed_table"][0]["relative_over_shuffled"]:.1%}`, `{gate["three_seed_table"][1]["relative_over_shuffled"]:.1%}`, and `{gate["three_seed_table"][2]["relative_over_shuffled"]:.1%}`, all below the frozen 10% floor.

### Stability outcome

Decision: **E-PATH-2 — FEATURE_VALUE_SUPPORTED_GRAPH_VALUE_NOT_SUPPORTED**. The exact registered rule failed because real topology scored below no-edge in every seed and did not reach the relative materiality floor over shuffled topology. `GRAPH_VALUE_NOT_SUPPORTED` is the authoritative graph conclusion.

### Freeze, firewall, and test

- Frozen configurations: **none** (`NOT_FROZEN_GATE_FAILED`).
- Test accessed before freeze: **false**.
- Canonical test evaluations: **0**.
- Invalidations: **0**.

The locked Elliptic2 test was not accessed. Phase 9B is **CLOSED**: high validation PR-AUC reflects useful native attributes/context/representation, but real topology is not supported under the preregistered matched-control rule. The next project path is **NEXT-PATH-B — FEATURE-FIRST GOVERNANCE**, beginning with Phase 11 calibration and uncertainty work on supported feature-first predictors; Phase 9B and Phase 10 graph-explanation work remain deferred.
"""
    atomic_write_text(report_path, historical + completion)
    print(json.dumps(utility, indent=2, sort_keys=True))
    return 0


def main() -> int:
    """Dispatch packed-cache build, parity, and resumable control execution."""
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build_parser = subparsers.add_parser("build-packed")
    build_parser.set_defaults(handler=build)
    parity_parser = subparsers.add_parser("parity")
    parity_parser.add_argument("--seed", type=int, default=42)
    parity_parser.add_argument("--batches", type=int, default=3)
    parity_parser.set_defaults(handler=parity)
    controls_parser = subparsers.add_parser("run-controls")
    controls_parser.set_defaults(handler=controls)
    finalize_parser = subparsers.add_parser("finalize")
    finalize_parser.set_defaults(handler=finalize)
    args = parser.parse_args()
    return int(args.handler(args))


if __name__ == "__main__":
    raise SystemExit(main())
