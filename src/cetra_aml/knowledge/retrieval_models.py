"""Pinned local model inference with explicit token limits and CUDA OOM-only backoff."""

from __future__ import annotations

import importlib
import time
from typing import Any, cast

import numpy as np

from cetra_aml.knowledge.provenance import ROOT, require
from cetra_aml.knowledge.retrieval import Vector, normalize_vectors


def audit_lengths(tokenizer: Any, inputs: list[Any], maximum: int) -> dict[str, Any]:
    """Count actual special-token-inclusive inputs without truncation and fail on overflow."""
    lengths = [
        len(tokenizer(item, truncation=False, add_special_tokens=True)["input_ids"])
        if isinstance(item, str)
        else len(
            tokenizer(item[0], item[1], truncation=False, add_special_tokens=True)["input_ids"]
        )
        for item in inputs
    ]
    require(bool(lengths), "empty length audit")
    count = sum(n > maximum for n in lengths)
    require(
        count == 0, f"TOKEN_LIMIT_EXCEEDED: {count} inputs, max={max(lengths)}, limit={maximum}"
    )
    return {
        "count": len(lengths),
        "min": min(lengths),
        "mean": float(np.mean(lengths)),
        "median": float(np.median(lengths)),
        "p95": float(np.percentile(lengths, 95)),
        "max": max(lengths),
        "maximum_allowed": maximum,
        "truncation_count": 0,
    }


class LocalModels:
    """Load one model at a time from verified local files; never acquire during inference."""

    def __init__(self, registry: dict[str, Any], kind: str) -> None:
        self.torch = importlib.import_module("torch")
        require(self.torch.cuda.is_available(), "canonical retrieval requires CUDA")
        self.row = registry["models"][kind]
        self.kind = kind
        self.batch_size = self.row["batch_size"]
        self.oom_count = 0
        self.backoffs: list[int] = []
        self.calls = 0
        self.last_audit: dict[str, Any] = {}
        path = str(ROOT / self.row["local_path"])
        if kind == "embedding":
            self.model = importlib.import_module("sentence_transformers").SentenceTransformer(
                path,
                device="cuda",
                local_files_only=True,
                trust_remote_code=False,
                model_kwargs={
                    "torch_dtype": self.torch.float32,
                    "attn_implementation": "sdpa",
                },
                config_kwargs={"reference_compile": False},
            )
            self.tokenizer = self.model.tokenizer
            require(
                self.model.max_seq_length == self.row["model_max_length"], "model length mismatch"
            )
            require(
                self.model.get_sentence_embedding_dimension() == self.row["dimension"],
                "model dimension mismatch",
            )
        else:
            transformers = importlib.import_module("transformers")
            self.tokenizer = transformers.AutoTokenizer.from_pretrained(path, local_files_only=True)
            self.model = transformers.AutoModelForSequenceClassification.from_pretrained(
                path,
                local_files_only=True,
                torch_dtype=self.torch.float32,
                attn_implementation="sdpa",
            ).to("cuda")
        self.model.eval()
        self.torch.cuda.reset_peak_memory_stats()
        self.started = time.perf_counter()

    def _backoff(self) -> None:
        self.oom_count += 1
        if self.batch_size == 1:
            raise RuntimeError("CUDA OOM at batch size 1")
        self.batch_size = max(1, self.batch_size // 2)
        self.backoffs.append(self.batch_size)
        self.torch.cuda.empty_cache()

    def embed(self, texts: list[str], *, query: bool = False) -> tuple[Vector, dict[str, Any]]:
        """Prefix exact evidence; audit all lengths before any embedding model call."""
        require(self.kind == "embedding", "wrong model role")
        inputs = [self.row["query_prefix" if query else "document_prefix"] + t for t in texts]
        self.last_audit = audit_lengths(self.tokenizer, inputs, self.row["model_max_length"])
        while True:
            try:
                self.calls += 1
                raw = self.model.encode(
                    inputs,
                    batch_size=self.batch_size,
                    convert_to_numpy=True,
                    normalize_embeddings=False,
                    show_progress_bar=False,
                )
                return normalize_vectors(raw)
            except self.torch.cuda.OutOfMemoryError:
                self._backoff()

    def query(self, text: str) -> Vector:
        """Encode one query with the distinct query prefix and explicit overflow failure."""
        return cast(Vector, self.embed([text], query=True)[0][0])

    def rerank(self, query: str, texts: list[str]) -> list[float]:
        """Return raw sequence-classification logits; never sigmoid or truncate pairs."""
        require(self.kind == "reranker", "wrong model role")
        pairs = [(query, text) for text in texts]
        self.last_audit = audit_lengths(self.tokenizer, pairs, self.row["configured_max_length"])
        outputs: list[float] = []
        start = 0
        while start < len(pairs):
            try:
                self.calls += 1
                inputs = self.tokenizer(
                    pairs[start : start + self.batch_size],
                    padding=True,
                    truncation=False,
                    return_tensors="pt",
                ).to("cuda")
                with self.torch.inference_mode():
                    scores = self.model(**inputs, return_dict=True).logits.reshape(-1).float()
                require(bool(self.torch.isfinite(scores).all()), "nonfinite reranker logits")
                outputs.extend(scores.cpu().tolist())
                start += self.batch_size
                del inputs, scores
            except self.torch.cuda.OutOfMemoryError:
                self._backoff()
        return outputs

    def statistics(self) -> dict[str, Any]:
        """Observe hardware, elapsed time and actual inference calls/backoffs."""
        self.torch.cuda.synchronize()
        return {
            "device": "cuda",
            "gpu": self.torch.cuda.get_device_name(),
            "torch": self.torch.__version__,
            "cuda_runtime": self.torch.version.cuda,
            "dtype": "float32",
            "batch_size": self.batch_size,
            "oom_count": self.oom_count,
            "backoffs": self.backoffs,
            "model_calls": self.calls,
            "seconds": time.perf_counter() - self.started,
            "peak_allocated_bytes": self.torch.cuda.max_memory_allocated(),
            "peak_reserved_bytes": self.torch.cuda.max_memory_reserved(),
        }

    def close(self) -> None:
        """Release GPU model memory before loading the next role."""
        del self.model
        self.torch.cuda.empty_cache()
