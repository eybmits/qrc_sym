"""Plot the Lorenz rich covariant versus matched non-covariant control."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D


ROOT = Path(__file__).resolve().parent
CONTROL = ROOT / "lorenz_rich_covariant_control"
OUT_DIR = ROOT / "publication_figures"
CONTROL_PLOTS = CONTROL / "plots"
OUT_DIR.mkdir(exist_ok=True)
CONTROL_PLOTS.mkdir(exist_ok=True)

RC = {
    "font.family": "serif",
    "font.serif": ["Computer Modern Roman", "Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "cm",
    "figure.dpi": 350,
    "savefig.dpi": 700,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "font.size": 8.8,
    "axes.labelsize": 9.2,
    "xtick.labelsize": 8.1,
    "ytick.labelsize": 8.1,
    "legend.fontsize": 7.2,
    "axes.linewidth": 0.95,
    "lines.linewidth": 1.65,
    "xtick.major.width": 0.95,
    "ytick.major.width": 0.95,
    "xtick.minor.width": 0.70,
    "ytick.minor.width": 0.70,
    "xtick.major.size": 3.3,
    "ytick.major.size": 3.3,
    "xtick.minor.size": 2.0,
    "ytick.minor.size": 2.0,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "axes.spines.top": True,
    "axes.spines.right": True,
}

GREEN = "#1D9E75"
DARK_GREEN = "#085041"
RED = "#E24B4A"
GREY = "#444444"
GRID = "#D9D9D9"


def boxed(ax: plt.Axes) -> None:
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("0.15")
        spine.set_linewidth(0.95)
    ax.tick_params(axis="both", which="both", top=True, right=True)
    ax.grid(True, which="major", color=GRID, linestyle="--", linewidth=0.70, alpha=0.85)
    ax.grid(True, which="minor", color="#ECECEC", linestyle=":", linewidth=0.50, alpha=0.70)
    ax.set_axisbelow(True)


def panel_label(ax: plt.Axes, label: str) -> None:
    ax.text(
        -0.145,
        1.035,
        f"({label})",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=10.0,
        fontweight="normal",
        clip_on=False,
    )


def save_all(fig: plt.Figure, name: str) -> None:
    for folder in (OUT_DIR, CONTROL_PLOTS):
        fig.savefig(folder / f"{name}.pdf", bbox_inches="tight", pad_inches=0.012)
        fig.savefig(folder / f"{name}.png", bbox_inches="tight", pad_inches=0.012, dpi=700)
        try:
            fig.savefig(folder / f"{name}.pgf", bbox_inches="tight", pad_inches=0.012)
        except Exception as exc:
            print(f"PGF skipped for {folder / name}: {exc}")


def main() -> None:
    summary = pd.read_csv(CONTROL / "exp4_summary.csv")
    stats = pd.read_csv(CONTROL / "exp4_by_train_statistics.csv")
    summary = summary[summary["train_size"].isin([100, 200, 400])].copy()
    stats = stats[stats["train_size"].isin([100, 200, 400])].sort_values("train_size")

    cov = (
        summary[summary["model"] == "aligned_observable_assignment_qrc"]
        .sort_values("train_size")
        .reset_index(drop=True)
    )
    noncov = (
        summary[summary["model"] == "scrambled_observable_assignment_qrc"]
        .sort_values("train_size")
        .reset_index(drop=True)
    )

    x = cov["train_size"].to_numpy(dtype=float)
    cov_y = cov["mean_nrmse"].to_numpy(dtype=float)
    noncov_y = noncov["mean_nrmse"].to_numpy(dtype=float)

    gains = stats["relative_gain"].to_numpy(dtype=float) * 100.0
    ci_low = stats["relative_ci95_low"].to_numpy(dtype=float) * 100.0
    ci_high = stats["relative_ci95_high"].to_numpy(dtype=float) * 100.0
    yerr = np.vstack([gains - ci_low, ci_high - gains])

    with plt.rc_context(RC):
        fig = plt.figure(figsize=(5.95, 2.15))
        gs = fig.add_gridspec(1, 2, left=0.085, right=0.995, bottom=0.260, top=0.900, wspace=0.360)
        ax0 = fig.add_subplot(gs[0, 0])
        ax1 = fig.add_subplot(gs[0, 1])

        ax0.plot(
            x,
            noncov_y,
            color=RED,
            marker="s",
            markersize=4.2,
            markeredgecolor="white",
            markeredgewidth=0.55,
            label="rich non-covariant",
            zorder=3,
        )
        ax0.plot(
            x,
            cov_y,
            color=GREEN,
            marker="o",
            markersize=4.6,
            markeredgecolor="white",
            markeredgewidth=0.55,
            label="rich covariant",
            zorder=4,
        )
        ax0.set_xlabel("Training samples")
        ax0.set_ylabel("NRMSE")
        ax0.set_xticks([100, 200, 400])
        ax0.set_xlim(78, 422)
        ax0.set_ylim(0.214, 0.282)
        ax0.set_yticks([0.22, 0.24, 0.26, 0.28])
        ax0.minorticks_on()
        boxed(ax0)
        panel_label(ax0, "a")
        ax0.legend(
            loc="upper right",
            frameon=True,
            fancybox=False,
            edgecolor="0.75",
            facecolor="white",
            framealpha=0.92,
            borderpad=0.22,
            handlelength=1.30,
            handletextpad=0.45,
        )

        ax1.axhline(0.0, color="0.15", linewidth=0.95, zorder=1)
        ax1.errorbar(
            x,
            gains,
            yerr=yerr,
            color=DARK_GREEN,
            marker="o",
            markersize=4.8,
            markeredgecolor="white",
            markeredgewidth=0.60,
            capsize=3.0,
            elinewidth=1.05,
            capthick=1.05,
            zorder=4,
        )
        ax1.fill_between(x, ci_low, ci_high, color=GREEN, alpha=0.13, linewidth=0, zorder=2)
        for xi, yi in zip(x, gains):
            ax1.text(xi, yi + 0.72, f"+{yi:.1f}%", ha="center", va="bottom", fontsize=7.5, color=DARK_GREEN)
        ax1.set_xlabel("Training samples")
        ax1.set_ylabel("Covariant gain (\\%)")
        ax1.set_xticks([100, 200, 400])
        ax1.set_xlim(78, 422)
        ax1.set_ylim(11.5, 22.5)
        ax1.set_yticks([12, 16, 20])
        ax1.minorticks_on()
        boxed(ax1)
        panel_label(ax1, "b")

        handles = [
            Line2D([0], [0], color=GREEN, marker="o", markersize=4.6, label="same 61 features"),
            Line2D([0], [0], color=DARK_GREEN, marker="o", markersize=4.6, label="paired 95\\% CI"),
        ]
        ax1.legend(
            handles=handles,
            loc="lower left",
            frameon=True,
            fancybox=False,
            edgecolor="0.75",
            facecolor="white",
            framealpha=0.92,
            borderpad=0.22,
            handlelength=1.30,
            handletextpad=0.45,
        )

        save_all(fig, "fig-lorenz-rich-covariant-control")
        plt.close(fig)


if __name__ == "__main__":
    main()
