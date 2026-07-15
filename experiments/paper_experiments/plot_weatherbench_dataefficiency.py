"""Render the WeatherBench data-efficiency figure and bootstrap summary.

The checked sweep contains 100 reservoir seeds, five latitude rings, and seven
training sizes. Confidence intervals resample complete seed clusters because
the same reservoir seed is reused across latitude rings and training sizes.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from weatherbench_statistics import seed_cluster_bootstrap

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "exp7_weatherbench_realdata_stress" / "dataefficiency"
OUT = ROOT / "publication_figures"
OUT.mkdir(exist_ok=True)
SUMMARY_PATH = DATA / "datasweep_seed_cluster_summary.json"
N_BOOT = 10_000
RNG_SEED = 20260710

RC = {
    "font.family": "serif",
    "font.serif": ["Computer Modern Roman", "Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "cm",
    "font.size": 8.6,
    "axes.labelsize": 9.0,
    "xtick.labelsize": 8.0,
    "ytick.labelsize": 8.0,
    "legend.fontsize": 6.9,
    "axes.linewidth": 0.95,
    "lines.linewidth": 1.55,
    "xtick.major.width": 0.95,
    "ytick.major.width": 0.95,
    "xtick.major.size": 3.3,
    "ytick.major.size": 3.3,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
}

GREEN = "#1D9E75"
DARK = "#0B5340"

# Geometry + marker style shared verbatim with Fig. 4 (exp6) so the two
# side-by-side figures scale identically at \columnwidth and match in tick,
# label, and legend sizes. Fixed axes rect + no tight bbox => identical PDF size.
SHARED_FIGSIZE = (3.5, 1.46)
SHARED_RECT = (0.140, 0.215, 0.835, 0.760)  # [left, bottom, width, height]
MARK = dict(ms=4.2, mew=0.7, lw=1.7, elinewidth=0.95, capsize=2.3, capthick=0.95)


def _boxed(ax: plt.Axes) -> None:
    for s in ax.spines.values():
        s.set_visible(True)
        s.set_color("0.15")
        s.set_linewidth(0.95)
    ax.tick_params(axis="both", which="both", top=True, right=True)
    ax.grid(which="major", axis="both", color="0.83", linestyle="--", linewidth=0.6, alpha=0.8)
    ax.set_axisbelow(True)


def _summary_record(
    frame: pd.DataFrame,
    mean: float,
    low: float,
    high: float,
    per_seed: pd.Series,
) -> dict[str, object]:
    return {
        "train_sizes": [int(value) for value in sorted(frame["train_size"].unique())],
        "paired_rows": int(len(frame)),
        "seed_clusters": int(frame["seed"].nunique()),
        "mean_gain_fraction": mean,
        "ci95_low_fraction": low,
        "ci95_high_fraction": high,
        "mean_gain_percent": 100.0 * mean,
        "ci95_low_percent": 100.0 * low,
        "ci95_high_percent": 100.0 * high,
        "positive_seed_count": int((per_seed > 0.0).sum()),
    }


def main(output_name: str = "fig-exp7-dataefficiency") -> None:
    df = pd.read_csv(DATA / "datasweep_paired.csv", dtype={"config": str})
    df = df[df.config == "1111"].copy()
    df["gain_pct"] = df["gain"] * 100.0
    trains = np.array(sorted(df.train_size.unique()), dtype=float)

    # Each estimand receives the same documented seed independently, so adding
    # another summary cannot change an existing interval by advancing a shared
    # random-number stream.
    full_mean, full_low, full_high, per_seed_full = seed_cluster_bootstrap(
        df, np.random.default_rng(RNG_SEED), n_boot=N_BOOT
    )
    conservative = df[df["train_size"].isin([20, 40, 80])]
    cons_mean, cons_low, cons_high, per_seed_cons = seed_cluster_bootstrap(
        conservative, np.random.default_rng(RNG_SEED), n_boot=N_BOOT
    )

    pooled_m, pooled_lo, pooled_hi = [], [], []
    by_train: list[dict[str, object]] = []
    for t in trains:
        train_frame = df[df.train_size == t]
        mean, low, high, per_seed = seed_cluster_bootstrap(
            train_frame,
            np.random.default_rng(RNG_SEED + 1000 + int(t)),
            n_boot=N_BOOT,
        )
        pooled_m.append(100.0 * mean)
        pooled_lo.append(100.0 * low)
        pooled_hi.append(100.0 * high)
        record = _summary_record(train_frame, mean, low, high, per_seed)
        record["train_size"] = int(t)
        by_train.append(record)
    pooled_m = np.array(pooled_m)
    yerr = np.vstack([pooled_m - np.array(pooled_lo), np.array(pooled_hi) - pooled_m])

    summary = {
        "source_csv": "datasweep_paired.csv",
        "bootstrap": {
            "cluster": "reservoir seed",
            "independent_clusters": 100,
            "n_resamples": N_BOOT,
            "numpy_seed": RNG_SEED,
            "interval": "two-sided percentile 95%",
        },
        "full_sweep": _summary_record(
            df, full_mean, full_low, full_high, per_seed_full
        ),
        "conservative_subset": _summary_record(
            conservative, cons_mean, cons_low, cons_high, per_seed_cons
        ),
        "by_train": by_train,
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")

    with plt.rc_context(RC):
        # Fixed canvas + axes rectangle, shared verbatim with Fig. 4
        # (plot_exp6_measurement_budget_control) so both figures scale
        # identically at \columnwidth: same tick, label, and legend sizes.
        fig = plt.figure(figsize=SHARED_FIGSIZE, dpi=350, facecolor="white")
        ax = fig.add_axes(SHARED_RECT)

        # faint raw cloud: every individual seed x latitude-ring run
        rng_j = np.random.default_rng(7)
        jit = np.exp(rng_j.uniform(-0.032, 0.032, size=len(df)))
        ax.scatter(df.train_size.to_numpy(dtype=float) * jit, df.gain_pct.to_numpy(),
                   s=3.1, c=GREEN, alpha=0.13, edgecolors="none", zorder=2)

        # paper's current pooled headline, computed from the checked CSV
        full_mean_pct = 100.0 * full_mean
        ax.axhline(full_mean_pct, color="0.45", ls=(0, (2.4, 2.0)), lw=1.0, zorder=1)
        ax.text(9.5, full_mean_pct - 1.6, f"sweep average +{full_mean_pct:.1f}%", ha="left", va="top",
                fontsize=6.9, color="black",
                bbox=dict(facecolor="white", edgecolor="none", boxstyle="square,pad=0.2", alpha=0.9))

        # pooled mean with capped 95% CI
        ax.errorbar(trains, pooled_m, yerr=yerr, fmt="o-", color=DARK, mfc=GREEN,
                    mec=DARK, ecolor=DARK, zorder=5, label="pooled over 5 latitudes",
                    **MARK)

        # shade the paper's operating range (train 20-80)
        ax.axvspan(20, 80, color="0.5", alpha=0.05, zorder=0)

        ax.set_xscale("log")
        ax.set_xticks([10, 15, 20, 30, 40, 60, 80])
        ax.set_xticklabels(["10", "15", "20", "30", "40", "60", "80"])
        ax.set_xlim(9.2, 88)
        ax.set_ylim(0, max(pooled_hi) * 1.12)
        ax.set_xlabel("training steps")
        ax.set_ylabel("gain vs baseline (%)", fontsize=8.0, labelpad=2)
        _boxed(ax)
        ax.tick_params(axis="both", pad=2)

        leg = ax.legend(loc="upper right", frameon=True, fancybox=False, framealpha=0.94,
                        facecolor="white", edgecolor="0.7", handlelength=1.4, borderpad=0.3)
        leg.get_frame().set_linewidth(0.58)

        for ext in ("pdf", "png"):
            # No tight bbox: save the full fixed canvas so the PDF size is
            # identical to Fig. 4 and both scale the same at \columnwidth.
            fig.savefig(OUT / f"{output_name}.{ext}", facecolor="white", edgecolor="none",
                        dpi=700 if ext == "png" else None)
        plt.close(fig)
    print(f"wrote {OUT / f'{output_name}.pdf'}")
    print(f"wrote {SUMMARY_PATH}")


if __name__ == "__main__":
    main()
