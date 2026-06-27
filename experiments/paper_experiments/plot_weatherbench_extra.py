"""Extra WeatherBench real-data stress-test visualization.

This figure is intentionally not synced into the paper. It mirrors the
Fig. 2 visual grammar for the ERA5/WeatherBench2 z500 stress-test artifacts.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from plot_publication_figures import BOXED_PHYSICS_RC, _boxed_axes, panel_label


ROOT = Path(__file__).resolve().parent
EXP7 = ROOT / "exp7_weatherbench_realdata_stress"
OUT_DIR = ROOT / "publication_figures" / "extra"
OUT_DIR.mkdir(parents=True, exist_ok=True)


BASELINE = "#E24B4A"
FULL = "#0F6E56"
FULL_LIGHT = "#5DCAA5"
BLACK = "#111111"
LAT_COLORS = {
    -42.1875: "#6E2C2C",
    -19.6875: "#A05A2C",
    19.6875: "#607D2A",
    42.1875: "#20746B",
    59.0625: "#1D4E89",
}


def _load() -> tuple[pd.DataFrame, pd.DataFrame]:
    summary = pd.read_csv(EXP7 / "summary.csv")
    summary = summary[summary["train_size"].astype(str) != "all"].copy()
    summary["train_size"] = summary["train_size"].astype(int)

    trials = pd.read_csv(EXP7 / "weatherbench_z500_ring_spin61_trials.csv")
    trials["config_norm"] = trials["config"].astype(str).str.zfill(4)
    return summary, trials


def _jitter(n: int, scale: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return rng.uniform(-scale, scale, size=n)


def _draw_gain(ax: plt.Axes, row: pd.Series, *, show_ylabel: bool) -> None:
    gain = float(row["gain_percent"])
    lo = float(row["bootstrap_ci_low_percent"])
    hi = float(row["bootstrap_ci_high_percent"])
    train = int(row["train_size"])

    ax.bar([0, 1], [0.0, gain], color=["#E9EEEE", FULL], width=0.44, zorder=3)
    ax.errorbar(
        [1],
        [gain],
        yerr=[[gain - lo], [hi - gain]],
        fmt="none",
        ecolor=BLACK,
        elinewidth=0.75,
        capsize=2.2,
        capthick=0.75,
        zorder=4,
    )
    ax.text(0.04, 0.90, f"train={train}", transform=ax.transAxes, ha="left", va="top", fontsize=7.4)
    ax.text(
        1,
        gain + 0.32,
        f"+{gain:.2f}",
        ha="center",
        va="bottom",
        fontsize=7.8,
        fontweight="bold",
        color=FULL,
        zorder=5,
    )
    ax.text(
        0.96,
        0.08,
        f"CI [{lo:.2f},{hi:.2f}]",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=5.9,
        color="0.25",
        bbox=dict(facecolor="white", edgecolor="none", alpha=0.80, pad=0.35),
    )
    ax.axhline(0, color=BLACK, linewidth=0.85, zorder=2)
    ax.set_xlim(-0.45, 1.45)
    ax.set_ylim(0, 6.0)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["0000", "1111"])
    ax.set_yticks([0, 3, 6])
    if show_ylabel:
        ax.set_ylabel("Gain vs 0000 (%)", labelpad=1.1)
    else:
        ax.set_ylabel("")
    ax.grid(axis="both", color="#D8D8D8", linestyle="--", linewidth=0.72, alpha=0.75, zorder=0)
    _boxed_axes(ax, grid=False)


def _draw_distribution(
    ax: plt.Axes,
    trials: pd.DataFrame,
    row: pd.Series,
    *,
    show_ylabel: bool,
) -> None:
    train_size = int(row["train_size"])
    sub = trials[trials["train_size"] == train_size].copy()
    baseline = sub[sub["config_norm"] == "0000"]["nrmse"].to_numpy(dtype=float)
    full = sub[sub["config_norm"] == "1111"]["nrmse"].to_numpy(dtype=float)
    if len(baseline) == 0 or len(full) == 0:
        raise ValueError(f"missing WeatherBench paired rows for train={train_size}")

    ax.scatter(
        np.full(len(baseline), 0.0) + _jitter(len(baseline), 0.075, 1100 + train_size),
        baseline,
        s=14,
        color=BASELINE,
        alpha=0.74,
        edgecolor="white",
        linewidth=0.22,
        zorder=3,
    )
    ax.scatter(
        np.full(len(full), 1.0) + _jitter(len(full), 0.075, 2100 + train_size),
        full,
        s=14,
        color=FULL,
        alpha=0.78,
        edgecolor="white",
        linewidth=0.22,
        zorder=3,
    )
    for xpos, vals in [(0, baseline), (1, full)]:
        med = float(np.median(vals))
        ax.scatter([xpos], [med], marker="_", s=210, color=BLACK, linewidth=1.75, zorder=5)

    gain = float(row["gain_percent"])
    wins = int(row["paired_wins"])
    total = int(row["total_pairs"])
    ax.text(
        0.96,
        0.93,
        f"paired +{gain:.2f}%\n{wins}/{total}",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=6.15,
        color=FULL,
        linespacing=0.95,
    )
    ax.set_xlim(-0.45, 1.45)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["0000", "1111"])
    if show_ylabel:
        ax.set_ylabel("NRMSE", labelpad=1.1)
    else:
        ax.set_ylabel("")
    ax.grid(axis="both", color="#D8D8D8", linestyle="--", linewidth=0.72, alpha=0.75, zorder=0)
    _boxed_axes(ax, grid=False)


def main() -> None:
    summary, trials = _load()
    train_sizes = [20, 40, 80]
    summary = summary.set_index("train_size").loc[train_sizes].reset_index()

    rc = BOXED_PHYSICS_RC | {
        "font.size": 8.7,
        "axes.labelsize": 9.1,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.6,
        "legend.fontsize": 6.8,
    }
    with plt.rc_context(rc):
        fig = plt.figure(figsize=(6.70, 3.82), dpi=350, facecolor="white")
        gs = fig.add_gridspec(
            2,
            3,
            left=0.078,
            right=0.990,
            bottom=0.126,
            top=0.875,
            hspace=0.365,
            wspace=0.210,
            height_ratios=[0.95, 1.0],
        )
        axes_top = []
        axes_bottom = []
        for idx, row in summary.iterrows():
            ax_top = fig.add_subplot(gs[0, idx])
            ax_bottom = fig.add_subplot(gs[1, idx], sharey=axes_bottom[0] if axes_bottom else None)
            axes_top.append(ax_top)
            axes_bottom.append(ax_bottom)
            show_ylabel = idx == 0
            panel_label(ax_top, chr(ord("a") + idx), x=-0.135, y=1.055, fontsize=9.6)
            _draw_gain(ax_top, row, show_ylabel=show_ylabel)
            _draw_distribution(ax_bottom, trials, row, show_ylabel=show_ylabel)
            if not show_ylabel:
                ax_top.tick_params(axis="y", labelleft=False)
                ax_bottom.tick_params(axis="y", labelleft=False)

        y_values = trials["nrmse"].to_numpy(dtype=float)
        ymin = float(np.nanmin(y_values))
        ymax = float(np.nanmax(y_values))
        yrange = ymax - ymin
        for ax in axes_bottom:
            ax.set_ylim(ymin - 0.05 * yrange, ymax + 0.065 * yrange)
        axes_bottom[1].set_xlabel("configuration", labelpad=1.0)

        fig.text(
            0.078,
            0.944,
            "WeatherBench2 z500, 24h forecast, K=8 longitude rings",
            ha="left",
            va="top",
            fontsize=9.3,
            fontweight="bold",
            color=BLACK,
        )
        fig.text(
            0.990,
            0.944,
            "5 latitudes x 20 seeds, 61 features/site",
            ha="right",
            va="top",
            fontsize=7.3,
            color="0.28",
        )

        name = "fig-weatherbench-realdata-extra"
        for ext in ("pdf", "png"):
            fig.savefig(
                OUT_DIR / f"{name}.{ext}",
                facecolor="white",
                edgecolor="none",
                bbox_inches="tight",
                pad_inches=0.018,
                dpi=700 if ext == "png" else None,
            )
        plt.close(fig)
    print(f"wrote {OUT_DIR / (name + '.pdf')}")
    print(f"wrote {OUT_DIR / (name + '.png')}")

    with plt.rc_context(rc):
        fig, axes = plt.subplots(1, 3, figsize=(6.70, 2.55), dpi=350, facecolor="white", sharex=True, sharey=True)
        fig.subplots_adjust(left=0.105, right=0.990, bottom=0.180, top=0.830, wspace=0.155)
        latitudes = sorted(trials["actual_lat"].unique().tolist())
        y_positions = {lat: idx for idx, lat in enumerate(latitudes)}
        for idx, (ax, train_size) in enumerate(zip(axes, train_sizes, strict=True)):
            sub = trials[trials["train_size"] == train_size].copy()
            for lat in latitudes:
                lat_sub = sub[sub["actual_lat"] == lat]
                color = LAT_COLORS.get(float(lat), "0.3")
                base_vals = lat_sub[lat_sub["config_norm"] == "0000"]["nrmse"].to_numpy(dtype=float)
                full_vals = lat_sub[lat_sub["config_norm"] == "1111"]["nrmse"].to_numpy(dtype=float)
                y = y_positions[lat]
                jitter_base = _jitter(len(base_vals), 0.055, 5100 + train_size + y)
                jitter_full = _jitter(len(full_vals), 0.055, 6100 + train_size + y)
                ax.scatter(
                    base_vals,
                    np.full(len(base_vals), y - 0.055) + jitter_base,
                    s=11,
                    color=BASELINE,
                    alpha=0.42,
                    edgecolor="none",
                    zorder=2,
                )
                ax.scatter(
                    full_vals,
                    np.full(len(full_vals), y + 0.055) + jitter_full,
                    s=11,
                    color=FULL,
                    alpha=0.48,
                    edgecolor="none",
                    zorder=2,
                )
                base_mean = float(np.mean(base_vals))
                full_mean = float(np.mean(full_vals))
                ax.plot([base_mean, full_mean], [y, y], color=color, linewidth=1.35, alpha=0.95, zorder=3)
                ax.scatter([base_mean], [y], marker="o", s=25, color=BASELINE, edgecolor="white", linewidth=0.35, zorder=4)
                ax.scatter([full_mean], [y], marker="o", s=25, color=FULL, edgecolor="white", linewidth=0.35, zorder=4)
            row = summary[summary["train_size"] == train_size].iloc[0]
            ax.text(
                0.96,
                0.94,
                f"train={train_size}\npaired +{float(row['gain_percent']):.2f}%",
                transform=ax.transAxes,
                ha="right",
                va="top",
                fontsize=7.0,
                color=BLACK,
                linespacing=0.95,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.82, pad=0.35),
            )
            panel_label(ax, chr(ord("a") + idx), x=-0.120, y=1.045, fontsize=9.2)
            ax.grid(axis="both", color="#DADADA", linestyle="--", linewidth=0.70, alpha=0.70, zorder=0)
            ax.set_axisbelow(True)
            _boxed_axes(ax, grid=False)
        axes[0].set_yticks([y_positions[lat] for lat in latitudes])
        axes[0].set_yticklabels([f"{lat:+.1f}" for lat in latitudes])
        axes[0].set_ylabel("latitude ring", labelpad=1.0)
        axes[1].set_xlabel("NRMSE", labelpad=1.0)
        axes[0].set_xlim(0.46, 0.89)
        axes[0].set_xticks([0.5, 0.6, 0.7, 0.8])
        handles = [
            plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=BASELINE, markeredgecolor="white", markersize=5.0, label="0000"),
            plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=FULL, markeredgecolor="white", markersize=5.0, label="1111"),
        ]
        axes[2].legend(
            handles=handles,
            loc="lower left",
            frameon=True,
            fancybox=False,
            framealpha=0.92,
            edgecolor="#BDBDBD",
            borderpad=0.25,
            handletextpad=0.35,
            labelspacing=0.15,
        )
        fig.text(
            0.105,
            0.932,
            "WeatherBench NRMSE stratified by latitude ring",
            ha="left",
            va="top",
            fontsize=9.2,
            fontweight="bold",
            color=BLACK,
        )
        fig.text(
            0.990,
            0.932,
            "points = seeds; lines = latitude means",
            ha="right",
            va="top",
            fontsize=7.2,
            color="0.28",
        )
        name_lat = "fig-weatherbench-realdata-by-lat-extra"
        for ext in ("pdf", "png"):
            fig.savefig(
                OUT_DIR / f"{name_lat}.{ext}",
                facecolor="white",
                edgecolor="none",
                bbox_inches="tight",
                pad_inches=0.018,
                dpi=700 if ext == "png" else None,
            )
        plt.close(fig)
    print(f"wrote {OUT_DIR / (name_lat + '.pdf')}")
    print(f"wrote {OUT_DIR / (name_lat + '.png')}")


if __name__ == "__main__":
    main()
