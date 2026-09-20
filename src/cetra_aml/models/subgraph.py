"""Small sparse subgraph classifiers for the MDA-D Elliptic2 benchmark.

The models operate only on an explicitly supplied batch of labelled core subgraphs.
They never materialize the Elliptic2 background graph and do not infer labels for nodes.
"""

from __future__ import annotations

from typing import Literal, cast

import torch
from torch import nn


def _sum_pool(values: torch.Tensor, batch: torch.Tensor, graph_count: int) -> torch.Tensor:
    pooled = values.new_zeros((graph_count, values.shape[1]))
    pooled.index_add_(0, batch, values)
    return pooled


def _mean_pool(values: torch.Tensor, batch: torch.Tensor, graph_count: int) -> torch.Tensor:
    pooled = _sum_pool(values, batch, graph_count)
    counts = values.new_zeros((graph_count, 1))
    counts.index_add_(0, batch, values.new_ones((values.shape[0], 1)))
    return pooled / counts.clamp_min(1.0)


class DeepSetsSubgraphClassifier(nn.Module):
    """Permutation-invariant node-set classifier with no topology input."""

    def __init__(self, input_dim: int, hidden_dim: int, dropout: float = 0.1) -> None:
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
        )
        self.head = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, 1),
        )

    def forward(
        self,
        node_features: torch.Tensor,
        edge_index: torch.Tensor,
        batch: torch.Tensor,
        roles: torch.Tensor,
        graph_count: int,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Return graph logits and pooled representations; topology arguments are ignored."""
        del edge_index, roles
        encoded = self.encoder(node_features)
        mean = _mean_pool(encoded, batch, graph_count)
        squared_mean = _mean_pool(encoded.square(), batch, graph_count)
        representation = torch.cat(
            (mean, (squared_mean - mean.square()).clamp_min(1e-12).sqrt()), 1
        )
        return self.head(representation).squeeze(1), representation


class SparseSubgraphClassifier(nn.Module):
    """GIN/GraphSAGE core-subgraph classifier with global or boundary-role pooling."""

    def __init__(
        self,
        architecture: Literal["gin", "graphsage"],
        input_dim: int,
        hidden_dim: int,
        *,
        layers: int = 2,
        dropout: float = 0.1,
        boundary_pooling: bool = False,
    ) -> None:
        super().__init__()
        if layers < 1:
            raise ValueError("a subgraph encoder needs at least one message-passing layer")
        self.architecture = architecture
        self.boundary_pooling = boundary_pooling
        self.input = nn.Linear(input_dim, hidden_dim)
        multiplier = 2 if architecture == "graphsage" else 1
        self.layers = nn.ModuleList(
            nn.Linear(hidden_dim * multiplier, hidden_dim) for _ in range(layers)
        )
        self.dropout = nn.Dropout(dropout)
        pool_multiplier = 6 if boundary_pooling else 2
        self.head = nn.Sequential(
            nn.Linear(hidden_dim * pool_multiplier, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, 1),
        )

    def _message_layer(
        self, values: torch.Tensor, edge_index: torch.Tensor, layer: nn.Linear
    ) -> torch.Tensor:
        aggregate = values.new_zeros(values.shape)
        degree = values.new_zeros((values.shape[0], 1))
        if edge_index.numel():
            source, target = edge_index[0], edge_index[1]
            aggregate.index_add_(0, target, values[source])
            degree.index_add_(0, target, values.new_ones((target.numel(), 1)))
        if self.architecture == "graphsage":
            mean = aggregate / degree.clamp_min(1.0)
            return cast(torch.Tensor, layer(torch.cat((values, mean), 1)))
        return cast(torch.Tensor, layer(values + aggregate))

    def _boundary_pool(
        self, values: torch.Tensor, batch: torch.Tensor, roles: torch.Tensor, graph_count: int
    ) -> torch.Tensor:
        pools: list[torch.Tensor] = []
        for role in (0, 1, 2):
            mask = roles == role
            if bool(mask.any()):
                mean = _mean_pool(values[mask], batch[mask], graph_count)
                count = values.new_zeros((graph_count, 1))
                count.index_add_(0, batch[mask], values.new_ones((int(mask.sum()), 1)))
                present = count > 0
            else:
                mean = values.new_zeros((graph_count, values.shape[1]))
                present = values.new_zeros((graph_count, 1), dtype=torch.bool)
            global_mean = _mean_pool(values, batch, graph_count)
            pools.extend(
                (
                    torch.where(present, mean, global_mean),
                    torch.where(present, mean.square(), global_mean.square()),
                )
            )
        return torch.cat(pools, 1)

    def forward(
        self,
        node_features: torch.Tensor,
        edge_index: torch.Tensor,
        batch: torch.Tensor,
        roles: torch.Tensor,
        graph_count: int,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Encode a sparse mini-batch and return one logit per labelled subgraph."""
        values = torch.relu(self.input(node_features))
        for layer in self.layers:
            values = self.dropout(
                torch.relu(self._message_layer(values, edge_index, cast(nn.Linear, layer)))
            )
        if self.boundary_pooling:
            representation = self._boundary_pool(values, batch, roles, graph_count)
        else:
            mean = _mean_pool(values, batch, graph_count)
            squared_mean = _mean_pool(values.square(), batch, graph_count)
            representation = torch.cat(
                (mean, (squared_mean - mean.square()).clamp_min(1e-12).sqrt()), 1
            )
        return self.head(representation).squeeze(1), representation


class EdgeAwareSubgraphClassifier(nn.Module):
    """Small edge-aware GraphSAGE-style classifier for native Elliptic2 attributes.

    For each directed edge ``u -> v`` the message is
    ``ReLU(W_m [h_u || W_e e_uv])``. Messages are mean-aggregated at ``v`` and
    combined with its current state. Consequently changing edge attributes can
    change logits even when node attributes and topology remain fixed.
    """

    def __init__(
        self,
        node_input_dim: int,
        edge_input_dim: int,
        hidden_dim: int,
        *,
        layers: int = 2,
        dropout: float = 0.1,
    ) -> None:
        super().__init__()
        if layers < 1:
            raise ValueError("an edge-aware encoder needs at least one message-passing layer")
        self.node_input = nn.Linear(node_input_dim, hidden_dim)
        self.edge_input = nn.Linear(edge_input_dim, hidden_dim)
        self.message_layers = nn.ModuleList(
            nn.Linear(hidden_dim * 2, hidden_dim) for _ in range(layers)
        )
        self.update_layers = nn.ModuleList(
            nn.Linear(hidden_dim * 2, hidden_dim) for _ in range(layers)
        )
        self.dropout = nn.Dropout(dropout)
        self.head = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, 1),
        )

    def forward(
        self,
        node_features: torch.Tensor,
        edge_index: torch.Tensor,
        edge_features: torch.Tensor,
        batch: torch.Tensor,
        graph_count: int,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Return graph logits and pooled representations using edge attributes."""
        values = torch.relu(self.node_input(node_features))
        encoded_edges = torch.relu(self.edge_input(edge_features))
        for message_layer, update_layer in zip(
            self.message_layers, self.update_layers, strict=True
        ):
            aggregate = values.new_zeros(values.shape)
            degree = values.new_zeros((values.shape[0], 1))
            if edge_index.numel():
                source, target = edge_index[0], edge_index[1]
                messages = torch.relu(
                    message_layer(torch.cat((values[source], encoded_edges), dim=1))
                )
                aggregate.index_add_(0, target, messages)
                degree.index_add_(0, target, values.new_ones((target.numel(), 1)))
            mean = aggregate / degree.clamp_min(1.0)
            values = self.dropout(torch.relu(update_layer(torch.cat((values, mean), dim=1))))
        pooled_mean = _mean_pool(values, batch, graph_count)
        pooled_squared = _mean_pool(values.square(), batch, graph_count)
        representation = torch.cat(
            (pooled_mean, (pooled_squared - pooled_mean.square()).clamp_min(1e-12).sqrt()),
            dim=1,
        )
        return self.head(representation).squeeze(1), representation


def subgraph_parameter_counts(model: nn.Module) -> dict[str, int]:
    """Return transparent parameter counts for encoder, pooling, head, and total."""
    input_parameters = sum(
        value.numel() for value in getattr(model, "input", nn.Identity()).parameters()
    )
    encoder_parameters = sum(
        value.numel() for value in getattr(model, "encoder", nn.Identity()).parameters()
    )
    encoder_parameters += sum(
        value.numel() for value in getattr(model, "layers", nn.ModuleList()).parameters()
    )
    head_parameters = sum(
        value.numel() for value in getattr(model, "head", nn.Identity()).parameters()
    )
    total = sum(value.numel() for value in model.parameters())
    return {
        "input": int(input_parameters),
        "encoder": int(encoder_parameters),
        "pool": 0,
        "head": int(head_parameters),
        "total": int(total),
    }
