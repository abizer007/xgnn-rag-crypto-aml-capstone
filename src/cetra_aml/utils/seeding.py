"""Deterministic CPU seed utilities."""

from __future__ import annotations

import os
import random

import numpy as np


def set_deterministic_seed(seed: int) -> np.random.Generator:
    """Seed Python and NumPy and return an explicit NumPy generator."""
    if seed < 0:
        raise ValueError("seed must be non-negative")
    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)
    np.random.seed(seed)
    return np.random.default_rng(seed)
