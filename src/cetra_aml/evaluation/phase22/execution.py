"""Reuse frozen parents and train only missing preregistered variant cells."""

from __future__ import annotations

import copy
import gc
import platform
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import torch

from cetra_aml.evaluation.phase21.contracts import (
    ROOT,
    Predictions,
    array_digest,
    binding,
    check_binding,
    digest,
    read,
    split_isolation,
    temporal_isolation,
    write,
)
from cetra_aml.evaluation.phase21.metrics import metrics
from cetra_aml.evaluation.phase21.predictive import load_predictions, resources
from cetra_aml.evaluation.phase21.seeds import seed_all
from cetra_aml.schema_validation import validate_record


def receipt(p: dict[str, Any], r: dict[str, Any], root: Path) -> None:
    """Record real execution resources and failures in the common experiment schema."""
    record = {
        "schema_version": "1.0.0",
        "experiment_id": r["run_id"],
        "hypothesis": "Frozen Phase22 matched component contribution",
        "changed_variable": r["model_id"],
        "expected_observation": "Preserve positive, null and negative effects",
        "stopping_rule": "frozen epochs/validation selection; no test tuning",
        "git_commit": p["git_commit"],
        "configuration_checksum": digest(r["configuration"]),
        "dataset_checksum": r.get("dataset_fingerprint", "UNAVAILABLE"),
        "split_identifier": p["split"],
        "feature_manifest_identifier": r.get("feature_fingerprint", "UNAVAILABLE"),
        "seed": r["seed"],
        "model": r["model_id"],
        "loss": "FROZEN_EXISTING_ENGINE",
        "imbalance_strategy": r["configuration"].get("loss_strategy", "unweighted_bce"),
        "calibration_method": "none_frozen_0.5",
        "hardware": platform.processor() + "; " + r["device"],
        "software_environment": platform.python_version() + "; torch " + torch.__version__,
        "start_time": r["start_time"],
        "elapsed_time": r["elapsed_seconds"],
        "peak_ram": r["resources"]["peak_ram_mib"],
        "peak_vram": r.get("peak_allocated_mib", 0.0),
        "checkpoint_path": r.get("checkpoint", {}).get("path", "UNAVAILABLE"),
        "predictions_path": r.get("prediction", {}).get("path", "UNAVAILABLE"),
        "explanations_path": "UNAVAILABLE",
        "retrieval_outputs_path": "DEPENDENCY_BLOCKED",
        "metrics": r.get("metrics", {}),
        "failure_status": "SUCCEEDED" if r["status"] == "VALID" else r["failure"],
    }
    validate_record(record, "experiment_result.schema.json")
    write(root / f"evaluation_registry/phase22_experiments/{r['run_id']}.json", record)


def resume(path: Path, p: dict[str, Any], root: Path) -> dict[str, Any] | None:
    """Reuse only intact exact successful cells; failed receipts remain visible."""
    if not path.exists():
        return None
    r: dict[str, Any] = read(path)
    if r["protocol_fingerprint"] != p["fingerprint"]:
        raise ValueError("resume protocol mismatch")
    if r["status"] != "VALID":
        raise ValueError("FAILED_CELL_REQUIRES_EXPLICIT_REPAIR:" + r["run_id"])
    check_binding(r["prediction"], root)
    check_binding(r["checkpoint"], root)
    if r.get("subgraph_prediction"):
        check_binding(r["subgraph_prediction"], root)
    return r


def _data(engine: int, root: Path) -> Any:
    limits = dict.fromkeys(("train", "validation", "test"))
    if engine == 5:
        from cetra_aml.evaluation.gnn_data import load_amlsim_graph

        return load_amlsim_graph(
            split_id="amlsim_temporal_v1", row_limits=limits, seed=42, root=root
        )
    if engine == 6:
        from cetra_aml.evaluation.temporal_data import load_amlsim_temporal

        return load_amlsim_temporal(
            split_id="amlsim_temporal_v1", row_limits=limits, history_size=4, seed=42, root=root
        )
    from cetra_aml.evaluation.phase7_data import (
        build_phase7_subgraph_records,
        load_amlsim_phase7,
        load_amlsim_phase7_subgraphs,
    )

    records, _ = build_phase7_subgraph_records(root, seed=42)
    data = load_amlsim_phase7(
        split_id="amlsim_temporal_v1", row_limits=limits, history_size=4, seed=42, root=root
    )
    return data, load_amlsim_phase7_subgraphs(records, history_size=4, root=root)


def _historical(row: dict[str, Any], root: Path) -> dict[str, Any] | None:
    if row["engine"] not in (7, 8):
        return None
    for r in read(root / f"evaluation_registry/phase{row['engine']}_evidence.json")[
        "canonical_runs"
    ]:
        if r["split_id"] != "amlsim_temporal_v1":
            continue
        if row["id"] == "motif_full" or row["id"] == r.get("method_name"):
            return dict(r)
    return None


def execute(p: dict[str, Any], *, tasks: list[str] | None = None, root: Path = ROOT) -> None:
    """Run serial CUDA fits; use one data load per engine and bounded model matrix."""
    selected = {r["id"] for r in p["models"] if tasks is None or r["task"] in tasks}
    for c in p["comparisons"]:
        if tasks is None or c["task"] in tasks:
            selected.update([c["parent"], c["variant"]])
    old = read(root / "evaluation_registry/phase21_predictive_results.json")["results"]
    cache: dict[int, Any] = {}
    start = time.perf_counter()
    for row in p["models"]:
        if row["id"] not in selected:
            continue
        for seed in p["seeds"]:
            run_id = "phase22-" + digest([p["fingerprint"], row, seed])[:20]
            path = root / f"evaluation_registry/phase22_runs/{run_id}.json"
            if resume(path, p, root) is not None:
                continue
            if time.perf_counter() - start > p["compute"]["maximum_wall_seconds"]:
                raise TimeoutError("PHASE22_COMPUTE_BUDGET_EXHAUSTED")
            started = time.perf_counter()
            cfg = copy.deepcopy(row["configuration"])
            r: dict[str, Any] = {
                "run_id": run_id,
                "model_id": row["id"],
                "model": row["model"],
                "dataset": "amlsim",
                "split": p["split"],
                "seed": seed,
                "target_unit": "transaction",
                "evidence_class": "CONTROLLED_SYNTHETIC",
                "configuration": cfg,
                "protocol_fingerprint": p["fingerprint"],
                "start_time": datetime.now(UTC).isoformat(),
                "status": "RUNNING",
                "device": "cuda",
                "new_fit": False,
                "training_seconds": 0.0,
                "pretraining_seconds": 0.0,
                "parameter_count": None,
                "inference_seconds": None,
            }
            write(path, r)
            print("START", row["id"], seed, flush=True)
            try:
                seed_all(seed)
                model: Any
                if not torch.cuda.is_available():
                    raise RuntimeError("CUDA_UNAVAILABLE_FOR_PREREGISTERED_NEW_FITS")
                torch.cuda.reset_peak_memory_stats()
                historical = next(
                    (
                        x
                        for x in old
                        if seed == 42
                        and x["model"] == row["historical_model"]
                        and x["split"] == p["split"]
                    ),
                    None,
                )
                if historical is not None:
                    pred, _ = load_predictions(historical, old, root)
                    if metrics(pred) != historical["metrics"]:
                        raise ValueError("PHASE21_METRIC_PARITY_FAILURE")
                    # Reject changed supervised settings; contrastive-only keys are irrelevant to scratch.
                    hc = historical["configuration"]
                    for k in (
                        "hidden_dim",
                        "layers",
                        "dropout",
                        "learning_rate",
                        "maximum_epochs",
                        "early_stopping_patience",
                        "optimizer",
                        "weight_decay",
                    ):
                        if cfg[k] != hc[k]:
                            raise ValueError("HISTORICAL_CONFIGURATION_MISMATCH:" + k)
                    r.update(
                        {
                            k: historical[k]
                            for k in (
                                "prediction",
                                "checkpoint",
                                "dataset_fingerprint",
                                "split_fingerprint",
                                "feature_fingerprint",
                            )
                        }
                    )
                    r.update(
                        device="cpu",
                        reused_run=historical["id"],
                        provenance="HISTORICAL_EXACT_SCORE_REUSE",
                    )
                    # Reliable parameter count from actual architecture, never file size.
                    if row["engine"] == 5:
                        from cetra_aml.evaluation.phase5 import load_checkpoint

                        model, _ = load_checkpoint(check_binding(r["checkpoint"], root))
                    else:
                        from cetra_aml.evaluation.phase6 import load_temporal_checkpoint

                        model, _ = load_temporal_checkpoint(check_binding(r["checkpoint"], root))
                    r["parameter_count"] = sum(
                        v.numel() for v in model.parameters() if v.requires_grad
                    )
                else:
                    engine = min(row["engine"], 7)
                    if engine not in cache:
                        cache.clear()
                        gc.collect()
                        cache[engine] = _data(engine, root)
                    data = cache[engine]
                    temporal = data[0].temporal if engine == 7 else data
                    split_isolation(
                        *(getattr(temporal, part).rows for part in ("train", "validation", "test"))
                    )
                    if engine != 5:
                        temporal_isolation(
                            *(
                                getattr(temporal, part).timestamps.numpy()
                                for part in ("train", "validation", "test")
                            )
                        )
                    r.update(
                        dataset_fingerprint=temporal.dataset_checksum,
                        split_fingerprint=temporal.split_fingerprint,
                        feature_fingerprint=data[0].context_fingerprint
                        if engine == 7
                        else data.feature_fingerprint,
                    )
                    output = root / "artifacts/phase22" / run_id
                    output.mkdir(parents=True, exist_ok=True)
                    checkpoint = output / "checkpoint.pt"
                    cfg["device"] = "cuda"
                    prior = _historical(row, root) if seed == 42 else None
                    if prior:
                        from cetra_aml.models.cetra_motif import build_cetra_motif_model

                        lineage = prior["lineage"]
                        bound = {
                            "path": lineage["checkpoint_path"],
                            "sha256": lineage["checkpoint_sha256"],
                        }
                        checkpoint = check_binding(bound, root)
                        payload = torch.load(checkpoint, map_location="cpu", weights_only=True)
                        actual = dict(payload["model_config"])
                        expected = dict(cfg)
                        actual.pop("device", None)
                        expected.pop("device", None)
                        if actual != expected:
                            raise ValueError("historical checkpoint config mismatch")
                        model = build_cetra_motif_model("cetra_motif", cfg)
                        model.load_state_dict(payload["state_dict"])
                        model.eval()
                        device = torch.device("cpu")
                        r.update(
                            device="cpu",
                            reused_run=prior["experiment_id"],
                            provenance="HISTORICAL_CHECKPOINT_REPLAY",
                        )
                    else:
                        r["new_fit"] = True
                        if engine == 5:
                            from cetra_aml.evaluation.phase5 import train_gnn

                            trained: Any = train_gnn(
                                data, row["model"], cfg, seed=seed, checkpoint_path=checkpoint
                            )
                        elif engine == 6:
                            from cetra_aml.evaluation.phase6 import (
                                pretrain_temporal,
                                train_temporal,
                            )

                            pre = None
                            if cfg["pretraining_enabled"]:
                                pre = output / "pretrained.pt"
                                pr = pretrain_temporal(data, cfg, seed=seed, checkpoint_path=pre)
                                r["pretraining_seconds"] = pr["runtime_seconds"]
                                r["pretraining"] = {
                                    "checkpoint": binding(pre, root),
                                    "labels_consumed": pr["labels_consumed"],
                                    "maximum_timestamp": pr["maximum_timestamp"],
                                    "event_count": pr["event_count"],
                                }
                            trained = train_temporal(
                                data,
                                row["model"],
                                cfg,
                                seed=seed,
                                checkpoint_path=checkpoint,
                                pretrained_checkpoint=pre,
                            )
                        elif row["engine"] == 7:
                            from cetra_aml.evaluation.phase7 import train_phase7

                            trained = train_phase7(
                                data[0],
                                data[1],
                                row["model"],
                                cfg,
                                seed=seed,
                                checkpoint_path=checkpoint,
                            )
                        else:
                            from cetra_aml.evaluation.phase8 import train_phase8

                            trained = train_phase8(
                                data[0],
                                data[1],
                                cfg,
                                seed=seed,
                                checkpoint_path=checkpoint,
                                root=root,
                            )
                        model, device = trained.model, trained.device
                        r.update(
                            training_seconds=trained.training_seconds,
                            trace=trained.history,
                            provenance="PHASE22_CANONICAL_ABLATION",
                        )
                    r["parameter_count"] = sum(
                        v.numel() for v in model.parameters() if v.requires_grad
                    )
                    model.eval()
                    inference = time.perf_counter()
                    with torch.no_grad():
                        if engine == 5:
                            from cetra_aml.evaluation.phase5 import _loss, _partition_scores

                            embeddings = model.encode(
                                data.node_features.to(device), data.message_edge_index.to(device)
                            )
                            scores, _ = _partition_scores(
                                model,
                                embeddings,
                                data.test,
                                device=device,
                                batch_size=int(cfg["edge_batch_size"]),
                                loss_function=_loss(cfg, data.train.labels, device),
                            )
                            ids = data.test.identifiers.numpy().astype(str)
                            labels = data.test.labels.numpy().astype(np.int64)
                        elif engine == 6:
                            from cetra_aml.evaluation.phase6 import (
                                _partition_scores as temporal_scores,
                            )

                            scores, _ = temporal_scores(
                                model,
                                data.node_features.to(device),
                                data.test,
                                device=device,
                                batch_size=int(cfg["event_batch_size"]),
                                loss_function=torch.nn.BCEWithLogitsLoss(),
                            )
                            ids, labels = (
                                data.test.identifiers.numpy().astype(str),
                                data.test.labels.numpy().astype(np.int64),
                            )
                        else:
                            from cetra_aml.evaluation.phase7 import (
                                _partition_outputs,
                                _subgraph_output,
                            )

                            d, sub = data
                            scores, _, _, _ = _partition_outputs(
                                model,
                                d.temporal.node_features.to(device),
                                d.test,
                                device=device,
                                batch_size=int(cfg["event_batch_size"]),
                            )
                            ids = d.test.temporal.identifiers.numpy().astype(str)
                            labels = d.test.temporal.labels.numpy().astype(np.int64)
                            sg = _subgraph_output(
                                model, sub.node_features.to(device), sub.test, device
                            )
                            assert sg.subgraph_logits is not None
                            sp = Predictions(
                                np.asarray(sub.test.group_ids),
                                sub.test.labels.numpy().astype(np.int64),
                                torch.sigmoid(sg.subgraph_logits).cpu().numpy().astype(np.float64),
                            )
                            np.savez_compressed(
                                output / "subgraph.npz",
                                ids=sp.ids,
                                label=sp.labels,
                                probability=sp.scores,
                            )
                            r["subgraph_prediction"] = binding(output / "subgraph.npz", root)
                            r["subgraph_metrics"] = metrics(sp)
                            r["subgraph_fingerprint"] = sub.records_fingerprint
                    r["inference_seconds"] = time.perf_counter() - inference
                    pred = Predictions(ids, labels, np.asarray(scores, dtype=np.float64))
                    np.savez_compressed(
                        output / "predictions.npz",
                        ids=pred.ids,
                        label=pred.labels,
                        probability=pred.scores,
                        split=np.full(len(ids), "test"),
                    )
                    r["prediction"] = binding(output / "predictions.npz", root)
                    r["checkpoint"] = binding(checkpoint, root)
                r.update(
                    status="VALID",
                    metrics=metrics(pred),
                    id_checksum=array_digest(pred.ids),
                    label_checksum=array_digest(pred.labels),
                    prediction_checksum=array_digest(pred.scores),
                )
            except Exception as exc:
                r.update(status="FAILED", failure=type(exc).__name__ + ": " + str(exc))
            r.update(
                elapsed_seconds=time.perf_counter() - started,
                resources=resources(),
                peak_allocated_mib=torch.cuda.max_memory_allocated() / 2**20
                if torch.cuda.is_available()
                else 0.0,
                peak_reserved_mib=torch.cuda.max_memory_reserved() / 2**20
                if torch.cuda.is_available()
                else 0.0,
            )
            r["configuration"] = row["configuration"]
            write(path, r)
            receipt(p, r, root)
            print(
                r["status"],
                row["id"],
                seed,
                round(r["elapsed_seconds"], 2),
                r.get("failure", ""),
                flush=True,
            )
            if r["status"] != "VALID":
                raise RuntimeError(r["failure"])
            del model
            gc.collect()
            torch.cuda.empty_cache()
