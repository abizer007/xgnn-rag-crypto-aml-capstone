"""Feed-forward Phase 4 networks with no graph message passing."""

from __future__ import annotations

from collections.abc import Sequence
from typing import cast

import torch
from torch import nn


class FeedForwardMLP(nn.Module):
    """Configurable tabular encoder and binary-logit head."""

    def __init__(
        self,
        input_dim: int,
        hidden_dims: Sequence[int],
        *,
        activation: str = "relu",
        dropout: float = 0.2,
        normalization: str = "layer_norm",
        output_dim: int = 1,
    ) -> None:
        super().__init__()
        if input_dim < 1 or output_dim < 1 or not hidden_dims:
            raise ValueError("MLP dimensions must be positive and include a hidden layer")
        if not 0.0 <= dropout < 1.0:
            raise ValueError("dropout must be in [0, 1)")
        activations: dict[str, type[nn.Module]] = {"relu": nn.ReLU, "gelu": nn.GELU}
        if activation not in activations:
            raise ValueError(f"unsupported activation: {activation}")
        layers: list[nn.Module] = []
        previous = input_dim
        for width in hidden_dims:
            layers.append(nn.Linear(previous, width))
            if normalization == "batch_norm":
                layers.append(nn.BatchNorm1d(width))
            elif normalization == "layer_norm":
                layers.append(nn.LayerNorm(width))
            elif normalization != "none":
                raise ValueError(f"unsupported normalization: {normalization}")
            layers.extend((activations[activation](), nn.Dropout(dropout)))
            previous = width
        self.encoder = nn.Sequential(*layers)
        self.output = nn.Linear(previous, output_dim)
        self.embedding_dim = previous

    def encode(self, features: torch.Tensor) -> torch.Tensor:
        """Return feed-forward embeddings without using labels or neighborhoods."""
        return cast(torch.Tensor, self.encoder(features))

    def forward(self, features: torch.Tensor) -> torch.Tensor:
        """Return raw logits; sigmoid/softmax belongs outside the loss call."""
        return cast(torch.Tensor, self.output(self.encode(features)))
