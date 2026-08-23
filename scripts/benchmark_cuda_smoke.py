from __future__ import annotations

import copy
import json

import torch

from cetra_aml.models.portability import SparseNodeClassifier
from cetra_aml.utils.compute import SynchronizedTimer, memory_telemetry, reset_memory_telemetry


def measured(device: torch.device, state: dict[str, torch.Tensor]) -> tuple[float, float, float]:
    torch.manual_seed(42)
    model = SparseNodeClassifier("gcn", 32, 32, layers=2, dropout=0.0).to(device).eval()
    model.load_state_dict(state)
    features = torch.randn(8192, 32, device=device)
    generator = torch.Generator(device="cpu").manual_seed(42)
    edges = torch.randint(0, 8192, (2, 65536), generator=generator).to(device)
    with torch.no_grad():
        for _ in range(3):
            model(features, edges)
    reset_memory_telemetry(device)
    with SynchronizedTimer(device) as timer, torch.no_grad():
        for _ in range(20):
            output = model(features, edges)
    if not torch.isfinite(output).all():
        raise FloatingPointError("benchmark produced non-finite output")
    memory = memory_telemetry(device)
    return timer.seconds, memory.peak_allocated_mib, memory.peak_reserved_mib


def main() -> int:
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA_REQUIRED_BUT_UNAVAILABLE")
    torch.manual_seed(42)
    template = SparseNodeClassifier("gcn", 32, 32, layers=2, dropout=0.0)
    state = copy.deepcopy(template.state_dict())
    cpu_seconds, _, _ = measured(torch.device("cpu"), state)
    gpu_seconds, allocated, reserved = measured(torch.device("cuda"), state)
    print(
        json.dumps(
            {
                "fixture": "sparse_gcn_8192_nodes_65536_edges_20_inference_iterations",
                "seed": 42,
                "cpu_seconds": cpu_seconds,
                "gpu_seconds": gpu_seconds,
                "speedup": cpu_seconds / gpu_seconds,
                "peak_allocated_mib": allocated,
                "peak_reserved_mib": reserved,
                "engineering_evidence_only": True,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
