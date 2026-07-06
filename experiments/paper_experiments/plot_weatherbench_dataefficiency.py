"""WeatherBench data-efficiency figure: aligned-vs-baseline gain grows as the
training set shrinks, the low-data behavior predicted by the equivariance
prior. Reads the persisted 20-seed sweep and renders in the paper's PRA style.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "exp7_weatherbench_realdata_stress" / "dataefficiency"
OUT = ROOT / "publication_figures"
OUT.mkdir(exist_ok=True)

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
PAPER_POOLED = 5.61  # headline: aligned gain averaged across the 10-80 budget sweep (100-seed)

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


def _ci(x: np.ndarray, n: int = 5000) -> tuple[float, float]:
    rng = np.random.default_rng(20260704)
    x = np.asarray(x, float)
    b = np.array([rng.choice(x, x.size, replace=True).mean() for _ in range(n)])
    return float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def main(output_name: str = "fig-exp7-dataefficiency") -> None:
    df = pd.read_csv(DATA / "datasweep_paired.csv")
    df = df[df.config == 1111].copy()
    df["gain_pct"] = df["gain"] * 100.0
    trains = np.array(sorted(df.train_size.unique()), dtype=float)

    pooled_m, pooled_lo, pooled_hi = [], [], []
    for t in trains:
        g = df[df.train_size == t]["gain_pct"].to_numpy()
        pooled_m.append(g.mean())
        lo, hi = _ci(g)
        pooled_lo.append(lo)
        pooled_hi.append(hi)
    pooled_m = np.array(pooled_m)
    yerr = np.vstack([pooled_m - np.array(pooled_lo), np.array(pooled_hi) - pooled_m])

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

        # paper's current pooled headline
        ax.axhline(PAPER_POOLED, color="0.45", ls=(0, (2.4, 2.0)), lw=1.0, zorder=1)
        ax.text(9.5, PAPER_POOLED - 1.6, "sweep average +5.6%", ha="left", va="top",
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


if __name__ == "__main__":
    main()
