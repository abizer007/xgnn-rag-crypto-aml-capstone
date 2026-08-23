"""Registered feed-forward and sparse graph-neural models."""

from cetra_aml.models.cetra_guard import CETRAGuard, GraphUtilityGate, GuardLoss, GuardOutput
from cetra_aml.models.cetra_motif import (
    PHASE7_MODELS,
    CetraMotifModel,
    build_cetra_motif_model,
    phase7_model_metadata,
)
from cetra_aml.models.gnn import SUPPORTED_MODELS, TransactionGNN, build_model, model_metadata
from cetra_aml.models.mlp import FeedForwardMLP
from cetra_aml.models.temporal import (
    TEMPORAL_MODELS,
    TemporalTransactionModel,
    build_temporal_model,
    temporal_model_metadata,
)

__all__ = [
    "PHASE7_MODELS",
    "SUPPORTED_MODELS",
    "TEMPORAL_MODELS",
    "CETRAGuard",
    "CetraMotifModel",
    "FeedForwardMLP",
    "GraphUtilityGate",
    "GuardLoss",
    "GuardOutput",
    "TemporalTransactionModel",
    "TransactionGNN",
    "build_cetra_motif_model",
    "build_model",
    "build_temporal_model",
    "model_metadata",
    "phase7_model_metadata",
    "temporal_model_metadata",
]
