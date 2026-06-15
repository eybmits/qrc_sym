from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd


def _wilcoxon_p(baseline: np.ndarray, model: np.ndarray) -> float:
    try:
        from scipy.stats import wilcoxon

        return float(wilcoxon(baseline, model, zero_method="wilcox", alternative="two-sided").pvalue)
    except Exception:
        return float("nan")


def _bootstrap_ci(values: np.ndarray, seed: int, n_boot: int = 2000) -> tuple[float, float]:
    values = np.asarray(values, dtype=float)
    if len(values) <= 1:
        mean = float(values.mean()) if len(values) else float("nan")
        return mean, mean
    rng = np.random.default_rng(seed)
    boot = np.empty(int(n_boot), dtype=float)
    n = len(values)
    for i in range(int(n_boot)):
        boot[i] = float(values[rng.integers(0, n, n)].mean())
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return float(lo), float(hi)


def paired_stats(
    baseline: Iterable[float],
    model: Iterable[float],
    *,
    seed: int = 20260511,
    n_boot: int = 2000,
) -> dict[str, float | int]:
    """Return paired statistics where positive gain means model < baseline."""
    b = np.asarray(list(baseline), dtype=float)
    m = np.asarray(list(model), dtype=float)
    if b.shape != m.shape:
        raise ValueError(f"baseline/model shape mismatch: {b.shape} vs {m.shape}")
    if len(b) == 0:
        raise ValueError("paired_stats requires at least one pair")
    abs_gain = b - m
    rel_gain = abs_gain / np.maximum(np.abs(b), 1e-12)
    abs_lo, abs_hi = _bootstrap_ci(abs_gain, seed=seed, n_boot=n_boot)
    rel_lo, rel_hi = _bootstrap_ci(rel_gain, seed=seed + 17, n_boot=n_boot)
    abs_std = float(abs_gain.std(ddof=1)) if len(abs_gain) > 1 else 0.0
    rel_std = float(rel_gain.std(ddof=1)) if len(rel_gain) > 1 else 0.0
    abs_se = abs_std / float(np.sqrt(len(abs_gain))) if len(abs_gain) > 1 else 0.0
    rel_se = rel_std / float(np.sqrt(len(rel_gain))) if len(rel_gain) > 1 else 0.0
    dz = float(abs_gain.mean() / (abs_std + 1e-12)) if len(abs_gain) > 1 else float("nan")
    return {
        "n_pairs": int(len(b)),
        "baseline_mean_nrmse": float(b.mean()),
        "model_mean_nrmse": float(m.mean()),
        "baseline_std_nrmse": float(b.std(ddof=1)) if len(b) > 1 else 0.0,
        "model_std_nrmse": float(m.std(ddof=1)) if len(m) > 1 else 0.0,
        "abs_gain": float(abs_gain.mean()),
        "abs_gain_se": abs_se,
        "abs_ci95_low": abs_lo,
        "abs_ci95_high": abs_hi,
        "relative_gain": float(rel_gain.mean()),
        "relative_gain_se": rel_se,
        "relative_ci95_low": rel_lo,
        "relative_ci95_high": rel_hi,
        "win_rate": float(np.mean(m < b)),
        "p_wilcoxon": _wilcoxon_p(b, m),
        "cohen_dz": dz,
    }


def benjamini_hochberg(p_values: Iterable[float]) -> np.ndarray:
    p = np.asarray(list(p_values), dtype=float)
    q = np.full_like(p, np.nan, dtype=float)
    valid = np.isfinite(p)
    if not np.any(valid):
        return q
    pv = p[valid]
    order = np.argsort(pv)
    ranked = pv[order]
    m = float(len(ranked))
    adjusted = ranked * m / np.arange(1, len(ranked) + 1, dtype=float)
    adjusted = np.minimum.accumulate(adjusted[::-1])[::-1]
    adjusted = np.clip(adjusted, 0.0, 1.0)
    out_valid = np.empty_like(pv)
    out_valid[order] = adjusted
    q[valid] = out_valid
    return q


def add_q_values(df: pd.DataFrame, p_col: str = "p_wilcoxon", q_col: str = "q_value") -> pd.DataFrame:
    out = df.copy()
    out[q_col] = benjamini_hochberg(out[p_col].to_numpy()) if len(out) else []
    return out


def add_robust_flag(
    df: pd.DataFrame,
    *,
    ci_col: str = "relative_ci95_low",
    q_col: str = "q_value",
    win_col: str = "win_rate",
    out_col: str = "robust_positive",
) -> pd.DataFrame:
    out = df.copy()
    out[out_col] = (
        (out["relative_gain"] > 0.0)
        & (out[ci_col] > 0.0)
        & (out[q_col] < 0.05)
        & (out[win_col] >= 0.70)
    )
    return out


def format_pct(value: float) -> str:
    return f"{100.0 * float(value):+.2f}%"


def format_float(value: float, digits: int = 4) -> str:
    if not np.isfinite(float(value)):
        return ""
    return f"{float(value):.{digits}f}"
