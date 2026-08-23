"""Explicit, fail-closed compute selection and synchronized runtime telemetry."""

from __future__ import annotations

import platform
import subprocess
import time
from dataclasses import asdict, dataclass
from types import TracebackType
from typing import Literal

import torch

DeviceRequest = Literal["auto", "cpu", "cuda"]


@dataclass(frozen=True, slots=True)
class ComputeMetadata:
    """Resolved runtime facts recorded with every neural experiment."""

    requested_device: DeviceRequest
    resolved_device: str
    cpu_fallback_used: bool
    cuda_available: bool
    device_name: str
    compute_capability: str | None
    python_version: str
    pytorch_version: str
    pytorch_cuda_runtime: str | None
    nvidia_driver: str | None
    total_vram_mib: float | None
    mixed_precision_mode: str
    determinism_policy: str

    def as_dict(self) -> dict[str, object]:
        """Return JSON/YAML-safe metadata."""
        return asdict(self)


@dataclass(frozen=True, slots=True)
class MemoryTelemetry:
    """Peak CUDA allocator measurements in explicit MiB units."""

    peak_allocated_mib: float
    peak_reserved_mib: float

    def as_dict(self) -> dict[str, float]:
        """Return JSON/YAML-safe telemetry."""
        return asdict(self)


def _nvidia_driver() -> str | None:
    try:
        result = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=driver_version",
                "--format=csv,noheader",
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (FileNotFoundError, subprocess.SubprocessError):
        return None
    value = result.stdout.strip().splitlines()
    return value[0].strip() if value else None


def resolve_torch_device(
    requested: DeviceRequest,
    *,
    allow_cpu_fallback: bool = True,
) -> tuple[torch.device, bool]:
    """Resolve only the torch device; an explicit CUDA request always fails closed."""
    if requested not in {"auto", "cpu", "cuda"}:
        raise ValueError(f"unsupported device request: {requested}")
    cuda_available = torch.cuda.is_available()
    fallback = False
    if requested == "cuda":
        if not cuda_available:
            raise RuntimeError("CUDA_REQUIRED_BUT_UNAVAILABLE")
        device = torch.device("cuda")
    elif requested == "auto":
        if cuda_available:
            device = torch.device("cuda")
        elif allow_cpu_fallback:
            device = torch.device("cpu")
            fallback = True
        else:
            raise RuntimeError("AUTO_ACCELERATOR_UNAVAILABLE_AND_CPU_FALLBACK_DISABLED")
    else:
        device = torch.device("cpu")

    return device, fallback


def resolve_device(
    requested: DeviceRequest,
    *,
    allow_cpu_fallback: bool = True,
    mixed_precision_mode: str = "fp32",
) -> tuple[torch.device, ComputeMetadata]:
    """Resolve a device and collect reproducible environment metadata."""
    device, fallback = resolve_torch_device(requested, allow_cpu_fallback=allow_cpu_fallback)
    cuda_available = torch.cuda.is_available()
    if device.type == "cuda":
        index = device.index or torch.cuda.current_device()
        properties = torch.cuda.get_device_properties(index)
        name = properties.name
        capability: str | None = f"{properties.major}.{properties.minor}"
        vram: float | None = round(properties.total_memory / 1024**2, 2)
    else:
        name = platform.processor() or "CPU"
        capability = None
        vram = None
    metadata = ComputeMetadata(
        requested_device=requested,
        resolved_device=str(device),
        cpu_fallback_used=fallback,
        cuda_available=cuda_available,
        device_name=name,
        compute_capability=capability,
        python_version=platform.python_version(),
        pytorch_version=torch.__version__,
        pytorch_cuda_runtime=torch.version.cuda,
        nvidia_driver=_nvidia_driver() if cuda_available else None,
        total_vram_mib=vram,
        mixed_precision_mode=mixed_precision_mode,
        determinism_policy="DETERMINISTIC_SEED_CONTROLLED",
    )
    return device, metadata


def seed_torch(seed: int, device: torch.device) -> None:
    """Seed PyTorch CPU and all active CUDA devices without claiming bitwise parity."""
    if seed < 0:
        raise ValueError("seed must be non-negative")
    torch.manual_seed(seed)
    if device.type == "cuda":
        torch.cuda.manual_seed_all(seed)


def reset_memory_telemetry(device: torch.device) -> None:
    """Reset CUDA peaks for a measured workload; CPU is intentionally a no-op."""
    if device.type == "cuda":
        torch.cuda.synchronize(device)
        torch.cuda.reset_peak_memory_stats(device)


def memory_telemetry(device: torch.device) -> MemoryTelemetry:
    """Return synchronized CUDA allocator peaks, or explicit zeros for CPU."""
    if device.type != "cuda":
        return MemoryTelemetry(0.0, 0.0)
    torch.cuda.synchronize(device)
    return MemoryTelemetry(
        round(torch.cuda.max_memory_allocated(device) / 1024**2, 3),
        round(torch.cuda.max_memory_reserved(device) / 1024**2, 3),
    )


class SynchronizedTimer:
    """Measure comparable wall time by synchronizing CUDA at both boundaries."""

    def __init__(self, device: torch.device) -> None:
        self.device = device
        self.seconds = 0.0
        self._started = 0.0

    def __enter__(self) -> SynchronizedTimer:
        if self.device.type == "cuda":
            torch.cuda.synchronize(self.device)
        self._started = time.perf_counter()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if self.device.type == "cuda":
            torch.cuda.synchronize(self.device)
        self.seconds = time.perf_counter() - self._started


def recover_from_cuda_oom(device: torch.device) -> None:
    """Release abandoned CUDA cache after a recorded development OOM."""
    if device.type == "cuda":
        torch.cuda.empty_cache()
