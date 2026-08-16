"""Sparse Phase 5 account encoders and transaction-risk prediction heads."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, cast

import torch
from torch import nn


def _activation(name: str) -> nn.Module:
    choices: dict[str, type[nn.Module]] = {"relu": nn.ReLU, "gelu": nn.GELU}
    if name not in choices:
        raise ValueError(f"unsupported activation: {name}")
    return choices[name]()


def _normalization(name: str, width: int) -> nn.Module:
    if name == "layer_norm":
        return nn.LayerNorm(width)
    if name == "batch_norm":
        return nn.BatchNorm1d(width)
    if name == "none":
        return nn.Identity()
    raise ValueError(f"unsupported normalization: {name}")


def validate_graph_inputs(node_features: torch.Tensor, edge_index: torch.Tensor) -> None:
    """Reject malformed sparse graph tensors and missing edge endpoints."""
    if node_features.ndim != 2 or node_features.shape[0] < 1 or node_features.shape[1] < 1:
        raise ValueError("node_features must have shape [nodes, features]")
    if not torch.is_floating_point(node_features) or not torch.isfinite(node_features).all():
        raise ValueError("node_features must be finite floating point values")
    if edge_index.ndim != 2 or edge_index.shape[0] != 2 or edge_index.dtype != torch.long:
        raise ValueError("edge_index must be int64 with shape [2, edges]")
    if edge_index.numel() and (
        int(edge_index.min()) < 0 or int(edge_index.max()) >= node_features.shape[0]
    ):
        raise ValueError("edge_index contains a missing node endpoint")


def _with_self_loops(edge_index: torch.Tensor, node_count: int) -> torch.Tensor:
    nodes = torch.arange(node_count, dtype=torch.long, device=edge_index.device)
    loops = torch.stack((nodes, nodes))
    return torch.cat((edge_index, loops), dim=1)


class SparseGCNLayer(nn.Module):
    """Directed sparse graph convolution without materializing dense adjacency."""

    def __init__(self, input_dim: int, output_dim: int) -> None:
        super().__init__()
        self.linear = nn.Linear(input_dim, output_dim, bias=False)
        self.bias = nn.Parameter(torch.zeros(output_dim))

    def forward(self, values: torch.Tensor, edge_index: torch.Tensor) -> torch.Tensor:
        """Aggregate symmetrically normalized source messages at destinations."""
        edges = _with_self_loops(edge_index, values.shape[0])
        source, destination = edges
        transformed = self.linear(values)
        out_degree = torch.bincount(source, minlength=values.shape[0]).clamp_min(1)
        in_degree = torch.bincount(destination, minlength=values.shape[0]).clamp_min(1)
        weights = (out_degree[source] * in_degree[destination]).to(values.dtype).rsqrt()
        output = transformed.new_zeros((values.shape[0], transformed.shape[1]))
        output.index_add_(0, destination, transformed[source] * weights.unsqueeze(1))
        return cast(torch.Tensor, output + self.bias)


class SparseSAGELayer(nn.Module):
    """Sparse incoming-neighbor mean GraphSAGE layer with a root transform."""

    def __init__(self, input_dim: int, output_dim: int) -> None:
        super().__init__()
        self.neighbor = nn.Linear(input_dim, output_dim, bias=False)
        self.root = nn.Linear(input_dim, output_dim)

    def forward(self, values: torch.Tensor, edge_index: torch.Tensor) -> torch.Tensor:
        """Combine the node root representation with mean incoming messages."""
        source, destination = edge_index
        aggregate = values.new_zeros(values.shape)
        if source.numel():
            aggregate.index_add_(0, destination, values[source])
        degree = torch.bincount(destination, minlength=values.shape[0]).clamp_min(1)
        aggregate = aggregate / degree.to(values.dtype).unsqueeze(1)
        return cast(torch.Tensor, self.root(values) + self.neighbor(aggregate))


class SparseGATLayer(nn.Module):
    """Sparse multi-head graph attention using destination-segment softmax."""

    def __init__(
        self,
        input_dim: int,
        output_dim: int,
        *,
        heads: int,
        attention_dropout: float,
        concatenate: bool,
    ) -> None:
        super().__init__()
        if heads < 1 or (concatenate and output_dim % heads):
            raise ValueError("GAT heads must divide output_dim when concatenating")
        self.heads = heads
        self.concatenate = concatenate
        self.head_dim = output_dim // heads if concatenate else output_dim
        self.linear = nn.Linear(input_dim, heads * self.head_dim, bias=False)
        self.source_attention = nn.Parameter(torch.empty(heads, self.head_dim))
        self.destination_attention = nn.Parameter(torch.empty(heads, self.head_dim))
        self.dropout = nn.Dropout(attention_dropout)
        self.bias = nn.Parameter(torch.zeros(output_dim))
        nn.init.xavier_uniform_(self.source_attention)
        nn.init.xavier_uniform_(self.destination_attention)

    def forward(self, values: torch.Tensor, edge_index: torch.Tensor) -> torch.Tensor:
        """Attend over sparse incoming edges and self-loops only."""
        edges = _with_self_loops(edge_index, values.shape[0])
        source, destination = edges
        projected = self.linear(values).view(values.shape[0], self.heads, self.head_dim)
        logits = (projected[source] * self.source_attention).sum(dim=-1) + (
            projected[destination] * self.destination_attention
        ).sum(dim=-1)
        logits = torch.nn.functional.leaky_relu(logits, negative_slope=0.2)
        maxima = logits.new_full((values.shape[0], self.heads), -torch.inf)
        maxima.scatter_reduce_(
            0,
            destination.unsqueeze(1).expand(-1, self.heads),
            logits,
            reduce="amax",
            include_self=True,
        )
        exponentials = torch.exp(logits - maxima[destination])
        denominators = logits.new_zeros((values.shape[0], self.heads))
        denominators.index_add_(0, destination, exponentials)
        attention = self.dropout(exponentials / denominators[destination].clamp_min(1e-12))
        output = projected.new_zeros((values.shape[0], self.heads, self.head_dim))
        output.index_add_(0, destination, projected[source] * attention.unsqueeze(-1))
        reduced = output.reshape(values.shape[0], -1) if self.concatenate else output.mean(dim=1)
        return cast(torch.Tensor, reduced + self.bias)


class SparseGINLayer(nn.Module):
    """GIN sum aggregation with a learnable epsilon and two-layer MLP update."""

    def __init__(self, input_dim: int, output_dim: int) -> None:
        super().__init__()
        self.epsilon = nn.Parameter(torch.zeros(()))
        self.mlp = nn.Sequential(
            nn.Linear(input_dim, output_dim),
            nn.ReLU(),
            nn.Linear(output_dim, output_dim),
        )

    def forward(self, values: torch.Tensor, edge_index: torch.Tensor) -> torch.Tensor:
        """Apply the standard GIN neighborhood-sum update."""
        source, destination = edge_index
        aggregate = values.new_zeros(values.shape)
        if source.numel():
            aggregate.index_add_(0, destination, values[source])
        return cast(torch.Tensor, self.mlp((1.0 + self.epsilon) * values + aggregate))


class AccountEncoder(nn.Module):
    """Common stack wrapper for registered sparse account encoders."""

    def __init__(
        self,
        layers: list[nn.Module],
        *,
        hidden_dim: int,
        activation: str,
        normalization: str,
        dropout: float,
        residual: bool,
        input_dim: int,
    ) -> None:
        super().__init__()
        self.layers = nn.ModuleList(layers)
        self.normalizations = nn.ModuleList(
            [_normalization(normalization, hidden_dim) for _ in layers]
        )
        self.activation = _activation(activation)
        self.dropout = nn.Dropout(dropout)
        self.residual = residual
        self.skip_projections = nn.ModuleList(
            [
                nn.Linear(input_dim if index == 0 else hidden_dim, hidden_dim, bias=False)
                if residual
                else nn.Identity()
                for index in range(len(layers))
            ]
        )

    def forward(self, values: torch.Tensor, edge_index: torch.Tensor) -> torch.Tensor:
        """Encode accounts with optional explicit projected residual paths."""
        for layer, normalization, skip in zip(
            self.layers, self.normalizations, self.skip_projections, strict=True
        ):
            updated = layer(values, edge_index)
            if self.residual:
                updated = updated + skip(values)
            values = self.dropout(self.activation(normalization(updated)))
        return values


class TransactionRiskHead(nn.Module):
    """Classify directed transactions from endpoint embeddings and safe edge fields."""

    def __init__(self, embedding_dim: int, edge_feature_dim: int, hidden_dim: int) -> None:
        super().__init__()
        input_dim = embedding_dim * 4 + edge_feature_dim
        self.network = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, 1),
        )

    def forward(
        self,
        embeddings: torch.Tensor,
        prediction_edges: torch.Tensor,
        edge_features: torch.Tensor,
    ) -> torch.Tensor:
        """Return one raw logit per directed transaction edge."""
        if prediction_edges.ndim != 2 or prediction_edges.shape[0] != 2:
            raise ValueError("prediction_edges must have shape [2, transactions]")
        if edge_features.ndim != 2 or edge_features.shape[0] != prediction_edges.shape[1]:
            raise ValueError("edge_features must align with prediction edges")
        source, destination = prediction_edges
        if source.numel() and (
            int(prediction_edges.min()) < 0 or int(prediction_edges.max()) >= embeddings.shape[0]
        ):
            raise ValueError("prediction edge contains a missing node endpoint")
        source_values, destination_values = embeddings[source], embeddings[destination]
        combined = torch.cat(
            (
                source_values,
                destination_values,
                torch.abs(source_values - destination_values),
                source_values * destination_values,
                edge_features,
            ),
            dim=1,
        )
        return cast(torch.Tensor, self.network(combined)).squeeze(1)


@dataclass(frozen=True, slots=True)
class ModelMetadata:
    """Serializable architecture facts needed by experiment manifests."""

    model_name: str
    layers: int
    hidden_dim: int
    parameter_count: int
    aggregation: str
    attention_heads: int | None
    attention_concatenate: bool | None
    residual_path: str | None


class TransactionGNN(nn.Module):
    """Shared account-encoder to transaction-risk-head Phase 5 model contract."""

    def __init__(self, model_name: str, encoder: AccountEncoder, head: TransactionRiskHead) -> None:
        super().__init__()
        self.model_name = model_name
        self.encoder = encoder
        self.head = head

    def encode(self, node_features: torch.Tensor, edge_index: torch.Tensor) -> torch.Tensor:
        """Return reusable account embeddings after validating sparse graph inputs."""
        validate_graph_inputs(node_features, edge_index)
        return cast(torch.Tensor, self.encoder(node_features, edge_index))

    def forward(
        self,
        node_features: torch.Tensor,
        message_edge_index: torch.Tensor,
        prediction_edge_index: torch.Tensor,
        edge_features: torch.Tensor,
    ) -> torch.Tensor:
        """Return transaction logits under a caller-supplied topology policy."""
        return cast(
            torch.Tensor,
            self.head(
                self.encode(node_features, message_edge_index),
                prediction_edge_index,
                edge_features,
            ),
        )


SUPPORTED_MODELS = ("gcn", "graphsage", "gat", "gin", "skip_gcn")


def build_model(
    model_name: str,
    model_config: Mapping[str, Any],
    *,
    node_feature_dim: int,
    edge_feature_dim: int,
) -> TransactionGNN:
    """Build any registered Phase 5 model through one configuration-driven API."""
    if model_name not in SUPPORTED_MODELS:
        raise ValueError(f"unsupported model: {model_name}; choose from {SUPPORTED_MODELS}")
    hidden_dim = int(model_config.get("hidden_dim", 16))
    layer_count = int(model_config.get("layers", 2))
    dropout = float(model_config.get("dropout", 0.2))
    if node_feature_dim < 1 or edge_feature_dim < 1 or hidden_dim < 1 or layer_count < 1:
        raise ValueError("model and feature dimensions must be positive")
    if not 0.0 <= dropout < 1.0:
        raise ValueError("dropout must be in [0, 1)")
    layers: list[nn.Module] = []
    for index in range(layer_count):
        input_dim = node_feature_dim if index == 0 else hidden_dim
        if model_name in {"gcn", "skip_gcn"}:
            layer: nn.Module = SparseGCNLayer(input_dim, hidden_dim)
        elif model_name == "graphsage":
            layer = SparseSAGELayer(input_dim, hidden_dim)
        elif model_name == "gat":
            layer = SparseGATLayer(
                input_dim,
                hidden_dim,
                heads=int(model_config.get("attention_heads", 2)),
                attention_dropout=float(model_config.get("attention_dropout", 0.1)),
                concatenate=bool(model_config.get("attention_concatenate", True)),
            )
        else:
            layer = SparseGINLayer(input_dim, hidden_dim)
        layers.append(layer)
    encoder = AccountEncoder(
        layers,
        hidden_dim=hidden_dim,
        activation=str(model_config.get("activation", "relu")),
        normalization=str(model_config.get("normalization", "layer_norm")),
        dropout=dropout,
        residual=model_name == "skip_gcn",
        input_dim=node_feature_dim,
    )
    head = TransactionRiskHead(
        hidden_dim, edge_feature_dim, int(model_config.get("head_hidden_dim", hidden_dim))
    )
    return TransactionGNN(model_name, encoder, head)


def model_metadata(model: TransactionGNN, config: Mapping[str, Any]) -> ModelMetadata:
    """Return deterministic architecture metadata including trainable parameter count."""
    name = model.model_name
    aggregations = {
        "gcn": "directed_symmetric_normalized_sum",
        "skip_gcn": "directed_symmetric_normalized_sum",
        "graphsage": str(config.get("aggregation", "mean")),
        "gat": "sparse_destination_attention",
        "gin": "sum_with_mlp",
    }
    return ModelMetadata(
        model_name=name,
        layers=int(config.get("layers", 2)),
        hidden_dim=int(config.get("hidden_dim", 16)),
        parameter_count=sum(parameter.numel() for parameter in model.parameters()),
        aggregation=aggregations[name],
        attention_heads=int(config.get("attention_heads", 2)) if name == "gat" else None,
        attention_concatenate=bool(config.get("attention_concatenate", True))
        if name == "gat"
        else None,
        residual_path="learned_projection_added_after_each_gcn_layer"
        if name == "skip_gcn"
        else None,
    )
