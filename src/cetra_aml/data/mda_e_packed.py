"""Parity-preserving packed context cache for MDA-E graph training."""

from __future__ import annotations

import json
import uuid
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, cast

import numpy as np
import numpy.typing as npt
import torch

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import atomic_write_text, sha256_file
from cetra_aml.evaluation.mda_e import epoch_random_seed

FloatArray = npt.NDArray[np.float32]
IntArray = npt.NDArray[np.int64]
BoolArray = npt.NDArray[np.bool_]
Control = Literal["real", "none", "shuffled"]

ARRAY_NAMES = (
    "component_index",
    "shard_component_offsets",
    "node_offsets",
    "edge_offsets",
    "node_features",
    "edge_features",
    "edge_index",
    "core_mask",
)


def _open_memmap(path: Path, *, dtype: npt.DTypeLike, shape: tuple[int, ...]) -> npt.NDArray[Any]:
    return cast(
        npt.NDArray[Any],
        np.lib.format.open_memmap(path, mode="w+", dtype=dtype, shape=shape),  # type: ignore[no-untyped-call]
    )


def _transform(
    values: FloatArray, prefix: str, stats: Mapping[str, npt.NDArray[Any]]
) -> FloatArray:
    mean = stats[f"{prefix}_mean"]
    scale = stats[f"{prefix}_scale"]
    keep = stats[f"{prefix}_keep"]
    missing_keep = stats[f"{prefix}_missing_keep"]
    missing = ~np.isfinite(values)
    imputed = np.where(missing, mean, values)
    scaled = ((imputed[:, keep] - mean[keep]) / scale[keep]).astype(np.float32)
    if not bool(missing_keep.any()):
        return cast(FloatArray, scaled)
    return cast(
        FloatArray,
        np.concatenate((scaled, missing[:, missing_keep].astype(np.float32)), axis=1),
    )


def _array_record(root: Path, path: Path, array: npt.NDArray[Any]) -> dict[str, Any]:
    return {
        "path": path.relative_to(root).as_posix(),
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
        "shape": list(array.shape),
        "dtype": str(array.dtype),
    }


def _manifest_payload(
    *,
    root: Path,
    output_dir: Path,
    context_fingerprint: str,
    preprocessing_fingerprint: str,
    seeds: tuple[int, ...],
    arrays: Mapping[str, npt.NDArray[Any]],
    component_count: int,
    node_count: int,
    edge_count: int,
    shard_count: int,
    node_width: int,
    edge_width: int,
) -> dict[str, Any]:
    records = {
        name: _array_record(root, output_dir / f"{name}.npy", array)
        for name, array in arrays.items()
    }
    payload: dict[str, Any] = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_E_COMPLETE",
        "representation": "BOUNDED_CONTEXT_GLOBAL_MEMMAP",
        "source_context_fingerprint": context_fingerprint,
        "preprocessing_fingerprint": preprocessing_fingerprint,
        "labels_present": False,
        "model_outputs_used": False,
        "component_order": "SOURCE_CONTEXT_SHARD_THEN_COMPONENT_ORDER",
        "node_order": "EXACT_SOURCE_CONTEXT_ORDER",
        "edge_order": "EXACT_SOURCE_CONTEXT_ORDER",
        "control_seeds": list(seeds),
        "shuffle_policy": "FIXED_TARGET_PERMUTATION_PER_COMPONENT_SEED",
        "counts": {
            "components": component_count,
            "nodes": node_count,
            "edges": edge_count,
            "shards": shard_count,
            "node_width": node_width,
            "edge_width": edge_width,
        },
        "arrays": records,
    }
    payload["fingerprint"] = stable_sha256(payload)
    return payload


def build_packed_context(
    *,
    root: Path,
    context_manifest_path: Path,
    preprocessing_manifest_path: Path,
    output_dir: Path,
    registry_manifest_path: Path,
    stats: Mapping[str, npt.NDArray[Any]],
    seeds: tuple[int, ...],
) -> dict[str, Any]:
    """Build a label-free bounded-context memmap cache from verified context shards."""
    context = json.loads(context_manifest_path.read_text(encoding="utf-8"))
    preprocessing = json.loads(preprocessing_manifest_path.read_text(encoding="utf-8"))
    if registry_manifest_path.is_file() and output_dir.is_dir():
        existing = json.loads(registry_manifest_path.read_text(encoding="utf-8"))
        if (
            existing.get("source_context_fingerprint") == context["fingerprint"]
            and existing.get("preprocessing_fingerprint") == preprocessing["fingerprint"]
            and tuple(existing.get("control_seeds", [])) == seeds
        ):
            PackedContext.open(root, existing, verify_checksums=True)
            return cast(dict[str, Any], existing)
        raise ValueError("existing packed cache does not match the authoritative source contracts")

    shards = context["shards"]
    component_count = int(sum(int(row["components"]) for row in shards))
    node_count = int(sum(int(row["nodes"]) for row in shards))
    edge_count = int(sum(int(row["edges"]) for row in shards))
    node_width = int(np.asarray(stats["node_keep"]).sum()) + int(
        np.asarray(stats["node_missing_keep"]).sum()
    )
    edge_width = int(np.asarray(stats["edge_keep"]).sum()) + int(
        np.asarray(stats["edge_missing_keep"]).sum()
    )
    expected_shapes = {
        "component_index": (component_count,),
        "shard_component_offsets": (len(shards) + 1,),
        "node_offsets": (component_count + 1,),
        "edge_offsets": (component_count + 1,),
        "node_features": (node_count, node_width),
        "edge_features": (edge_count, edge_width),
        "edge_index": (2, edge_count),
        "core_mask": (node_count,),
        **{f"shuffled_target_s{seed}": (edge_count,) for seed in seeds},
    }
    if output_dir.is_dir() and not registry_manifest_path.is_file():
        recovered: dict[str, npt.NDArray[Any]] = {}
        for name, shape in expected_shapes.items():
            path = output_dir / f"{name}.npy"
            array = np.load(path, mmap_mode="r", allow_pickle=False)
            if array.shape != shape:
                raise ValueError(f"recovered packed cache shape mismatch: {name}")
            recovered[name] = array
        payload = _manifest_payload(
            root=root,
            output_dir=output_dir,
            context_fingerprint=str(context["fingerprint"]),
            preprocessing_fingerprint=str(preprocessing["fingerprint"]),
            seeds=seeds,
            arrays=recovered,
            component_count=component_count,
            node_count=node_count,
            edge_count=edge_count,
            shard_count=len(shards),
            node_width=node_width,
            edge_width=edge_width,
        )
        atomic_write_text(
            registry_manifest_path, json.dumps(payload, indent=2, sort_keys=True) + "\n"
        )
        return payload
    temporary = output_dir.parent / f"{output_dir.name}.building-{uuid.uuid4().hex}"
    temporary.mkdir(parents=True, exist_ok=False)

    arrays: dict[str, npt.NDArray[Any]] = {
        "component_index": _open_memmap(
            temporary / "component_index.npy", dtype=np.int64, shape=(component_count,)
        ),
        "shard_component_offsets": _open_memmap(
            temporary / "shard_component_offsets.npy",
            dtype=np.int64,
            shape=(len(shards) + 1,),
        ),
        "node_offsets": _open_memmap(
            temporary / "node_offsets.npy", dtype=np.int64, shape=(component_count + 1,)
        ),
        "edge_offsets": _open_memmap(
            temporary / "edge_offsets.npy", dtype=np.int64, shape=(component_count + 1,)
        ),
        "node_features": _open_memmap(
            temporary / "node_features.npy",
            dtype=np.float32,
            shape=(node_count, node_width),
        ),
        "edge_features": _open_memmap(
            temporary / "edge_features.npy",
            dtype=np.float32,
            shape=(edge_count, edge_width),
        ),
        "edge_index": _open_memmap(
            temporary / "edge_index.npy", dtype=np.int64, shape=(2, edge_count)
        ),
        "core_mask": _open_memmap(temporary / "core_mask.npy", dtype=np.bool_, shape=(node_count,)),
    }
    for seed in seeds:
        arrays[f"shuffled_target_s{seed}"] = _open_memmap(
            temporary / f"shuffled_target_s{seed}.npy",
            dtype=np.int64,
            shape=(edge_count,),
        )

    component_base = 0
    node_base = 0
    edge_base = 0
    arrays["node_offsets"][0] = 0
    arrays["edge_offsets"][0] = 0
    arrays["shard_component_offsets"][0] = 0
    for shard_number, row in enumerate(shards):
        path = root / row["path"]
        if sha256_file(path) != row["sha256"]:
            raise ValueError(f"context shard checksum mismatch: {path.name}")
        with np.load(path, allow_pickle=False) as shard:
            components = shard["component_index"].astype(np.int64, copy=False)
            node_features = _transform(shard["node_features"], "node", stats)
            edge_features = _transform(shard["edge_features"], "edge", stats)
            shard_nodes = int(node_features.shape[0])
            shard_edges = int(edge_features.shape[0])
            shard_components = int(components.shape[0])
            component_slice = slice(component_base, component_base + shard_components)
            node_slice = slice(node_base, node_base + shard_nodes)
            edge_slice = slice(edge_base, edge_base + shard_edges)
            arrays["component_index"][component_slice] = components
            arrays["node_features"][node_slice] = node_features
            arrays["edge_features"][edge_slice] = edge_features
            arrays["edge_index"][:, edge_slice] = shard["edge_index"]
            arrays["core_mask"][node_slice] = shard["core_mask"]
            arrays["node_offsets"][component_base + 1 : component_base + shard_components + 1] = (
                shard["node_offsets"][1:] + node_base
            )
            arrays["edge_offsets"][component_base + 1 : component_base + shard_components + 1] = (
                shard["edge_offsets"][1:] + edge_base
            )
            for local, component in enumerate(components.tolist()):
                start = edge_base + int(shard["edge_offsets"][local])
                stop = edge_base + int(shard["edge_offsets"][local + 1])
                targets = shard["edge_index"][
                    1, shard["edge_offsets"][local] : shard["edge_offsets"][local + 1]
                ]
                for seed in seeds:
                    if stop - start > 1:
                        rng = np.random.default_rng(
                            (seed * 1_000_003 + int(component) * 97_409) % (2**63 - 1)
                        )
                        arrays[f"shuffled_target_s{seed}"][start:stop] = targets[
                            rng.permutation(stop - start)
                        ]
                    else:
                        arrays[f"shuffled_target_s{seed}"][start:stop] = targets
            component_base += shard_components
            node_base += shard_nodes
            edge_base += shard_edges
            arrays["shard_component_offsets"][shard_number + 1] = component_base

    if (component_base, node_base, edge_base) != (component_count, node_count, edge_count):
        raise ValueError("packed context counts do not match the registered shard totals")
    for array in arrays.values():
        if isinstance(array, np.memmap):
            array.flush()
            memory_map = getattr(array, "_mmap", None)
            if memory_map is not None:
                memory_map.close()

    output_dir.parent.mkdir(parents=True, exist_ok=True)
    if output_dir.exists():
        raise FileExistsError(f"refusing to replace existing packed cache: {output_dir}")
    temporary.replace(output_dir)
    reopened = {
        name: np.load(output_dir / f"{name}.npy", mmap_mode="r", allow_pickle=False)
        for name in arrays
    }
    payload = _manifest_payload(
        root=root,
        output_dir=output_dir,
        context_fingerprint=str(context["fingerprint"]),
        preprocessing_fingerprint=str(preprocessing["fingerprint"]),
        seeds=seeds,
        arrays=reopened,
        component_count=component_count,
        node_count=node_count,
        edge_count=edge_count,
        shard_count=len(shards),
        node_width=node_width,
        edge_width=edge_width,
    )
    atomic_write_text(registry_manifest_path, json.dumps(payload, indent=2, sort_keys=True) + "\n")
    return payload


@dataclass(slots=True)
class PackedContext:
    """Read-only memory-mapped MDA-E cache with deterministic batch collation."""

    root: Path
    manifest: dict[str, Any]
    arrays: dict[str, npt.NDArray[Any]]

    @classmethod
    def open(cls, root: Path, manifest: dict[str, Any], *, verify_checksums: bool) -> PackedContext:
        """Open and validate the registered packed arrays without copying them into RAM."""
        arrays: dict[str, npt.NDArray[Any]] = {}
        for name, record in manifest["arrays"].items():
            path = root / record["path"]
            if not path.is_file():
                raise FileNotFoundError(f"missing packed cache array: {path}")
            if verify_checksums and sha256_file(path) != record["sha256"]:
                raise ValueError(f"packed cache checksum mismatch: {name}")
            array = np.load(path, mmap_mode="r", allow_pickle=False)
            if list(array.shape) != record["shape"] or str(array.dtype) != record["dtype"]:
                raise ValueError(f"packed cache array contract mismatch: {name}")
            arrays[name] = array
        return cls(root=root, manifest=manifest, arrays=arrays)

    def batches(
        self,
        partition: IntArray,
        *,
        partition_labels: IntArray | None,
        batch_size: int,
        seed: int,
        epoch: int,
        control: Control,
    ) -> Iterator[dict[str, torch.Tensor]]:
        """Yield batches identical in membership and order to the original shard loader."""
        component_count = int(self.manifest["counts"]["components"])
        membership = np.zeros(component_count, dtype=np.bool_)
        membership[partition] = True
        label_lookup = np.zeros(component_count, dtype=np.float32)
        if partition_labels is not None:
            if partition_labels.shape[0] != partition.shape[0]:
                raise ValueError("partition label alignment mismatch")
            label_lookup[partition] = partition_labels
        shard_offsets = self.arrays["shard_component_offsets"]
        shard_order = np.arange(shard_offsets.shape[0] - 1, dtype=np.int64)
        rng = np.random.default_rng(epoch_random_seed(seed, epoch))
        if epoch >= 0:
            shard_order = rng.permutation(shard_order)
        for shard_number in shard_order.tolist():
            first = int(shard_offsets[shard_number])
            last = int(shard_offsets[shard_number + 1])
            shard_components = self.arrays["component_index"][first:last]
            locals_ = np.flatnonzero(membership[shard_components]) + first
            if epoch >= 0 and locals_.size > 1:
                locals_ = locals_[rng.permutation(locals_.size)]
            for start in range(0, locals_.size, batch_size):
                selected = locals_[start : start + batch_size]
                yield self._collate(selected, label_lookup, seed=seed, control=control)

    def _collate(
        self, selected: IntArray, label_lookup: FloatArray, *, seed: int, control: Control
    ) -> dict[str, torch.Tensor]:
        nodes: list[npt.NDArray[Any]] = []
        edges: list[npt.NDArray[Any]] = []
        edge_features: list[npt.NDArray[Any]] = []
        batches: list[IntArray] = []
        core_masks: list[BoolArray] = []
        targets: list[int] = []
        node_base = 0
        node_offsets = self.arrays["node_offsets"]
        edge_offsets = self.arrays["edge_offsets"]
        for batch_index, component_local in enumerate(selected.tolist()):
            ns, ne = (int(value) for value in node_offsets[component_local : component_local + 2])
            es, ee = (int(value) for value in edge_offsets[component_local : component_local + 2])
            edge_index = self.arrays["edge_index"][:, es:ee].astype(np.int64, copy=True)
            if control == "none":
                edge_index[1] = edge_index[0]
            elif control == "shuffled":
                edge_index[1] = self.arrays[f"shuffled_target_s{seed}"][es:ee]
            nodes.append(self.arrays["node_features"][ns:ne])
            edge_features.append(self.arrays["edge_features"][es:ee])
            edges.append(edge_index + node_base)
            batches.append(np.full(ne - ns, batch_index, dtype=np.int64))
            core_masks.append(self.arrays["core_mask"][ns:ne])
            component = int(self.arrays["component_index"][component_local])
            targets.append(int(label_lookup[component]))
            node_base += ne - ns
        return {
            "component_ids": torch.from_numpy(
                self.arrays["component_index"][selected].astype(np.int64, copy=True)
            ),
            "nodes": torch.from_numpy(np.concatenate(nodes, axis=0)),
            "edges": torch.from_numpy(np.concatenate(edges, axis=1)),
            "edge_features": torch.from_numpy(np.concatenate(edge_features, axis=0)),
            "batch": torch.from_numpy(np.concatenate(batches, axis=0)),
            "core_mask": torch.from_numpy(np.concatenate(core_masks, axis=0)),
            "labels": torch.tensor(targets, dtype=torch.float32),
        }
