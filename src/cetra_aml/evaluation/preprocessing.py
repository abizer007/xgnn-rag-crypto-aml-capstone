"""Train-only numeric preprocessing with explicit leakage safeguards."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

from cetra_aml.data.integrity import stable_sha256

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int64]

PROHIBITED_NAMES = frozenset(
    {
        "fraud",
        "is_fraud",
        "label",
        "target",
        "split",
        "split_id",
        "tx_id",
        "transaction_id",
        "alert_id",
        "source_filename",
    }
)
FUTURE_MARKERS = ("future_", "post_event", "after_investigation", "label_known")


@dataclass(slots=True)
class TrainOnlyPreprocessor:
    """Median-impute and standardize using training observations only."""

    medians: FloatArray | None = None
    means: FloatArray | None = None
    scales: FloatArray | None = None
    keep_mask: NDArray[np.bool_] | None = None
    input_feature_names: tuple[str, ...] = ()
    output_feature_names: tuple[str, ...] = ()
    audit: dict[str, object] | None = None
    fitted_on: str = "UNFITTED"

    def fit(
        self,
        features: FloatArray,
        labels: IntArray,
        feature_names: tuple[str, ...],
        *,
        fitted_on: str,
    ) -> TrainOnlyPreprocessor:
        """Audit and fit state exclusively from a named training partition."""
        if fitted_on != "train":
            raise ValueError("learned preprocessing may be fitted only on the train partition")
        if features.ndim != 2 or features.shape[1] != len(feature_names):
            raise ValueError("feature matrix and feature-name dimensions differ")
        normalized = tuple(name.lower() for name in feature_names)
        prohibited = sorted(name for name in normalized if name in PROHIBITED_NAMES)
        future = sorted(name for name in normalized if any(key in name for key in FUTURE_MARKERS))
        if prohibited:
            raise ValueError(f"prohibited target/split/identifier features: {prohibited}")
        if future:
            raise ValueError(f"future-derived features are prohibited: {future}")
        exact_label_copies = [
            feature_names[index]
            for index in range(features.shape[1])
            if np.all(np.isfinite(features[:, index]))
            and np.array_equal(features[:, index], labels.astype(np.float64))
        ]
        if exact_label_copies:
            raise ValueError(f"exact target copies detected: {exact_label_copies}")
        positive_only: list[str] = []
        for index, name in enumerate(feature_names):
            populated = np.isfinite(features[:, index])
            if (
                populated.any()
                and populated[labels == 0].sum() == 0
                and populated[labels == 1].sum() > 0
            ):
                positive_only.append(name)
        if positive_only:
            raise ValueError(f"features populated only for positive labels: {positive_only}")
        with np.errstate(all="ignore"):
            medians = np.nanmedian(features, axis=0)
        medians = np.where(np.isfinite(medians), medians, 0.0)
        imputed = np.where(np.isfinite(features), features, medians)
        variance = np.var(imputed, axis=0)
        keep = variance > 0.0
        if not keep.any():
            raise ValueError("all selected features are constant on the training partition")
        kept = imputed[:, keep]
        means = kept.mean(axis=0)
        scales = kept.std(axis=0)
        scales[scales == 0.0] = 1.0
        constants = [
            name for name, retained in zip(feature_names, keep, strict=True) if not retained
        ]
        missing = {
            name: int(np.isnan(features[:, index]).sum())
            for index, name in enumerate(feature_names)
            if np.isnan(features[:, index]).any()
        }
        self.medians = medians
        self.means = means
        self.scales = scales
        self.keep_mask = keep
        self.input_feature_names = feature_names
        self.output_feature_names = tuple(
            name for name, retained in zip(feature_names, keep, strict=True) if retained
        )
        self.audit = {
            "target_copy_features": [],
            "constant_features_removed": constants,
            "positive_only_features": [],
            "missing_training_values": missing,
            "categorical_encoding": "NOT_REQUIRED_NUMERIC_PREPARED_VIEW",
            "identifier_columns": "REJECTED_BEFORE_FIT",
            "fitted_partition": "train",
        }
        self.fitted_on = fitted_on
        return self

    def transform(self, features: FloatArray) -> FloatArray:
        """Apply immutable training statistics without observing transform data statistics."""
        if any(value is None for value in (self.medians, self.means, self.scales, self.keep_mask)):
            raise RuntimeError("preprocessor is not fitted")
        medians = self.medians
        means = self.means
        scales = self.scales
        keep = self.keep_mask
        assert medians is not None and means is not None and scales is not None and keep is not None
        if features.ndim != 2 or features.shape[1] != len(medians):
            raise ValueError("transform feature dimension differs from fitted dimension")
        imputed = np.where(np.isfinite(features), features, medians)
        return ((imputed[:, keep] - means) / scales).astype(np.float64, copy=False)

    def manifest(self) -> dict[str, Any]:
        """Return fitted statistics and a stable configuration checksum."""
        if self.medians is None or self.means is None or self.scales is None:
            raise RuntimeError("preprocessor is not fitted")
        record: dict[str, Any] = {
            "schema_version": "1.0.0",
            "fitted_partition": self.fitted_on,
            "input_features": list(self.input_feature_names),
            "output_features": list(self.output_feature_names),
            "medians": self.medians.tolist(),
            "means": self.means.tolist(),
            "scales": self.scales.tolist(),
            "audit": self.audit,
        }
        record["preprocessing_hash"] = stable_sha256(record)
        return record
