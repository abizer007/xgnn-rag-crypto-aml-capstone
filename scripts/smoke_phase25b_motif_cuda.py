from __future__ import annotations

import json
from typing import Any

import torch

from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.evaluation.phase25 import gpu_queue
from cetra_aml.models.cetra_motif import CetraMotifModel, build_cetra_motif_model
from cetra_aml.schema_validation import validate_record

VARIANTS = {
    "full": ("temporal", "subgraph", "motif", "relation"),
    "without_motif": ("temporal", "subgraph", "relation"),
    "without_relation": ("temporal", "subgraph", "motif"),
    "temporal_only": ("temporal",),
    "temporal_subgraph": ("temporal", "subgraph"),
}


def _config(active_channels: tuple[str, ...]) -> dict[str, Any]:
    return {
        "hidden_dim": 8,
        "fusion_dim": 8,
        "head_hidden_dim": 8,
        "history_size": 4,
        "time_encoding_dim": 4,
        "layers": 1,
        "attention_heads": 1,
        "wavelet_level": 1,
        "dropout": 0.0,
        "pooling": "motif_role_gated",
        "typology_enabled": True,
        "typology_classes": 2,
        "active_channels": list(active_channels),
    }


def _inputs(device: torch.device) -> list[torch.Tensor]:
    generator = torch.Generator().manual_seed(25_025)
    count = 6
    history = 4
    source_history = torch.rand(count, history, 4, generator=generator)
    destination_history = torch.rand(count, history, 4, generator=generator)
    source_history[..., -1].abs_()
    destination_history[..., -1].abs_()
    values = [
        torch.rand(3, 1, generator=generator),
        torch.tensor([[0, 0, 1, 1, 2, 2], [1, 2, 2, 0, 0, 1]]),
        torch.rand(count, 3, generator=generator),
        source_history,
        destination_history,
        torch.ones(count, history, dtype=torch.bool),
        torch.ones(count, history, dtype=torch.bool),
        torch.rand(count, 8, generator=generator),
        torch.rand(count, 10, generator=generator),
        torch.rand(count, 4, generator=generator),
        torch.tensor([0, 0, 0, 1, 1, 1]),
    ]
    return [value.to(device) for value in values]


def _inactive_modules(model: CetraMotifModel, inactive: set[str]) -> list[torch.nn.Module]:
    mapping: dict[str, list[torch.nn.Module]] = {
        "temporal": [model.temporal_encoder, model.event_feature_projection, model.event_norm],
        "subgraph": [model.subgraph_encoder],
        "motif": [model.motif_encoder],
        "relation": [model.relation_encoder],
    }
    return [module for name in sorted(inactive) for module in mapping[name]]


def main() -> int:
    """Run a CUDA-only native MoTIF isolation smoke without claiming scientific performance."""
    root = project_root()
    output_path = root / "evaluation_registry/phase25b/motif_cuda_smoke.json"
    if output_path.exists():
        raise FileExistsError("MoTIF CUDA smoke evidence is immutable; refusing to overwrite")
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA_REQUIRED_BUT_UNAVAILABLE")
    device = torch.device("cuda:0")
    torch.manual_seed(25_025)
    torch.cuda.manual_seed_all(25_025)
    torch.empty(1, device=device)
    torch.cuda.reset_peak_memory_stats(device)
    channel_names = {"temporal", "subgraph", "motif", "relation"}
    results: list[dict[str, Any]] = []
    with gpu_queue(root, True):
        for name, active_channels in VARIANTS.items():
            model = build_cetra_motif_model("cetra_motif", _config(active_channels)).to(device)
            model.train()
            values = _inputs(device)
            output = model(*values[:10], values[10], 2)
            tensors = [
                output.transaction_logits,
                output.transaction_embeddings,
                output.channel_gates,
                output.subgraph_logits,
                output.typology_logits,
            ]
            if any(value is None or not torch.isfinite(value).all() for value in tensors):
                raise FloatingPointError(f"non-finite MoTIF CUDA output: {name}")
            if output.subgraph_logits is None or output.typology_logits is None:
                raise RuntimeError(f"missing MoTIF auxiliary output: {name}")
            objective = (
                output.transaction_logits.square().mean()
                + output.subgraph_logits.square().mean()
                + output.typology_logits.square().mean()
            )
            objective.backward()
            inactive = channel_names - set(active_channels)
            inactive_gradients = [
                parameter.grad
                for module in _inactive_modules(model, inactive)
                for parameter in module.parameters()
            ]
            inactive_nonzero = sum(
                gradient is not None and int(torch.count_nonzero(gradient)) > 0
                for gradient in inactive_gradients
            )
            if inactive_nonzero:
                raise RuntimeError(f"inactive MoTIF CUDA gradient detected: {name}")
            inactive_indices = [
                index
                for index, channel in enumerate(("temporal", "subgraph", "motif", "relation"))
                if channel in inactive
            ]
            inactive_gate_maximum = (
                float(output.channel_gates[:, inactive_indices].abs().max().detach().cpu())
                if inactive_indices
                else 0.0
            )
            results.append(
                {
                    "variant": name,
                    "active_channels": list(active_channels),
                    "finite_forward": True,
                    "finite_objective": bool(torch.isfinite(objective)),
                    "inactive_nonzero_gradient_tensor_count": inactive_nonzero,
                    "inactive_gate_maximum": inactive_gate_maximum,
                    "active_gate_sum_maximum_delta": float(
                        (output.channel_gates.sum(dim=1) - 1.0).abs().max().detach().cpu()
                    ),
                }
            )
    payload = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25B",
        "status": "PASS",
        "scientific_result": False,
        "device": {
            "requested": "cuda",
            "resolved": str(device),
            "name": torch.cuda.get_device_name(device),
            "peak_allocated_mib": torch.cuda.max_memory_allocated(device) / (1024**2),
        },
        "torch": {"version": torch.__version__, "cuda_runtime": torch.version.cuda},
        "source_sha256": sha256_file(root / "src/cetra_aml/models/cetra_motif.py"),
        "variants": results,
        "test_partition_accessed": False,
    }
    validate_record(payload, "phase25b_motif_cuda_smoke")
    atomic_write_text(output_path, json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
