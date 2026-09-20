"""Frozen configuration training with validation-only selection and resumable receipts."""

from __future__ import annotations

import copy
import pickle
import random
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import torch
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import average_precision_score

from cetra_aml.losses.rare_event import cetra_rare_transaction_loss, training_class_weights

from .contracts import (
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
from .metrics import metrics
from .predictive import aggregate_seeds, experiment, resources


def seed_all(seed: int) -> None:
    """Set all RNGs; report CUDA sparse reductions as potentially nondeterministic."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.set_num_threads(4)


def train_neural(
    row: dict[str, Any], inputs: Any, labels: Any, train: Any, validation: Any, root: Path
) -> tuple[Any, list[dict[str, Any]], str]:
    """Use existing model/loss math; move the unchanged full-batch contract to CUDA."""
    from cetra_aml.evaluation import mda_b as legacy

    config = copy.deepcopy(legacy.load_mda_b_config(root))
    config["models"][row["model"]] = row["configuration"]
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = legacy._build_torch_model(row["model"], config, inputs).to(device)
    for name in ("native", "temporal", "structural", "motif", "edge_index"):
        setattr(inputs, name, getattr(inputs, name).to(device))
    y = torch.as_tensor(labels.astype(np.float32), device=device)
    ti = torch.as_tensor(train, device=device)
    vi = torch.as_tensor(validation, device=device)
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=float(config["learning_rate"]),
        weight_decay=float(config["weight_decay"]),
    )
    rare = row["model"] == "cetra_rare_adapted"
    cfg = row["configuration"]
    weights = (
        training_class_weights(
            y[ti], strategy="effective_number", beta=float(cfg["beta"]), split="train"
        )
        if rare
        else None
    )
    best = -1.0
    state = {}
    trace = []
    patience = 0
    for epoch in range(1, int(config["maximum_epochs"]) + 1):
        model.train()
        optimizer.zero_grad(set_to_none=True)
        logits, _, _ = legacy._forward(model, row["model"], inputs)
        if rare:
            assert weights is not None
            losses, _ = cetra_rare_transaction_loss(
                logits[ti],
                y[ti],
                inputs.structural[ti],
                weights,
                split="train",
                alpha_positive=float(cfg["alpha_positive"]),
                alpha_negative=float(cfg["alpha_negative"]),
                gamma_positive=float(cfg["gamma_positive"]),
                gamma_negative=float(cfg["gamma_negative"]),
                lambda_ranking=float(cfg["lambda_ranking"]),
                ranking_temperature=float(cfg["ranking_temperature"]),
                maximum_pairs=int(cfg["maximum_pairs"]),
                hard_fraction=float(cfg["hard_fraction"]),
                seed=row["seed"] + epoch,
            )
            loss = losses["total"]
        else:
            loss = torch.nn.functional.binary_cross_entropy_with_logits(logits[ti], y[ti])
        if not torch.isfinite(loss):
            raise FloatingPointError("nonfinite loss")
        loss.backward()  # type: ignore[no-untyped-call]
        torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
        optimizer.step()
        model.eval()
        with torch.no_grad():
            logits, _, _ = legacy._forward(model, row["model"], inputs)
            score = torch.sigmoid(logits[vi]).cpu().numpy()
        ap = float(average_precision_score(labels[validation], score))
        trace.append({"epoch": epoch, "training_loss": float(loss.detach()), "validation_ap": ap})
        if ap > best:
            best = ap
            state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
            patience = 0
        else:
            patience += 1
            if patience >= config["early_stopping_patience"]:
                break
    model.load_state_dict(state)
    return model.eval(), trace, device


def five_seed(p: dict[str, Any], root: Path = ROOT) -> dict[str, Any]:
    """Run only preregistered model cells; verify and reuse successful seeds."""
    from cetra_aml.data.mda_d import fit_train_preprocessing, load_ethereum_accounts
    from cetra_aml.evaluation import mda_b as legacy

    historical = read(root / "evaluation_registry/phase21_predictive_results.json")["results"]
    results = []
    cache: dict[str, Any] = {}
    start_block = time.perf_counter()
    for original in [r for r in p["predictions"] if r["id"] in p["five_seed_models"]]:
        cells = []
        for seed in p["seeds"]:
            row = {**original, "seed": seed}
            if seed == 42:
                cells.append(next(r for r in historical if r["id"] == original["id"]))
                continue
            run_id = "phase21-train-" + digest([p["fingerprint"], original["id"], seed])[:18]
            receipt = root / f"evaluation_registry/phase21_seed_runs/{run_id}.json"
            if receipt.exists():
                old = read(receipt)
                if old["status"] == "VALID":
                    check_binding(old["prediction"], root)
                    check_binding(old["checkpoint"], root)
                cells.append(old)
                continue
            started = time.perf_counter()
            result = {
                **row,
                "run_id": run_id,
                "start_time": datetime.now(UTC).isoformat(),
                "protocol_fingerprint": p["fingerprint"],
                "status": "RUNNING",
                "trace": [],
            }
            write(receipt, result)
            try:
                if started - start_block > p["compute"]["maximum_wall_seconds"]:
                    raise TimeoutError("preregistered block wall budget exceeded")
                seed_all(seed)
                if torch.cuda.is_available():
                    torch.cuda.reset_peak_memory_stats()
                if row["dataset"] not in cache:
                    split = read(
                        root / f"data_registry/split_indices/{row['dataset']}/{row['split']}.json"
                    )
                    with np.load(root / split["indices_artifact"], allow_pickle=False) as arr:
                        train, validation, test = (
                            arr[k].astype(np.int64) for k in ("train", "validation", "test")
                        )
                    split_isolation(train, validation, test)
                    if row["dataset"] == "ethereum_fraud":
                        data: Any = load_ethereum_accounts(root)
                        x, pre = fit_train_preprocessing(data.features, train)
                        ids = np.asarray(
                            [
                                __import__("hashlib")
                                .sha256(str(i).encode("utf-8"))
                                .hexdigest()[:16]
                                for i in data.identifiers
                            ]
                        )
                        inputs = None
                        groups = ids
                    else:
                        data = legacy.load_transaction_data("elliptic", root)
                        inputs, pre = legacy.prepare_inputs(data, train, row["split"])
                        x = inputs.native.numpy().astype(np.float64)
                        ids = data.transaction_ids.astype(str)
                        groups = data.time_step
                        temporal_isolation(
                            data.time_step[train], data.time_step[validation], data.time_step[test]
                        )
                    cache[row["dataset"]] = (
                        data,
                        x,
                        pre,
                        ids,
                        groups,
                        inputs,
                        train,
                        validation,
                        test,
                    )
                data, x, pre, ids, groups, inputs, train, validation, test = cache[row["dataset"]]
                if (
                    row["dataset"] == "ethereum_fraud"
                    and pre["fingerprint"] != row["feature_fingerprint"]
                ):
                    raise ValueError("preprocessing differs from freeze")
                if (
                    row["dataset"] == "elliptic"
                    and inputs.feature_fingerprint != row["feature_fingerprint"]
                ):
                    raise ValueError("feature contract differs from freeze")
                output = root / "artifacts/phase21" / run_id
                output.mkdir(parents=True, exist_ok=True)
                config = dict(row["configuration"])
                train_started = time.perf_counter()
                if row["model"] in (
                    "histogram_gradient_boosting",
                    "random_forest",
                    "feature_baseline",
                ):
                    config.pop("estimator", None)
                    model = (
                        RandomForestClassifier(**config, random_state=seed, n_jobs=4)
                        if row["model"] == "random_forest"
                        else HistGradientBoostingClassifier(**config, random_state=seed)
                    )
                    kw = {}
                    if (
                        row["dataset"] == "ethereum_fraud"
                        and row["model"] == "histogram_gradient_boosting"
                    ):
                        y = data.labels[train]
                        kw["sample_weight"] = np.where(
                            y == 1, len(y) / (2 * np.sum(y == 1)), len(y) / (2 * np.sum(y == 0))
                        )
                    model.fit(x[train], data.labels[train], **kw)
                    checkpoint = output / "checkpoint.pkl"
                    checkpoint.write_bytes(pickle.dumps(model))
                    validation_score = model.predict_proba(x[validation])[:, 1]
                    result["trace"] = [
                        {
                            "iterations": int(
                                getattr(model, "n_iter_", config.get("n_estimators", 0) or 0)
                            ),
                            "validation_ap": float(
                                average_precision_score(data.labels[validation], validation_score)
                            ),
                            "selection": "FIXED_CONFIG_NO_PHASE21_SELECTION",
                        }
                    ]
                    result["device"] = "cpu"
                    result["training_seconds"] = time.perf_counter() - train_started
                    inference = time.perf_counter()
                    score = model.predict_proba(x[test])[:, 1]
                else:
                    model, trace, device = train_neural(
                        row, inputs, data.labels, train, validation, root
                    )
                    result["trace"] = trace
                    result["device"] = device
                    checkpoint = output / "checkpoint.pt"
                    torch.save(model.state_dict(), checkpoint)
                    result["training_seconds"] = time.perf_counter() - train_started
                    inference = time.perf_counter()
                    with torch.no_grad():
                        logits, _, _ = legacy._forward(model, row["model"], inputs)
                        score = (
                            torch.sigmoid(logits[torch.as_tensor(test, device=device)])
                            .cpu()
                            .numpy()
                            .astype(np.float64)
                        )
                    if device == "cuda":
                        torch.cuda.synchronize()
                result["inference_seconds"] = time.perf_counter() - inference
                pred = Predictions(ids[test].astype(str), data.labels[test], score)
                artifact = output / "predictions.npz"
                np.savez_compressed(
                    artifact,
                    ids=pred.ids,
                    label=pred.labels,
                    probability=pred.scores,
                    time_step=groups[test],
                )
                result.update(
                    {
                        "status": "VALID",
                        "metrics": metrics(pred),
                        "prediction": binding(artifact, root),
                        "checkpoint": binding(checkpoint, root),
                        "label_checksum": array_digest(pred.labels),
                        "id_checksum": array_digest(pred.ids),
                        "prediction_checksum": array_digest(pred.scores),
                        "preprocessing": pre,
                        "threshold_source": p["threshold_source"],
                        "determinism": "seeded Python/NumPy/Torch CPU/CUDA; cuDNN deterministic; sparse CUDA reductions may be nondeterministic",
                    }
                )
            except Exception as exc:
                result.update(
                    {
                        "status": "RESOURCE_BLOCKED"
                        if isinstance(exc, (TimeoutError, torch.cuda.OutOfMemoryError))
                        else "INVALIDATED_FIREWALL",
                        "failure": type(exc).__name__ + ": " + str(exc),
                    }
                )
            result["elapsed_seconds"] = time.perf_counter() - started
            result["resources"] = resources()
            result["peak_allocated_mib"] = (
                torch.cuda.max_memory_allocated() / 2**20 if torch.cuda.is_available() else 0.0
            )
            result["peak_reserved_mib"] = (
                torch.cuda.max_memory_reserved() / 2**20 if torch.cuda.is_available() else 0.0
            )
            experiment(
                result,
                p,
                result["elapsed_seconds"],
                result,
                root,
                failure="SUCCEEDED" if result["status"] == "VALID" else "FAILED",
            )
            write(receipt, result)
            cells.append(result)
            print(run_id, row["model"], seed, result["status"], flush=True)
        results.append(
            {
                "model_id": original["id"],
                "dataset": original["dataset"],
                "model": original["model"],
                "split": original["split"],
                **aggregate_seeds(cells, p["seeds"]),
            }
        )
        write(
            root / "evaluation_registry/phase21_seed_results.json",
            {
                "schema_version": "1.0.0",
                "protocol_fingerprint": p["fingerprint"],
                "studies": results,
            },
        )
    return {"studies": results}
