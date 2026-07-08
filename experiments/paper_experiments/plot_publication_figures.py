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
EXP1_MINIMAL = ROOT / "exp1_minimal_orbit_full_61"
EXP1_REALISTIC = ROOT / "exp1_symmetry_placement_realistic_k"
EXP2 = ROOT / "exp2_low_data_qrc_vs_esn"
EXP2_MATCHED_KS = ROOT / "exp2_qrc_vs_matched_esn_ks_k8_longtrain"
EXP3 = ROOT / "exp3_quantum_feature_map_vs_cyclic_rf"
EXP4 = ROOT / "exp4_measurement_visible_symmetry"
EXP6 = ROOT / "exp6_measurement_budget_control"
OUT_DIR = ROOT / "publication_figures"
OUT_DIR.mkdir(exist_ok=True)


def make_heatmap_cmap() -> LinearSegmentedColormap:
    positions = (HEAT_POSITIONS - HEAT_POSITIONS[0]) / (HEAT_POSITIONS[-1] - HEAT_POSITIONS[0])
    return LinearSegmentedColormap.from_list("symqrc_div", list(zip(positions, HEAT_COLORS)), N=512)


def soften_cmap(cmap: LinearSegmentedColormap, *, amount: float, name: str) -> LinearSegmentedColormap:
    colors = cmap(np.linspace(0.0, 1.0, 2048))
    colors[:, :3] = colors[:, :3] * (1.0 - amount) + amount
    return LinearSegmentedColormap.from_list(name, colors, N=2048)


def dataset_label(dataset_key: str, *, compact: bool) -> str:
    display, k, _ = cross.DATASETS[dataset_key]
    if display == "Lorenz-96":
        return f"L96 K={k}" if compact else f"Lorenz-96 (K={k})"
    if display == "Kuramoto-Sivashinsky":
        return f"KS K={k}" if compact else f"Kuramoto-Sivashinsky (K={k})"
    if display == "Coupled Map Lattice":
        return f"CML K={k}" if compact else f"Coupled Map Lattice (K={k})"
    return f"{display} K={k}" if compact else f"{display} (K={k})"


def dataset_color(dataset_key: str) -> str:
    display, k, _ = cross.DATASETS[dataset_key]
    if display == "Advection":
        return {6: "#085041", 8: "#0F6E56", 10: "#1D9E75", 12: "#5DCAA5", 16: "#9FE1CB"}.get(k, "#1D9E75")
    if display == "Kuramoto-Sivashinsky":
        return {6: "#5DCAA5", 8: "#1D9E75", 10: "#0F6E56", 12: "#085041", 16: "#9FE1CB"}.get(k, "#1D9E75")
    if display == "Lorenz-96":
        return {6: "#E24B4A", 8: "#A32D2D", 10: "#9FE1CB", 12: "#5DCAA5", 16: "#1D9E75"}.get(k, "#E24B4A")
    return "#791F1F"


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


def _realistic_dataset_order(keys: set[str], *, spin: bool) -> list[str]:
    attr = "SPIN_REALISTIC_DATASETS" if spin else "DIGITAL_REALISTIC_DATASETS"
    preferred = list(getattr(cross, attr, []))
    ordered = [key for key in preferred if key in keys]
    if len(ordered) == len(keys):
        return ordered

    def fallback_key(key: str) -> tuple[int, int, str]:
        display, k, _ = cross.DATASETS[key]
        family_order = {"Lorenz-96": 0, "Advection": 1, "Kuramoto-Sivashinsky": 2}.get(display, 9)
        return (family_order, int(k), key)

    return sorted(keys, key=fallback_key)


def _short_realistic_label(dataset_key: str) -> str:
    display, k, _ = cross.DATASETS[dataset_key]
    prefix = {
        "Lorenz-96": "L96",
        "Advection": "Adv",
        "Kuramoto-Sivashinsky": "KS",
    }.get(display, display)
    return f"{prefix} K={k}"


def _gain_cmap() -> LinearSegmentedColormap:
    return LinearSegmentedColormap.from_list(
        "symqrc_gain",
        [
            (0.00, "#791F1F"),
            (0.24, "#E24B4A"),
            (0.49, "#FCEBEB"),
            (0.50, "#E1F5EE"),
            (0.74, "#22B589"),
            (1.00, "#075140"),
        ],
        N=256,
    )


def plot_exp1_realistic_k() -> None:
    train400 = pd.read_csv(EXP1_REALISTIC / "exp1_by_train_statistics.csv")
    train400 = train400[
        (train400["config_id"].astype(str).str.zfill(4) == "1111")
        & (train400["train_size"] == 400)
    ].copy()
    if train400.empty:
        raise ValueError("missing Exp. 1 realistic-K train=400 full-symmetry rows")
    order = _realistic_dataset_order(set(train400["dataset_key"]), spin=False)
    train400 = train400.set_index("dataset_key").loc[order].reset_index()

    with plt.rc_context(
        BOXED_PHYSICS_RC
        | {
            "figure.dpi": 350,
            "savefig.dpi": 700,
            "font.size": 8.4,
            "axes.labelsize": 8.8,
            "xtick.labelsize": 7.8,
            "ytick.labelsize": 7.8,
            "legend.fontsize": 6.8,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.002,
        }
    ):
        fig, ax = plt.subplots(figsize=(3.38, 2.25), dpi=350, facecolor="white")
        y = np.arange(len(train400))
        gain = 100.0 * train400["relative_gain"].to_numpy(dtype=float)
        lo = 100.0 * train400["relative_ci95_low"].to_numpy(dtype=float)
        hi = 100.0 * train400["relative_ci95_high"].to_numpy(dtype=float)
        colors = [dataset_color(key) for key in train400["dataset_key"]]
        ax.barh(y, gain, color=colors, edgecolor="#202020", linewidth=0.42, height=0.58, zorder=3)
        ax.errorbar(gain, y, xerr=[gain - lo, hi - gain], fmt="none", color="#202020", lw=0.72, capsize=1.8, zorder=4)
        for yi, val, low, high in zip(y, gain, lo, hi):
            ax.text(
                val + 1.6,
                yi,
                f"{val:+.1f}%",
                va="center",
                ha="left",
                fontsize=7.2,
                color="#101010",
            )
        ax.axvline(0, color="#111111", lw=0.82, zorder=2)
        ax.set_yticks(y, [_short_realistic_label(key) for key in train400["dataset_key"]])
        ax.invert_yaxis()
        ax.set_xlim(0, max(105.0, float(np.nanmax(hi)) + 8.0))
        ax.set_xlabel("Full-symmetry gain at train=400 (%)", labelpad=1.0)
        ax.set_ylabel("")
        _boxed_axes(ax, grid=True)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="both", which="major", pad=1.5)
        ax.text(
            0.985,
            0.035,
            "20 paired seeds",
            transform=ax.transAxes,
            ha="right",
            va="bottom",
            fontsize=6.8,
            color="0.24",
        )
        fig.tight_layout(pad=0.14)
        _save_all(fig, "fig-exp1-realistic-k", tight=True, pad=0.002)
        plt.close(fig)
    print("wrote fig-exp1-realistic-k")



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



def plot_exp1_single_factor_vs_full() -> None:
    stats = pd.read_csv(EXP1 / "exp1_paired_statistics.csv")
    order = [
        "Lorenz96_K6",
        "Lorenz96_K8",
        "Lorenz96_K10",
        "Lorenz96_K12",
        "Advection_K6",
        "Advection_K8",
        "Advection_K10",
        "Advection_K12",
        "KuramotoSivashinsky_K6",
        "KuramotoSivashinsky_K8",
        "KuramotoSivashinsky_K10",
        "KuramotoSivashinsky_K12",
    ]
    order = [key for key in order if key in set(stats["dataset_key"])]
    config_order = [("1000", "E only"), ("0100", "H only"), ("0010", "O only"), ("0001", "R only"), ("1111", "E+H+O+R")]
    stats = stats.copy()
    stats["ehor"] = stats["config_id"].astype(int).astype(str).str.zfill(4)

    values = np.zeros((len(config_order), len(order)), dtype=float)
    ci_low = np.zeros_like(values)
    ci_high = np.zeros_like(values)
    for conf_idx, (ehor, _) in enumerate(config_order):
        for data_idx, dataset_key in enumerate(order):
            match = stats[(stats["dataset_key"] == dataset_key) & (stats["ehor"] == ehor)]
            if match.empty:
                raise ValueError(f"missing Exp. 1 statistics for {dataset_key} {ehor}")
            row = match.iloc[0]
            values[conf_idx, data_idx] = 100.0 * float(row["relative_gain"])
            ci_low[conf_idx, data_idx] = 100.0 * float(row["relative_ci95_low"])
            ci_high[conf_idx, data_idx] = 100.0 * float(row["relative_ci95_high"])

    colors = {
        "E only": "#9FE1CB",
        "H only": "#5DCAA5",
        "O only": "#1D9E75",
        "R only": "#E24B4A",
        "E+H+O+R": "#085041",
    }
    with plt.rc_context(
        BOXED_PHYSICS_RC
        | {
            "font.size": 7.7,
            "axes.labelsize": 8.0,
            "xtick.labelsize": 5.9,
            "ytick.labelsize": 7.0,
            "legend.fontsize": 5.55,
        }
    ):
        fig, ax = plt.subplots(figsize=(3.50, 2.48), dpi=350, facecolor="white")
        x = np.arange(len(order), dtype=float)
        bar_width = 0.135
        offsets = (np.arange(len(config_order)) - (len(config_order) - 1) / 2.0) * bar_width

        for conf_idx, (_, label) in enumerate(config_order):
            gains = values[conf_idx]
            yerr = np.vstack([gains - ci_low[conf_idx], ci_high[conf_idx] - gains])
            ax.bar(
                x + offsets[conf_idx],
                gains,
                width=bar_width * 0.82,
                color=colors[label],
                edgecolor="white",
                linewidth=0.36,
                label=label,
                zorder=3,
            )
            ax.errorbar(
                x + offsets[conf_idx],
                gains,
                yerr=yerr,
                fmt="none",
                ecolor="0.18",
                elinewidth=0.42,
                capsize=0.85,
                capthick=0.42,
                alpha=0.75,
                zorder=4,
            )

        ax.axhline(0, color="0.12", linewidth=1.05, zorder=2)
        ax.set_xlim(-0.62, len(order) - 0.38)
        ax.set_ylim(-12, 105)
        ax.set_yticks([0, 20, 40, 60, 80, 100])
        ax.set_yticklabels(["0", "20", "40", "60", "80", "100"])
        ax.set_xticks(x)
        ax.set_xticklabels([_matrix_column_label(key) for key in order])
        ax.set_ylabel("NRMSE gain vs baseline (%)", fontweight="normal", labelpad=2.0)
        ax.set_xticks(np.arange(-0.5, len(order) - 0.4, 1), minor=True)
        _boxed_axes(ax, grid=True, minor_x=True)
        ax.tick_params(axis="x", pad=1.0)
        ax.tick_params(axis="y", pad=1.0)

        legend = ax.legend(
            loc="upper center",
            bbox_to_anchor=(0.5, 1.15),
            ncol=5,
            frameon=True,
            fancybox=False,
            framealpha=0.88,
            facecolor="white",
            edgecolor="0.78",
            handlelength=0.95,
            handletextpad=0.26,
            columnspacing=0.48,
            borderaxespad=0.0,
            borderpad=0.20,
        )
        legend.get_frame().set_linewidth(0.65)
        for patch in legend.get_patches():
            patch.set_height(4.0)
            patch.set_width(7.4)

        fig.tight_layout(pad=0.12)
    name = "fig-exp1"
    _save_all(fig, name, tight=True, pad=0.025)
    plt.close(fig)
    print("wrote fig-exp1")


def plot_exp1_single_factor_vs_full_b() -> None:
    """Exp. 1 overview variant with stronger bar separation and in-panel legend."""
    stats = pd.read_csv(EXP1 / "exp1_paired_statistics.csv")
    order = [
        "Lorenz96_K6",
        "Lorenz96_K8",
        "Lorenz96_K10",
        "Lorenz96_K12",
        "Advection_K6",
        "Advection_K8",
        "Advection_K10",
        "Advection_K12",
        "KuramotoSivashinsky_K6",
        "KuramotoSivashinsky_K8",
        "KuramotoSivashinsky_K10",
        "KuramotoSivashinsky_K12",
    ]
    order = [key for key in order if key in set(stats["dataset_key"])]
    config_order = [
        ("1000", "E only"),
        ("0100", "H only"),
        ("0010", "O only"),
        ("0001", "R only"),
        ("1111", "E+H+O+R"),
    ]
    stats = stats.copy()
    stats["ehor"] = stats["config_id"].astype(int).astype(str).str.zfill(4)

    values = np.zeros((len(config_order), len(order)), dtype=float)
    ci_low = np.zeros_like(values)
    ci_high = np.zeros_like(values)
    for conf_idx, (ehor, _) in enumerate(config_order):
        for data_idx, dataset_key in enumerate(order):
            match = stats[(stats["dataset_key"] == dataset_key) & (stats["ehor"] == ehor)]
            if match.empty:
                raise ValueError(f"missing Exp. 1 statistics for {dataset_key} {ehor}")
            row = match.iloc[0]
            values[conf_idx, data_idx] = 100.0 * float(row["relative_gain"])
            ci_low[conf_idx, data_idx] = 100.0 * float(row["relative_ci95_low"])
            ci_high[conf_idx, data_idx] = 100.0 * float(row["relative_ci95_high"])

    colors = {
        "E only": "#3B6EA8",
        "H only": "#D98C18",
        "O only": "#1D9E75",
        "R only": "#D94B4B",
        "E+H+O+R": "#183A5A",
    }
    with plt.rc_context(
        BOXED_PHYSICS_RC
        | {
            "font.size": 7.85,
            "axes.labelsize": 8.10,
            "xtick.labelsize": 5.95,
            "ytick.labelsize": 7.15,
            "legend.fontsize": 5.85,
        }
    ):
        fig, ax = plt.subplots(figsize=(3.50, 2.48), dpi=350, facecolor="white")
        x = np.arange(len(order), dtype=float)
        bar_width = 0.150
        offsets = (np.arange(len(config_order)) - (len(config_order) - 1) / 2.0) * bar_width

        for conf_idx, (_, label) in enumerate(config_order):
            gains = values[conf_idx]
            yerr = np.vstack([gains - ci_low[conf_idx], ci_high[conf_idx] - gains])
            ax.bar(
                x + offsets[conf_idx],
                gains,
                width=bar_width * 0.92,
                color=colors[label],
                edgecolor="0.10",
                linewidth=0.24,
                label=label,
                zorder=3,
            )
            ax.errorbar(
                x + offsets[conf_idx],
                gains,
                yerr=yerr,
                fmt="none",
                ecolor="0.08",
                elinewidth=0.46,
                capsize=0.95,
                capthick=0.46,
                alpha=0.70,
                zorder=4,
            )

        ax.axhline(0, color="0.10", linewidth=1.00, zorder=2)
        ax.set_xlim(-0.62, len(order) - 0.38)
        ax.set_ylim(-12, 105)
        ax.set_yticks([0, 20, 40, 60, 80, 100])
        ax.set_yticklabels(["0", "20", "40", "60", "80", "100"])
        ax.set_xticks(x)
        ax.set_xticklabels([_matrix_column_label(key) for key in order])
        ax.set_ylabel("NRMSE gain vs baseline (%)", fontweight="normal", labelpad=2.0)
        ax.set_xticks(np.arange(-0.5, len(order) - 0.4, 1), minor=True)
        _boxed_axes(ax, grid=True, minor_x=True)
        ax.tick_params(axis="x", pad=1.0)
        ax.tick_params(axis="y", pad=1.0)

        legend = ax.legend(
            loc="upper left",
            bbox_to_anchor=(0.010, 0.988),
            ncol=2,
            frameon=True,
            fancybox=False,
            framealpha=0.92,
            facecolor="white",
            edgecolor="0.70",
            handlelength=0.72,
            handleheight=0.62,
            handletextpad=0.58,
            columnspacing=0.95,
            labelspacing=0.18,
            borderaxespad=0.0,
            borderpad=0.28,
        )
        legend.get_frame().set_linewidth(0.58)
        for patch in legend.get_patches():
            patch.set_height(3.7)
            patch.set_width(6.2)

        fig.tight_layout(pad=0.12)
    name = "fig-exp1b"
    _save_all(fig, name, tight=True, pad=0.025)
    plt.close(fig)
    print("wrote fig-exp1b")


def plot_exp1_k6_ehor_distributions() -> None:
    """Extra Exp. 1 K=6 figure: EHOR bars plus baseline/full trial distributions."""

    factorial = pd.read_csv(EXP1 / "exp1_factorial_table.csv")
    trials = pd.read_csv(EXP1 / "exp1_trials.csv")
    factorial = factorial.copy()
    trials = trials.copy()
    factorial["EHOR_norm"] = factorial["EHOR"].astype(int).astype(str).str.zfill(4)
    factorial["gain_pct"] = factorial["gain_vs_baseline"].fillna(0.0).astype(float) * 100.0
    trials["config_norm"] = trials["config_id"].astype(int).astype(str).str.zfill(4)

    datasets = ["Lorenz96_K6", "Advection_K6", "KuramotoSivashinsky_K6"]
    config_order = [
        "0000",
        "1000",
        "0100",
        "0010",
        "0001",
        "1100",
        "1010",
        "1001",
        "0110",
        "0101",
        "0011",
        "1110",
        "1101",
        "1011",
        "0111",
        "1111",
    ]
    groups = [
        ("1 active", 1, 4),
        ("2 active", 5, 10),
        ("3 active", 11, 14),
    ]
    colors = {
        "baseline": "#8A8F96",
        "positive": "#5DCAA5",
        "negative": "#E24B4A",
        "full": "#085041",
    }
    rc = BOXED_PHYSICS_RC | {
        "figure.dpi": 350,
        "savefig.dpi": 700,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "font.size": 7.6,
        "axes.labelsize": 8.0,
        "xtick.labelsize": 6.8,
        "ytick.labelsize": 6.8,
        "axes.titlesize": 8.0,
        "font.weight": "normal",
        "axes.labelweight": "normal",
        "axes.titleweight": "normal",
        "axes.linewidth": 0.95,
        "lines.linewidth": 1.55,
        "lines.markersize": 2.90,
        "patch.linewidth": 0.55,
        "xtick.major.width": 0.95,
        "ytick.major.width": 0.95,
        "xtick.major.size": 3.2,
        "ytick.major.size": 3.2,
        "savefig.bbox": None,
        "savefig.pad_inches": 0.0,
    }

    def draw_bars(ax: plt.Axes, dataset_key: str) -> None:
        sub = factorial[factorial["dataset_key"] == dataset_key].set_index("EHOR_norm").reindex(config_order)
        if sub["gain_pct"].isna().any():
            missing = sub[sub["gain_pct"].isna()].index.tolist()
            raise ValueError(f"missing Exp. 1 gain rows for {dataset_key}: {missing}")
        x = np.arange(len(config_order), dtype=float)
        gains = sub["gain_pct"].to_numpy(dtype=float)
        nonbaseline = sub.loc[[cfg for cfg in config_order if cfg != "0000"]]
        highlight_config = str(nonbaseline["gain_pct"].idxmax())
        bar_colors = []
        for config, gain in zip(config_order, gains, strict=True):
            if config == highlight_config:
                bar_colors.append(colors["full"])
            elif config == "0000":
                bar_colors.append(colors["baseline"])
            elif gain >= 0:
                bar_colors.append(colors["positive"])
            else:
                bar_colors.append(colors["negative"])
        ax.bar(x, gains, color=bar_colors, edgecolor="white", linewidth=0.48, zorder=3)
        ax.axhline(0, color="#000000", lw=1.20, zorder=2)
        _boxed_axes(ax, grid=True, minor_x=False)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4, prune="upper"))

        ymin = float(np.nanmin(gains))
        ymax = float(np.nanmax(gains))
        yrange = max(1.0, ymax - ymin)
        ax.set_ylim(min(ymin, -0.7) - max(0.7, 0.035 * yrange), ymax + max(4.0, 0.150 * yrange))
        ax.set_xlim(-0.75, len(config_order) - 0.25)
        ax.set_xticks([])
        ax.tick_params(axis="x", length=0)

        full_idx = config_order.index(highlight_config)
        full_val = float(gains[full_idx])
        ax.text(
            full_idx - 0.18,
            full_val,
            f"{full_val:+.0f}",
            ha="center",
            va="bottom",
            fontsize=8.2,
            color=colors["full"],
            fontweight="bold",
            clip_on=False,
        )

        trans = blended_transform_factory(ax.transData, ax.transAxes)
        bracket_y_top = -0.050
        bracket_y_bot = -0.090
        text_y = -0.110
        for label, start, end in groups:
            ax.plot(
                [start - 0.35, start - 0.35, end + 0.35, end + 0.35],
                [bracket_y_top, bracket_y_bot, bracket_y_bot, bracket_y_top],
                transform=trans,
                color="#000000",
                lw=0.70,
                clip_on=False,
                zorder=10,
            )
            ax.text(
                (start + end) / 2.0,
                text_y,
                label,
                ha="center",
                va="top",
                transform=trans,
                fontsize=6.2,
                fontweight="normal",
                clip_on=False,
            )

    def draw_distributions(ax: plt.Axes, dataset_key: str) -> None:
        rng = np.random.default_rng(20260515)
        for xpos, (config, color) in enumerate([("0000", colors["baseline"]), ("1111", colors["full"])]):
            vals = (
                trials[(trials["dataset_key"] == dataset_key) & (trials["config_norm"] == config)]
                .sort_values(["train_size", "seed"])["nrmse"]
                .to_numpy(dtype=float)
            )
            if vals.size == 0:
                raise ValueError(f"missing Exp. 1 trial rows for {dataset_key} config {config}")
            jitter = rng.uniform(-0.22, 0.22, size=vals.size)
            ax.scatter(
                np.full(vals.size, xpos, dtype=float) + jitter,
                vals,
                s=13.5,
                color=color,
                alpha=0.82,
                edgecolors="white",
                linewidths=0.35,
                zorder=3,
            )
            ax.scatter([xpos], [np.median(vals)], marker="_", s=170, color="#000000", linewidth=1.75, zorder=4)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["baseline", "full sym."], fontsize=7.2, fontweight="normal")
        ax.set_xlim(-0.50, 1.50)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
        _boxed_axes(ax, grid=True, minor_x=False)

    with plt.rc_context(rc):
        fig, axes = plt.subplots(
            2,
            3,
            figsize=(7.00, 3.82),
            gridspec_kw=dict(
                hspace=0.360,
                wspace=0.110,
                height_ratios=[1.0, 1.0],
                left=0.055,
                right=0.998,
                bottom=0.104,
                top=0.920,
            ),
            facecolor="white",
        )
        for idx, dataset_key in enumerate(datasets):
            ax_bar = axes[0, idx]
            ax_dist = axes[1, idx]
            draw_bars(ax_bar, dataset_key)
            draw_distributions(ax_dist, dataset_key)
            panel_label(ax_bar, chr(ord("a") + idx), x=-0.118, y=1.035, fontsize=10.0)
            ax_bar.set_box_aspect(0.74)
            ax_dist.set_box_aspect(0.74)
            anchor = "E" if idx == 0 else "W" if idx == 2 else "C"
            ax_bar.set_anchor(anchor)
            ax_dist.set_anchor(anchor)
            if idx == 0:
                ax_bar.set_ylabel("Gain vs baseline (%)", labelpad=1.8)
                ax_dist.set_ylabel("NRMSE", labelpad=1.8)

        name = "fig-exp1-k6-extra-juicy"
        for ext in ("pdf", "png"):
            fig.savefig(
                OUT_DIR / f"{name}.{ext}",
                facecolor="white",
                edgecolor="none",
                bbox_inches=None,
                pad_inches=0.0,
                dpi=700 if ext == "png" else None,
            )
        try:
            pgf_path = OUT_DIR / f"{name}.pgf"
            fig.savefig(pgf_path, facecolor="white", edgecolor="none", bbox_inches=None, pad_inches=0.0)
            pgf_path.write_text("\n".join(line.rstrip() for line in pgf_path.read_text().splitlines()) + "\n")
        except Exception as exc:
            print(f"  (PGF skipped for {name}: {exc})")
        plt.close(fig)
    print("wrote fig-exp1-k6-extra-juicy")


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

    source_dir = EXP1 if exp_dir is None else exp_dir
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



def plot_exp2_lowdata_vs_best_esn() -> None:
    trials = pd.read_csv(EXP2 / "exp2_trials.csv")
    dataset_key = "Lorenz96_K6"
    train_sizes = [10, 20, 50, 100]
    model_order = [
        ("full_symmetry_1111_qrc", "QRC"),
        ("esn_feature_matched", "61"),
        ("esn_strong_200", "200"),
        ("esn_strong_500", "500"),
        ("esn_strong_1000", "1k"),
        ("esn_strong_2000", "2k"),
        ("esn_strong_5000", "5k"),
    ]
    colors = {
        "QRC": "#085041",
        "61": "#9FE1CB",
        "200": "#F7C1C1",
        "500": "#F09595",
        "1k": "#E24B4A",
        "2k": "#A32D2D",
        "5k": "#791F1F",
    }
    swarm_rc = BOXED_PHYSICS_RC | {
        "figure.dpi": 350,
        "savefig.dpi": 700,
        "font.size": 8.8,
        "axes.titlesize": 9.2,
        "axes.labelsize": 9.2,
        "xtick.labelsize": 8.1,
        "ytick.labelsize": 8.1,
        "axes.linewidth": 0.95,
        "xtick.major.width": 0.95,
        "ytick.major.width": 0.95,
        "xtick.major.size": 3.3,
        "ytick.major.size": 3.3,
        "lines.linewidth": 1.55,
        "savefig.bbox": None,
        "savefig.pad_inches": 0.02,
    }
    subset = trials[
        (trials["dataset_key"] == dataset_key)
        & (trials["train_size"].isin(train_sizes))
        & (trials["model"].isin([name for name, _ in model_order]))
    ].copy()
    if subset.empty:
        raise ValueError(f"missing Exp. 2 trial rows for {dataset_key}")

    with plt.rc_context(swarm_rc):
        fig = plt.figure(figsize=(3.95, 3.95), dpi=350, facecolor="white")
        panel_w = 0.350
        panel_h = 0.350
        axes = [
            fig.add_axes([0.155, 0.592, panel_w, panel_h]),
            fig.add_axes([0.620, 0.592, panel_w, panel_h]),
            fig.add_axes([0.155, 0.092, panel_w, panel_h]),
            fig.add_axes([0.620, 0.092, panel_w, panel_h]),
        ]
        fig.text(0.040, 0.329, "NRMSE", rotation=90, ha="center", va="center", fontsize=11.4, color="0.02")
        for panel_idx, (ax, train_size) in enumerate(zip(axes, train_sizes, strict=True)):
            panel = subset[subset["train_size"] == train_size]
            rng = np.random.default_rng(20260515 + train_size)
            for xpos, (model, label) in enumerate(model_order):
                vals = panel[panel["model"] == model].sort_values("seed")["nrmse"].to_numpy(dtype=float)
                if len(vals) == 0:
                    continue
                jitter = rng.normal(loc=0.0, scale=0.060, size=len(vals))
                jitter = np.clip(jitter, -0.12, 0.12)
                ax.scatter(
                    xpos + jitter,
                    vals,
                s=24,
                color=colors[label],
                alpha=0.78,
                edgecolors="white",
                linewidths=0.35,
                zorder=3,
            )
                mean = float(np.mean(vals))
                ax.plot(
                    [xpos - 0.33, xpos + 0.33],
                    [mean, mean],
                    color="0.04",
                    linewidth=1.95,
                    solid_capstyle="butt",
                    zorder=5,
                )

            vals_all = panel["nrmse"].to_numpy(dtype=float)
            y_min = float(np.min(vals_all))
            y_max = float(np.max(vals_all))
            y_pad = max(0.009, 0.115 * (y_max - y_min))
            ax.set_ylim(y_min - y_pad, y_max + y_pad)
            if panel_idx == 1:
                ax.set_yticks([0.20, 0.22, 0.24, 0.26, 0.28])
            panel_label(ax, chr(ord("a") + panel_idx), x=-0.090, y=1.020, fontsize=8.4)
            ax.text(
                0.985,
                1.020,
                f"train={train_size}",
                transform=ax.transAxes,
                ha="right",
                va="bottom",
                fontsize=6.4,
                color="0.04",
                clip_on=False,
            )
            ax.set_xlim(-0.45, len(model_order) - 0.55)
            ax.set_xticks(np.arange(len(model_order)))
            if panel_idx in (2, 3):
                ax.set_xticklabels([label for _, label in model_order], rotation=42, ha="right", rotation_mode="anchor")
            else:
                ax.set_xticklabels([])
            _boxed_axes(ax, grid=True, minor_x=False)
            ax.tick_params(axis="both", which="major", pad=2.0)

        name = "fig-exp2"
        fig.savefig(OUT_DIR / f"{name}.pdf", facecolor="white", edgecolor="none", bbox_inches=None)
        fig.savefig(OUT_DIR / f"{name}.png", facecolor="white", edgecolor="none", bbox_inches=None, dpi=700)
        try:
            pgf_path = OUT_DIR / f"{name}.pgf"
            fig.savefig(pgf_path, facecolor="white", edgecolor="none", bbox_inches=None)
            pgf_path.write_text("\n".join(line.rstrip() for line in pgf_path.read_text().splitlines()) + "\n")
        except Exception as exc:
            print(f"  (PGF skipped for {name}: {exc})")
        plt.close(fig)
    print("wrote fig-exp2")


def plot_exp2_realistic_k_capacity_control() -> None:
    trials = pd.read_csv(EXP2 / "exp2_trials.csv")
    paired = pd.read_csv(EXP2 / "exp2_paired_vs_esn.csv")
    dataset_key = "Lorenz96_K8"
    models = ["full_symmetry_1111_qrc", "esn_feature_matched"]
    subset = trials[(trials["dataset_key"] == dataset_key) & (trials["model"].isin(models))].copy()
    paired = paired[
        (paired["dataset_key"] == dataset_key)
        & (paired["baseline_model"] == "esn_feature_matched")
        & (paired["model"] == "full_symmetry_1111_qrc")
    ].sort_values("train_size")
    if subset.empty or paired.empty:
        raise ValueError(f"missing fixed matched-ESN rows for {dataset_key}")

    train_sizes = paired["train_size"].to_numpy(dtype=float)
    grouped = subset.groupby(["train_size", "model"])["nrmse"].agg(["mean", "std", "count"])
    qrc = grouped.xs("full_symmetry_1111_qrc", level="model").reindex(paired["train_size"])
    esn = grouped.xs("esn_feature_matched", level="model").reindex(paired["train_size"])
    if qrc.isna().any().any() or esn.isna().any().any():
        raise ValueError("fixed matched-ESN audit has incomplete train-size coverage")

    qrc_mean = qrc["mean"].to_numpy(dtype=float)
    esn_mean = esn["mean"].to_numpy(dtype=float)
    qrc_ci = 1.96 * qrc["std"].to_numpy(dtype=float) / np.sqrt(qrc["count"].to_numpy(dtype=float))
    esn_ci = 1.96 * esn["std"].to_numpy(dtype=float) / np.sqrt(esn["count"].to_numpy(dtype=float))
    gain = 100.0 * paired["relative_gain"].to_numpy(dtype=float)
    gain_lo = 100.0 * paired["relative_ci95_low"].to_numpy(dtype=float)
    gain_hi = 100.0 * paired["relative_ci95_high"].to_numpy(dtype=float)
    robust = paired["robust_positive"].to_numpy(dtype=bool)

    rc = BOXED_PHYSICS_RC | {
        "figure.dpi": 350,
        "savefig.dpi": 700,
        "font.size": 8.6,
        "axes.labelsize": 9.1,
        "xtick.labelsize": 7.6,
        "ytick.labelsize": 7.8,
        "legend.fontsize": 6.8,
        "axes.linewidth": 0.95,
        "lines.linewidth": 1.55,
        "savefig.bbox": None,
        "savefig.pad_inches": 0.0,
    }
    qrc_color = "#1D9E75"
    esn_color = "#E24B4A"
    with plt.rc_context(rc):
        fig = plt.figure(figsize=(3.38, 3.18), dpi=350, facecolor="white")
        gs = fig.add_gridspec(
            2,
            1,
            left=0.155,
            right=0.975,
            top=0.935,
            bottom=0.155,
            hspace=0.235,
            height_ratios=[1.38, 0.82],
        )
        ax_n = fig.add_subplot(gs[0, 0])
        ax_g = fig.add_subplot(gs[1, 0], sharex=ax_n)
        for ax in (ax_n, ax_g):
            ax.set_xlim(8.0, 102.0)
            ax.set_xticks([10, 20, 40, 60, 80, 100])
            ax.set_xticks(train_sizes, minor=True)
            _boxed_axes(ax, grid=False, minor_x=True)
            ax.grid(which="major", axis="both", color="#D7D7D7", linewidth=0.82, alpha=0.82, linestyle=(0, (2.2, 2.2)), zorder=0)
            ax.grid(which="minor", axis="x", color="#E7E7E7", linewidth=0.55, alpha=0.60, linestyle=(0, (1.5, 2.4)), zorder=0)

        y_min = min(float(np.min(qrc_mean - qrc_ci)), float(np.min(esn_mean - esn_ci)))
        y_max = max(float(np.max(qrc_mean + qrc_ci)), float(np.max(esn_mean + esn_ci)))
        y_pad = 0.12 * (y_max - y_min)
        ax_n.set_ylim(y_min - y_pad, y_max + y_pad)
        ax_n.fill_between(train_sizes, qrc_mean - qrc_ci, qrc_mean + qrc_ci, color=qrc_color, alpha=0.14, linewidth=0, zorder=2)
        ax_n.fill_between(train_sizes, esn_mean - esn_ci, esn_mean + esn_ci, color=esn_color, alpha=0.13, linewidth=0, zorder=1)
        ax_n.plot(
            train_sizes,
            qrc_mean,
            color=qrc_color,
            marker="o",
            markersize=3.2,
            markeredgewidth=0.50,
            markeredgecolor="white",
            label="Sym-QRC L96 K=8",
            zorder=4,
        )
        ax_n.plot(
            train_sizes,
            esn_mean,
            color=esn_color,
            marker="o",
            markersize=3.2,
            markeredgewidth=0.50,
            markeredgecolor="white",
            label="matched ESN-61",
            zorder=3,
        )
        ax_n.set_ylabel("NRMSE", labelpad=1.0)
        ax_n.tick_params(axis="x", labelbottom=False)
        ax_n.legend(
            loc="upper right",
            frameon=True,
            fancybox=False,
            framealpha=0.92,
            facecolor="white",
            edgecolor="#BDBDBD",
            borderpad=0.25,
            handlelength=1.35,
            handletextpad=0.38,
            labelspacing=0.18,
        ).get_frame().set_linewidth(0.55)
        panel_label(ax_n, "a", x=-0.110, y=1.018, fontsize=10.0)

        ax_g.axhspan(0, 18, color=green_band, alpha=0.88, zorder=-1)
        ax_g.axhspan(-18, 0, color=red_band, alpha=0.80, zorder=-1)
        ax_g.axhline(0, color="0.10", lw=0.90, zorder=2)
        ax_g.fill_between(train_sizes, gain_lo, gain_hi, color=qrc_color, alpha=0.15, linewidth=0, zorder=2)
        ax_g.plot(
            train_sizes,
            gain,
            color=qrc_color,
            marker="o",
            markersize=3.2,
            markeredgewidth=0.50,
            markeredgecolor="white",
            zorder=4,
        )
        ax_g.scatter(train_sizes[robust], gain[robust], s=10, color="black", linewidths=0, zorder=5)
        ax_g.set_ylim(-18.0, 18.0)
        ax_g.set_yticks([-10, 0, 10])
        ax_g.set_ylabel("Gain (%)", labelpad=1.0)
        ax_g.set_xlabel("Training samples", labelpad=0.8)
        ax_g.text(10.5, 16.4, "QRC better", ha="left", va="top", fontsize=6.9, color="#0B6E4F")
        ax_g.text(10.5, -16.4, "ESN better", ha="left", va="bottom", fontsize=6.9, color="#8F1D1D")
        panel_label(ax_g, "b", x=-0.110, y=1.018, fontsize=10.0)
        ax_g.tick_params(axis="both", which="major", pad=1.2)
        ax_n.tick_params(axis="both", which="major", pad=1.2)
        name = "fig-exp2-realistic-k-capacity-control"
        _save_all(fig, name, tight=True, pad=0.006)
        plt.close(fig)
    print("wrote fig-exp2-realistic-k-capacity-control")


def plot_exp2_lowdata_gain_curves_b() -> None:
    df = pd.read_csv(EXP2 / "exp2_best_esn.csv")
    present = set(df["dataset_key"].unique())
    order = [key for key in cross.MAIN_DATASETS if key in present]
    curve_rc = BOXED_PHYSICS_RC | {
        "figure.dpi": 350,
        "savefig.dpi": 700,
        "font.size": 8.8,
        "axes.labelsize": 9.2,
        "xtick.labelsize": 8.0,
        "ytick.labelsize": 8.0,
        "legend.fontsize": 5.2,
        "axes.linewidth": 0.95,
        "xtick.major.width": 0.95,
        "ytick.major.width": 0.95,
        "xtick.major.size": 3.3,
        "ytick.major.size": 3.3,
        "lines.linewidth": 1.55,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.002,
    }
    with plt.rc_context(curve_rc):
        fig, ax = plt.subplots(figsize=(3.15, 2.55), dpi=350, facecolor="white")

        for key in order:
            sub = df[df["dataset_key"] == key].sort_values("train_size")
            if sub.empty:
                continue
            x = sub["train_size"].to_numpy(dtype=float)
            gain = 100.0 * sub["relative_gain"].to_numpy(dtype=float)
            lo = 100.0 * sub["relative_ci95_low"].to_numpy(dtype=float)
            hi = 100.0 * sub["relative_ci95_high"].to_numpy(dtype=float)
            color = dataset_color(key)
            ax.fill_between(x, lo, hi, color=color, alpha=0.095, linewidth=0, zorder=1)
            ax.plot(
                x,
                gain,
                color=color,
                marker="o",
                markersize=1.7,
                markeredgewidth=0.45,
                markeredgecolor="white",
                solid_capstyle="round",
                label=dataset_label(key, compact=True),
                zorder=3,
            )

        ax.axhline(0, color="0.10", lw=0.90, zorder=2)
        ax.set_xlim(9, 108)
        ax.set_ylim(-410, 140)
        ax.set_yscale("symlog", linthresh=20, linscale=0.72, base=10)
        ax.set_xticks([10, 25, 50, 75, 100])
        ax.set_xticks(np.arange(10, 101, 10), minor=True)
        yticks = [-400, -100, -20, 0, 20, 100]
        ax.set_yticks(yticks)
        ax.set_yticklabels([f"{v:+d}%" if v > 0 else "0" if v == 0 else f"{v:d}%" for v in yticks])
        ax.set_xlabel("Training samples", fontweight="normal", labelpad=0.5)
        ax.set_ylabel("Gain (%)", fontweight="normal", labelpad=0.5)
        ax.tick_params(axis="both", which="major", pad=1.0)
        ax.tick_params(axis="x", which="minor", width=0.55, length=1.4)
        _boxed_axes(ax, grid=True, minor_x=True)

        legend = ax.legend(
            loc="lower left",
            bbox_to_anchor=(0.030, 0.060),
            ncol=3,
            frameon=True,
            fancybox=False,
            framealpha=0.90,
            facecolor="white",
            edgecolor="#BDBDBD",
            handlelength=1.00,
            handletextpad=0.22,
            columnspacing=0.40,
            borderpad=0.18,
            labelspacing=0.15,
        )
        legend.get_frame().set_linewidth(0.50)
        for line in legend.get_lines():
            line.set_linewidth(1.45)
            line.set_markersize(1.8)

        fig.tight_layout(pad=0.12)
        name = "fig-exp2b"
        for ext in ("pdf", "png"):
            fig.savefig(
                OUT_DIR / f"{name}.{ext}",
                facecolor="white",
                edgecolor="none",
                bbox_inches="tight",
                pad_inches=0.002,
                dpi=700 if ext == "png" else None,
            )
        try:
            pgf_path = OUT_DIR / f"{name}.pgf"
            fig.savefig(pgf_path, facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.002)
            pgf_path.write_text("\n".join(line.rstrip() for line in pgf_path.read_text().splitlines()) + "\n")
        except Exception as exc:
            print(f"  (PGF skipped for {name}: {exc})")
        plt.close(fig)
    print("wrote fig-exp2b")


def plot_exp2_gain_overview_with_detail(layout: str = "horizontal") -> None:
    if layout not in {"horizontal", "stacked"}:
        raise ValueError(f"unknown Exp. 2 overview layout: {layout}")
    best = pd.read_csv(EXP2 / "exp2_best_esn.csv")
    trials = pd.read_csv(EXP2 / "exp2_trials.csv")
    present = set(best["dataset_key"].unique())
    order = [key for key in cross.MAIN_DATASETS if key in present]
    detail_key = "Lorenz96_K6"
    qrc_color = "#1D9E75"
    esn_models = [
        ("esn_feature_matched", "ESN-61", "#F6B8B8", 1.95),
        ("esn_strong_200", "ESN-200", "#F28E8E", 1.95),
        ("esn_strong_500", "ESN-500", "#E24B4A", 2.05),
        ("esn_strong_1000", "ESN-1000", "#C73535", 1.95),
        ("esn_strong_2000", "ESN-2000", "#A32D2D", 2.05),
        ("esn_strong_5000", "ESN-5000", "#791F1F", 2.15),
    ]
    curve_rc = BOXED_PHYSICS_RC | {
        "figure.dpi": 350,
        "savefig.dpi": 700,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "font.size": 8.8,
        "axes.labelsize": 9.2,
        "xtick.labelsize": 8.1,
        "ytick.labelsize": 8.1,
        "legend.fontsize": 6.8,
        "font.weight": "normal",
        "axes.labelweight": "normal",
        "axes.linewidth": 0.95,
        "xtick.major.width": 0.95,
        "ytick.major.width": 0.95,
        "xtick.major.size": 3.3,
        "ytick.major.size": 3.3,
        "lines.linewidth": 1.55,
        "savefig.bbox": None,
        "savefig.pad_inches": 0.0,
    }
    with plt.rc_context(curve_rc):
        common_spine_lw = 0.95
        common_axis_lw = 0.95
        common_line_lw = 1.55
        common_marker_size = 3.35
        common_legend_marker = 3.30
        if layout == "horizontal":
            fig = plt.figure(figsize=(6.85, 2.52), dpi=350, facecolor="white")
            gs = fig.add_gridspec(
                1,
                2,
                left=0.078,
                right=0.992,
                top=0.925,
                bottom=0.235,
                wspace=0.235,
                width_ratios=[1.00, 1.00],
            )
            ax = fig.add_subplot(gs[0, 0])
            ax_detail = fig.add_subplot(gs[0, 1])
            name = "fig-exp2-overview-detail"
        else:
            fig = plt.figure(figsize=(2.62, 4.56), dpi=350, facecolor="white")
            gs = fig.add_gridspec(
                2,
                1,
                left=0.205,
                right=0.970,
                top=0.965,
                bottom=0.090,
                hspace=0.465,
                height_ratios=[1.00, 1.00],
            )
            ax = fig.add_subplot(gs[0, 0])
            ax_detail = fig.add_subplot(gs[1, 0])
            name = "fig-exp2-overview-detail-stacked"
        if layout == "horizontal":
            ax.set_box_aspect(0.62)
            ax_detail.set_box_aspect(0.62)
        else:
            ax.set_box_aspect(1.0)
            ax_detail.set_box_aspect(1.0)

        for key in order:
            sub = best[best["dataset_key"] == key].sort_values("train_size")
            if sub.empty:
                continue
            x = sub["train_size"].to_numpy(dtype=float)
            gain = 100.0 * sub["relative_gain"].to_numpy(dtype=float)
            lo = 100.0 * sub["relative_ci95_low"].to_numpy(dtype=float)
            hi = 100.0 * sub["relative_ci95_high"].to_numpy(dtype=float)
            color = dataset_color(key)
            linewidth = common_line_lw
            alpha = 1.0 if key == detail_key else 0.88
            ax.fill_between(x, lo, hi, color=color, alpha=0.145 if key == detail_key else 0.105, linewidth=0, zorder=1)
            ax.plot(
                x,
                gain,
                color=color,
                marker="o",
                markersize=common_marker_size,
                markeredgewidth=0.55,
                markeredgecolor="white",
                linewidth=linewidth,
                alpha=alpha,
                solid_capstyle="round",
                label=dataset_label(key, compact=True).replace("Advection", "Adv."),
                zorder=4 if key == detail_key else 3,
            )

        ax.axhline(0, color="0.10", lw=common_spine_lw, zorder=2)
        ax.set_xlim(8, 104)
        ax.set_ylim(-410, 140)
        ax.set_yscale("symlog", linthresh=20, linscale=0.72, base=10)
        ax.set_xticks([10, 25, 50, 75, 100])
        ax.set_xticks(np.arange(10, 101, 10), minor=True)
        yticks = [-400, -100, -20, 0, 20, 100]
        ax.set_yticks(yticks)
        ax.set_yticklabels([f"{v:+d}%" if v > 0 else "0" if v == 0 else f"{v:d}%" for v in yticks])
        grid_major = dict(color="#D7D7D7", linewidth=0.95, alpha=0.82, linestyle=(0, (2.2, 2.2)), zorder=0)
        grid_minor = dict(color="#E7E7E7", linewidth=0.72, alpha=0.72, linestyle=(0, (1.5, 2.4)), zorder=0)
        ax.set_axisbelow(True)
        ax.grid(which="major", axis="both", **grid_major)
        ax.grid(which="minor", axis="x", **grid_minor)
        ax.set_xlabel("Training samples", labelpad=0.05, fontweight="normal")
        ax.set_ylabel("Gain (%)", labelpad=0.05, fontweight="normal")
        panel_label(ax, "a", x=0.5, y=-0.225, fontsize=10.0, ha="center", va="top")
        ax.tick_params(axis="both", which="major", pad=0.8)
        ax.tick_params(axis="x", which="minor", width=common_axis_lw * 0.75, length=3.3)
        _boxed_axes(ax, grid=False)
        legend = ax.legend(
            loc="lower left",
            bbox_to_anchor=(0.025, 0.025),
            ncol=3,
            frameon=True,
            fancybox=False,
            framealpha=0.90,
            facecolor="white",
            edgecolor="#BDBDBD",
            handlelength=1.25,
            handletextpad=0.38,
            columnspacing=0.50,
            borderaxespad=0.00,
            borderpad=0.25,
            labelspacing=0.16,
        )
        legend.get_frame().set_linewidth(0.80)
        for line in legend.get_lines():
            line.set_linewidth(1.55)
            line.set_markersize(common_legend_marker)
        detail_trials = trials[trials["dataset_key"] == detail_key].copy()
        train_sizes = sorted(detail_trials["train_size"].unique().tolist())
        qrc_frame = (
            detail_trials[detail_trials["model"] == "full_symmetry_1111_qrc"][["seed", "train_size", "nrmse"]]
            .copy()
        )
        plotted_y: list[float] = []
        detail_curves: list[tuple[str, str, str, float, np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = []
        for model, label, color, lw in esn_models:
            frame = detail_trials[detail_trials["model"] == model]
            grouped = frame.groupby("train_size")["nrmse"].agg(["mean", "std", "count"]).reindex(train_sizes)
            x = np.asarray(train_sizes, dtype=float)
            y = grouped["mean"].to_numpy(dtype=float)
            se = grouped["std"].to_numpy(dtype=float) / np.sqrt(grouped["count"].to_numpy(dtype=float))
            lo = y - 1.96 * se
            hi = y + 1.96 * se
            plotted_y.extend(lo[np.isfinite(lo)].tolist())
            plotted_y.extend(hi[np.isfinite(hi)].tolist())
            detail_curves.append((model, label, color, lw, x, y, lo, hi))

        qrc_grouped = qrc_frame.groupby("train_size")["nrmse"].agg(["mean", "std", "count"]).reindex(train_sizes)
        x_qrc = np.asarray(train_sizes, dtype=float)
        y_qrc = qrc_grouped["mean"].to_numpy(dtype=float)
        se_qrc = qrc_grouped["std"].to_numpy(dtype=float) / np.sqrt(qrc_grouped["count"].to_numpy(dtype=float))
        lo_qrc = y_qrc - 1.96 * se_qrc
        hi_qrc = y_qrc + 1.96 * se_qrc
        plotted_y.extend(lo_qrc[np.isfinite(lo_qrc)].tolist())
        plotted_y.extend(hi_qrc[np.isfinite(hi_qrc)].tolist())

        ymin = float(np.nanmin(plotted_y))
        ymax = float(np.nanmax(plotted_y))
        pad = 0.105 * (ymax - ymin)
        ax_detail.set_ylim(ymin - pad, ymax + pad)

        regime_boundary = float(train_sizes[5])
        ax_detail.axvspan(9.0, regime_boundary, color="#EAF7F1", alpha=0.95, zorder=0)
        ax_detail.axvspan(regime_boundary, 104.0, color="#FCEEEE", alpha=0.90, zorder=0)
        for _, label, color, lw, x, y, lo, hi in detail_curves:
            ax_detail.fill_between(x, lo, hi, color=color, alpha=0.135, linewidth=0, zorder=1)
            ax_detail.plot(
                x,
                y,
                color=color,
                marker="o",
                markersize=common_marker_size,
                markeredgewidth=0.45,
                markeredgecolor="white",
                linewidth=common_line_lw,
                alpha=0.98,
                label=label,
                zorder=3,
            )
        ax_detail.fill_between(x_qrc, lo_qrc, hi_qrc, color=qrc_color, alpha=0.145, linewidth=0, zorder=4)
        ax_detail.plot(
            x_qrc,
            y_qrc,
            color=qrc_color,
            marker="o",
            markersize=common_marker_size,
            markeredgewidth=0.55,
            markeredgecolor="white",
            linewidth=common_line_lw,
            solid_capstyle="round",
            label="QRC L96 K=6",
            zorder=5,
        )
        ax_detail.set_xlim(8, 104)
        ax_detail.set_xticks([10, 25, 50, 75, 100])
        ax_detail.set_xticks(np.arange(10, 101, 10), minor=True)
        ax_detail.set_xlabel("Training samples", labelpad=0.05, fontweight="normal")
        ax_detail.set_ylabel("NRMSE", labelpad=0.05, fontweight="normal")
        panel_label(ax_detail, "b", x=0.5, y=-0.225, fontsize=10.0, ha="center", va="top")
        ax_detail.tick_params(axis="both", which="major", pad=0.8)
        ax_detail.tick_params(axis="x", which="minor", width=common_axis_lw * 0.75, length=3.3)
        ax_detail.set_axisbelow(True)
        ax_detail.grid(which="major", axis="both", **grid_major)
        ax_detail.grid(which="minor", axis="x", **grid_minor)
        ax_detail.text(0.390, 0.925, "QRC better", transform=ax_detail.transAxes, ha="center", va="top", fontsize=7.2, color="#0B6E4F", fontweight="normal")
        ax_detail.text(0.945, 0.835, "ESN better", transform=ax_detail.transAxes, ha="right", va="top", fontsize=7.2, color="#8F1D1D", fontweight="normal")
        detail_legend = ax_detail.legend(
            loc="lower left",
            bbox_to_anchor=(0.025, 0.025),
            ncol=2,
            frameon=True,
            fancybox=False,
            framealpha=0.90,
            facecolor="white",
            edgecolor="#BDBDBD",
            fontsize=6.8,
            handlelength=1.25,
            handletextpad=0.38,
            columnspacing=0.60,
            borderaxespad=0.00,
            borderpad=0.25,
            labelspacing=0.16,
        )
        for line in detail_legend.get_lines():
            line.set_linewidth(1.55)
            line.set_markersize(common_legend_marker)
        _boxed_axes(ax_detail, grid=False)

        output_names = [name]
        if layout == "horizontal":
            output_names.append("fig-exp2-overview-detail-prstyle")
            output_names.append("fig-exp2-overview-detail-boxed")
        for output_name in output_names:
            for ext in ("pdf", "png"):
                fig.savefig(
                    OUT_DIR / f"{output_name}.{ext}",
                    facecolor="white",
                    edgecolor="none",
                    bbox_inches="tight",
                    pad_inches=0.012,
                    dpi=700 if ext == "png" else None,
                )
            try:
                pgf_path = OUT_DIR / f"{output_name}.pgf"
                fig.savefig(pgf_path, facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.012)
                pgf_path.write_text("\n".join(line.rstrip() for line in pgf_path.read_text().splitlines()) + "\n")
            except Exception as exc:
                print(f"  (PGF skipped for {output_name}: {exc})")
        plt.close(fig)
    print(f"wrote {name}")


def plot_exp2_realistic_k_matched_esn() -> None:
    best = pd.read_csv(EXP2_MATCHED_KS / "exp2_best_esn.csv")
    trials = pd.read_csv(EXP2_MATCHED_KS / "exp2_trials.csv")
    dataset_key = "KuramotoSivashinsky_K8"
    best = best[best["dataset_key"] == dataset_key].sort_values("train_size").copy()
    trials = trials[trials["dataset_key"] == dataset_key].copy()
    if best.empty or trials.empty:
        raise ValueError("missing matched ESN rerun rows for KuramotoSivashinsky_K8")

    train_sizes = best["train_size"].to_numpy(dtype=float)
    qrc = (
        trials[trials["model"] == "full_symmetry_1111_qrc"]
        .groupby("train_size")["nrmse"]
        .agg(["mean", "std", "count"])
        .reindex(best["train_size"])
    )
    untied = (
        trials[trials["model"] == "all_untied_0000_qrc"]
        .groupby("train_size")["nrmse"]
        .agg(["mean", "std", "count"])
        .reindex(best["train_size"])
    )
    esn = (
        trials[trials["model"] == "esn_feature_matched"]
        .groupby("train_size")["nrmse"]
        .agg(["mean", "std", "count"])
        .reindex(best["train_size"])
    )
    if qrc.isna().any().any() or untied.isna().any().any() or esn.isna().any().any():
        raise ValueError("matched ESN rerun has incomplete train-size coverage")

    qrc_mean = qrc["mean"].to_numpy(dtype=float)
    untied_mean = untied["mean"].to_numpy(dtype=float)
    esn_mean = esn["mean"].to_numpy(dtype=float)
    qrc_ci = 1.96 * qrc["std"].to_numpy(dtype=float) / np.sqrt(qrc["count"].to_numpy(dtype=float))
    untied_ci = 1.96 * untied["std"].to_numpy(dtype=float) / np.sqrt(untied["count"].to_numpy(dtype=float))
    esn_ci = 1.96 * esn["std"].to_numpy(dtype=float) / np.sqrt(esn["count"].to_numpy(dtype=float))
    gain = 100.0 * best["relative_gain"].to_numpy(dtype=float)
    gain_lo = 100.0 * best["relative_ci95_low"].to_numpy(dtype=float)
    gain_hi = 100.0 * best["relative_ci95_high"].to_numpy(dtype=float)
    qrc_seed = (
        trials[trials["model"] == "full_symmetry_1111_qrc"][["train_size", "seed", "nrmse"]]
        .sort_values(["train_size", "seed"])
        .copy()
    )
    untied_seed = (
        trials[trials["model"] == "all_untied_0000_qrc"][["train_size", "seed", "nrmse"]]
        .sort_values(["train_size", "seed"])
        .copy()
    )
    esn_seed = (
        trials[trials["model"] == "esn_feature_matched"][["train_size", "seed", "nrmse"]]
        .sort_values(["train_size", "seed"])
        .copy()
    )
    seed_gain = qrc_seed.merge(
        esn_seed,
        on=["train_size", "seed"],
        suffixes=("_qrc", "_esn"),
        validate="one_to_one",
    )
    seed_gain["gain"] = 100.0 * (seed_gain["nrmse_esn"] - seed_gain["nrmse_qrc"]) / seed_gain["nrmse_esn"]
    untied_seed_gain = untied_seed.merge(
        esn_seed,
        on=["train_size", "seed"],
        suffixes=("_untied", "_esn"),
        validate="one_to_one",
    )
    untied_seed_gain["gain"] = 100.0 * (
        untied_seed_gain["nrmse_esn"] - untied_seed_gain["nrmse_untied"]
    ) / untied_seed_gain["nrmse_esn"]
    untied_gain_stats = (
        untied_seed_gain.groupby("train_size")["gain"]
        .agg(["mean", "std", "count"])
        .reindex(best["train_size"])
    )
    untied_gain = untied_gain_stats["mean"].to_numpy(dtype=float)
    untied_gain_ci = 1.96 * untied_gain_stats["std"].to_numpy(dtype=float) / np.sqrt(
        untied_gain_stats["count"].to_numpy(dtype=float)
    )
    jitter_rng = np.random.default_rng(20260615)

    rc = BOXED_PHYSICS_RC | {
        "figure.dpi": 350,
        "savefig.dpi": 700,
        "font.size": 8.6,
        "axes.labelsize": 9.1,
        "xtick.labelsize": 7.3,
        "ytick.labelsize": 7.8,
        "legend.fontsize": 6.8,
        "axes.linewidth": 0.95,
        "lines.linewidth": 1.55,
        "savefig.bbox": None,
        "savefig.pad_inches": 0.0,
    }
    qrc_color = "#1D9E75"
    untied_color = "#E24B4A"
    esn_color = "#6A6A6A"
    with plt.rc_context(rc):
        fig = plt.figure(figsize=(3.38, 3.18), dpi=350, facecolor="white")
        gs = fig.add_gridspec(
            2,
            1,
            left=0.155,
            right=0.975,
            top=0.935,
            bottom=0.155,
            hspace=0.300,
            height_ratios=[1.38, 0.82],
        )
        ax_n = fig.add_subplot(gs[0, 0])
        ax_g = fig.add_subplot(gs[1, 0], sharex=ax_n)

        x_min, x_max = 9.0, 1320.0
        for ax in (ax_n, ax_g):
            ax.set_xscale("log")
            ax.set_xlim(x_min, x_max)
            _boxed_axes(ax, grid=False)
            ax.grid(which="major", axis="both", color="#D7D7D7", linewidth=0.82, alpha=0.82, linestyle=(0, (2.2, 2.2)), zorder=0)
            ax.grid(which="minor", axis="x", color="#E7E7E7", linewidth=0.55, alpha=0.60, linestyle=(0, (1.5, 2.4)), zorder=0)

        ax_n.set_ylim(0.017, 0.030)
        ax_n.set_yticks([0.017, 0.020, 0.025])
        qrc_seed_x = qrc_seed["train_size"].to_numpy(dtype=float) * np.exp(jitter_rng.uniform(-0.050, -0.008, size=len(qrc_seed)))
        esn_seed_x = esn_seed["train_size"].to_numpy(dtype=float) * np.exp(jitter_rng.uniform(0.008, 0.050, size=len(esn_seed)))
        ax_n.fill_between(train_sizes, qrc_mean - qrc_ci, qrc_mean + qrc_ci, color=qrc_color, alpha=0.14, linewidth=0, zorder=2)
        ax_n.fill_between(
            train_sizes,
            untied_mean - untied_ci,
            untied_mean + untied_ci,
            color=untied_color,
            alpha=0.11,
            linewidth=0,
            zorder=1.8,
        )
        ax_n.fill_between(train_sizes, esn_mean - esn_ci, esn_mean + esn_ci, color=esn_color, alpha=0.13, linewidth=0, zorder=1)
        ax_n.scatter(qrc_seed_x, qrc_seed["nrmse"].to_numpy(dtype=float), s=2.8, color=qrc_color, alpha=0.075, linewidths=0, zorder=2.5)
        untied_seed_x = untied_seed["train_size"].to_numpy(dtype=float) * np.exp(
            jitter_rng.uniform(-0.018, 0.018, size=len(untied_seed))
        )
        ax_n.scatter(
            untied_seed_x,
            untied_seed["nrmse"].to_numpy(dtype=float),
            s=2.6,
            color=untied_color,
            alpha=0.060,
            linewidths=0,
            zorder=2.3,
        )
        ax_n.scatter(esn_seed_x, esn_seed["nrmse"].to_numpy(dtype=float), s=2.8, color=esn_color, alpha=0.070, linewidths=0, zorder=2.4)
        ax_n.plot(
            train_sizes,
            qrc_mean,
            color=qrc_color,
            marker="o",
            markersize=3.2,
            markeredgewidth=0.50,
            markeredgecolor="white",
            label="Sym-QRC",
            zorder=4,
        )
        ax_n.plot(
            train_sizes,
            untied_mean,
            color=untied_color,
            linestyle=(0, (3.0, 1.7)),
            marker="o",
            markersize=2.8,
            markeredgewidth=0.45,
            markeredgecolor="white",
            label="QRC",
            zorder=3.5,
        )
        ax_n.plot(
            train_sizes,
            esn_mean,
            color=esn_color,
            marker="o",
            markersize=3.2,
            markeredgewidth=0.50,
            markeredgecolor="white",
            label="matched ESN-61",
            zorder=3,
        )
        ax_n.set_ylabel("NRMSE", labelpad=1.0)
        ax_n.tick_params(axis="x", labelbottom=False)
        ax_n.legend(
            loc="upper right",
            frameon=True,
            fancybox=False,
            framealpha=0.92,
            facecolor="white",
            edgecolor="#BDBDBD",
            borderpad=0.25,
            handlelength=1.35,
            handletextpad=0.38,
            labelspacing=0.18,
        ).get_frame().set_linewidth(0.55)
        panel_label(ax_n, "a", x=-0.110, y=0.998, fontsize=10.0)

        ax_g.axhline(0, color="0.10", lw=0.90, zorder=2)
        seed_gain_x = seed_gain["train_size"].to_numpy(dtype=float) * np.exp(jitter_rng.uniform(-0.034, 0.034, size=len(seed_gain)))
        ax_g.scatter(seed_gain_x, seed_gain["gain"].to_numpy(dtype=float), s=2.8, color="#1E1E1E", alpha=0.075, linewidths=0, zorder=1.6)
        untied_seed_gain_x = untied_seed_gain["train_size"].to_numpy(dtype=float) * np.exp(
            jitter_rng.uniform(-0.030, 0.030, size=len(untied_seed_gain))
        )
        ax_g.scatter(
            untied_seed_gain_x,
            untied_seed_gain["gain"].to_numpy(dtype=float),
            s=2.6,
            color=untied_color,
            alpha=0.060,
            linewidths=0,
            zorder=1.4,
        )
        ax_g.fill_between(train_sizes, gain_lo, gain_hi, color=qrc_color, alpha=0.15, linewidth=0, zorder=2)
        ax_g.fill_between(
            train_sizes,
            untied_gain - untied_gain_ci,
            untied_gain + untied_gain_ci,
            color=untied_color,
            alpha=0.10,
            linewidth=0,
            zorder=1.8,
        )
        ax_g.plot(
            train_sizes,
            gain,
            color=qrc_color,
            marker=None,
            zorder=4,
        )
        ax_g.scatter(
            train_sizes,
            gain,
            s=34,
            color=qrc_color,
            alpha=0.18,
            linewidths=0,
            zorder=4.6,
        )
        ax_g.scatter(
            train_sizes,
            gain,
            s=13,
            color=qrc_color,
            edgecolors="white",
            linewidths=0.45,
            zorder=5,
        )
        ax_g.plot(
            train_sizes,
            untied_gain,
            color=untied_color,
            linestyle=(0, (3.0, 1.8)),
            marker="o",
            markersize=3.0,
            markeredgewidth=0.45,
            markeredgecolor="white",
            zorder=3.5,
        )
        y_min_g = min(
            float(np.min(gain_lo)),
            float(seed_gain["gain"].min()),
            float(np.min(untied_gain - untied_gain_ci)),
            float(untied_seed_gain["gain"].min()),
        )
        y_max_g = max(
            float(np.max(gain_hi)),
            float(seed_gain["gain"].max()),
            float(np.max(untied_gain + untied_gain_ci)),
            float(untied_seed_gain["gain"].max()),
        )
        y_pad_g = 0.055 * (y_max_g - y_min_g)
        ax_g.set_ylim(min(y_min_g - y_pad_g, -13.0), y_max_g + y_pad_g)
        ax_g.set_yticks([-10, 0, 20, 40])
        ax_g.set_ylabel("Gain (%)", labelpad=1.0)
        ax_g.set_xlabel("Training samples", labelpad=0.8)
        panel_label(ax_g, "b", x=-0.110, y=1.060, fontsize=10.0)

        xticks = [10, 20, 50, 100, 200, 400, 800, 1200]
        ax_g.set_xticks(xticks)
        ax_g.set_xticklabels([str(t) for t in xticks])
        ax_g.tick_params(axis="both", which="major", pad=1.2)
        ax_n.tick_params(axis="both", which="major", pad=1.2)

        name = "fig-exp2-realistic-k-matched-esn"
        _save_all(fig, name, tight=True, pad=0.006)
        plt.close(fig)
    print("wrote fig-exp2-realistic-k-matched-esn")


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



def _draw_card_heatmap(
    card_ax: plt.Axes,
    horizons: list[int],
    trains: list[int],
    gain: np.ndarray,
    robust: np.ndarray,
    cmap: LinearSegmentedColormap,
    title: str,
    panel: str,
    show_ylabel: bool = True,
    show_xticklabels: bool = True,
) -> mpl.image.AxesImage:
    grid = gain.T
    mask = robust.T
    card_ax.set_axis_off()
    panel_label(card_ax, panel, x=0.018, y=0.945, fontsize=10.0)

    left = 0.165 if show_ylabel else 0.035
    width = 0.805 if show_ylabel else 0.935
    bottom = 0.105 if show_xticklabels else 0.055
    height = 0.815 if show_xticklabels else 0.865
    ax = card_ax.inset_axes([left, bottom, width, height])
    im = ax.imshow(grid, aspect="auto", cmap=cmap, vmin=-1, vmax=1, interpolation="nearest", origin="upper")
    rr, cc = np.where(mask)
    for r, c in zip(rr, cc):
        ax.plot(c, r, marker=".", color="#111111", markersize=1.55, markeredgewidth=0, linestyle="None")

    h_ticks = [i for i, _ in enumerate(horizons) if i % 5 == 0]
    if len(horizons) - 1 not in h_ticks:
        h_ticks.append(len(horizons) - 1)
    ax.set_xticks(h_ticks)
    if show_xticklabels:
        ax.set_xticklabels([horizons[i] for i in h_ticks])
    else:
        ax.set_xticklabels([])
    ax.set_yticks(range(len(trains)))
    ax.set_xlabel("")
    if show_ylabel:
        ax.set_yticklabels(trains)
        ax.set_ylabel("Train size", fontsize=7.2, fontweight="normal", labelpad=1.0)
    else:
        ax.set_yticklabels([])
        ax.set_ylabel("")
    ax.tick_params(axis="both", labelsize=6.8, length=2.0, width=0.65, direction="in", top=True, right=True)
    ax.set_xticks(np.arange(-0.5, len(horizons), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(trains), 1), minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=0.30, alpha=0.60)
    ax.tick_params(which="minor", bottom=False, left=False)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("0.15")
        spine.set_linewidth(0.65)
    return im


def plot_heatmap_cards_2x2() -> None:
    data = load_exp3_data()
    horizons = data["horizons"]
    trains = data["trains"]
    datasets = data["datasets"]
    cmap = soften_cmap(make_heatmap_cmap(), amount=0.24, name="symqrc_div_soft")
    preferred = ["Advection_K12", "Advection_K6", "Advection_K10", "Lorenz96_K10"]
    keys = [key for key in preferred if key in datasets]
    if len(keys) < 4:
        ranked = sorted(datasets, key=lambda key: int(datasets[key]["robust"].sum()), reverse=True)
        keys.extend(key for key in ranked if key not in keys)
    keys = keys[:4]

    with plt.rc_context(BOXED_PHYSICS_RC | {"font.size": 8.2, "axes.labelsize": 8.4, "xtick.labelsize": 7.2, "ytick.labelsize": 7.2}):
        fig = plt.figure(figsize=(6.20, 4.55), dpi=350, facecolor="white")
        gs = fig.add_gridspec(2, 2, left=0.026, right=0.992, top=0.988, bottom=0.030, hspace=0.070, wspace=0.060)
        ims = []
        for idx, key in enumerate(keys):
            row, col = divmod(idx, 2)
            ax = fig.add_subplot(gs[row, col])
            info = datasets[key]
            panel = chr(ord("a") + idx)
            ims.append(
                _draw_card_heatmap(
                    ax,
                    horizons,
                    trains,
                    info["gain"],
                    info["robust"],
                    cmap,
                    dataset_label(key, compact=False),
                    panel,
                    show_ylabel=(col == 0),
                    show_xticklabels=(row == 1),
                )
            )
        name = "fig-exp3"
        _save_all(fig, name, tight=True, pad=0.010)
        plt.close(fig)
    print("wrote fig-exp3")


def _robust_runs(horizons: list[int], robust_counts: np.ndarray, *, threshold: int) -> list[tuple[int, int]]:
    runs: list[tuple[int, int]] = []
    start: int | None = None
    prev: int | None = None
    for horizon, count in zip(horizons, robust_counts, strict=True):
        if int(count) >= threshold:
            if start is None:
                start = horizon
            prev = horizon
        elif start is not None and prev is not None:
            runs.append((start, prev))
            start = None
            prev = None
    if start is not None and prev is not None:
        runs.append((start, prev))
    return runs


def plot_exp3_lorenz96_k10_composite() -> None:
    dataset_key = "Lorenz96_K10"
    summary = pd.read_csv(EXP3 / "exp3_summary.csv")
    paired = pd.read_csv(EXP3 / "exp3_paired_vs_rf.csv")
    data = load_exp3_data()
    horizons = data["horizons"]
    trains = data["trains"]
    info = data["datasets"][dataset_key]
    cmap = make_heatmap_cmap()

    qrc_model = "ham_cyclic_rich_context_qrc_best_grid"
    rf_model = "classical_equiv_rf_best_61"
    qrc_color = "#1D9E75"
    rf_color = "#E24B4A"
    grid_color = "0.80"
    line_rc = BOXED_PHYSICS_RC | {
        "figure.dpi": 350,
        "savefig.dpi": 700,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "font.size": 8.8,
        "axes.titlesize": 9.2,
        "axes.labelsize": 9.2,
        "xtick.labelsize": 8.1,
        "ytick.labelsize": 8.1,
        "axes.linewidth": 0.95,
        "xtick.major.width": 0.95,
        "ytick.major.width": 0.95,
        "xtick.major.size": 3.3,
        "ytick.major.size": 3.3,
        "lines.linewidth": 1.55,
        "savefig.bbox": None,
        "savefig.pad_inches": 0.0,
    }

    with plt.rc_context(line_rc):
        fig = plt.figure(figsize=(3.95, 3.95), dpi=350, facecolor="white")
        # Fixed square axes: the plot boxes themselves are exactly 1:1.
        # Axis labels and tick labels sit outside these boxes and cannot distort them.
        panel_size = 0.375
        left_col = 0.085
        right_col = 0.585
        top_row = 0.565
        bottom_row = 0.075

        ax_a = fig.add_axes([left_col, top_row, panel_size, panel_size])
        heat = info["gain"].T
        robust = info["robust"].T
        ax_a.imshow(heat, aspect="auto", cmap=cmap, vmin=-1, vmax=1, interpolation="nearest", origin="upper")
        rr, cc = np.where(robust)
        if len(rr):
            ax_a.plot(cc, rr, ".", color="#111111", markersize=1.85, markeredgewidth=0, linestyle="None")
        h_to_col = {horizon: idx for idx, horizon in enumerate(horizons)}
        h_ticks = [i for i, horizon in enumerate(horizons) if horizon in {1, 6, 11, 21, 30}]
        ax_a.set_xticks(h_ticks)
        ax_a.set_xticklabels([horizons[i] for i in h_ticks])
        ax_a.set_yticks(range(len(trains)))
        ax_a.set_yticklabels(trains)
        ax_a.set_xticks(np.arange(-0.5, len(horizons), 1), minor=True)
        ax_a.set_yticks(np.arange(-0.5, len(trains), 1), minor=True)
        ax_a.grid(which="minor", color="white", linewidth=0.38, alpha=0.84)
        ax_a.tick_params(which="minor", bottom=False, left=False)
        ax_a.tick_params(axis="both", length=0, pad=1.2)
        ax_a.set_xlabel("horizon", labelpad=1.0)
        ax_a.set_ylabel("train", labelpad=1.0)
        legend_cmap = soften_cmap(cmap, amount=0.055, name="symqrc_div_legend_soft")
        legend_box = FancyBboxPatch(
            (0.772, 0.050),
            0.220,
            0.440,
            boxstyle="round,pad=0.010,rounding_size=0.010",
            transform=ax_a.transAxes,
            facecolor="white",
            edgecolor="none",
            alpha=0.86,
            linewidth=0,
            zorder=4,
        )
        ax_a.add_patch(legend_box)
        cax = ax_a.inset_axes([0.805, 0.205, 0.038, 0.255], transform=ax_a.transAxes)
        cax.set_zorder(6)
        cax.imshow(
            np.linspace(1.0, -1.0, 4096)[:, None],
            cmap=legend_cmap,
            vmin=-1,
            vmax=1,
            aspect="auto",
            interpolation="bicubic",
        )
        cax.set_xticks([])
        cax.set_yticks([])
        for spine in cax.spines.values():
            spine.set_visible(False)
        ax_a.text(0.858, 0.460, "+100", transform=ax_a.transAxes, ha="left", va="center", fontsize=5.0, color="0.08", zorder=7)
        ax_a.text(0.858, 0.333, "0", transform=ax_a.transAxes, ha="left", va="center", fontsize=5.0, color="0.08", zorder=7)
        ax_a.text(0.858, 0.205, "-100", transform=ax_a.transAxes, ha="left", va="center", fontsize=5.0, color="0.08", zorder=7)
        ax_a.plot([0.805], [0.105], ".", transform=ax_a.transAxes, color="#111111", markersize=3.4, clip_on=False, zorder=7)
        ax_a.text(0.834, 0.105, "robust", transform=ax_a.transAxes, ha="left", va="center", fontsize=5.0, color="0.08", zorder=7)
        for spine in ax_a.spines.values():
            spine.set_visible(True)
            spine.set_color("0.15")
            spine.set_linewidth(0.95)

        def draw_horizon_curves(ax: plt.Axes, horizon: int, panel: str) -> None:
            sub = summary[(summary["dataset_key"] == dataset_key) & (summary["horizon"] == horizon)].copy()
            qrc = sub[sub["model"] == qrc_model].sort_values("train_size")
            rf = sub[sub["model"] == rf_model].sort_values("train_size")
            if qrc.empty or rf.empty:
                raise ValueError(f"missing Exp. 3 summary rows for {dataset_key}, horizon {horizon}")
            for frame, color, label in [(rf, rf_color, "RF"), (qrc, qrc_color, "QRC")]:
                x_vals = frame["train_size"].to_numpy(dtype=float)
                y_vals = frame["mean_nrmse"].to_numpy(dtype=float)
                se = frame["std_nrmse"].to_numpy(dtype=float) / np.sqrt(frame["n"].to_numpy(dtype=float))
                lo = np.maximum(y_vals - 1.96 * se, 1e-8)
                hi = y_vals + 1.96 * se
                ax.fill_between(x_vals, lo, hi, color=color, alpha=0.18, linewidth=0, zorder=1)
                ax.plot(
                    x_vals,
                    y_vals,
                    color=color,
                    marker="o",
                    markersize=3.35,
                    markeredgewidth=0.50,
                    markeredgecolor="white",
                    linewidth=1.55,
                    label=label,
                    zorder=3,
                )
            ax.set_xscale("log")
            ax.set_yscale("log")
            ax.set_xlim(9, 1550)
            ax.set_xticks([10, 50, 200, 1200])
            ax.set_xticklabels(["10", "50", "200", "1200"])
            ax.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda value, _: f"{value:.2g}"))
            ax.yaxis.set_minor_formatter(mpl.ticker.NullFormatter())
            y_all = np.concatenate(
                [
                    qrc["mean_nrmse"].to_numpy(dtype=float),
                    rf["mean_nrmse"].to_numpy(dtype=float),
                ]
            )
            ax.set_ylim(float(np.min(y_all)) * 0.88, float(np.max(y_all)) * 1.10)
            ax.grid(True, which="both", color=grid_color, linestyle="--", linewidth=0.55, alpha=0.82)
            ax.set_xlabel("train", labelpad=1.0)
            ax.set_ylabel("NRMSE", labelpad=1.0)
            legend = ax.legend(
                loc="lower left",
                bbox_to_anchor=(0.030, 0.030),
                frameon=True,
                fontsize=6.8,
                title=f"h={horizon}",
                title_fontsize=6.8,
                handlelength=1.05,
                handletextpad=0.22,
                borderpad=0.18,
                borderaxespad=0.0,
                labelspacing=0.12,
                facecolor="white",
                edgecolor="0.72",
                framealpha=0.92,
                fancybox=False,
            )
            legend._legend_box.align = "left"
            _boxed_axes(ax, grid=False)

        ax_c = fig.add_axes([left_col, bottom_row, panel_size, panel_size])
        draw_horizon_curves(ax_c, 14, "c")

        ax_b = fig.add_axes([right_col, top_row, panel_size, panel_size])
        paired_ds = paired[paired["dataset_key"] == dataset_key].copy()
        profile = (
            paired_ds.groupby("horizon")
            .agg(max_gain=("relative_gain", "max"), robust_count=("robust_positive", "sum"))
            .reindex(horizons)
            .reset_index()
        )
        x = profile["horizon"].to_numpy(dtype=int)
        y = 100.0 * profile["max_gain"].to_numpy(dtype=float)
        robust_counts = profile["robust_count"].to_numpy(dtype=int)
        for start, end in _robust_runs(list(x), robust_counts, threshold=5):
            ax_b.axvspan(start - 0.5, end + 0.5, color=qrc_color, alpha=0.12, zorder=0)
        negative = y < 0.0
        if np.any(negative):
            start = None
            prev = None
            for horizon, is_negative in zip(x, negative, strict=True):
                if is_negative and start is None:
                    start = horizon
                if is_negative:
                    prev = horizon
                elif start is not None and prev is not None:
                    ax_b.axvspan(start - 0.5, prev + 0.5, color=rf_color, alpha=0.12, zorder=0)
                    start = None
                    prev = None
            if start is not None and prev is not None:
                ax_b.axvspan(start - 0.5, prev + 0.5, color=rf_color, alpha=0.12, zorder=0)
        ax_b.axhline(0, color="0.12", linewidth=0.85, zorder=2)
        ax_b.plot(x, y, color=qrc_color, marker="o", markersize=3.45, markeredgewidth=0.55, markeredgecolor="white", linewidth=1.85, zorder=3)
        ax_b.set_xlim(0.5, 31.5)
        ax_b.set_ylim(float(np.nanmin(y)) - 2.5, float(np.nanmax(y)) + 1.6)
        ax_b.set_xticks([1, 5, 10, 15, 20, 25, 30])
        ax_b.set_xlabel("horizon", labelpad=1.0)
        ax_b.set_ylabel("max gain (%)", labelpad=1.0)
        ax_b.yaxis.set_label_coords(-0.195, 0.5)
        ax_b.grid(True, color=grid_color, linestyle="--", linewidth=0.55, alpha=0.82)
        _boxed_axes(ax_b, grid=False)

        ax_d = fig.add_axes([right_col, bottom_row, panel_size, panel_size])
        draw_horizon_curves(ax_d, 3, "d")
        ax_d.set_ylabel("")

        for label, anchor_ax in [
            ("a", ax_a),
            ("b", ax_b),
            ("c", ax_c),
            ("d", ax_d),
        ]:
            bbox = anchor_ax.get_position()
            fig.text(
                bbox.x0 - 0.010,
                bbox.y1 + 0.006,
                f"({label})",
                ha="left",
                va="bottom",
                fontsize=10.0,
                fontweight="normal",
                color="#000000",
            )

        name = "fig-exp3-lorenz96-k10-composite"
        for ext in ("pdf", "png"):
            fig.savefig(
                OUT_DIR / f"{name}.{ext}",
                facecolor="white",
                edgecolor="none",
                bbox_inches="tight",
                pad_inches=0.015,
                dpi=700 if ext == "png" else None,
            )
        try:
            pgf_path = OUT_DIR / f"{name}.pgf"
            fig.savefig(pgf_path, facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.015)
            pgf_path.write_text("\n".join(line.rstrip() for line in pgf_path.read_text().splitlines()) + "\n")
        except Exception as exc:
            print(f"  (PGF skipped for {name}: {exc})")
        plt.close(fig)
    print("wrote fig-exp3-lorenz96-k10-composite")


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


def plot_exp4_static_timeseries_copies() -> None:
    sources = [
        (
            "fig-exp4-timeseries-sim",
            EXP4
            / "sim_small_advection_k6_train12_val6_test12_shot256"
            / "plots"
            / "exp4_timeseries_aligned_scrambled.png",
        ),
        (
            "fig-exp4-hardware-timeseries",
            EXP4
            / "hardware_ibm_advection_k6_train12_val6_test12_256"
            / "plots"
            / "hardware_timeseries_site2.png",
        ),
    ]
    rc = BOXED_PHYSICS_RC | {
        "font.size": 8.8,
        "axes.labelsize": 9.2,
        "xtick.labelsize": 8.1,
        "ytick.labelsize": 8.1,
    }
    with plt.rc_context(rc):
        for name, source in sources:
            if not source.exists():
                continue
            image = plt.imread(source)
            h, w = image.shape[:2]
            fig = plt.figure(figsize=(w / 700.0, h / 700.0), dpi=700, facecolor="white")
            ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
            ax.imshow(image)
            ax.set_axis_off()
            panel_label(ax, "a", x=0.012, y=0.982, fontsize=15.5)
            fig.savefig(OUT_DIR / f"{name}.pdf", facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.0)
            fig.savefig(
                OUT_DIR / f"{name}.png",
                facecolor="white",
                edgecolor="none",
                bbox_inches="tight",
                pad_inches=0.0,
                dpi=700,
            )
            plt.close(fig)
            print(f"wrote {name}")


def main() -> None:
    plot_exp1_realistic_k_composite()
    plot_exp6_measurement_budget_control()
    print(f"\nAll publication figures saved to: {OUT_DIR}")


if __name__ == "__main__":
    main()
