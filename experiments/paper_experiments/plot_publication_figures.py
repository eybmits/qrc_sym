"""Publication-ready plots for the SymQRC paper package.

The script reads only the finalized CSV files in this directory and writes
PDF/PNG figures to ``publication_figures/``. PGF export is attempted as an
optional LaTeX-native output when a local TeX installation is available.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyBboxPatch
from matplotlib.ticker import MaxNLocator
from matplotlib.transforms import blended_transform_factory

import datasets as cross


BASE_FONT_PT = 9

BOXED_PHYSICS_RC = {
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
    "legend.fontsize": 6.8,
    "axes.linewidth": 0.95,
    "lines.linewidth": 1.55,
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

# Geometry + marker style shared verbatim with plot_weatherbench_dataefficiency.py
# (Fig. 5) so the two side-by-side figures scale identically at \columnwidth and
# match in tick, label, and legend sizes. Keep these two in sync.
SHARED_FIGSIZE = (3.5, 1.46)
SHARED_RECT = (0.140, 0.215, 0.835, 0.760)  # [left, bottom, width, height]
SHARED_MARK = dict(ms=4.2, mew=0.7, lw=1.7, elinewidth=0.95, capsize=2.3, capthick=0.95)

mpl.rcParams.update(
    {
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "font.family": "serif",
        "font.serif": ["Computer Modern Roman", "DejaVu Serif", "Times New Roman"],
        "mathtext.fontset": "cm",
        "font.size": BASE_FONT_PT,
        "axes.titlesize": BASE_FONT_PT,
        "axes.labelsize": BASE_FONT_PT,
        "xtick.labelsize": BASE_FONT_PT - 1,
        "ytick.labelsize": BASE_FONT_PT - 1,
        "legend.fontsize": BASE_FONT_PT - 1,
        "figure.titlesize": BASE_FONT_PT + 1,
        "axes.linewidth": 0.5,
        "xtick.major.width": 0.5,
        "ytick.major.width": 0.5,
        "xtick.major.size": 3,
        "ytick.major.size": 3,
        "lines.linewidth": 0.9,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
    }
)


ROOT = Path(__file__).resolve().parent
EXP1_MINIMAL = ROOT / "exp1_minimal_orbit_full_61"
EXP6 = ROOT / "exp6_measurement_budget_control"
OUT_DIR = ROOT / "publication_figures"
OUT_DIR.mkdir(exist_ok=True)


def panel_label(
    ax: plt.Axes,
    label: str,
    *,
    x: float = -0.120,
    y: float = 1.030,
    fontsize: float = 16.0,
    ha: str = "left",
    va: str = "bottom",
) -> None:
    clean = label.strip().lower()
    if not (clean.startswith("(") and clean.endswith(")")):
        clean = f"({clean})"
    ax.text(
        x,
        y,
        clean,
        transform=ax.transAxes,
        ha=ha,
        va=va,
        fontsize=fontsize,
        fontweight="normal",
        color="#000000",
        clip_on=False,
    )


def _boxed_axes(ax: plt.Axes, *, grid: bool = True, minor_x: bool = False, minor_y: bool = False) -> None:
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("0.15")
        spine.set_linewidth(float(mpl.rcParams.get("axes.linewidth", 0.95)))
    ax.tick_params(axis="both", which="both", top=True, right=True)
    if grid:
        ax.grid(which="major", axis="both", color="0.83", linestyle="--", linewidth=0.65, alpha=0.80)
        if minor_x or minor_y:
            axis = "both" if minor_x and minor_y else "x" if minor_x else "y"
            ax.grid(which="minor", axis=axis, color="0.90", linestyle="--", linewidth=0.45, alpha=0.75)
    ax.set_axisbelow(True)


def _save_all(fig: plt.Figure, name: str, *, tight: bool = True, pad: float = 0.025) -> None:
    bbox = "tight" if tight else None
    for ext in ("pdf", "png"):
        fig.savefig(
            OUT_DIR / f"{name}.{ext}",
            facecolor="white",
            edgecolor="none",
            bbox_inches=bbox,
            pad_inches=pad,
            dpi=700 if ext == "png" else None,
        )
    try:
        pgf_path = OUT_DIR / f"{name}.pgf"
        fig.savefig(pgf_path, facecolor="white", edgecolor="none", bbox_inches=bbox, pad_inches=pad)
        pgf_path.write_text("\n".join(line.rstrip() for line in pgf_path.read_text().splitlines()) + "\n")
    except Exception as exc:
        print(f"  (PGF skipped for {name}: {exc})")


def _matrix_column_label(dataset_key: str) -> str:
    display, k, _ = cross.DATASETS[dataset_key]
    short = {"Advection": "Adv", "Lorenz-96": "L96", "Kuramoto-Sivashinsky": "KS"}.get(display, display)
    return f"{short}\n{k}"


def _short_realistic_label(dataset_key: str) -> str:
    display, k, _ = cross.DATASETS[dataset_key]
    prefix = {
        "Lorenz-96": "L96",
        "Advection": "Adv",
        "Kuramoto-Sivashinsky": "KS",
    }.get(display, display)
    return f"{prefix} K={k}"


def plot_exp1_aligned_composite(
    representative_k: int = 12,
    output_suffix: str = "",
    representative_datasets: list[str] | None = None,
    exp_dir: Path | None = None,
    overview_order: list[str] | None = None,
    overview_xlim: tuple[float, float] = (-14.0, 105.0),
    overview_xticks: list[float] | None = None,
    output_name: str | None = None,
    fixed_panel_limits: bool = True,
) -> None:
    """Exp. 1 composite: three EHOR panels plus a 12-setting overview panel."""

    source_dir = EXP1_MINIMAL if exp_dir is None else exp_dir
    factorial = pd.read_csv(source_dir / "exp1_factorial_table.csv").copy()
    trials = pd.read_csv(source_dir / "exp1_trials.csv").copy()
    stats = pd.read_csv(source_dir / "exp1_paired_statistics.csv").copy()
    factorial["EHOR_norm"] = factorial["EHOR"].astype(int).astype(str).str.zfill(4)
    factorial["gain_pct"] = factorial["gain_vs_baseline"].fillna(0.0).astype(float) * 100.0
    trials["config_norm"] = trials["config_id"].astype(int).astype(str).str.zfill(4)
    stats["ehor"] = stats["config_id"].astype(int).astype(str).str.zfill(4)

    if representative_datasets is None:
        if representative_k not in {6, 8, 10, 12}:
            raise ValueError(f"unsupported representative_k={representative_k}")
        representative_datasets = [
            f"Lorenz96_K{representative_k}",
            f"Advection_K{representative_k}",
            f"KuramotoSivashinsky_K{representative_k}",
        ]
    if len(representative_datasets) != 3:
        raise ValueError("representative_datasets must contain exactly three dataset keys")
    config_order = [
        "0000", "1000", "0100", "0010", "0001",
        "1100", "1010", "1001", "0110", "0101", "0011",
        "1110", "1101", "1011", "0111", "1111",
    ]
    k6_colors = {
        "baseline": "#8A8F96",
        "positive": "#5DCAA5",
        "negative": "#E24B4A",
        "full": "#085041",
    }

    def mix_hex_color(start: str, end: str, weight: float) -> tuple[float, float, float]:
        weight = float(np.clip(weight, 0.0, 1.0))
        start_rgb = np.array(mpl.colors.to_rgb(start))
        end_rgb = np.array(mpl.colors.to_rgb(end))
        return tuple(start_rgb * (1.0 - weight) + end_rgb * weight)

    if overview_order is None:
        overview_order = [
            "Lorenz96_K6", "Lorenz96_K8", "Lorenz96_K10", "Lorenz96_K12",
            "Advection_K6", "Advection_K8", "Advection_K10", "Advection_K12",
            "KuramotoSivashinsky_K6", "KuramotoSivashinsky_K8",
            "KuramotoSivashinsky_K10", "KuramotoSivashinsky_K12",
        ]
    overview_order = [key for key in overview_order if key in set(stats["dataset_key"])]
    if not overview_order:
        raise ValueError(f"no overview datasets found in {source_dir}")
    overview_configs = [("1000", "E"), ("0100", "H"), ("0010", "O"), ("0001", "R"), ("1111", "E+H+O+R")]
    overview_colors = {"E": "#3B6EA8", "H": "#D98C18", "O": "#1D9E75", "R": "#D94B4B", "E+H+O+R": "#183A5A"}

    rc = BOXED_PHYSICS_RC | {
        "figure.dpi": 350,
        "savefig.dpi": 700,
        "font.size": 8.8,
        "axes.labelsize": 9.2,
        "xtick.labelsize": 7.6,
        "ytick.labelsize": 7.6,
        "legend.fontsize": 6.2,
        "axes.linewidth": 0.95,
        "xtick.major.width": 0.95,
        "ytick.major.width": 0.95,
        "xtick.major.size": 3.3,
        "ytick.major.size": 3.3,
        "lines.linewidth": 1.55,
        "savefig.bbox": None,
        "savefig.pad_inches": 0.0,
    }

    def draw_k6_bars(ax: plt.Axes, dataset_key: str) -> None:
        sub = factorial[factorial["dataset_key"] == dataset_key].set_index("EHOR_norm").reindex(config_order)
        if sub["gain_pct"].isna().any():
            raise ValueError(f"missing Exp. 1 gain rows for {dataset_key}")
        rng = np.random.default_rng(20260703)
        active_groups = [("0", 0), ("1", 1), ("2", 2), ("3", 3), ("4", 4)]
        selected_configs: list[str] = []
        selected_labels: list[str] = []
        best_gains: list[float] = []
        for label, active_count in active_groups:
            candidates = [config for config in config_order if config.count("1") == active_count]
            gains_for_group = sub.loc[candidates, "gain_pct"].astype(float)
            selected_configs.append(str(gains_for_group.idxmax()))
            selected_labels.append(label)
            best_gains.append(float(gains_for_group.max()))
            # All configurations at this level, faint, behind the summary line.
            values = gains_for_group.to_numpy(dtype=float)
            jitter = rng.uniform(-0.14, 0.14, size=values.size) if values.size > 1 else np.zeros(values.size)
            dot_colors = [k6_colors["positive"] if v >= 0 else k6_colors["negative"] for v in values]
            ax.scatter(active_count + jitter, values, s=8.5, c=dot_colors, alpha=0.50, edgecolors="none", zorder=3)
        x = np.arange(len(selected_configs), dtype=float)
        gains = np.asarray(best_gains, dtype=float)
        ax.plot(x, gains, color=k6_colors["full"], lw=1.65, solid_capstyle="round", zorder=4)
        ax.scatter(x, gains, s=27.0, color=k6_colors["full"], edgecolors="white", linewidths=0.6, zorder=5)
        _boxed_axes(ax, grid=True, minor_x=False)
        ax.tick_params(axis="y", pad=0.8)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4, prune="upper"))
        all_gains = sub["gain_pct"].astype(float).to_numpy()
        ymin = float(np.nanmin(all_gains))
        ymax = float(np.nanmax(all_gains))
        yrange = max(1.0, ymax - ymin)
        lower = 0.0 if ymin >= 0.0 else ymin - max(0.28, 0.045 * yrange)
        # extra top headroom so the "+N" endpoint label sits clear above the line
        upper = ymax + max(4.2, 0.150 * max(1.0, abs(ymax)), 0.240 * yrange)
        if fixed_panel_limits and dataset_key == "Advection_K8":
            upper = max(upper, 111.0)
        if fixed_panel_limits and dataset_key == "Lorenz96_K10":
            upper = max(upper, 22.0)
        if fixed_panel_limits and dataset_key == "KuramotoSivashinsky_K8":
            upper = max(upper, 18.8)
        ax.set_ylim(lower, upper)
        if fixed_panel_limits and dataset_key == "Lorenz96_K10":
            ax.set_yticks([0, 8, 16])
        if fixed_panel_limits and dataset_key == "Advection_K8":
            ax.set_yticks([0, 30, 60, 90])
        if fixed_panel_limits and dataset_key == "KuramotoSivashinsky_K8":
            ax.set_yticks([0, 6, 12, 18])
        ax.set_xlim(-0.55, len(selected_configs) - 0.45)
        ax.set_xticks(x)
        ax.set_xticklabels(selected_labels, fontweight="normal")
        ax.tick_params(axis="x", length=0, pad=2.0)
        # same size as the "baseline"/"full sym." tick labels in the lower panels
        ax.set_xlabel("aligned stages", fontsize=7.4, labelpad=1.6)
        full_idx = selected_configs.index("1111")
        full_val = float(gains[full_idx])
        ax.text(
            0.035,
            0.930,
            _short_realistic_label(dataset_key),
            transform=ax.transAxes,
            ha="left",
            va="top",
            fontsize=6.6,
            color="0.12",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.74, pad=0.55),
            zorder=8,
        )
        # endpoint label lifted a few points above the final marker so it never
        # sits on the tracking line
        ax.annotate(
            f"{full_val:+.0f}",
            xy=(full_idx, full_val),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8.4,
            color=k6_colors["full"],
            fontweight="bold",
            clip_on=False,
            zorder=8,
        )

    def draw_k6_distribution(ax: plt.Axes, dataset_key: str) -> None:
        rng = np.random.default_rng(20260515)
        baseline = (
            trials[(trials["dataset_key"] == dataset_key) & (trials["config_norm"] == "0000")]
            [["train_size", "seed", "nrmse"]]
            .rename(columns={"nrmse": "baseline_nrmse"})
        )
        full = (
            trials[(trials["dataset_key"] == dataset_key) & (trials["config_norm"] == "1111")]
            [["train_size", "seed", "nrmse"]]
            .rename(columns={"nrmse": "full_nrmse"})
        )
        paired = baseline.merge(full, on=["train_size", "seed"], how="inner", validate="one_to_one")
        if paired.empty:
            raise ValueError(f"missing paired Exp. 1 trial rows for {dataset_key}")

        base_values = paired["baseline_nrmse"].to_numpy(dtype=float)
        full_values = paired["full_nrmse"].to_numpy(dtype=float)
        jitter = rng.uniform(-0.17, 0.17, size=paired.shape[0])
        x_base = jitter
        x_full = 1.0 + jitter
        paired_gain = (base_values - full_values) / np.maximum(np.abs(base_values), 1e-12)
        base_med = float(np.nanmedian(base_values))
        full_med = float(np.nanmedian(full_values))
        for xpos, values, color in [
            (x_base, base_values, k6_colors["negative"]),
            (x_full, full_values, k6_colors["full"]),
        ]:
            ax.scatter(
                xpos,
                values,
                s=12.2,
                color=color,
                alpha=0.88,
                edgecolors="white",
                linewidths=0.30,
                zorder=3,
            )
        ax.scatter([0.0], [base_med], marker="_", s=170, color="#000000", linewidth=1.55, zorder=4)
        ax.scatter([1.0], [full_med], marker="_", s=170, color="#000000", linewidth=1.55, zorder=4)

        full_stats = stats[(stats["dataset_key"] == dataset_key) & (stats["ehor"] == "1111")]
        if not full_stats.empty:
            row = full_stats.iloc[0]
            rel_gain = 100.0 * float(row["relative_gain"])
            q_value = float(row["q_value"]) if "q_value" in row and pd.notna(row["q_value"]) else np.nan
            if np.isfinite(q_value):
                if q_value < 1e-8:
                    q_text = r"$q<10^{-8}$"
                elif q_value < 1e-3:
                    mantissa, exponent = f"{q_value:.1e}".split("e")
                    q_text = rf"$q={float(mantissa):.1f}\times10^{{{int(exponent)}}}$"
                else:
                    q_text = rf"$q={q_value:.3f}$"
                annotation = f"paired {rel_gain:+.0f}%\n{q_text}"
            else:
                annotation = f"paired {rel_gain:+.0f}%"
            ax.text(
                0.975,
                0.945,
                annotation,
                transform=ax.transAxes,
                ha="right",
                va="top",
                fontsize=5.9,
                color=k6_colors["full"],
                fontweight="normal",
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.78, pad=0.65),
                zorder=8,
            )
        all_values = np.concatenate([base_values, full_values])
        ymin = float(np.nanmin(all_values))
        ymax = float(np.nanmax(all_values))
        yrange = max(1e-9, ymax - ymin)
        pad = max(0.001, 0.12 * yrange)
        if ymax < 0.05:
            pad = max(0.0006, 0.18 * yrange)
        lower = ymin - pad
        if ymin <= pad:
            lower = -max(0.0008, 0.05 * yrange)
        else:
            lower = max(0.0, lower)
        ax.set_ylim(lower, ymax + pad)
        if lower < 0.0 and ymax > 0.06:
            ax.set_yticks([0.0, 0.025, 0.050, 0.075])
        else:
            ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["baseline", "full sym."], fontsize=7.4, fontweight="normal")
        ax.set_xlim(-0.45, 1.45)
        _boxed_axes(ax, grid=True, minor_x=False)
        ax.tick_params(axis="y", pad=0.8)

    def draw_overview(ax: plt.Axes) -> None:
        y = np.arange(len(overview_order), dtype=float)
        bar_height = 0.168 if len(overview_order) <= 7 else 0.132
        offsets = (np.arange(len(overview_configs)) - (len(overview_configs) - 1) / 2.0) * bar_height
        for conf_idx, (ehor, label) in enumerate(overview_configs):
            gains, lows, highs = [], [], []
            for dataset_key in overview_order:
                match = stats[(stats["dataset_key"] == dataset_key) & (stats["ehor"] == ehor)]
                if match.empty:
                    raise ValueError(f"missing Exp. 1 statistics for {dataset_key} {ehor}")
                row = match.iloc[0]
                gains.append(100.0 * float(row["relative_gain"]))
                lows.append(100.0 * float(row["relative_ci95_low"]))
                highs.append(100.0 * float(row["relative_ci95_high"]))
            gains_arr = np.asarray(gains, dtype=float)
            xerr = np.vstack([gains_arr - np.asarray(lows), np.asarray(highs) - gains_arr])
            ax.barh(
                y + offsets[conf_idx],
                gains_arr,
                height=bar_height * 0.88,
                color=overview_colors[label],
                edgecolor="0.10",
                linewidth=0.26,
                label=label,
                zorder=3,
            )
            ax.errorbar(
                gains_arr,
                y + offsets[conf_idx],
                xerr=xerr,
                fmt="none",
                ecolor="0.12",
                elinewidth=0.48,
                capsize=0.96,
                capthick=0.48,
                alpha=0.72,
                zorder=4,
            )
        ax.axvline(0, color="0.10", linewidth=1.02, zorder=2)
        ax.set_xlim(*overview_xlim)
        ax.set_ylim(-0.65, len(overview_order) - 0.35)
        ax.invert_yaxis()
        ax.set_xticks([0, 50, 100] if overview_xticks is None else overview_xticks)
        ax.set_yticks(y)
        ax.set_yticklabels([_matrix_column_label(key) for key in overview_order])
        ax.set_xlabel("gain vs baseline (%)", fontweight="normal", labelpad=1.3)
        minor_min = np.ceil(overview_xlim[0] / 25.0) * 25.0
        minor_max = np.floor(overview_xlim[1] / 25.0) * 25.0
        ax.set_xticks(np.arange(minor_min, minor_max + 0.1, 25.0), minor=True)
        _boxed_axes(ax, grid=True, minor_x=True)
        ax.tick_params(axis="x", pad=1.0, labelsize=7.6)
        ax.tick_params(axis="y", pad=1.0, labelsize=7.6)
        legend = ax.legend(
            loc="lower left",
            bbox_to_anchor=(0.012, 0.014),
            ncol=2,
            frameon=True,
            fancybox=False,
            framealpha=0.92,
            facecolor="white",
            edgecolor="0.70",
            handlelength=0.70,
            handletextpad=0.38,
            columnspacing=0.72,
            labelspacing=0.13,
            borderaxespad=0.0,
            borderpad=0.22,
            fontsize=6.10,
        )
        legend.get_frame().set_linewidth(0.58)

    def draw_config_dotplot(ax: plt.Axes) -> None:
        """All 16 E/H/O/R configurations ranked by mean gain across the
        overview settings: faint per-setting dots, mean marker with capped
        95% CI, colored by activation level."""
        rng = np.random.default_rng(20260703)
        shades = {0: "#E24B4A", 1: "#BFE9DA", 2: "#8FD8BE", 3: "#4DBD96", 4: "#085041"}
        rows: list[tuple[str, np.ndarray]] = []
        for config in config_order:
            values = (
                100.0
                * stats[(stats["ehor"] == config) & (stats["dataset_key"].isin(overview_order))]["relative_gain"].astype(float).to_numpy()
            )
            if values.size == 0:
                if config != "0000":
                    raise ValueError(f"missing per-setting gains for {config}")
                values = np.zeros(1)  # the baseline's gain vs itself
            rows.append((config, values))
        rows.sort(key=lambda item: float(np.mean(item[1])))
        for i, (config, values) in enumerate(rows):
            color = shades[config.count("1")]
            jitter = rng.uniform(-0.17, 0.17, size=values.size)
            ax.scatter(values, i + jitter, s=7.0, color=color, alpha=0.42, edgecolors="none", zorder=3)
            mean = float(np.mean(values))
            ci = 1.96 * float(np.std(values, ddof=1)) / np.sqrt(values.size) if values.size > 1 else 0.0
            ax.errorbar(
                mean,
                i,
                xerr=[[ci], [ci]],
                fmt="o",
                ms=4.4,
                color=color,
                mec="#1D2A35",
                mew=0.55,
                ecolor="0.15",
                elinewidth=0.80,
                capsize=1.9,
                capthick=0.80,
                zorder=5,
            )
        ax.axvline(0, color="0.15", lw=0.95, zorder=2)
        ax.set_ylim(-0.7, len(rows) - 0.3)
        ax.set_yticks(np.arange(len(rows)))
        labels = ax.set_yticklabels([config for config, _ in rows], fontsize=6.9)
        for label, (config, _) in zip(labels, rows, strict=True):
            if config == "1111":
                label.set_fontweight("bold")
                label.set_color("#085041")
            elif config == "0000":
                label.set_color("#B03A33")
        ax.set_xlabel("gain vs 0000 baseline (%)", labelpad=1.5)
        _boxed_axes(ax, grid=True)
        ax.tick_params(axis="y", pad=1.2, length=0)
        ax.tick_params(axis="x", pad=1.2)
        handles = [
            mpl.lines.Line2D([], [], marker="o", ls="none", ms=4.4, mfc=shades[a], mec="#1D2A35", mew=0.5, label=(f"{a} active" if a else "baseline"))
            for a in (4, 3, 2, 1, 0)
        ]
        legend = ax.legend(
            handles=handles,
            loc="lower right",
            frameon=True,
            fancybox=False,
            framealpha=0.94,
            facecolor="white",
            edgecolor="0.70",
            handlelength=0.7,
            handletextpad=0.42,
            labelspacing=0.22,
            borderpad=0.30,
            fontsize=6.1,
        )
        legend.get_frame().set_linewidth(0.58)

    def draw_ehor_lattice(ax: plt.Axes, cax: plt.Axes | None = None) -> None:
        summary_path = source_dir / "minimal_orbit_ehor_summary.csv"
        if summary_path.exists():
            summary = pd.read_csv(summary_path, dtype={"EHOR": str}).copy()
            summary["EHOR_norm"] = summary["EHOR"].astype(str).str.zfill(4)
            gain_by_config = (100.0 * summary.set_index("EHOR_norm")["mean_gain"].astype(float)).to_dict()
        else:
            gain_by_config = (100.0 * stats.groupby("ehor")["relative_gain"].mean()).to_dict()
        missing = [config for config in config_order if config not in gain_by_config]
        if missing:
            raise ValueError(f"missing EHOR lattice gains for {missing}")

        lattice_order = {
            0: ["0000"],
            1: ["1000", "0100", "0010", "0001"],
            2: ["1100", "1010", "1001", "0110", "0101", "0011"],
            3: ["1110", "1101", "1011", "0111"],
            4: ["1111"],
        }
        xy: dict[str, tuple[float, float]] = {}
        for level, configs in lattice_order.items():
            xs = (np.arange(len(configs), dtype=float) - (len(configs) - 1.0) / 2.0) * 0.78
            for x, config in zip(xs, configs, strict=True):
                xy[config] = (float(x + 0.22), float(level))

        def is_parent(parent: str, child: str) -> bool:
            return (
                child.count("1") == parent.count("1") + 1
                and all(int(a) <= int(b) for a, b in zip(parent, child, strict=True))
            )

        cmap = LinearSegmentedColormap.from_list(
            "ehor_lattice_gain",
            [
                (0.00, "#FFFFFF"),
                (0.08, "#E1F7EE"),
                (0.22, "#9FE1CB"),
                (0.55, "#5DCAA5"),
                (1.00, "#085041"),
            ],
            N=256,
        )
        max_gain = max(max(gain_by_config.values()), 1.0)
        norm = mpl.colors.Normalize(vmin=0.0, vmax=max_gain)
        baseline_color = "#DE5B52"
        ax.set_facecolor("white")
        for parent in config_order:
            for child in config_order:
                if not is_parent(parent, child):
                    continue
                x0, y0 = xy[parent]
                x1, y1 = xy[child]
                ax.plot([x0, x1], [y0, y1], color="0.76", linewidth=0.72, alpha=0.82, zorder=0)

        for config in config_order:
            x, y = xy[config]
            gain = float(gain_by_config[config])
            radius = 0.286
            if config == "0000":
                face = baseline_color
            else:
                face = cmap(norm(max(gain, 0.0)))
            edge_color = "#1D2A35"
            edge_width = 0.64
            ax.add_patch(
                Circle(
                    (x, y),
                    radius=radius,
                    facecolor=face,
                    edgecolor=edge_color,
                    linewidth=edge_width,
                    zorder=3,
                )
            )
            ax.text(
                x,
                y,
                config,
                ha="center",
                va="center_baseline",
                fontsize=7.45,
                color="white" if config == "1111" else "#101820",
                fontweight="bold",
                zorder=4,
            )
            ax.text(
                x,
                y - radius - 0.075,
                f"{gain:+.1f}%",
                ha="center",
                va="top",
                fontsize=6.25,
                color="0.23",
                bbox=dict(
                    boxstyle="round,pad=0.065,rounding_size=0.018",
                    facecolor="white",
                    edgecolor="none",
                    alpha=0.92,
                ),
                zorder=4,
            )

        if cax is not None:
            sm = mpl.cm.ScalarMappable(norm=norm, cmap=cmap)
            sm.set_array([])
            cbar = ax.figure.colorbar(sm, cax=cax, orientation="horizontal")
            cbar.ax.set_title("")
            cbar.ax.text(
                0.00,
                1.30,
                "gain (%)",
                transform=cbar.ax.transAxes,
                ha="left",
                va="bottom",
                fontsize=7.25,
                color="0.18",
                clip_on=False,
            )
            cbar.ax.tick_params(labelsize=7.15, width=0.78, length=3.15, pad=1.15)
            cbar.outline.set_linewidth(0.76)
            legend_ticks = [0.0, min(40.0, float(max_gain))]
            cbar.set_ticks(legend_ticks)
            cbar.ax.set_xticklabels([f"{int(t)}" for t in legend_ticks])
            cbar.ax.xaxis.set_ticks_position("bottom")

        for label, y_frac in [
            ("fully aligned", 0.922),
            ("3 active", 0.728),
            ("2 active", 0.535),
            ("1 active", 0.341),
            ("all-untied", 0.148),
        ]:
            ax.text(
                0.006,
                y_frac,
                label,
                transform=ax.transAxes,
                ha="left",
                va="center",
                fontsize=6.55,
                fontstyle="italic",
                color="0.40",
                clip_on=True,
                zorder=6,
            )

        ax.set_xlim(-2.72, 2.72)
        ax.set_ylim(-0.78, 4.38)
        ax.set_aspect("equal", adjustable="box")
        ax.axis("off")

    with plt.rc_context(rc):
        # Natural canvas deliberately smaller than \textwidth so that, when the
        # figure* is scaled up to \textwidth, every font/line/marker lands at the
        # same on-page size as the single-column Figs. 4-5 (which sit near 1:1).
        # Aspect preserved => identical on-page footprint, no page-budget change.
        fig = plt.figure(figsize=(6.76, 2.87), dpi=350, facecolor="white")
        # A dedicated narrow spacer column separates the a/b/c block from panel
        # (d) without widening the gaps within a/b/c; (d) also pulled left off the
        # right edge via a right margin.
        gs = fig.add_gridspec(
            2,
            5,
            width_ratios=[1.08, 1.08, 1.08, 0.15, 2.14],
            height_ratios=[1.0, 1.0],
            left=0.042,
            right=0.965,
            bottom=0.132,
            top=0.915,
            hspace=0.338,
            wspace=0.230,
        )
        for idx, dataset_key in enumerate(representative_datasets):
            ax_bar = fig.add_subplot(gs[0, idx])
            ax_dist = fig.add_subplot(gs[1, idx])
            draw_k6_bars(ax_bar, dataset_key)
            draw_k6_distribution(ax_dist, dataset_key)
            if idx > 0:
                ax_dist.tick_params(axis="y", labelleft=True, labelsize=6.7, pad=0.55)
            panel_label(ax_bar, chr(ord("a") + idx), x=-0.128, y=1.050, fontsize=9.2)
            if idx == 0:
                ax_bar.set_ylabel("Gain vs baseline (%)", labelpad=1.2)
                ax_dist.set_ylabel("NRMSE", labelpad=1.2)

        ax_overview = fig.add_subplot(gs[:, 4])
        draw_config_dotplot(ax_overview)
        panel_label(ax_overview, "d", x=-0.115, y=1.050, fontsize=9.6)

        name = output_name or f"fig-exp1-aligned-composite{output_suffix}"
        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"{name}.{ext}", facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.008, dpi=700 if ext == "png" else None)
        try:
            pgf_path = OUT_DIR / f"{name}.pgf"
            fig.savefig(pgf_path, facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.018)
            pgf_path.write_text("\n".join(line.rstrip() for line in pgf_path.read_text().splitlines()) + "\n")
        except Exception as exc:
            print(f"  (PGF skipped for {name}: {exc})")
        plt.close(fig)
    print(f"wrote {name}")


def plot_exp1_realistic_k_composite() -> None:
    plot_exp1_aligned_composite(
        output_suffix="-realistic-k",
        representative_k=12,
        exp_dir=EXP1_MINIMAL,
        output_name="fig-exp1-realistic-k-composite",
        overview_order=[
            "Lorenz96_K8",
            "Lorenz96_K10",
            "Lorenz96_K12",
            "Advection_K8",
            "Advection_K10",
            "Advection_K12",
            "KuramotoSivashinsky_K8",
            "KuramotoSivashinsky_K10",
            "KuramotoSivashinsky_K12",
        ],
        overview_xlim=(-9.5, 13.5),
        overview_xticks=[-5, 0, 5, 10],
        fixed_panel_limits=False,
    )


def plot_exp6_measurement_budget_control() -> None:
    summary_path = EXP6 / "exp6_train400_summary.csv"
    budget_path = EXP6 / "exp6_budget_curve.csv"
    if not (summary_path.exists() and budget_path.exists()):
        print("skipped fig-exp6-measurement-budget-control (Exp. 6 outputs missing)")
        return

    summary = pd.read_csv(summary_path)
    budget = pd.read_csv(budget_path)
    # Per-seed raw runs (train-400, the budget-curve setting) for the pale cloud.
    trials_path = EXP6 / "exp6_budget_trials.csv"
    seed_pts = None
    if trials_path.exists():
        tr = pd.read_csv(trials_path)
        tr = tr[tr["train_size"] == 400]
        seed_pts = tr.pivot_table(
            index=["dataset_key", "seed", "feature_budget_m"], columns="model", values="nrmse"
        ).reset_index()
        seed_pts["rg"] = 100.0 * (seed_pts["random-m"] - seed_pts["aligned-m"]) / seed_pts["random-m"]
    # Matched to fig-exp7-dataefficiency (Fig. 5) so the two share one style:
    # same axis label/tick/legend point sizes and line weights.
    rc = BOXED_PHYSICS_RC | {
        "font.size": 8.6,
        "axes.labelsize": 9.0,
        "xtick.labelsize": 8.0,
        "ytick.labelsize": 8.0,
        "legend.fontsize": 6.9,
        "lines.linewidth": 1.55,
        # save the full fixed canvas (not a tight crop) so the PDF size matches
        # Fig. 5 exactly and both scale identically at \columnwidth.
        "savefig.bbox": "standard",
    }
    tasks = [
        ("Advection_", "Advection", "#085041", "o"),
        ("KuramotoSivashinsky_", "Kuramoto–Sivashinsky", "#1D9E75", "s"),
        ("Lorenz96_", "Lorenz–96", "#7FD4B4", "D"),
    ]
    budgets = np.asarray(sorted(budget["feature_budget_m"].unique()), dtype=float)
    rng_j = np.random.default_rng(6)
    with plt.rc_context(rc):
        fig = plt.figure(figsize=SHARED_FIGSIZE, facecolor="white")
        ax = fig.add_axes(SHARED_RECT)
        for prefix, label, color, marker in tasks:
            keys = sorted(k for k in budget["dataset_key"].unique() if k.startswith(prefix))
            per_setting = []
            for key in keys:
                sub = budget[budget["dataset_key"] == key].sort_values("feature_budget_m")
                y = 100.0 * sub["relative_gain"].to_numpy(dtype=float)
                per_setting.append(y)
            # faint raw cloud: every individual seed x ring-size run for this task
            if seed_pts is not None:
                sp = seed_pts[seed_pts["dataset_key"].str.startswith(prefix)]
                jit = np.exp(rng_j.uniform(-0.030, 0.030, size=len(sp)))
                ax.scatter(sp["feature_budget_m"].to_numpy(dtype=float) * jit, sp["rg"].to_numpy(),
                           s=3.0, c=color, alpha=0.12, edgecolors="none", zorder=2)
            per_setting_arr = np.vstack(per_setting)
            mean = per_setting_arr.mean(axis=0)
            yerr = np.vstack([mean - per_setting_arr.min(axis=0), per_setting_arr.max(axis=0) - mean])
            ax.errorbar(
                budgets,
                mean,
                yerr=yerr,
                fmt=f"{marker}-",
                color=color,
                mec="white",
                ecolor=color,
                label=label,
                zorder=4,
                **SHARED_MARK,
            )
            # Control check at the full budget: open marker = gain vs the
            # category-scrambled control (nearly identical to vs random).
            scr = 100.0 * summary[summary["dataset_key"].str.startswith(prefix)]["aligned_gain_vs_scrambled"].astype(float).mean()
            ax.scatter([70.0], [scr], marker=marker, facecolors="white", edgecolors=color, s=17.0, linewidths=0.95, zorder=5, clip_on=False)
        ax.axhline(0.0, color="0.15", linewidth=0.80, zorder=1)
        ax.set_xscale("log", base=2)
        ax.set_xlim(3.4, 78.0)
        ax.set_xticks([4, 8, 16, 32, 61])
        ax.set_xticklabels(["4", "8", "16", "32", "61"])
        ax.set_xlabel("measured features per sensor", labelpad=1.6)
        ax.set_ylabel("gain vs control (%)", fontsize=8.0, labelpad=2)
        ax.set_ylim(-6.0, 102.0)
        handles, labels = ax.get_legend_handles_labels()
        handles.append(
            mpl.lines.Line2D([], [], marker="o", ls="none", ms=4.2, mfc="white", mec="0.25", mew=0.9, label="vs scrambled (61)")
        )
        labels.append("vs scrambled (61)")
        legend = ax.legend(
            handles,
            labels,
            loc="upper left",
            frameon=True,
            fancybox=False,
            framealpha=0.94,
            facecolor="white",
            edgecolor="0.7",
            handlelength=1.4,
            handletextpad=0.45,
            labelspacing=0.24,
            borderpad=0.3,
        )
        legend.get_frame().set_linewidth(0.58)
        _boxed_axes(ax, minor_x=False)
        ax.tick_params(axis="both", pad=2)

        _save_all(fig, "fig-exp6-measurement-budget-control", tight=False)
        plt.close(fig)
    print("wrote fig-exp6-measurement-budget-control")


def main() -> None:
    plot_exp1_realistic_k_composite()
    plot_exp6_measurement_budget_control()
    print(f"\nAll publication figures saved to: {OUT_DIR}")


if __name__ == "__main__":
    main()
