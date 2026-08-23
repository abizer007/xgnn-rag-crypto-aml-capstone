"""Contract-preserving CETRA task adapters and availability-aware fusion.

The portability layer preserves each source target unit.  Dataset-specific native
features are projected to a shared width; unavailable semantic channels are removed
from the fusion simplex rather than represented by a numeric zero vector.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Final, Literal, cast

import numpy as np
import numpy.typing as npt
import torch
from torch import nn

from cetra_aml.models.gnn import (
    AccountEncoder,
    SparseGATLayer,
    SparseGCNLayer,
    SparseSAGELayer,
    validate_graph_inputs,
)

ChannelName = Literal["temporal", "structural", "motif", "relation"]
TargetUnit = Literal[
    "transaction_node",
    "connected_component_subgraph",
    "account_address",
    "review_node",
    "user_node",
]

CHANNELS: Final[tuple[ChannelName, ...]] = (
    "temporal",
    "structural",
    "motif",
    "relation",
)


@dataclass(frozen=True, slots=True)
class CETRATaskAdapter:
    """Typed dataset-to-task contract used by the shared CETRA core."""

    dataset_id: str
    target_unit: TargetUnit
    graph_unit: str
    native_input_dim: int
    available_channels: tuple[ChannelName, ...]
    topology_policy: str
    prediction_head: str
    loss_contract: str
    unknown_policy: str
    label_mask_required: bool = True

    def availability(self) -> torch.Tensor:
        """Return the canonical channel availability vector in ``CHANNELS`` order."""
        return torch.tensor(
            [channel in self.available_channels for channel in CHANNELS], dtype=torch.bool
        )

    def require_supported_head(self, head: str) -> None:
        """Reject AMLSim-only auxiliary supervision for incompatible targets."""
        if head != self.prediction_head:
            raise ValueError(
                f"{self.dataset_id} supports only {self.prediction_head}; {head} is unavailable"
            )


def task_adapter(dataset_id: str, *, strict_temporal: bool = True) -> CETRATaskAdapter:
    """Return a source-faithful adapter for every MDA-B compatibility dataset."""
    adapters: dict[str, CETRATaskAdapter] = {
        "elliptic": CETRATaskAdapter(
            "elliptic",
            "transaction_node",
            "directed_transaction_flow_graph",
            93,
            ("temporal", "structural", "motif"),
            (
                "STRICT_CAUSAL_TRANSACTION_SUBGRAPH"
                if strict_temporal
                else "TRANSDUCTIVE_TOPOLOGY_LABEL_MASKED"
            ),
            "transaction_risk",
            "binary_transaction_node_risk_known_labels_only",
            "unknown_retained_as_context_never_supervised",
        ),
        "elliptic_plus_plus": CETRATaskAdapter(
            "elliptic_plus_plus",
            "transaction_node",
            "directed_transaction_flow_graph",
            93,
            ("temporal", "structural", "motif"),
            (
                "STRICT_CAUSAL_TRANSACTION_SUBGRAPH"
                if strict_temporal
                else "TRANSDUCTIVE_TOPOLOGY_LABEL_MASKED"
            ),
            "transaction_risk",
            "binary_transaction_node_risk_known_labels_only",
            "unknown_retained_as_context_never_supervised",
        ),
        "elliptic2": CETRATaskAdapter(
            "elliptic2",
            "connected_component_subgraph",
            "bounded_sparse_connected_component",
            8,
            ("structural",),
            "COMPONENT_INDUCTIVE_SHARED_BACKGROUND_DISCLOSED",
            "subgraph_risk",
            "binary_source_component_label",
            "no_unknown_component_is_coerced_to_negative",
        ),
        "ethereum_fraud": CETRATaskAdapter(
            "ethereum_fraud",
            "account_address",
            "no_native_graph",
            34,
            (),
            "TABULAR_ENTITY_INDUCTIVE",
            "account_risk",
            "binary_quarantined_unique_address_label",
            "ambiguous_duplicate_addresses_excluded",
        ),
        "yelpchi": CETRATaskAdapter(
            "yelpchi",
            "review_node",
            "native_multi_relation_review_graph",
            32,
            ("relation",),
            "NODE_INDUCTIVE_RELATION_GRAPH",
            "review_risk",
            "binary_review_spam_label_not_aml",
            "unknown_never_coerced_to_negative",
        ),
        "amazon_fraud_graph": CETRATaskAdapter(
            "amazon_fraud_graph",
            "user_node",
            "native_multi_relation_user_graph",
            25,
            ("relation",),
            "NODE_INDUCTIVE_RELATION_GRAPH",
            "user_risk",
            "binary_user_fraud_label_not_aml",
            "unknown_never_coerced_to_negative",
        ),
    }
    try:
        return adapters[dataset_id]
    except KeyError as exc:
        raise KeyError(f"no MDA-B task adapter for {dataset_id}") from exc


class DatasetInputProjection(nn.Module):
    """Map a dataset-native feature width into the shared CETRA latent width."""

    def __init__(self, input_dim: int, latent_dim: int) -> None:
        super().__init__()
        if input_dim < 1 or latent_dim < 1:
            raise ValueError("projection dimensions must be positive")
        self.input_dim = input_dim
        self.latent_dim = latent_dim
        self.network = nn.Sequential(
            nn.Linear(input_dim, latent_dim), nn.GELU(), nn.LayerNorm(latent_dim)
        )

    def forward(self, values: torch.Tensor) -> torch.Tensor:
        """Project finite aligned source features."""
        if values.ndim != 2 or values.shape[1] != self.input_dim:
            raise ValueError("dataset input projection received an incompatible feature width")
        if not torch.isfinite(values).all():
            raise ValueError("projection inputs must be train-only-imputed and finite")
        return cast(torch.Tensor, self.network(values))


class AvailabilityAwareFusion(nn.Module):
    """Fuse only semantically available channel vectors with a masked softmax."""

    def __init__(self, latent_dim: int, channel_count: int = len(CHANNELS)) -> None:
        super().__init__()
        if latent_dim < 1 or channel_count < 1:
            raise ValueError("fusion dimensions must be positive")
        self.latent_dim = latent_dim
        self.channel_count = channel_count
        self.gate = nn.Linear(latent_dim * channel_count, channel_count)
        self.normalization = nn.LayerNorm(latent_dim)

    def forward(
        self, channel_values: torch.Tensor, availability: torch.Tensor
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Return fused values and gates; unavailable channels receive exact zero mass."""
        if channel_values.ndim != 3:
            raise ValueError("channel values must have shape [batch, channels, latent]")
        batch, channels, width = channel_values.shape
        if channels != self.channel_count or width != self.latent_dim:
            raise ValueError("channel tensor is incompatible with the fusion contract")
        if availability.ndim == 1:
            availability = availability.unsqueeze(0).expand(batch, -1)
        if availability.shape != (batch, channels) or availability.dtype != torch.bool:
            raise ValueError("availability must be boolean [channels] or [batch, channels]")
        if torch.any(~availability.any(dim=1)):
            raise ValueError("at least one semantic channel must be available per target")
        logits = self.gate(channel_values.reshape(batch, channels * width))
        logits = logits.masked_fill(~availability, -torch.inf)
        gates = torch.softmax(logits, dim=1)
        fused = (channel_values * gates.unsqueeze(-1)).sum(dim=1)
        return cast(torch.Tensor, self.normalization(fused)), gates


class SparseNodeClassifier(nn.Module):
    """Full-graph sparse node classifier for the Elliptic static ladder."""

    def __init__(
        self,
        architecture: Literal["gcn", "graphsage", "gat"],
        input_dim: int,
        hidden_dim: int,
        *,
        layers: int,
        dropout: float,
    ) -> None:
        super().__init__()
        modules: list[nn.Module] = []
        for index in range(layers):
            width = input_dim if index == 0 else hidden_dim
            if architecture == "gcn":
                module: nn.Module = SparseGCNLayer(width, hidden_dim)
            elif architecture == "graphsage":
                module = SparseSAGELayer(width, hidden_dim)
            elif architecture == "gat":
                module = SparseGATLayer(
                    width,
                    hidden_dim,
                    heads=2,
                    attention_dropout=min(dropout, 0.2),
                    concatenate=True,
                )
            else:
                raise ValueError(f"unsupported node GNN architecture: {architecture}")
            modules.append(module)
        self.architecture = architecture
        self.encoder = AccountEncoder(
            modules,
            hidden_dim=hidden_dim,
            activation="relu",
            normalization="layer_norm",
            dropout=dropout,
            residual=False,
            input_dim=input_dim,
        )
        self.head = nn.Linear(hidden_dim, 1)

    def encode(self, features: torch.Tensor, edge_index: torch.Tensor) -> torch.Tensor:
        """Return sparse message-passed transaction-node representations."""
        validate_graph_inputs(features, edge_index)
        return cast(torch.Tensor, self.encoder(features, edge_index))

    def forward(self, features: torch.Tensor, edge_index: torch.Tensor) -> torch.Tensor:
        """Return one transaction-node logit per graph node."""
        return cast(torch.Tensor, self.head(self.encode(features, edge_index)).squeeze(1))


class PortableTransactionModel(nn.Module):
    """Elliptic transaction-node adaptation of temporal and CETRA channel families."""

    def __init__(
        self,
        native_dim: int,
        temporal_dim: int,
        structural_dim: int,
        motif_dim: int,
        *,
        latent_dim: int,
        available_channels: tuple[ChannelName, ...],
        dropout: float,
    ) -> None:
        super().__init__()
        self.available_channels = available_channels
        self.native_projection = DatasetInputProjection(native_dim, latent_dim)
        dimensions = {
            "temporal": temporal_dim,
            "structural": structural_dim,
            "motif": motif_dim,
            "relation": 1,
        }
        self.channel_projections = nn.ModuleDict(
            {
                channel: nn.Sequential(
                    nn.Linear(latent_dim + dimensions[channel], latent_dim),
                    nn.GELU(),
                    nn.LayerNorm(latent_dim),
                )
                for channel in available_channels
            }
        )
        self.fusion = AvailabilityAwareFusion(latent_dim)
        self.head = nn.Sequential(
            nn.Linear(latent_dim, latent_dim),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(latent_dim, 1),
        )

    def encode(
        self,
        native: torch.Tensor,
        temporal: torch.Tensor,
        structural: torch.Tensor,
        motif: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Encode the target without fabricating unavailable channel semantics."""
        base = self.native_projection(native)
        source = {"temporal": temporal, "structural": structural, "motif": motif}
        values: list[torch.Tensor] = []
        availability = []
        for channel in CHANNELS:
            if channel in self.available_channels:
                context = source.get(channel)
                if context is None:
                    raise ValueError(f"missing available {channel} context")
                values.append(self.channel_projections[channel](torch.cat((base, context), dim=1)))
                availability.append(True)
            else:
                # Placeholder allocation is never observed: the fusion mask assigns exact zero mass.
                values.append(torch.zeros_like(base))
                availability.append(False)
        stacked = torch.stack(values, dim=1)
        mask = torch.tensor(availability, dtype=torch.bool, device=native.device)
        fused, gates = self.fusion(stacked, mask)
        return cast(torch.Tensor, fused), cast(torch.Tensor, gates)

    def forward(
        self,
        native: torch.Tensor,
        temporal: torch.Tensor,
        structural: torch.Tensor,
        motif: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """Return logits, common representations, and diagnostic (non-explanatory) gates."""
        embedding, gates = self.encode(native, temporal, structural, motif)
        return cast(torch.Tensor, self.head(embedding).squeeze(1)), embedding, gates


@dataclass(frozen=True, slots=True)
class CausalContext:
    """Deterministic causal transaction-flow channels for an Elliptic view."""

    edge_index: npt.NDArray[np.int64]
    temporal: npt.NDArray[np.float32]
    structural: npt.NDArray[np.float32]
    motif: npt.NDArray[np.float32]


def build_causal_context(
    features: npt.NDArray[np.float32],
    time_step: npt.NDArray[np.uint8],
    edge_index: npt.NDArray[np.integer[Any]],
    *,
    strict_temporal: bool,
) -> CausalContext:
    """Build sparse one-hop context without future-complete graph information."""
    if features.ndim != 2 or time_step.shape != (features.shape[0],):
        raise ValueError("causal context inputs are not node-aligned")
    edges = np.asarray(edge_index, dtype=np.int64)
    if edges.ndim != 2 or edges.shape[0] != 2:
        raise ValueError("edge_index must have shape [2, edges]")
    source, destination = edges
    if strict_temporal:
        permitted = time_step[source] <= time_step[destination]
        message_edges = edges[:, permitted]
    else:
        message_edges = edges
    source, destination = message_edges
    count = np.bincount(destination, minlength=len(features)).astype(np.float32)
    sums = np.zeros_like(features, dtype=np.float32)
    np.add.at(sums, destination, features[source])
    predecessor_mean = np.divide(
        sums,
        count[:, None],
        out=np.zeros_like(sums),
        where=count[:, None] > 0,
    )
    deltas = (time_step[destination].astype(np.float32) - time_step[source]).clip(min=0)
    delta_sum = np.bincount(destination, weights=deltas, minlength=len(features)).astype(np.float32)
    mean_delta = np.divide(delta_sum, count, out=np.zeros_like(delta_sum), where=count > 0)
    temporal = np.column_stack((predecessor_mean, np.log1p(mean_delta))).astype(np.float32)

    incoming = count
    if strict_temporal:
        successor_allowed = time_step[destination] <= time_step[source]
        causal_out_edges = message_edges[:, successor_allowed]
    else:
        causal_out_edges = message_edges
    outgoing = np.bincount(causal_out_edges[0], minlength=len(features)).astype(np.float32)
    structural = np.column_stack(
        (
            np.log1p(incoming),
            np.log1p(outgoing),
            (incoming > 0).astype(np.float32),
            (outgoing > 0).astype(np.float32),
            np.log1p(incoming + outgoing),
            time_step.astype(np.float32) / 49.0,
        )
    ).astype(np.float32)

    reciprocal: set[tuple[int, int]] = set(zip(source.tolist(), destination.tolist(), strict=True))
    cycle = np.zeros(len(features), dtype=np.float32)
    for left, right in reciprocal:
        if (right, left) in reciprocal and (
            not strict_temporal or int(time_step[right]) <= int(time_step[left])
        ):
            cycle[left] = 1.0
    motif = np.column_stack(
        (
            np.log1p(incoming),  # predecessor concentration
            np.log1p(outgoing),  # successor dispersion
            ((incoming > 0) & (outgoing > 0)).astype(np.float32),  # chain interior
            ((incoming > 0) ^ (outgoing > 0)).astype(np.float32),  # chain endpoint
            (incoming >= 2).astype(np.float32),  # local merge
            (outgoing >= 2).astype(np.float32),  # local split
            cycle,  # bounded completed reciprocal cycle
            ((incoming + outgoing) >= 3).astype(np.float32),  # local hub-like position
        )
    ).astype(np.float32)
    return CausalContext(message_edges, temporal, structural, motif)


def parameter_counts(model: nn.Module) -> dict[str, int]:
    """Return encoder, head, and total trainable parameter counts."""
    head = sum(
        parameter.numel() for name, parameter in model.named_parameters() if name.startswith("head")
    )
    total = sum(parameter.numel() for parameter in model.parameters())
    return {"encoder": total - head, "head": head, "total": total}
