"""Shared cluster-bootstrap utilities for the WeatherBench experiment."""

from __future__ import annotations

import numpy as np
import pandas as pd


def seed_cluster_bootstrap(
    frame: pd.DataFrame,
    rng: np.random.Generator,
    *,
    n_boot: int = 10_000,
    seed_col: str = "seed",
    value_col: str = "gain",
) -> tuple[float, float, float, pd.Series]:
    """Bootstrap a mean by resampling complete reservoir-seed clusters.

    Every seed must contribute the same number of rows. This is the design used
    by the WeatherBench sweep, where each seed is evaluated on the same
    latitude rings and training sizes. The returned point estimate is the
    pooled mean, followed by the percentile interval and the per-seed means.
    """

    if frame.empty:
        raise ValueError("cannot bootstrap an empty frame")
    missing = {seed_col, value_col}.difference(frame.columns)
    if missing:
        raise KeyError(f"missing bootstrap columns: {sorted(missing)}")
    if int(n_boot) <= 0:
        raise ValueError("n_boot must be positive")

    cluster_sizes = frame.groupby(seed_col, sort=True).size()
    if cluster_sizes.nunique() != 1:
        raise ValueError(
            "seed-cluster bootstrap requires a balanced design; "
            f"observed cluster sizes {sorted(cluster_sizes.unique().tolist())}"
        )

    per_seed = frame.groupby(seed_col, sort=True)[value_col].mean()
    values = per_seed.to_numpy(dtype=float)
    indices = rng.integers(0, len(values), size=(int(n_boot), len(values)))
    bootstrap_means = values[indices].mean(axis=1)
    low, high = np.percentile(bootstrap_means, [2.5, 97.5])
    return (
        float(frame[value_col].mean()),
        float(low),
        float(high),
        per_seed,
    )
