"""Causal bounded-history models for Phase 6 transaction-risk prediction."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from typing import Any, cast

import torch
from torch import nn
from torch.nn import functional as F

TEMPORAL_MODELS = (
    "temporal_gnn",
    "temporal_transformer",
    "wavelet_temporal",
    "contrastive_temporal",
)


def haar_decompose(values: torch.Tensor, level: int) -> tuple[torch.Tensor, ...]:
    """Return orthonormal causal-window Haar coarse/detail components.

    The last tensor is the final coarse component. Earlier tensors are detail
    components ordered from fine to coarse. The input window must be divisible
    by ``2**level``; padding is intentionally handled by the data contract.
    """
    if values.ndim < 2:
        raise ValueError("Haar input must include batch and history dimensions")
    if level < 1 or values.shape[1] % (2**level):
        raise ValueError("history length must be divisible by 2**level")
    current = values
    details: list[torch.Tensor] = []
    root_two = math.sqrt(2.0)
    for _ in range(level):
        even = current[:, 0::2]
        odd = current[:, 1::2]
        details.append((even - odd) / root_two)
        current = (even + odd) / root_two
    return (*details, current)


def haar_coefficients(values: torch.Tensor, level: int) -> torch.Tensor:
    """Flatten Haar components into a deterministic coarse-to-fine sequence."""
    components = haar_decompose(values, level)
    return torch.cat((components[-1], *reversed(components[:-1])), dim=1)


class NativeStepTimeEncoding(nn.Module):
    """Deterministic sinusoidal encoding of non-negative native-step deltas."""

    def __init__(self, dimension: int) -> None:
        super().__init__()
        if dimension < 2:
            raise ValueError("time encoding dimension must be at least two")
        self.dimension = dimension
        frequencies = torch.exp(
            torch.arange(0, dimension, 2, dtype=torch.float32) * (-math.log(10_000.0) / dimension)
        )
        self.register_buffer("_frequencies", frequencies, persistent=True)

    def forward(self, native_step_delta: torch.Tensor) -> torch.Tensor:
        """Encode native-step deltas without assigning physical-time units."""
        if torch.any(native_step_delta < 0):
            raise ValueError("native-step deltas must be non-negative")
        angles = native_step_delta.unsqueeze(-1) * cast(torch.Tensor, self._frequencies)
        result = torch.zeros(
            (*native_step_delta.shape, self.dimension),
            dtype=native_step_delta.dtype,
            device=native_step_delta.device,
        )
        result[..., 0::2] = torch.sin(angles)
        result[..., 1::2] = torch.cos(angles[..., : result[..., 1::2].shape[-1]])
        return result


class TemporalHistoryEncoder(nn.Module):
    """Encode one account's bounded causal event history."""

    def __init__(
        self,
        *,
        architecture: str,
        history_feature_dim: int,
        hidden_dim: int,
        time_encoding_dim: int,
        layers: int,
        attention_heads: int,
        dropout: float,
        wavelet_level: int,
    ) -> None:
        super().__init__()
        if architecture not in {"gru", "transformer", "wavelet_transformer"}:
            raise ValueError(f"unsupported temporal encoder: {architecture}")
        if hidden_dim % attention_heads and architecture != "gru":
            raise ValueError("hidden width must be divisible by attention heads")
        self.architecture = architecture
        self.hidden_dim = hidden_dim
        self.wavelet_level = wavelet_level
        self.time_encoding = NativeStepTimeEncoding(time_encoding_dim)
        token_input = history_feature_dim - 1 + time_encoding_dim
        self.input_projection = nn.Linear(token_input, hidden_dim)
        if architecture == "gru":
            self.sequence: nn.Module = nn.GRU(
                hidden_dim,
                hidden_dim,
                num_layers=layers,
                batch_first=True,
                dropout=dropout if layers > 1 else 0.0,
            )
        else:
            layer = nn.TransformerEncoderLayer(
                d_model=hidden_dim,
                nhead=attention_heads,
                dim_feedforward=hidden_dim * 2,
                dropout=dropout,
                activation="gelu",
                batch_first=True,
                norm_first=True,
            )
            self.sequence = nn.TransformerEncoder(layer, num_layers=layers)
        self.output_norm = nn.LayerNorm(hidden_dim)

    def forward(self, history: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Encode histories whose current and future events are absent."""
        if history.ndim != 3 or mask.shape != history.shape[:2]:
            raise ValueError("history and mask shapes do not align")
        if history.shape[-1] < 2 or mask.dtype != torch.bool:
            raise ValueError(
                "history requires signal fields plus native-step delta and boolean mask"
            )
        safe_mask = mask.clone()
        empty = ~safe_mask.any(dim=1)
        safe_mask[empty, -1] = True
        signals = history[..., :-1]
        delta = history[..., -1].clamp_min(0.0)
        tokens = torch.cat((signals, self.time_encoding(delta)), dim=-1)
        if self.architecture == "wavelet_transformer":
            tokens = haar_coefficients(tokens, self.wavelet_level)
        tokens = self.input_projection(tokens)
        tokens = tokens.masked_fill(~safe_mask.unsqueeze(-1), 0.0)
        if self.architecture == "gru":
            encoded, _ = cast(nn.GRU, self.sequence)(tokens)
        else:
            encoded = self.sequence(tokens, src_key_padding_mask=~safe_mask)
        weights = safe_mask.to(encoded.dtype).unsqueeze(-1)
        pooled = (encoded * weights).sum(dim=1) / weights.sum(dim=1).clamp_min(1.0)
        pooled[empty] = 0.0
        return cast(torch.Tensor, self.output_norm(pooled))


class TemporalTransactionRiskHead(nn.Module):
    """Small shared edge head over source/destination temporal representations."""

    def __init__(
        self, hidden_dim: int, edge_feature_dim: int, head_hidden_dim: int, dropout: float
    ) -> None:
        super().__init__()
        width = hidden_dim * 4 + edge_feature_dim
        self.network = nn.Sequential(
            nn.Linear(width, head_hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(head_hidden_dim, 1),
        )

    def forward(
        self, source: torch.Tensor, destination: torch.Tensor, edge_features: torch.Tensor
    ) -> torch.Tensor:
        """Score current transactions without mutating any temporal state."""
        if source.shape != destination.shape or source.shape[0] != edge_features.shape[0]:
            raise ValueError("temporal representations and edge features must align")
        context = torch.cat(
            (
                source,
                destination,
                torch.abs(source - destination),
                source * destination,
                edge_features,
            ),
            dim=1,
        )
        return cast(torch.Tensor, self.network(context).squeeze(1))


class TemporalTransactionModel(nn.Module):
    """Repository-compatible causal temporal transaction-risk model."""

    def __init__(
        self,
        *,
        model_name: str,
        node_feature_dim: int,
        history_feature_dim: int,
        edge_feature_dim: int,
        config: Mapping[str, Any],
    ) -> None:
        super().__init__()
        if model_name not in TEMPORAL_MODELS:
            raise ValueError(f"unsupported temporal model: {model_name}")
        self.model_name = model_name
        hidden_dim = int(config["hidden_dim"])
        architecture = {
            "temporal_gnn": "gru",
            "temporal_transformer": "transformer",
            "wavelet_temporal": "wavelet_transformer",
            "contrastive_temporal": "gru",
        }[model_name]
        self.node_projection = nn.Linear(node_feature_dim, hidden_dim)
        self.history_encoder = TemporalHistoryEncoder(
            architecture=architecture,
            history_feature_dim=history_feature_dim,
            hidden_dim=hidden_dim,
            time_encoding_dim=int(config["time_encoding_dim"]),
            layers=int(config["layers"]),
            attention_heads=int(config.get("attention_heads", 1)),
            dropout=float(config["dropout"]),
            wavelet_level=int(config.get("wavelet_level", 1)),
        )
        self.context_norm = nn.LayerNorm(hidden_dim)
        self.head = TemporalTransactionRiskHead(
            hidden_dim,
            edge_feature_dim,
            int(config["head_hidden_dim"]),
            float(config["dropout"]),
        )

    def encode_accounts(
        self,
        node_features: torch.Tensor,
        endpoints: torch.Tensor,
        source_history: torch.Tensor,
        destination_history: torch.Tensor,
        source_mask: torch.Tensor,
        destination_mask: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Encode endpoint accounts from identity-safe features and permitted history."""
        if endpoints.ndim != 2 or endpoints.shape[0] != 2:
            raise ValueError("endpoints must have shape [2, events]")
        if endpoints.numel() and (
            int(endpoints.min()) < 0 or int(endpoints.max()) >= len(node_features)
        ):
            raise ValueError("endpoint references a missing account")
        source = self.node_projection(node_features[endpoints[0]])
        destination = self.node_projection(node_features[endpoints[1]])
        source = self.context_norm(source + self.history_encoder(source_history, source_mask))
        destination = self.context_norm(
            destination + self.history_encoder(destination_history, destination_mask)
        )
        return source, destination

    def encode_events(
        self,
        node_features: torch.Tensor,
        endpoints: torch.Tensor,
        source_history: torch.Tensor,
        destination_history: torch.Tensor,
        source_mask: torch.Tensor,
        destination_mask: torch.Tensor,
    ) -> torch.Tensor:
        """Return label-independent event contexts for contrastive pretraining."""
        source, destination = self.encode_accounts(
            node_features,
            endpoints,
            source_history,
            destination_history,
            source_mask,
            destination_mask,
        )
        return (source + destination + torch.abs(source - destination)) / 3.0

    def forward(
        self,
        node_features: torch.Tensor,
        endpoints: torch.Tensor,
        edge_features: torch.Tensor,
        source_history: torch.Tensor,
        destination_history: torch.Tensor,
        source_mask: torch.Tensor,
        destination_mask: torch.Tensor,
    ) -> torch.Tensor:
        """Predict each current event from state constructed before that event."""
        source, destination = self.encode_accounts(
            node_features,
            endpoints,
            source_history,
            destination_history,
            source_mask,
            destination_mask,
        )
        return cast(torch.Tensor, self.head(source, destination, edge_features))


class ContrastiveTemporalLearner(nn.Module):
    """Separable projection head and NT-Xent objective around a temporal encoder."""

    def __init__(
        self, encoder: TemporalTransactionModel, hidden_dim: int, projection_dim: int
    ) -> None:
        super().__init__()
        self.encoder = encoder
        self.projection_head = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim), nn.ReLU(), nn.Linear(hidden_dim, projection_dim)
        )

    def project(self, representations: torch.Tensor) -> torch.Tensor:
        """Project and normalize representations for contrastive learning only."""
        return F.normalize(self.projection_head(representations), dim=1)


def nt_xent_loss(first: torch.Tensor, second: torch.Tensor, temperature: float) -> torch.Tensor:
    """Symmetric in-batch InfoNCE loss; other event contexts are negatives."""
    if first.shape != second.shape or first.ndim != 2 or first.shape[0] < 2:
        raise ValueError("contrastive views require aligned batches with at least two events")
    if temperature <= 0:
        raise ValueError("contrastive temperature must be positive")
    logits = first @ second.T / temperature
    targets = torch.arange(len(first), device=first.device)
    return (F.cross_entropy(logits, targets) + F.cross_entropy(logits.T, targets)) / 2.0


@dataclass(frozen=True, slots=True)
class TemporalModelMetadata:
    """Auditable architecture metadata for Phase 6 manifests."""

    architecture: str
    parameter_count: int
    encoder_parameter_count: int
    head_parameter_count: int
    layers: int
    hidden_width: int
    history_size: int
    history_strategy: str
    time_encoding: str
    time_encoding_dimension: int
    attention_heads: int | None
    temporal_state_policy: str
    wavelet_representation_dimension: int | None


def build_temporal_model(
    model_name: str,
    config: Mapping[str, Any],
    *,
    node_feature_dim: int,
    history_feature_dim: int,
    edge_feature_dim: int,
) -> TemporalTransactionModel:
    """Build a registered Phase 6 model under the common edge-risk contract."""
    return TemporalTransactionModel(
        model_name=model_name,
        node_feature_dim=node_feature_dim,
        history_feature_dim=history_feature_dim,
        edge_feature_dim=edge_feature_dim,
        config=config,
    )


def temporal_model_metadata(
    model: TemporalTransactionModel, config: Mapping[str, Any]
) -> TemporalModelMetadata:
    """Describe encoder/head size and temporal policies separately."""
    parameters = sum(value.numel() for value in model.parameters())
    head_parameters = sum(value.numel() for value in model.head.parameters())
    history_size = int(config["history_size"])
    history_signal_dim = int(config["history_signal_dim"])
    return TemporalModelMetadata(
        architecture=model.model_name,
        parameter_count=parameters,
        encoder_parameter_count=parameters - head_parameters,
        head_parameter_count=head_parameters,
        layers=int(config["layers"]),
        hidden_width=int(config["hidden_dim"]),
        history_size=history_size,
        history_strategy="bounded_last_k_account_events",
        time_encoding="deterministic_sinusoidal_native_step_delta",
        time_encoding_dimension=int(config["time_encoding_dim"]),
        attention_heads=(
            int(config["attention_heads"])
            if model.model_name in {"temporal_transformer", "wavelet_temporal"}
            else None
        ),
        temporal_state_policy="ephemeral_per_run_predict_before_update",
        wavelet_representation_dimension=(
            history_size * (history_signal_dim - 1 + int(config["time_encoding_dim"]))
            if model.model_name == "wavelet_temporal"
            else None
        ),
    )


def metadata_dict(model: TemporalTransactionModel, config: Mapping[str, Any]) -> dict[str, Any]:
    """Return JSON-ready temporal model metadata."""
    return asdict(temporal_model_metadata(model, config))
