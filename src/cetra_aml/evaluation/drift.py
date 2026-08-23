"""Train-reference-only drift indicators for deployment-valid MDA-C scoring."""

from __future__ import annotations

from dataclasses import dataclass
from typing import cast

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]


@dataclass(frozen=True, slots=True)
class DriftReference:
    """Per-field train statistics; labels and future values are never consumed."""

    mean: FloatArray
    scale: FloatArray

    @classmethod
    def fit(cls, train_values: FloatArray) -> DriftReference:
        """Fit finite mean/scale statistics on the allowed training matrix only."""
        if train_values.ndim != 2 or not len(train_values):
            raise ValueError("drift reference requires a non-empty matrix")
        mean = np.nanmean(train_values, axis=0)
        scale = np.nanstd(train_values, axis=0)
        mean = np.where(np.isfinite(mean), mean, 0.0)
        scale = np.where(np.isfinite(scale) & (scale > 1e-12), scale, 1.0)
        return cls(mean.astype(np.float64), scale.astype(np.float64))

    def score(self, values: FloatArray) -> FloatArray:
        """Return dimension-normalized root-mean-square standardized distance."""
        if values.ndim != 2 or values.shape[1] != len(self.mean):
            raise ValueError("drift values do not match the fitted feature width")
        imputed = np.where(np.isfinite(values), values, self.mean)
        standardized = (imputed - self.mean) / self.scale
        return cast(
            FloatArray,
            np.sqrt(np.mean(standardized * standardized, axis=1)).astype(np.float64),
        )
