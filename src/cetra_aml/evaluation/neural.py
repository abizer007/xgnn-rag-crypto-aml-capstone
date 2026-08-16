"""Deterministic mini-batch training for non-message-passing Phase 4 MLPs."""

from __future__ import annotations

import copy
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import numpy as np
import torch
from numpy.typing import NDArray
from torch import nn
from torch.utils.data import DataLoader, Dataset, TensorDataset

from cetra_aml.models.mlp import FeedForwardMLP


@dataclass(slots=True)
class MLPTrainingResult:
    """Best-validation feed-forward model and its complete bounded history."""

    model: FeedForwardMLP
    best_epoch: int
    stopped_epoch: int
    training_history: list[float]
    validation_history: list[float]
    checkpoint_path: Path
    device: str


def _device(requested: str) -> torch.device:
    if requested == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if requested == "cuda" and not torch.cuda.is_available():
        raise ValueError("CUDA requested but unavailable")
    if requested not in {"cpu", "cuda"}:
        raise ValueError(f"unsupported device: {requested}")
    return torch.device(requested)


def _loader(
    features: NDArray[np.float64],
    labels: NDArray[np.int64],
    *,
    batch_size: int,
    shuffle: bool,
    seed: int,
) -> DataLoader[tuple[torch.Tensor, torch.Tensor]]:
    dataset = cast(
        Dataset[tuple[torch.Tensor, torch.Tensor]],
        TensorDataset(
            torch.from_numpy(features.astype(np.float32, copy=False)),
            torch.from_numpy(labels.astype(np.float32, copy=False)),
        ),
    )
    generator = torch.Generator().manual_seed(seed)
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=shuffle,
        generator=generator,
        num_workers=0,
        drop_last=False,
    )


def train_mlp(
    train_features: NDArray[np.float64],
    train_labels: NDArray[np.int64],
    validation_features: NDArray[np.float64],
    validation_labels: NDArray[np.int64],
    parameters: dict[str, Any],
    *,
    seed: int,
    checkpoint_path: Path,
) -> MLPTrainingResult:
    """Train on train mini-batches and stop using validation loss only."""
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)
    device = _device(str(parameters.get("device", "cpu")))
    model = FeedForwardMLP(
        train_features.shape[1],
        [int(value) for value in parameters.get("hidden_dims", [32, 16])],
        activation=str(parameters.get("activation", "relu")),
        dropout=float(parameters.get("dropout", 0.2)),
        normalization=str(parameters.get("normalization", "layer_norm")),
        output_dim=1,
    ).to(device)
    weighted = bool(parameters.get("weighted_loss", False))
    positive = int(train_labels.sum())
    negative = len(train_labels) - positive
    positive_weight = negative / positive if weighted and positive else 1.0
    loss_function = nn.BCEWithLogitsLoss(
        pos_weight=torch.tensor([positive_weight], dtype=torch.float32, device=device)
    )
    optimizer_name = str(parameters.get("optimizer", "adamw"))
    optimizer_type: type[torch.optim.Optimizer]
    if optimizer_name == "adamw":
        optimizer_type = torch.optim.AdamW
    elif optimizer_name == "adam":
        optimizer_type = torch.optim.Adam
    else:
        raise ValueError(f"unsupported optimizer: {optimizer_name}")
    optimizer = optimizer_type(
        model.parameters(),
        lr=float(parameters.get("learning_rate", 1e-3)),
        weight_decay=float(parameters.get("weight_decay", 1e-4)),
    )
    batch_size = int(parameters.get("batch_size", 256))
    train_loader = _loader(
        train_features, train_labels, batch_size=batch_size, shuffle=True, seed=seed
    )
    validation_loader = _loader(
        validation_features,
        validation_labels,
        batch_size=batch_size,
        shuffle=False,
        seed=seed,
    )
    patience = int(parameters.get("early_stopping_patience", 5))
    maximum_epochs = int(parameters.get("maximum_epochs", 30))
    gradient_clip = float(parameters.get("gradient_clip", 1.0))
    best_loss = float("inf")
    best_state: dict[str, torch.Tensor] | None = None
    best_epoch = 0
    stale = 0
    training_history: list[float] = []
    validation_history: list[float] = []
    stopped_epoch = maximum_epochs
    for epoch in range(1, maximum_epochs + 1):
        model.train()
        losses: list[float] = []
        for batch_features, batch_labels in train_loader:
            optimizer.zero_grad(set_to_none=True)
            logits = model(batch_features.to(device)).squeeze(1)
            loss = loss_function(logits, batch_labels.to(device))
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), gradient_clip)
            optimizer.step()
            losses.append(float(loss.detach().cpu()))
        training_history.append(float(np.mean(losses)))
        model.eval()
        validation_losses: list[float] = []
        with torch.no_grad():
            for batch_features, batch_labels in validation_loader:
                logits = model(batch_features.to(device)).squeeze(1)
                loss = loss_function(logits, batch_labels.to(device))
                validation_losses.append(float(loss.detach().cpu()))
        validation_loss = float(np.mean(validation_losses))
        validation_history.append(validation_loss)
        if validation_loss < best_loss - 1e-10:
            best_loss = validation_loss
            best_epoch = epoch
            best_state = copy.deepcopy(model.state_dict())
            stale = 0
        else:
            stale += 1
            if stale >= patience:
                stopped_epoch = epoch
                break
    if best_state is None:
        raise RuntimeError("MLP training produced no validation checkpoint")
    model.load_state_dict(best_state)
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "state_dict": best_state,
            "input_dimension": train_features.shape[1],
            "embedding_dimension": model.embedding_dim,
            "best_epoch": best_epoch,
            "stopped_epoch": stopped_epoch,
            "parameters": parameters,
            "seed": seed,
        },
        checkpoint_path,
    )
    return MLPTrainingResult(
        model=model,
        best_epoch=best_epoch,
        stopped_epoch=stopped_epoch,
        training_history=training_history,
        validation_history=validation_history,
        checkpoint_path=checkpoint_path,
        device=str(device),
    )


def mlp_probabilities(
    model: FeedForwardMLP,
    features: NDArray[np.float64],
    *,
    device: str,
    batch_size: int,
) -> NDArray[np.float64]:
    """Return uncalibrated sigmoid scores from raw binary logits."""
    model.eval()
    target = torch.device(device)
    result: list[NDArray[np.float64]] = []
    tensor = torch.from_numpy(features.astype(np.float32, copy=False))
    loader = DataLoader(TensorDataset(tensor), batch_size=batch_size, shuffle=False)
    with torch.no_grad():
        for (batch,) in loader:
            logits = model(batch.to(target)).squeeze(1)
            result.append(torch.sigmoid(logits).cpu().numpy().astype(np.float64))
    return np.concatenate(result)


def mlp_embeddings(
    model: FeedForwardMLP,
    features: NDArray[np.float64],
    *,
    device: str,
    batch_size: int,
) -> NDArray[np.float64]:
    """Extract label-free feed-forward embeddings for a two-stage classifier."""
    model.eval()
    target = torch.device(device)
    result: list[NDArray[np.float64]] = []
    tensor = torch.from_numpy(features.astype(np.float32, copy=False))
    loader = DataLoader(TensorDataset(tensor), batch_size=batch_size, shuffle=False)
    with torch.no_grad():
        for (batch,) in loader:
            result.append(model.encode(batch.to(target)).cpu().numpy().astype(np.float64))
    return np.concatenate(result)
