"""Publication-ready plots for the final SymQRC reviewer experiment package.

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
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch


COLUMN_WIDTH_IN = 7.0
FULLWIDTH_IN = 7.0
BASE_FONT_PT = 9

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

HEAT_COLORS = [
    "#791F1F",
    "#A32D2D",
    "#E24B4A",
    "#F09595",
    "#F7C1C1",
    "#FCEBEB",
    "#E1F5EE",
    "#9FE1CB",
    "#5DCAA5",
    "#1D9E75",
    "#0F6E56",
    "#085041",
]
HEAT_POSITIONS = np.array([-1.0, -0.5, -0.25, -0.1, -0.025, -0.001, 0.001, 0.025, 0.1, 0.25, 0.5, 1.0])

ROOT = Path(__file__).resolve().parent
EXP1 = ROOT / "exp1_symmetry_placement_factorial"
EXP2 = ROOT / "exp2_low_data_qrc_vs_esn"
EXP3 = ROOT / "exp3_quantum_feature_map_vs_cyclic_rf"
OUT_DIR = ROOT / "publication_figures"
OUT_DIR.mkdir(exist_ok=True)


def make_heatmap_cmap() -> LinearSegmentedColormap:
    positions = (HEAT_POSITIONS - HEAT_POSITIONS[0]) / (HEAT_POSITIONS[-1] - HEAT_POSITIONS[0])
    return LinearSegmentedColormap.from_list("symqrc_div", list(zip(positions, HEAT_COLORS)), N=512)


def save_all(fig: plt.Figure, name: str) -> None:
    for old_aux in OUT_DIR.glob(f"{name}-img*.png"):
        old_aux.unlink()
    for ext in ("pdf", "png"):
        fig.savefig(OUT_DIR / f"{name}.{ext}")
    try:
        pgf_path = OUT_DIR / f"{name}.pgf"
        fig.savefig(pgf_path)
        lines = pgf_path.read_text().splitlines()
        pgf_path.write_text("\n".join(line.rstrip() for line in lines) + "\n")
    except Exception as exc:
        print(f"  (PGF skipped for {name}: {exc})")


def plot_full_pipeline_gains() -> None:
    df = pd.read_csv(EXP1 / "exp1_full_symmetry_statistics.csv")
    short = {
        "Lorenz96_K6": "L96 $K=6$",
        "Lorenz96_K8": "L96 $K=8$",
        "Lorenz96_K10": "L96 $K=10$",
        "Lorenz96_K12": "L96 $K=12$",
        "CoupledMapLattice_K6": "CML $K=6$",
        "Advection_K6": "Adv. $K=6$",
        "KuramotoSivashinsky_K8": "KS $K=8$",
    }
    order = [
        "Lorenz96_K6",
        "Lorenz96_K8",
        "Lorenz96_K10",
        "Lorenz96_K12",
        "CoupledMapLattice_K6",
        "Advection_K6",
        "KuramotoSivashinsky_K8",
    ]
    df = df.set_index("dataset_key").loc[order].reset_index()

    gain = df["relative_gain"].to_numpy() * 100.0
    ci_lo = df["relative_ci95_low"].to_numpy() * 100.0
    ci_hi = df["relative_ci95_high"].to_numpy() * 100.0
    labels = [short[k] for k in df["dataset_key"]]

    fig, ax = plt.subplots(figsize=(COLUMN_WIDTH_IN, 2.4))
    y = np.arange(len(df))
    ax.barh(y, gain, height=0.62, color="#1D9E75", edgecolor="#0F6E56", linewidth=0.4, zorder=2)
    ax.errorbar(
        gain,
        y,
        xerr=[gain - ci_lo, ci_hi - gain],
        fmt="none",
        ecolor="#0F6E56",
        elinewidth=0.8,
        capsize=2.0,
        capthick=0.8,
        zorder=3,
    )
    for yi, value in zip(y, gain):
        ax.text(value + 1.2, yi, f"{value:.1f}%", va="center", ha="left", fontsize=BASE_FONT_PT - 1)

    ax.axvline(0, color="black", linewidth=0.5, zorder=1)
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xlabel("Full E/H/O/R gain vs. untied baseline (%)")
    ax.set_xlim(-2, max(85.0, float(max(gain)) * 1.18))
    ax.set_xticks([0, 20, 40, 60, 80])
    ax.grid(axis="x", linestyle=":", linewidth=0.4, color="0.7", zorder=0)
    ax.tick_params(axis="y", length=0, pad=2)
    ax.spines["left"].set_visible(False)
    save_all(fig, "exp1_panel_a_full_pipeline_gains")
    plt.close(fig)
    print("wrote exp1_panel_a_full_pipeline_gains")


def _config_rows(dataset_key: str) -> list[dict[str, object]]:
    stats = pd.read_csv(EXP1 / "exp1_paired_statistics.csv")
    table = pd.read_csv(EXP1 / "exp1_factorial_table.csv")
    stats = stats[stats["dataset_key"] == dataset_key].copy()
    table = table[table["dataset_key"] == dataset_key].copy()
    stats["config_id_norm"] = stats["config_id"].astype(int).astype(str).str.zfill(4)

    rows: list[dict[str, object]] = []
    for _, row in table.sort_values("#").iterrows():
        ehor = f"{int(row['E'])}{int(row['H'])}{int(row['O'])}{int(row['R'])}"
        if ehor == "0000":
            rows.append(
                {
                    "ehor": ehor,
                    "E": 0,
                    "H": 0,
                    "O": 0,
                    "R": 0,
                    "label": "Baseline (all untied)",
                    "gain": 0.0,
                    "ci_lo": 0.0,
                    "ci_hi": 0.0,
                    "robust": False,
                    "baseline": True,
                }
            )
            continue
        match = stats[stats["config_id_norm"] == ehor]
        if match.empty:
            raise ValueError(f"missing paired statistics for {dataset_key} config {ehor}")
        s = match.iloc[0]
        rows.append(
            {
                "ehor": ehor,
                "E": int(row["E"]),
                "H": int(row["H"]),
                "O": int(row["O"]),
                "R": int(row["R"]),
                "label": str(row["configuration"]),
                "gain": float(s["relative_gain"]) * 100.0,
                "ci_lo": float(s["relative_ci95_low"]) * 100.0,
                "ci_hi": float(s["relative_ci95_high"]) * 100.0,
                "robust": bool(s["robust_positive"]),
                "baseline": False,
            }
        )
    return sorted(rows, key=lambda r: float(r["gain"]))


def plot_16_configs(dataset_key: str, out_name: str | None = None) -> None:
    rows = _config_rows(dataset_key)
    n = len(rows)
    fig_height = 0.30 * n + 0.9
    fig = plt.figure(figsize=(COLUMN_WIDTH_IN, fig_height))
    gs = fig.add_gridspec(1, 2, width_ratios=[0.10, 1.0], wspace=0.02)
    ax_dots = fig.add_subplot(gs[0, 0])
    ax_bars = fig.add_subplot(gs[0, 1], sharey=ax_dots)
    y = np.arange(n)

    ax_dots.set_xlim(-0.5, 3.5)
    for ci, col in enumerate(["E", "H", "O", "R"]):
        for yi, row in zip(y, rows):
            active = int(row[col]) == 1
            ax_dots.scatter(
                ci,
                yi,
                s=22 if active else 18,
                c="#534AB7" if active else "white",
                edgecolors="#534AB7" if active else "0.7",
                linewidths=0.7,
                zorder=2,
            )
        ax_dots.text(ci, -0.7, col, ha="center", va="bottom", fontsize=BASE_FONT_PT, fontweight="bold")
    ax_dots.set_ylim(n - 0.5, -1.2)
    ax_dots.set_xticks([])
    ax_dots.set_yticks([])
    for spine in ax_dots.spines.values():
        spine.set_visible(False)

    gains = np.array([float(row["gain"]) for row in rows])
    ci_los = np.array([float(row["ci_lo"]) for row in rows])
    ci_his = np.array([float(row["ci_hi"]) for row in rows])
    x_min = min(float(gains.min()), float(ci_los.min()))
    x_max = max(float(gains.max()), float(ci_his.max()))
    pad = max(1.0, (x_max - x_min) * 0.04)

    for yi, row in zip(y, rows):
        gain = float(row["gain"])
        if row["baseline"]:
            ax_bars.scatter(0, yi, s=18, color="#5F5E5A", zorder=3)
            continue
        color = "#1D9E75" if gain > 0 else "#E24B4A"
        edge = "#0F6E56" if gain > 0 else "#A32D2D"
        ax_bars.barh(yi, gain, height=0.62, color=color, edgecolor=edge, linewidth=0.4, alpha=0.92, zorder=2)
        ax_bars.errorbar(
            gain,
            yi,
            xerr=[[gain - float(row["ci_lo"])], [float(row["ci_hi"]) - gain]],
            fmt="none",
            ecolor=edge,
            elinewidth=0.7,
            capsize=1.8,
            capthick=0.7,
            zorder=3,
        )

    for yi, row in zip(y, rows):
        if row["baseline"]:
            ax_bars.text(x_max + pad, yi, "reference", va="center", ha="left", fontsize=BASE_FONT_PT - 1, style="italic", color="0.4")
        else:
            ax_bars.text(
                x_max + pad,
                yi,
                f"{float(row['gain']):+.1f}%",
                va="center",
                ha="left",
                fontsize=BASE_FONT_PT - 1,
                fontweight="bold" if row["robust"] else "normal",
            )
            if row["robust"]:
                ax_bars.scatter(x_max + pad * 0.4, yi, s=8, color="#0F6E56", zorder=4)

    ax_bars.set_yticks(y)
    ax_bars.set_yticklabels([str(row["label"]) for row in rows])
    ax_bars.tick_params(axis="y", length=0, pad=2)
    ax_bars.axvline(0, color="black", linewidth=0.5, zorder=1)
    ax_bars.set_xlim(x_min - pad, x_max + pad * 7)
    ax_bars.set_xlabel("Relative NRMSE gain vs. 0000 baseline (%)")
    ax_bars.grid(axis="x", linestyle=":", linewidth=0.4, color="0.7", zorder=0)
    ax_bars.spines["left"].set_visible(False)

    pretty = {
        "Advection_K6": "Advection ($K=6$)",
        "Lorenz96_K10": "Lorenz-96 ($K=10$)",
        "CoupledMapLattice_K6": "Coupled Map Lattice ($K=6$)",
    }.get(dataset_key, dataset_key)
    fig.suptitle(f"All 16 E/H/O/R configurations: {pretty}", fontsize=BASE_FONT_PT + 1, y=0.995)
    save_all(fig, out_name or f"exp1_configs_16_{dataset_key.lower()}")
    plt.close(fig)
    print(f"wrote {out_name or f'exp1_configs_16_{dataset_key.lower()}'}")


def _compact_configuration_label(label: str) -> str:
    replacements = {
        "readout shared only": "R only",
        "Hamiltonian tied only": "H only",
        "observable orbits only": "O only",
        "encoding tied only": "E only",
        "Baseline (all untied)": "Baseline",
        "Full symmetry": "Full E+H+O+R",
    }
    return replacements.get(label, label.replace(" + ", "+"))


def _draw_config_ladder_compact(ax_dots: plt.Axes, ax_labels: plt.Axes, ax_bars: plt.Axes, dataset_key: str) -> None:
    rows = _config_rows(dataset_key)
    y = np.arange(len(rows))
    ax_dots.set_xlim(-0.5, 3.5)
    ax_dots.set_ylim(len(rows) - 0.5, -1.25)
    ax_labels.set_xlim(0, 1)
    ax_labels.set_ylim(len(rows) - 0.5, -1.25)
    ax_bars.set_ylim(len(rows) - 0.5, -1.25)

    for ci, col in enumerate(["E", "H", "O", "R"]):
        ax_dots.text(ci, -0.70, col, ha="center", va="bottom", fontsize=BASE_FONT_PT - 1, fontweight="bold")
        for yi, row in zip(y, rows):
            active = int(row[col]) == 1
            ax_dots.scatter(
                ci,
                yi,
                s=17 if active else 14,
                c="#534AB7" if active else "white",
                edgecolors="#534AB7" if active else "0.72",
                linewidths=0.6,
                zorder=3,
            )

    ax_labels.text(0.0, -0.70, "Configuration", ha="left", va="bottom", fontsize=BASE_FONT_PT - 1, fontweight="bold")
    for yi, row in zip(y, rows):
        label = _compact_configuration_label(str(row["label"]))
        weight = "bold" if row["baseline"] or label.startswith("Full") else "normal"
        ax_labels.text(0.0, yi, label, ha="left", va="center", fontsize=BASE_FONT_PT - 2, fontweight=weight, color="0.18")

    for yi, row in zip(y, rows):
        gain = float(row["gain"])
        if row["baseline"]:
            ax_bars.scatter(0, yi, s=12, color="#3A3A36", zorder=4)
            ax_bars.text(88, yi, "ref.", ha="right", va="center", fontsize=BASE_FONT_PT - 2, style="italic", color="0.35")
            continue
        color = "#1D9E75" if gain > 0 else "#E24B4A"
        edge = "#0F6E56" if gain > 0 else "#A32D2D"
        ax_bars.barh(yi, gain, height=0.56, color=color, edgecolor=edge, linewidth=0.35, alpha=0.92, zorder=2)
        ax_bars.errorbar(
            gain,
            yi,
            xerr=[[gain - float(row["ci_lo"])], [float(row["ci_hi"]) - gain]],
            fmt="none",
            ecolor=edge,
            elinewidth=0.65,
            capsize=1.6,
            capthick=0.65,
            zorder=3,
        )
        ax_bars.text(88, yi, f"{gain:+.1f}%", ha="right", va="center", fontsize=BASE_FONT_PT - 2, fontweight="bold" if row["robust"] else "normal")
        if row["robust"]:
            ax_bars.scatter(91.2, yi, s=7, color="#0F6E56", clip_on=False, zorder=4)

    for ax in (ax_dots, ax_labels):
        ax.set_axis_off()
    ax_bars.axvline(0, color="black", linewidth=0.45, zorder=1)
    ax_bars.set_xlim(-10, 92)
    ax_bars.set_xticks([-10, 0, 20, 40, 60, 80])
    ax_bars.set_xticklabels(["-10%", "0%", "20%", "40%", "60%", "80%"])
    ax_bars.set_yticks([])
    ax_bars.set_xlabel("Relative NRMSE gain vs. 0000 baseline", labelpad=2)
    ax_bars.grid(axis="x", linestyle=":", linewidth=0.4, color="0.75", zorder=0)
    ax_bars.spines["left"].set_visible(False)


def _draw_config_ladder_landscape(ax: plt.Axes, dataset_key: str) -> None:
    rows = _config_rows(dataset_key)
    y = np.arange(len(rows))
    dot_x = {"E": -66.0, "H": -62.0, "O": -58.0, "R": -54.0}
    label_x = -47.0
    gain_x = 98.0
    robust_x = 103.0

    ax.set_xlim(-70, 106)
    ax.set_ylim(len(rows) - 0.5, -1.45)

    for col, xpos in dot_x.items():
        ax.text(
            xpos,
            -0.80,
            col,
            ha="center",
            va="bottom",
            fontsize=BASE_FONT_PT,
            fontweight="bold",
            color="0.20",
            clip_on=False,
        )
        for yi, row in zip(y, rows):
            active = int(row[col]) == 1
            ax.scatter(
                xpos,
                yi,
                s=17 if active else 14,
                c="#534AB7" if active else "white",
                edgecolors="#534AB7" if active else "0.72",
                linewidths=0.6,
                zorder=4,
                clip_on=False,
            )

    ax.text(
        label_x,
        -0.80,
        "Configuration",
        ha="left",
        va="bottom",
        fontsize=BASE_FONT_PT,
        fontweight="bold",
        color="0.20",
        clip_on=False,
    )
    ax.text(
        gain_x,
        -0.80,
        "gain",
        ha="right",
        va="bottom",
        fontsize=BASE_FONT_PT,
        fontweight="bold",
        color="0.20",
        clip_on=False,
    )

    for yi, row in zip(y, rows):
        label = str(row["label"])
        weight = "bold" if row["baseline"] or label == "Full symmetry" else "normal"
        ax.text(label_x, yi, label, ha="left", va="center", fontsize=BASE_FONT_PT - 1, fontweight=weight, color="0.20")

    for yi, row in zip(y, rows):
        gain = float(row["gain"])
        if row["baseline"]:
            ax.scatter(0, yi, s=14, color="#3A3A36", zorder=5)
            ax.text(gain_x, yi, "reference", ha="right", va="center", fontsize=BASE_FONT_PT - 1, style="italic", color="0.30")
            continue
        color = "#1D9E75" if gain > 0 else "#E24B4A"
        edge = "#0F6E56" if gain > 0 else "#A32D2D"
        ax.barh(yi, gain, height=0.58, color=color, edgecolor=edge, linewidth=0.35, alpha=0.92, zorder=2)
        ax.errorbar(
            gain,
            yi,
            xerr=[[gain - float(row["ci_lo"])], [float(row["ci_hi"]) - gain]],
            fmt="none",
            ecolor=edge,
            elinewidth=0.70,
            capsize=1.7,
            capthick=0.70,
            zorder=3,
        )
        ax.text(
            gain_x,
            yi,
            f"{gain:+.1f}%",
            ha="right",
            va="center",
            fontsize=BASE_FONT_PT - 1,
            fontweight="bold" if row["robust"] else "normal",
            color="0.18",
        )
        if row["robust"]:
            ax.scatter(robust_x, yi, s=10, color="#0F6E56", zorder=4, clip_on=False)

    ax.axvline(0, color="black", linewidth=0.5, zorder=1)
    ax.set_xticks([-10, 0, 10, 20, 40, 60, 80])
    ax.set_xticklabels(["-10%", "0%", "10%", "20%", "40%", "60%", "80%"])
    ax.set_yticks([])
    ax.set_xlabel("Relative NRMSE gain vs. 0000 baseline", labelpad=2)
    for xpos in [-10, 0, 10, 20, 40, 60, 80]:
        ax.axvline(xpos, linestyle=":", linewidth=0.4, color="0.75", zorder=0)
    for spine in ("left", "right", "top"):
        ax.spines[spine].set_visible(False)
    ax.tick_params(axis="x", length=3, width=0.5, pad=2)


def _draw_full_pipeline_overview(ax: plt.Axes) -> None:
    df = pd.read_csv(EXP1 / "exp1_full_symmetry_statistics.csv")
    short = {
        "Lorenz96_K6": "L96 K=6",
        "Lorenz96_K8": "L96 K=8",
        "Lorenz96_K10": "L96 K=10",
        "Lorenz96_K12": "L96 K=12",
        "CoupledMapLattice_K6": "CML K=6",
        "Advection_K6": "Adv. K=6",
        "KuramotoSivashinsky_K8": "KS K=8",
    }
    order = [
        "Lorenz96_K6",
        "Lorenz96_K8",
        "Lorenz96_K10",
        "Lorenz96_K12",
        "CoupledMapLattice_K6",
        "Advection_K6",
        "KuramotoSivashinsky_K8",
    ]
    df = df.set_index("dataset_key").loc[order].reset_index()
    gain = df["relative_gain"].to_numpy() * 100.0
    ci_lo = df["relative_ci95_low"].to_numpy() * 100.0
    ci_hi = df["relative_ci95_high"].to_numpy() * 100.0
    labels = [short[key] for key in df["dataset_key"]]
    y = np.arange(len(labels))

    ax.barh(y, gain, height=0.58, color="#1D9E75", edgecolor="#0F6E56", linewidth=0.35, zorder=2)
    ax.errorbar(
        gain,
        y,
        xerr=[gain - ci_lo, ci_hi - gain],
        fmt="none",
        ecolor="#0F6E56",
        elinewidth=0.75,
        capsize=1.9,
        capthick=0.75,
        zorder=3,
    )
    for yi, value in zip(y, gain):
        ax.text(value + 1.4, yi, f"{value:.1f}%", ha="left", va="center", fontsize=BASE_FONT_PT - 2, fontweight="bold")
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xlim(0, 90)
    ax.set_xticks([0, 20, 40, 60, 80])
    ax.set_xticklabels(["0%", "20%", "40%", "60%", "80%"])
    ax.set_xlabel("Full E/H/O/R gain")
    ax.set_title("Across dataset/K settings", loc="left", fontsize=BASE_FONT_PT, fontweight="bold")
    ax.grid(axis="x", linestyle=":", linewidth=0.4, color="0.75", zorder=0)
    ax.tick_params(axis="y", length=0, pad=2, labelsize=BASE_FONT_PT - 2)
    ax.spines["left"].set_visible(False)


def _draw_ehor_legend(ax: plt.Axes) -> None:
    ax.set_axis_off()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    items = [
        (0.00, "dot_active", "component active"),
        (0.17, "dot_inactive", "untied"),
        (0.28, "patch_positive", "positive gain"),
        (0.43, "patch_negative", "negative gain"),
        (0.58, "ci", "95% CI"),
        (0.70, "robust", "robust positive (q<0.05, CI>0)"),
    ]
    for x, kind, label in items:
        if kind == "dot_active":
            ax.scatter(x + 0.012, 0.50, s=18, color="#534AB7", transform=ax.transAxes, clip_on=False)
            text_x = x + 0.026
        elif kind == "dot_inactive":
            ax.scatter(x + 0.012, 0.50, s=18, facecolor="white", edgecolor="0.72", linewidth=0.7, transform=ax.transAxes, clip_on=False)
            text_x = x + 0.026
        elif kind == "patch_positive":
            ax.add_patch(
                FancyBboxPatch(
                    (x, 0.37),
                    0.018,
                    0.24,
                    boxstyle="round,pad=0.001,rounding_size=0.004",
                    facecolor="#1D9E75",
                    edgecolor="#0F6E56",
                    linewidth=0.4,
                    transform=ax.transAxes,
                )
            )
            text_x = x + 0.026
        elif kind == "patch_negative":
            ax.add_patch(
                FancyBboxPatch(
                    (x, 0.37),
                    0.018,
                    0.24,
                    boxstyle="round,pad=0.001,rounding_size=0.004",
                    facecolor="#E24B4A",
                    edgecolor="#A32D2D",
                    linewidth=0.4,
                    transform=ax.transAxes,
                )
            )
            text_x = x + 0.026
        elif kind == "ci":
            ax.plot([x, x + 0.030], [0.50, 0.50], color="#0F6E56", linewidth=0.8, transform=ax.transAxes, clip_on=False)
            ax.plot([x, x], [0.43, 0.57], color="#0F6E56", linewidth=0.8, transform=ax.transAxes, clip_on=False)
            ax.plot([x + 0.030, x + 0.030], [0.43, 0.57], color="#0F6E56", linewidth=0.8, transform=ax.transAxes, clip_on=False)
            text_x = x + 0.040
        else:
            ax.scatter(x + 0.012, 0.50, s=18, color="#0F6E56", transform=ax.transAxes, clip_on=False)
            text_x = x + 0.026
        ax.text(text_x, 0.50, label, ha="left", va="center", fontsize=BASE_FONT_PT - 2, color="0.22", transform=ax.transAxes)


def plot_exp1_advection_landscape() -> None:
    fig = plt.figure(figsize=(7.0, 4.92), facecolor="white")
    legend_ax = fig.add_axes([0.04, 0.900, 0.92, 0.075])
    _draw_ehor_legend(legend_ax)

    card_ax = fig.add_axes([0.035, 0.055, 0.93, 0.830])
    card_ax.set_axis_off()
    card_ax.add_patch(
        FancyBboxPatch(
            (0.0, 0.0),
            1.0,
            1.0,
            boxstyle="round,pad=0.010,rounding_size=0.022",
            transform=card_ax.transAxes,
            facecolor="white",
            edgecolor="#D9D9D4",
            linewidth=0.55,
            clip_on=False,
            zorder=0,
        )
    )
    ax = card_ax.inset_axes([0.012, 0.080, 0.976, 0.875])
    _draw_config_ladder_landscape(ax, "Advection_K6")
    save_all(fig, "exp1_advection_ehor_landscape")
    plt.close(fig)
    print("wrote exp1_advection_ehor_landscape")


def _exp2_gain_style(gain_pct: float) -> tuple[str, str]:
    if gain_pct >= 20.0:
        return "#0B5A49", "white"
    if gain_pct > 0.0:
        return "#61C7A5", "0.12"
    if abs(gain_pct) < 0.05:
        return "#F3F1EA", "0.18"
    if gain_pct > -20.0:
        return "#F29499", "0.12"
    return "#8B2523", "white"


def plot_exp2_lowdata_vs_best_esn() -> None:
    df = pd.read_csv(EXP2 / "exp2_best_esn.csv")
    order = [
        "Advection_K6",
        "KuramotoSivashinsky_K8",
        "Lorenz96_K12",
        "Lorenz96_K10",
        "Lorenz96_K6",
        "Lorenz96_K8",
        "CoupledMapLattice_K6",
    ]
    labels = {
        "Advection_K6": "Adv.",
        "KuramotoSivashinsky_K8": "KS",
        "Lorenz96_K12": "L96 K=12",
        "Lorenz96_K10": "L96 K=10",
        "Lorenz96_K6": "L96 K=6",
        "Lorenz96_K8": "L96 K=8",
        "CoupledMapLattice_K6": "CML",
    }
    train_sizes = list(range(10, 101, 10))
    gains = (
        df.pivot(index="dataset_key", columns="train_size", values="relative_gain")
        .reindex(index=order, columns=train_sizes)
        .to_numpy()
        * 100.0
    )

    fig = plt.figure(figsize=(7.0, 2.05), facecolor="white")

    legend_ax = fig.add_axes([0.085, 0.770, 0.83, 0.160])
    legend_ax.set_axis_off()
    legend_ax.set_xlim(0, 1)
    legend_ax.set_ylim(0, 1)
    legend_items = [
        ("QRC strongly better", "#0B5A49"),
        ("QRC slightly better", "#61C7A5"),
        ("approx. equal", "#F3F1EA"),
        ("ESN slightly better", "#F29499"),
        ("ESN strongly better", "#8B2523"),
    ]
    legend_xs = [0.00, 0.190, 0.365, 0.500, 0.690]
    for legend_x, (text, color) in zip(legend_xs, legend_items):
        legend_ax.add_patch(
            FancyBboxPatch(
                (legend_x, 0.39),
                0.016,
                0.27,
                boxstyle="round,pad=0.001,rounding_size=0.004",
                facecolor=color,
                edgecolor="#D9D9D4" if color == "#F3F1EA" else color,
                linewidth=0.35,
                transform=legend_ax.transAxes,
            )
        )
        legend_ax.text(legend_x + 0.021, 0.53, text, ha="left", va="center", fontsize=BASE_FONT_PT - 3, color="0.22", transform=legend_ax.transAxes)

    card_ax = fig.add_axes([0.045, 0.060, 0.91, 0.770])
    card_ax.set_axis_off()
    card_ax.set_xlim(0, 1)
    card_ax.set_ylim(0, 1)

    label_x = 0.045
    grid_x0 = 0.175
    grid_y0 = 0.760
    cell_w = 0.072
    cell_h = 0.080
    gap_x = 0.004
    gap_y = 0.012
    frame_pad = 0.008
    grid_width = len(train_sizes) * cell_w + (len(train_sizes) - 1) * gap_x
    grid_height = len(order) * cell_h + (len(order) - 1) * gap_y
    card_ax.add_patch(
        FancyBboxPatch(
            (grid_x0 - frame_pad, grid_y0 - (len(order) - 1) * (cell_h + gap_y) - frame_pad),
            grid_width + 2 * frame_pad,
            grid_height + 2 * frame_pad,
            boxstyle="round,pad=0.006,rounding_size=0.016",
            transform=card_ax.transAxes,
            facecolor="white",
            edgecolor="#D9D9D4",
            linewidth=0.55,
            clip_on=False,
            zorder=0,
        )
    )
    for col, train in enumerate(train_sizes):
        x = grid_x0 + col * (cell_w + gap_x) + cell_w / 2
        card_ax.text(x, 0.910, f"{train}", ha="center", va="center", fontsize=BASE_FONT_PT - 1, fontweight="bold", color="0.22")

    for row, dataset_key in enumerate(order):
        y = grid_y0 - row * (cell_h + gap_y)
        card_ax.text(label_x, y + cell_h / 2, labels[dataset_key], ha="left", va="center", fontsize=BASE_FONT_PT - 1, fontweight="bold", color="0.04")
        for col, train in enumerate(train_sizes):
            gain_pct = float(gains[row, col])
            color, text_color = _exp2_gain_style(gain_pct)
            x = grid_x0 + col * (cell_w + gap_x)
            card_ax.add_patch(
                FancyBboxPatch(
                    (x, y),
                    cell_w,
                    cell_h,
                    boxstyle="round,pad=0.002,rounding_size=0.006",
                    facecolor=color,
                    edgecolor="white",
                    linewidth=0.45,
                    transform=card_ax.transAxes,
                )
            )
            card_ax.text(
                x + cell_w / 2,
                y + cell_h / 2,
                f"{gain_pct:+.0f}%",
                ha="center",
                va="center",
                fontsize=BASE_FONT_PT - 2,
                fontweight="bold" if abs(gain_pct) >= 20 else "normal",
                color=text_color,
                transform=card_ax.transAxes,
            )

    save_all(fig, "exp2_lowdata_qrc_vs_best_esn_grid")
    plt.close(fig)
    print("wrote exp2_lowdata_qrc_vs_best_esn_grid")


def load_exp3_data() -> dict[str, object]:
    df = pd.read_csv(EXP3 / "exp3_paired_vs_rf.csv")
    horizons = sorted(df["horizon"].unique().tolist())
    trains = sorted(df["train_size"].unique().tolist())
    datasets: dict[str, dict[str, np.ndarray]] = {}
    for dataset_key in df["dataset_key"].unique():
        sub = df[df["dataset_key"] == dataset_key]
        gain = sub.pivot(index="horizon", columns="train_size", values="relative_gain").reindex(index=horizons, columns=trains)
        robust = (
            sub.pivot(index="horizon", columns="train_size", values="robust_positive")
            .reindex(index=horizons, columns=trains)
            .fillna(False)
            .astype(bool)
        )
        datasets[dataset_key] = {"gain": gain.to_numpy(), "robust": robust.to_numpy()}
    return {"horizons": horizons, "trains": trains, "datasets": datasets}


def _draw_heatmap(
    ax: plt.Axes,
    horizons: list[int],
    trains: list[int],
    gain: np.ndarray,
    robust: np.ndarray,
    cmap: LinearSegmentedColormap,
    title: str,
    stats_text: str,
    show_xlabel: bool,
    show_ylabel: bool,
) -> mpl.image.AxesImage:
    grid = gain.T
    mask = robust.T
    im = ax.imshow(grid, aspect="auto", cmap=cmap, vmin=-1, vmax=1, interpolation="nearest", origin="upper")
    rr, cc = np.where(mask)
    for r, c in zip(rr, cc):
        dot_color = "white" if abs(float(grid[r, c])) > 0.25 else "#2C2C2A"
        ax.plot(c, r, marker=".", color=dot_color, markersize=1.6, markeredgewidth=0, linestyle="None")

    h_ticks = [i for i, _ in enumerate(horizons) if i % 5 == 0]
    if len(horizons) - 1 not in h_ticks:
        h_ticks.append(len(horizons) - 1)
    ax.set_xticks(h_ticks)
    ax.set_xticklabels([horizons[i] for i in h_ticks])
    ax.set_yticks(range(len(trains)))
    ax.set_yticklabels(trains)
    if show_xlabel:
        ax.set_xlabel("Forecast horizon")
    if show_ylabel:
        ax.set_ylabel("Train size")
    ax.set_title(f"{title}  {stats_text}", fontsize=BASE_FONT_PT - 1, pad=3, loc="left")
    ax.tick_params(length=2)
    for spine in ("top", "right", "left", "bottom"):
        ax.spines[spine].set_visible(True)
        ax.spines[spine].set_linewidth(0.3)
        ax.spines[spine].set_color("0.6")
    return im


def _draw_card_heatmap(
    card_ax: plt.Axes,
    horizons: list[int],
    trains: list[int],
    gain: np.ndarray,
    robust: np.ndarray,
    cmap: LinearSegmentedColormap,
    title: str,
) -> mpl.image.AxesImage:
    grid = gain.T
    mask = robust.T
    robust_count = int(mask.sum())
    total = int(mask.size)

    card_ax.set_axis_off()
    card = FancyBboxPatch(
        (0.0, 0.0),
        1.0,
        1.0,
        boxstyle="round,pad=0.010,rounding_size=0.028",
        transform=card_ax.transAxes,
        facecolor="white",
        edgecolor="#D9D9D4",
        linewidth=0.55,
        clip_on=False,
        zorder=0,
    )
    card_ax.add_patch(card)
    card_ax.text(0.04, 0.90, title, ha="left", va="center", fontsize=BASE_FONT_PT, fontweight="bold", color="0.08")
    card_ax.text(
        0.96,
        0.90,
        f"{robust_count}/{total}",
        ha="right",
        va="center",
        fontsize=BASE_FONT_PT - 1,
        color="#1F5E29",
        fontweight="bold",
    )

    ax = card_ax.inset_axes([0.13, 0.14, 0.82, 0.65])
    im = ax.imshow(grid, aspect="auto", cmap=cmap, vmin=-1, vmax=1, interpolation="nearest", origin="upper")
    rr, cc = np.where(mask)
    for r, c in zip(rr, cc):
        color = "white" if abs(float(grid[r, c])) > 0.25 else "#2C2C2A"
        ax.plot(c, r, marker=".", color=color, markersize=1.55, markeredgewidth=0, linestyle="None")

    h_ticks = [i for i, _ in enumerate(horizons) if i % 5 == 0]
    if len(horizons) - 1 not in h_ticks:
        h_ticks.append(len(horizons) - 1)
    ax.set_xticks(h_ticks)
    ax.set_xticklabels([horizons[i] for i in h_ticks])
    ax.set_yticks(range(len(trains)))
    ax.set_yticklabels(trains)
    ax.set_xlabel("Forecast horizon", fontsize=BASE_FONT_PT - 3, labelpad=1)
    ax.set_ylabel("Train size", fontsize=BASE_FONT_PT - 3, labelpad=1)
    ax.tick_params(axis="both", labelsize=BASE_FONT_PT - 3, length=0)
    ax.set_xticks(np.arange(-0.5, len(horizons), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(trains), 1), minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=0.28, alpha=0.55)
    ax.tick_params(which="minor", bottom=False, left=False)
    for spine in ax.spines.values():
        spine.set_visible(False)
    return im


def plot_heatmap_cards_2x2() -> None:
    data = load_exp3_data()
    horizons = data["horizons"]
    trains = data["trains"]
    datasets = data["datasets"]
    cmap = make_heatmap_cmap()
    keys = ["Advection_K6", "Lorenz96_K10", "Lorenz96_K8", "CoupledMapLattice_K6"]
    titles = {
        "Advection_K6": "Advection (K=6)",
        "Lorenz96_K10": "Lorenz-96 (K=10)",
        "Lorenz96_K8": "Lorenz-96 (K=8)",
        "CoupledMapLattice_K6": "Coupled Map Lattice (K=6)",
    }

    fig = plt.figure(figsize=(FULLWIDTH_IN, 4.72), facecolor="white")
    legend_ax = fig.add_axes([0.04, 0.885, 0.92, 0.095])
    legend_ax.set_axis_off()
    legend_ax.set_xlim(0, 1)
    legend_ax.set_ylim(0, 1)
    legend_ax.text(0.00, 0.70, "QRC much worse", ha="left", va="center", fontsize=BASE_FONT_PT - 1, color="0.22")
    legend_ax.imshow(np.linspace(-1, 1, 256)[None, :], cmap=cmap, vmin=-1, vmax=1, extent=[0.18, 0.41, 0.60, 0.86], aspect="auto")
    legend_ax.text(0.43, 0.70, "QRC much better", ha="left", va="center", fontsize=BASE_FONT_PT - 1, color="0.22")
    legend_ax.text(0.00, 0.18, "-100%", ha="left", va="center", fontsize=BASE_FONT_PT - 1, color="0.22")
    legend_ax.text(0.14, 0.18, "0", ha="center", va="center", fontsize=BASE_FONT_PT - 1, color="0.22")
    legend_ax.text(0.25, 0.18, "+100%", ha="center", va="center", fontsize=BASE_FONT_PT - 1, color="0.22")
    legend_ax.scatter(0.74, 0.70, s=16, color="#2C2C2A")
    legend_ax.text(0.755, 0.70, "robust positive (q<0.05, CI>0)", ha="left", va="center", fontsize=BASE_FONT_PT - 1, color="0.22")

    gs = fig.add_gridspec(2, 2, left=0.04, right=0.985, top=0.845, bottom=0.055, hspace=0.12, wspace=0.07)
    ims = []
    for idx, key in enumerate(keys):
        ax = fig.add_subplot(gs[idx // 2, idx % 2])
        info = datasets[key]
        ims.append(_draw_card_heatmap(ax, horizons, trains, info["gain"], info["robust"], cmap, titles[key]))
    save_all(fig, "exp3_heatmap_grid_2x2")
    plt.close(fig)
    print("wrote exp3_heatmap_grid_2x2")


def _draw_robust_cell_summary(
    ax: plt.Axes,
    horizons: list[int],
    trains: list[int],
    datasets: dict[str, dict[str, np.ndarray]],
    keys: list[str],
    pretty: dict[str, str],
) -> None:
    total = len(horizons) * len(trains)
    compact_labels = {
        "Advection_K6": "Adv. K6",
        "Lorenz96_K10": "L96 K10",
        "Lorenz96_K8": "L96 K8",
        "Lorenz96_K12": "L96 K12",
        "Lorenz96_K6": "L96 K6",
        "KuramotoSivashinsky_K8": "KS K8",
        "CoupledMapLattice_K6": "CML K6",
    }
    labels = [compact_labels.get(key, pretty[key]) for key in keys]
    robust = np.array([int(datasets[key]["robust"].sum()) for key in keys])
    other = total - robust
    y = np.arange(len(keys))

    ax.barh(y, robust, height=0.64, color="#14795F", edgecolor="#0F6E56", linewidth=0.4, label="Robust positive")
    ax.barh(y, other, left=robust, height=0.64, color="#C9C6BC", edgecolor="#B5B1A6", linewidth=0.4, label="Other")
    for yi, value in zip(y, robust):
        ax.text(
            min(value + 6, total - 8),
            yi,
            f"{value}",
            va="center",
            ha="left" if value < total - 35 else "right",
            fontsize=BASE_FONT_PT - 2,
            color="white" if value > 55 else "0.25",
            fontweight="bold" if value > 0 else "normal",
        )

    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlim(0, total)
    ax.set_xticks([0, 90, 180, 270])
    ax.set_xlabel(f"Robust cells (of {total})")
    ax.set_title("Robust-positive quantum cells", fontsize=BASE_FONT_PT, pad=3, loc="left")
    ax.grid(axis="x", linestyle=":", linewidth=0.4, color="0.7", zorder=0)
    ax.tick_params(axis="y", length=0, pad=2)
    ax.tick_params(axis="both", labelsize=BASE_FONT_PT - 2)
    ax.legend(
        loc="lower right",
        frameon=False,
        handlelength=0.8,
        handletextpad=0.35,
        borderpad=0.1,
        fontsize=BASE_FONT_PT - 2,
    )
    ax.spines["left"].set_visible(False)


def plot_heatmap_grid(
    selected_keys: list[str] | None,
    ncols: int,
    out_name: str,
    fill_empty_with_summary: bool = False,
) -> None:
    data = load_exp3_data()
    horizons = data["horizons"]
    trains = data["trains"]
    datasets = data["datasets"]
    cmap = make_heatmap_cmap()
    default_order = [
        "Advection_K6",
        "Lorenz96_K10",
        "Lorenz96_K8",
        "Lorenz96_K12",
        "Lorenz96_K6",
        "KuramotoSivashinsky_K8",
        "CoupledMapLattice_K6",
    ]
    keys = selected_keys if selected_keys is not None else default_order
    pretty = {
        "Advection_K6": "Advection ($K=6$)",
        "Lorenz96_K10": "L96 ($K=10$)",
        "Lorenz96_K8": "L96 ($K=8$)",
        "Lorenz96_K12": "L96 ($K=12$)",
        "Lorenz96_K6": "L96 ($K=6$)",
        "KuramotoSivashinsky_K8": "KS ($K=8$)",
        "CoupledMapLattice_K6": "CML ($K=6$)",
    }
    n = len(keys)
    nrows = int(np.ceil(n / ncols))
    cell_h = 1.6
    fig = plt.figure(figsize=(FULLWIDTH_IN, nrows * cell_h + 0.55))
    gs = fig.add_gridspec(
        nrows + 1,
        ncols,
        height_ratios=[1] * nrows + [0.07],
        hspace=0.62,
        wspace=0.24,
        left=0.06,
        right=0.99,
        top=0.95,
        bottom=0.10,
    )
    im = None
    for idx, key in enumerate(keys):
        row, col = divmod(idx, ncols)
        ax = fig.add_subplot(gs[row, col])
        info = datasets[key]
        robust_count = int(info["robust"].sum())
        stats_text = f"{robust_count}/270 robust"
        im = _draw_heatmap(
            ax,
            horizons,
            trains,
            info["gain"],
            info["robust"],
            cmap,
            pretty[key],
            stats_text,
            show_xlabel=(row == nrows - 1) or (idx + ncols >= n),
            show_ylabel=(col == 0),
        )
    start_hidden = n
    if fill_empty_with_summary and n < nrows * ncols:
        row, col = divmod(n, ncols)
        ax = fig.add_subplot(gs[row, col])
        _draw_robust_cell_summary(ax, horizons, trains, datasets, keys, pretty)
        start_hidden = n + 1

    for idx in range(start_hidden, nrows * ncols):
        row, col = divmod(idx, ncols)
        ax = fig.add_subplot(gs[row, col])
        ax.set_visible(False)
    cax = fig.add_subplot(gs[-1, :])
    assert im is not None
    cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=[-1, -0.5, 0, 0.5, 1])
    cb.set_label("Relative NRMSE gain (QRC vs. best RF), clipped to +/-100%", fontsize=BASE_FONT_PT)
    cb.ax.set_xticklabels(["-100%", "-50%", "0", "+50%", "+100%"])
    cb.outline.set_linewidth(0.3)
    cb.ax.tick_params(length=2)
    save_all(fig, out_name)
    plt.close(fig)
    print(f"wrote {out_name}")


def main() -> None:
    plot_full_pipeline_gains()
    plot_16_configs("Advection_K6")
    plot_16_configs("Lorenz96_K10")
    plot_exp1_advection_landscape()
    plot_exp2_lowdata_vs_best_esn()
    plot_heatmap_cards_2x2()
    plot_heatmap_grid(
        selected_keys=None,
        ncols=2,
        out_name="exp3_heatmap_grid_4x2",
        fill_empty_with_summary=True,
    )
    print(f"\nAll publication figures saved to: {OUT_DIR}")


if __name__ == "__main__":
    main()
