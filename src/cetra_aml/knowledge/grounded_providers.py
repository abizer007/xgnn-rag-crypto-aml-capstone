"""Local Transformers and privacy-gated Responses adapters for Phase 17."""

from __future__ import annotations

import importlib
import json
import os
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

from cetra_aml.knowledge.grounded_context import canonical
from cetra_aml.knowledge.grounded_generation import ProviderFailure, ProviderResponse, messages
from cetra_aml.knowledge.provenance import require

MODEL_ID = "Qwen/Qwen3-1.7B"
REVISION = "70d244cc86ccca08cf5af4e1e306ecf908b1ad5e"
CONFIG: dict[str, Any] = {
    "seed": 42,
    "temperature": 0.7,
    "top_p": 0.8,
    "top_k": 20,
    "min_p": 0.0,
    "max_new_tokens": 1800,
    "enable_thinking": False,
    "input_cap": 8192,
    "torch_dtype": "auto",
    "device_map": "auto",
    "runtime_id": "official-transformers-auto-v1",
}


class TransformersProvider:
    """Load official pinned local weights once; no implicit downloads or quantization."""

    provider_id = "local_transformers"
    model_id = MODEL_ID
    revision = REVISION
    native_schema_enforcement = False

    def __init__(self, model_path: Path, config: dict[str, Any]) -> None:
        self.config = config
        self.torch = importlib.import_module("torch")
        transformers = importlib.import_module("transformers")
        self.transformers_version = transformers.__version__
        self.tokenizer = transformers.AutoTokenizer.from_pretrained(
            str(model_path), local_files_only=True, trust_remote_code=False
        )
        start = time.perf_counter()
        self.model = transformers.AutoModelForCausalLM.from_pretrained(
            str(model_path),
            torch_dtype=config["torch_dtype"],
            device_map=config["device_map"],
            local_files_only=True,
            trust_remote_code=False,
        )
        self.model.eval()
        self.load_seconds = time.perf_counter() - start
        self.runtime = {
            "dtype": str(self.model.dtype),
            "device_map": self.model.hf_device_map,
            "device": str(self.model.device),
            "transformers": self.transformers_version,
            "torch": self.torch.__version__,
            "load_seconds": self.load_seconds,
        }

    def count_input(self, context: dict[str, Any], schema: dict[str, Any]) -> int:
        """Count exact chat template tokens, including schema and special tokens."""
        return len(
            self.tokenizer.apply_chat_template(
                messages(context, schema),
                tokenize=True,
                add_generation_prompt=True,
                enable_thinking=False,
            )
        )

    def generate_structured(
        self, context: dict[str, Any], schema: dict[str, Any]
    ) -> ProviderResponse:
        """Capture hardware diagnostics and disable a failed CUDA context."""
        require(not getattr(self, "failed", False), "LOCAL_PROVIDER_DISABLED_AFTER_FAILURE")
        started = time.perf_counter()
        count = self.count_input(context, schema)
        try:
            return self._generate(context, schema)
        except Exception as exc:
            if type(exc).__name__ not in ("AcceleratorError", "OutOfMemoryError"):
                raise
            self.failed = True
            raise ProviderFailure(
                "LOCAL_CUDA_OOM"
                if type(exc).__name__ == "OutOfMemoryError" or "out of memory" in str(exc).lower()
                else "LOCAL_ACCELERATOR_FAILURE",
                {
                    "input_tokens": count,
                    "output_tokens": None,
                    "latency_seconds": time.perf_counter() - started,
                    "hardware_error_type": type(exc).__name__,
                    "hardware_error_message": str(exc),
                    "output_received": False,
                    "peak_allocated_vram_mib": None,
                    "peak_reserved_vram_mib": None,
                },
            ) from None

    def _generate(self, context: dict[str, Any], schema: dict[str, Any]) -> ProviderResponse:
        """Run one seeded non-thinking generation; capture tokens and CUDA peaks."""
        torch = self.torch
        torch.manual_seed(self.config["seed"])
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(self.config["seed"])
            torch.cuda.reset_peak_memory_stats()
            torch.cuda.synchronize()
        text = self.tokenizer.apply_chat_template(
            messages(context, schema),
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
        inputs = self.tokenizer(text, return_tensors="pt", add_special_tokens=False).to(
            self.model.device
        )
        length = int(inputs["input_ids"].shape[-1])
        require(length <= self.config["input_cap"], "INPUT_BUDGET_EXCEEDED")
        start = time.perf_counter()
        with torch.inference_mode():
            result = self.model.generate(
                **inputs,
                do_sample=True,
                **{
                    k: self.config[k]
                    for k in ("temperature", "top_p", "top_k", "min_p", "max_new_tokens")
                },
            )
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        seconds = time.perf_counter() - start
        output = result[0][length:]
        return ProviderResponse(
            self.tokenizer.decode(output, skip_special_tokens=True),
            {
                "input_tokens": length,
                "output_tokens": len(output),
                "latency_seconds": seconds,
                "tokens_per_second": len(output) / seconds,
                "peak_allocated_vram_mib": torch.cuda.max_memory_allocated() / 2**20
                if torch.cuda.is_available()
                else 0,
                "peak_reserved_vram_mib": torch.cuda.max_memory_reserved() / 2**20
                if torch.cuda.is_available()
                else 0,
                "api_cost_usd": None,
                "output_cap_reached": len(output) >= self.config["max_new_tokens"],
            },
        )


def remote_rights(context: dict[str, Any], permission: dict[str, Any]) -> bool:
    """Require explicit permission for every source AND the case artifact fingerprint."""
    allowed = "REMOTE_PROCESSING_ALLOWED"
    cases = permission.get("case_artifacts", {})
    sources = permission.get("sources", {})
    return cases.get(context["CASE"]["artifact_fingerprint"]) == allowed and all(
        sources.get(p["source_id"], {}).get(p["source_sha256"]) == allowed
        for p in context["RETRIEVED_EVIDENCE"]
    )


def responses_transport(body: dict[str, Any]) -> dict[str, Any]:
    """Send only to the official Responses endpoint; never persist credentials/errors."""
    key = os.environ.get("OPENAI_API_KEY")
    require(bool(key), "API_EXECUTION_BLOCKED_NO_CREDENTIAL")
    request = urllib.request.Request(
        "https://api.openai.com/v1/responses",
        data=canonical(body).encode(),
        headers={"Authorization": "Bearer " + str(key), "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result: dict[str, Any] = json.load(response)
            return result
    except urllib.error.HTTPError:
        raise ValueError("API_HTTP_ERROR") from None


class ResponsesProvider:
    """Responses JSON Schema adapter with explicit rights and bounded call budget."""

    provider_id = "openai_responses"
    revision = "gpt-5.6-luna"
    native_schema_enforcement = True

    def __init__(
        self,
        model_id: str,
        permission: dict[str, Any],
        transport: Callable[[dict[str, Any]], dict[str, Any]] = responses_transport,
        fixture_fingerprint: str | None = None,
    ) -> None:
        self.model_id = model_id
        self.permission = permission
        self.transport = transport
        self.fixture_fingerprint = fixture_fingerprint
        self.calls = 0

    def generate_structured(
        self, context: dict[str, Any], schema: dict[str, Any]
    ) -> ProviderResponse:
        """Gate before transport, refuse tools/refusals/incomplete output and capture usage."""
        from cetra_aml.knowledge.provenance import fingerprint

        fixture = self.fixture_fingerprint == fingerprint(context)
        require(
            fixture or remote_rights(context, self.permission),
            "API_REAL_CONTEXT_EXECUTION_BLOCKED_RIGHTS",
        )
        require(self.calls < 7, "API_CALL_BUDGET_EXCEEDED")
        # Byte bound is conservative and requires no context transfer for token counting.
        require(
            len(canonical(messages(context, schema)).encode()) <= 8192 - 64,
            "API_INPUT_BUDGET_EXCEEDED",
        )
        body = {
            "model": self.model_id,
            "input": messages(context, schema),
            "store": False,
            "background": False,
            "tools": [],
            "max_output_tokens": 1800,
            "text": {
                "format": {
                    "type": "json_schema",
                    "name": "phase17_report",
                    "strict": True,
                    "schema": schema,
                }
            },
        }
        start = time.perf_counter()
        self.calls += 1
        response = self.transport(body)
        require(response.get("status") == "completed", "API_INCOMPLETE_OUTPUT")
        output = []
        for item in response.get("output", []):
            require(item.get("type") in ("message", "reasoning"), "API_TOOL_OUTPUT_REJECTED")
            if item.get("type") == "reasoning":
                continue
            for part in item.get("content", []):
                require(part.get("type") == "output_text", "API_REFUSAL_OR_INVALID_OUTPUT")
                output.append(part["text"])
        require(len(output) == 1, "API_INVALID_OUTPUT")
        usage = response.get("usage", {})
        return ProviderResponse(
            output[0],
            {
                "latency_seconds": time.perf_counter() - start,
                "input_tokens": usage.get("input_tokens"),
                "output_tokens": usage.get("output_tokens"),
                "api_usage": usage,
                "api_cost_usd": None,
                "api_cost_status": "NOT_REPORTED",
                "peak_allocated_vram_mib": None,
                "peak_reserved_vram_mib": None,
            },
        )
