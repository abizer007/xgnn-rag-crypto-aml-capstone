"""CETRA-MoTIF multi-channel, dual-resolution research architecture.

The implementation is deliberately compact and CPU-oriented.  It reuses the
Phase 6 bounded temporal encoder and adds only verified account/transaction-event
relations, deterministic causal motif roles, learned channel gates, and registered
auxiliary heads.  Gate and pooling weights are diagnostics, not explanations.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass
from typing import Any, cast

import torch
from torch import nn
from torch.nn import functional as F

from cetra_aml.models.temporal import TemporalTransactionModel, build_temporal_model

PHASE7_MODELS = (
    "subgraph_temporal_baseline",
    "hetero_temporal",
    "motif_temporal_fusion",
    "motif_temporal_camouflage",
    "cetra_motif",
)
POOLING_METHODS = ("mean", "max", "attention", "motif_role_gated")


@dataclass(frozen=True, slots=True)
class CetraMotifOutput:
    """Model outputs and retained diagnostics for one batch."""

    transaction_logits: torch.Tensor
    transaction_embeddings: torch.Tensor
    channel_gates: torch.Tensor
    subgraph_logits: torch.Tensor | None
    subgraph_embeddings: torch.Tensor | None
    typology_logits: torch.Tensor | None
    pooling_weights: torch.Tensor | None


@dataclass(frozen=True, slots=True)
class Phase7ModelMetadata:
    """Auditable Phase 7 parameter and architecture summary."""

    model_name: str
    parameter_count: int
    temporal_parameter_count: int
    relation_parameter_count: int
    shared_encoder_parameter_count: int
    transaction_head_parameter_count: int
    subgraph_head_parameter_count: int
    typology_head_parameter_count: int
    hidden_dimension: int
    fusion_dimension: int
    motif_role_dimension: int
    relation_types: tuple[str, ...]
    active_channels: tuple[str, ...]
    pooling: str
    typology_classes: tuple[str, ...]


class RelationAwareHeterogeneousEncoder(nn.Module):
    """Sparse bounded encoder with parameters specific to verified relation direction."""

    def __init__(
        self, history_feature_dim: int, relation_feature_dim: int, hidden_dim: int
    ) -> None:
        super().__init__()
        self.sends_projection = nn.Linear(history_feature_dim, hidden_dim)
        self.received_projection = nn.Linear(history_feature_dim, hidden_dim)
        self.relation_summary = nn.Sequential(
            nn.Linear(relation_feature_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim),
        )
        self.norm = nn.LayerNorm(hidden_dim)

    def forward(
        self,
        source_history: torch.Tensor,
        destination_history: torch.Tensor,
        source_mask: torch.Tensor,
        destination_mask: torch.Tensor,
        relation_features: torch.Tensor,
    ) -> torch.Tensor:
        """Aggregate bounded historical transaction-event messages by relation type."""
        history = torch.cat((source_history, destination_history), dim=1)
        mask = torch.cat((source_mask, destination_mask), dim=1)
        if history.ndim != 3 or mask.shape != history.shape[:2]:
            raise ValueError("heterogeneous history and mask dimensions do not align")
        if relation_features.ndim != 2 or len(relation_features) != len(history):
            raise ValueError("relation summary must align with event batch")
        direction = history[..., 0]
        sends = self.sends_projection(history)
        receives = self.received_projection(history)
        messages = torch.where((direction >= 0).unsqueeze(-1), sends, receives)
        weights = mask.to(messages.dtype).unsqueeze(-1)
        pooled = (messages * weights).sum(dim=1) / weights.sum(dim=1).clamp_min(1.0)
        empty = ~mask.any(dim=1)
        pooled[empty] = 0.0
        return cast(torch.Tensor, self.norm(pooled + self.relation_summary(relation_features)))


class MotifRoleGatedPool(nn.Module):
    """Permutation-invariant subgraph pooling with optional motif-role conditioning."""

    def __init__(self, hidden_dim: int, method: str) -> None:
        super().__init__()
        if method not in POOLING_METHODS:
            raise ValueError(f"unsupported subgraph pooling method: {method}")
        self.method = method
        attention_input = hidden_dim * 2 if method == "motif_role_gated" else hidden_dim
        self.attention = nn.Sequential(
            nn.Linear(attention_input, hidden_dim), nn.Tanh(), nn.Linear(hidden_dim, 1)
        )

    def forward(
        self,
        embeddings: torch.Tensor,
        motif_embeddings: torch.Tensor,
        group_index: torch.Tensor,
        group_count: int,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Pool event embeddings within each subgraph in an order-independent way."""
        if embeddings.ndim != 2 or motif_embeddings.shape != embeddings.shape:
            raise ValueError("pooling inputs must be aligned two-dimensional embeddings")
        if group_index.dtype != torch.long or group_index.shape != (len(embeddings),):
            raise ValueError("group index must align with pooled event embeddings")
        if group_count < 1 or group_index.numel() == 0:
            raise ValueError("subgraph pooling requires at least one non-empty group")
        if int(group_index.min()) < 0 or int(group_index.max()) >= group_count:
            raise ValueError("subgraph group index is out of bounds")
        pooled: list[torch.Tensor] = []
        all_weights = embeddings.new_zeros(len(embeddings))
        for group in range(group_count):
            selected = torch.nonzero(group_index == group, as_tuple=False).flatten()
            if selected.numel() == 0:
                raise ValueError("empty subgraph groups are prohibited")
            values = embeddings[selected]
            if self.method == "mean":
                weights = values.new_full((len(values),), 1.0 / len(values))
                result = values.mean(dim=0)
            elif self.method == "max":
                result = values.max(dim=0).values
                weights = values.new_full((len(values),), 1.0 / len(values))
            else:
                attention_input = (
                    torch.cat((values, motif_embeddings[selected]), dim=1)
                    if self.method == "motif_role_gated"
                    else values
                )
                weights = torch.softmax(self.attention(attention_input).squeeze(1), dim=0)
                result = (values * weights.unsqueeze(1)).sum(dim=0)
            all_weights[selected] = weights
            pooled.append(result)
        return torch.stack(pooled), all_weights


class CetraMotifModel(nn.Module):
    """Causal event/subgraph dual-resolution CETRA-MoTIF candidate model."""

    def __init__(
        self,
        *,
        model_name: str,
        node_feature_dim: int,
        history_feature_dim: int,
        edge_feature_dim: int,
        subgraph_feature_dim: int,
        motif_role_dim: int,
        relation_feature_dim: int,
        config: Mapping[str, Any],
    ) -> None:
        super().__init__()
        if model_name not in PHASE7_MODELS:
            raise ValueError(f"unsupported Phase 7 model: {model_name}")
        self.model_name = model_name
        hidden_dim = int(config["hidden_dim"])
        self.hidden_dim = hidden_dim
        fusion_dim = int(config.get("fusion_dim", hidden_dim))
        if fusion_dim != hidden_dim:
            raise ValueError("the compact Phase 7 implementation requires fusion_dim == hidden_dim")
        temporal_config = {
            **config,
            "attention_heads": int(config.get("attention_heads", 1)),
            "wavelet_level": int(config.get("wavelet_level", 1)),
        }
        self.temporal_encoder: TemporalTransactionModel = build_temporal_model(
            "temporal_gnn",
            temporal_config,
            node_feature_dim=node_feature_dim,
            history_feature_dim=history_feature_dim,
            edge_feature_dim=edge_feature_dim,
        )
        self.event_feature_projection = nn.Linear(edge_feature_dim, hidden_dim)
        self.event_norm = nn.LayerNorm(hidden_dim)
        self.subgraph_encoder = nn.Sequential(
            nn.Linear(subgraph_feature_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
        )
        self.motif_encoder = nn.Sequential(
            nn.Linear(motif_role_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
        )
        self.relation_encoder = RelationAwareHeterogeneousEncoder(
            history_feature_dim, relation_feature_dim, hidden_dim
        )
        channels_by_model = {
            "subgraph_temporal_baseline": ("temporal", "subgraph"),
            "hetero_temporal": ("temporal", "relation"),
            "motif_temporal_fusion": ("temporal", "subgraph", "motif", "relation"),
            "motif_temporal_camouflage": ("temporal", "subgraph", "motif", "relation"),
            "cetra_motif": ("temporal", "subgraph", "motif", "relation"),
        }
        configured = config.get("active_channels")
        self.active_channels = tuple(configured) if configured else channels_by_model[model_name]
        if not self.active_channels or not set(self.active_channels) <= {
            "temporal",
            "subgraph",
            "motif",
            "relation",
        }:
            raise ValueError("invalid active channel configuration")
        self.fusion_gate = nn.Sequential(
            nn.Linear(hidden_dim * 4, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, 4),
        )
        self.fusion_norm = nn.LayerNorm(hidden_dim)
        head_hidden = int(config["head_hidden_dim"])
        dropout = float(config["dropout"])
        self.transaction_head = nn.Sequential(
            nn.Linear(hidden_dim, head_hidden),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(head_hidden, 1),
        )
        pooling = str(config.get("pooling", "motif_role_gated"))
        self.pool = MotifRoleGatedPool(hidden_dim, pooling)
        self.subgraph_head = nn.Sequential(
            nn.Linear(hidden_dim, head_hidden),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(head_hidden, 1),
        )
        self.typology_enabled = bool(config.get("typology_enabled", model_name == "cetra_motif"))
        self.typology_head: nn.Module
        if self.typology_enabled:
            self.typology_head = nn.Linear(hidden_dim, int(config.get("typology_classes", 2)))
        else:
            self.typology_head = nn.Identity()

    def encode_channels(
        self,
        node_features: torch.Tensor,
        endpoints: torch.Tensor,
        edge_features: torch.Tensor,
        source_history: torch.Tensor,
        destination_history: torch.Tensor,
        source_mask: torch.Tensor,
        destination_mask: torch.Tensor,
        subgraph_features: torch.Tensor,
        motif_roles: torch.Tensor,
        relation_features: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """Encode active channels and exclude inactive paths before fusion.

        A disabled channel is represented by a detached zero embedding.  Its encoder is not
        evaluated, its values cannot enter the gate input or motif-conditioned pooling, and its
        channel-specific parameters therefore receive no prediction-objective gradient.
        """
        zero = edge_features.new_zeros((len(edge_features), self.hidden_dim))
        if "temporal" in self.active_channels:
            event = self.temporal_encoder.encode_events(
                node_features,
                endpoints,
                source_history,
                destination_history,
                source_mask,
                destination_mask,
            )
            event = self.event_norm(event + self.event_feature_projection(edge_features))
        else:
            event = zero
        subgraph = (
            self.subgraph_encoder(subgraph_features) if "subgraph" in self.active_channels else zero
        )
        motif = self.motif_encoder(motif_roles) if "motif" in self.active_channels else zero
        relation = (
            self.relation_encoder(
                source_history,
                destination_history,
                source_mask,
                destination_mask,
                relation_features,
            )
            if "relation" in self.active_channels
            else zero
        )
        channels = torch.stack((event, subgraph, motif, relation), dim=1)
        gate_logits = self.fusion_gate(torch.cat((event, subgraph, motif, relation), dim=1))
        channel_names = ("temporal", "subgraph", "motif", "relation")
        inactive = torch.tensor(
            [name not in self.active_channels for name in channel_names],
            dtype=torch.bool,
            device=gate_logits.device,
        )
        gate_logits = gate_logits.masked_fill(inactive.unsqueeze(0), -1e9)
        gates = torch.softmax(gate_logits, dim=1)
        fused = self.fusion_norm((channels * gates.unsqueeze(-1)).sum(dim=1))
        return fused, motif, gates

    def forward(
        self,
        node_features: torch.Tensor,
        endpoints: torch.Tensor,
        edge_features: torch.Tensor,
        source_history: torch.Tensor,
        destination_history: torch.Tensor,
        source_mask: torch.Tensor,
        destination_mask: torch.Tensor,
        subgraph_features: torch.Tensor,
        motif_roles: torch.Tensor,
        relation_features: torch.Tensor,
        group_index: torch.Tensor | None = None,
        group_count: int | None = None,
    ) -> CetraMotifOutput:
        """Predict transaction risk and optional pooled subgraph/typology outputs."""
        fused, motif, gates = self.encode_channels(
            node_features,
            endpoints,
            edge_features,
            source_history,
            destination_history,
            source_mask,
            destination_mask,
            subgraph_features,
            motif_roles,
            relation_features,
        )
        transaction_logits = self.transaction_head(fused).squeeze(1)
        if group_index is None:
            return CetraMotifOutput(
                transaction_logits,
                fused,
                gates,
                None,
                None,
                None,
                None,
            )
        if group_count is None:
            raise ValueError("group_count is required when group_index is supplied")
        pooled, weights = self.pool(fused, motif, group_index, group_count)
        subgraph_logits = self.subgraph_head(pooled).squeeze(1)
        typology_logits = (
            cast(torch.Tensor, self.typology_head(pooled)) if self.typology_enabled else None
        )
        return CetraMotifOutput(
            transaction_logits,
            fused,
            gates,
            subgraph_logits,
            pooled,
            typology_logits,
            weights,
        )

    def export_embeddings(self, output: CetraMotifOutput) -> dict[str, torch.Tensor]:
        """Export detached graph-model embeddings without creating a retrieval index."""
        exported = {"transaction": output.transaction_embeddings.detach().cpu()}
        if output.subgraph_embeddings is not None:
            exported["subgraph"] = output.subgraph_embeddings.detach().cpu()
        return exported


def bernoulli_jensen_shannon(
    first_logits: torch.Tensor, second_logits: torch.Tensor
) -> torch.Tensor:
    """Return finite Jensen-Shannon consistency for Bernoulli predictions."""
    if first_logits.shape != second_logits.shape:
        raise ValueError("clean and camouflage logits must align")
    first = torch.sigmoid(first_logits).clamp(1e-6, 1.0 - 1e-6)
    second = torch.sigmoid(second_logits).clamp(1e-6, 1.0 - 1e-6)
    midpoint = ((first + second) / 2.0).clamp(1e-6, 1.0 - 1e-6)

    def kl(left: torch.Tensor, right: torch.Tensor) -> torch.Tensor:
        return cast(
            torch.Tensor,
            left * torch.log(left / right) + (1.0 - left) * torch.log((1.0 - left) / (1.0 - right)),
        )

    return 0.5 * (kl(first, midpoint) + kl(second, midpoint)).mean()


def cross_scale_consistency(
    transaction_logits: torch.Tensor,
    subgraph_logits: torch.Tensor,
    group_index: torch.Tensor,
    group_count: int,
    *,
    margin: float = 0.15,
) -> torch.Tensor:
    """Penalize only subgraph risks outside a bounded transaction-evidence interval."""
    transaction_risk = torch.sigmoid(transaction_logits)
    subgraph_risk = torch.sigmoid(subgraph_logits)
    penalties: list[torch.Tensor] = []
    for group in range(group_count):
        values = transaction_risk[group_index == group]
        if values.numel() == 0:
            raise ValueError("cross-scale loss received an empty subgraph")
        lower = values.mean() - margin
        soft_top = (values * torch.softmax(values / 0.2, dim=0)).sum()
        upper = soft_top + margin
        penalties.append(F.relu(lower - subgraph_risk[group]).square())
        penalties.append(F.relu(subgraph_risk[group] - upper).square())
    return torch.stack(penalties).mean()


def multitask_loss(
    clean: CetraMotifOutput,
    *,
    transaction_labels: torch.Tensor,
    config: Mapping[str, Any],
    camouflage: CetraMotifOutput | None = None,
    subgraph_labels: torch.Tensor | None = None,
    typology_labels: torch.Tensor | None = None,
    group_index: torch.Tensor | None = None,
) -> dict[str, torch.Tensor]:
    """Compute the registered unweighted-BCE Phase 7 multi-task objective."""
    losses: dict[str, torch.Tensor] = {
        "transaction": F.binary_cross_entropy_with_logits(
            clean.transaction_logits, transaction_labels.to(clean.transaction_logits.dtype)
        )
    }
    zero = clean.transaction_logits.new_zeros(())
    losses["subgraph"] = zero
    losses["typology"] = zero
    losses["camouflage"] = zero
    losses["cross_scale"] = zero
    if subgraph_labels is not None:
        if clean.subgraph_logits is None:
            raise ValueError("subgraph labels require subgraph logits")
        losses["subgraph"] = F.binary_cross_entropy_with_logits(
            clean.subgraph_logits, subgraph_labels.to(clean.subgraph_logits.dtype)
        )
    if typology_labels is not None:
        if clean.typology_logits is None:
            raise ValueError("typology labels require an enabled typology head")
        known = typology_labels >= 0
        if known.any():
            losses["typology"] = F.cross_entropy(
                clean.typology_logits[known], typology_labels[known]
            )
    if camouflage is not None:
        losses["camouflage"] = bernoulli_jensen_shannon(
            clean.transaction_logits, camouflage.transaction_logits
        )
    if subgraph_labels is not None and group_index is not None:
        if clean.subgraph_logits is None:
            raise ValueError("cross-scale consistency requires subgraph logits")
        losses["cross_scale"] = cross_scale_consistency(
            clean.transaction_logits,
            clean.subgraph_logits,
            group_index,
            len(subgraph_labels),
        )
    losses["total"] = (
        losses["transaction"]
        + float(config.get("lambda_subgraph", 0.0)) * losses["subgraph"]
        + float(config.get("lambda_typology", 0.0)) * losses["typology"]
        + float(config.get("lambda_camouflage", 0.0)) * losses["camouflage"]
        + float(config.get("lambda_cross_scale", 0.0)) * losses["cross_scale"]
    )
    return losses


def build_cetra_motif_model(
    model_name: str,
    config: Mapping[str, Any],
    *,
    node_feature_dim: int = 1,
    history_feature_dim: int = 4,
    edge_feature_dim: int = 3,
    subgraph_feature_dim: int = 8,
    motif_role_dim: int = 10,
    relation_feature_dim: int = 4,
) -> CetraMotifModel:
    """Build a registered Phase 7 architecture under the shared contract."""
    return CetraMotifModel(
        model_name=model_name,
        node_feature_dim=node_feature_dim,
        history_feature_dim=history_feature_dim,
        edge_feature_dim=edge_feature_dim,
        subgraph_feature_dim=subgraph_feature_dim,
        motif_role_dim=motif_role_dim,
        relation_feature_dim=relation_feature_dim,
        config=config,
    )


def phase7_model_metadata(model: CetraMotifModel, config: Mapping[str, Any]) -> Phase7ModelMetadata:
    """Return separate relation/head counts for scientific audit."""
    total = sum(parameter.numel() for parameter in model.parameters())
    temporal = sum(parameter.numel() for parameter in model.temporal_encoder.parameters())
    relation = sum(parameter.numel() for parameter in model.relation_encoder.parameters())
    transaction_head = sum(parameter.numel() for parameter in model.transaction_head.parameters())
    subgraph_head = sum(parameter.numel() for parameter in model.subgraph_head.parameters())
    typology_head = sum(parameter.numel() for parameter in model.typology_head.parameters())
    head_total = transaction_head + subgraph_head + typology_head
    return Phase7ModelMetadata(
        model_name=model.model_name,
        parameter_count=total,
        temporal_parameter_count=temporal,
        relation_parameter_count=relation,
        shared_encoder_parameter_count=total - head_total,
        transaction_head_parameter_count=transaction_head,
        subgraph_head_parameter_count=subgraph_head,
        typology_head_parameter_count=typology_head,
        hidden_dimension=int(config["hidden_dim"]),
        fusion_dimension=int(config.get("fusion_dim", config["hidden_dim"])),
        motif_role_dimension=10,
        relation_types=(
            "account__sends__transaction_event",
            "transaction_event__received_by__account",
        ),
        active_channels=cast(tuple[str, ...], model.active_channels),
        pooling=model.pool.method,
        typology_classes=("cycle", "fan_in") if model.typology_enabled else (),
    )


def phase7_metadata_dict(model: CetraMotifModel, config: Mapping[str, Any]) -> dict[str, Any]:
    """Return JSON-ready architecture metadata."""
    return asdict(phase7_model_metadata(model, config))
