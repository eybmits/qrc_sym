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
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import MaxNLocator
from matplotlib.transforms import blended_transform_factory

import datasets as cross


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
EXP4 = ROOT / "exp4_measurement_visible_symmetry"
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
        return {6: "#085041", 8: "#0F6E56", 10: "#1D9E75", 12: "#5DCAA5"}.get(k, "#1D9E75")
    if display == "Kuramoto-Sivashinsky":
        return {6: "#5DCAA5", 8: "#1D9E75", 10: "#0F6E56", 12: "#085041"}.get(k, "#1D9E75")
    if display == "Lorenz-96":
        return {6: "#E24B4A", 8: "#A32D2D", 10: "#9FE1CB", 12: "#5DCAA5"}.get(k, "#E24B4A")
    return "#791F1F"


def panel_label(ax: plt.Axes, label: str, *, x: float = -0.120, y: float = 1.030, fontsize: float = 16.0) -> None:
    ax.text(
        x,
        y,
        label.lower(),
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=fontsize,
        fontweight="bold",
        color="#000000",
        clip_on=False,
    )


def _matrix_column_label(dataset_key: str) -> str:
    display, k, _ = cross.DATASETS[dataset_key]
    short = {"Advection": "Adv", "Lorenz-96": "L96", "Kuramoto-Sivashinsky": "KS"}.get(display, display)
    return f"{short}\n{k}"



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
        {
            "font.size": 8.5,
            "axes.labelsize": 8.5,
            "xtick.labelsize": 6.2,
            "ytick.labelsize": 7.2,
            "legend.fontsize": 5.65,
            "axes.linewidth": 0.95,
            "xtick.major.width": 0.95,
            "ytick.major.width": 0.95,
            "xtick.major.size": 3.0,
            "ytick.major.size": 3.0,
        }
    ):
        fig, ax = plt.subplots(figsize=(3.50, 2.52), dpi=350, facecolor="white")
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
                linewidth=0.28,
                label=label,
                zorder=3,
            )
            ax.errorbar(
                x + offsets[conf_idx],
                gains,
                yerr=yerr,
                fmt="none",
                ecolor="0.18",
                elinewidth=0.36,
                capsize=0.75,
                capthick=0.36,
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
        ax.grid(axis="y", color="0.86", linewidth=0.45, zorder=0)
        ax.tick_params(axis="x", pad=1.0)
        ax.tick_params(axis="y", pad=1.0)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        ax.spines["left"].set_color("0.12")
        ax.spines["bottom"].set_color("0.12")

        legend = ax.legend(
            loc="upper center",
            bbox_to_anchor=(0.5, 1.15),
            ncol=5,
            frameon=False,
            handlelength=0.95,
            handletextpad=0.26,
            columnspacing=0.48,
            borderaxespad=0.0,
        )
        for patch in legend.get_patches():
            patch.set_height(4.0)
            patch.set_width(7.4)

        fig.tight_layout(pad=0.12)
    name = "fig-exp1"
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
    print("wrote fig-exp1")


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
    groups = [("single", 1, 4), ("pairs", 5, 10), ("triples", 11, 14)]
    colors = {
        "baseline": "#8A8F96",
        "positive": "#5DCAA5",
        "negative": "#E24B4A",
        "full": "#085041",
    }
    rc = {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "mathtext.fontset": "dejavusans",
        "figure.dpi": 350,
        "savefig.dpi": 700,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "font.size": 10.4,
        "axes.labelsize": 10.8,
        "xtick.labelsize": 10.0,
        "ytick.labelsize": 9.6,
        "axes.titlesize": 10.8,
        "font.weight": "normal",
        "axes.labelweight": "normal",
        "axes.titleweight": "normal",
        "axes.linewidth": 2.05,
        "lines.linewidth": 2.85,
        "lines.markersize": 4.05,
        "patch.linewidth": 0.85,
        "xtick.major.width": 1.90,
        "ytick.major.width": 1.90,
        "xtick.major.size": 4.9,
        "ytick.major.size": 4.9,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#0A0A0A",
        "axes.labelcolor": "#000000",
        "text.color": "#000000",
        "xtick.color": "#0A0A0A",
        "ytick.color": "#0A0A0A",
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
        ax.bar(x, gains, color=bar_colors, edgecolor="white", linewidth=0.70, zorder=3)
        ax.axhline(0, color="#000000", lw=2.05, zorder=2)
        ax.grid(axis="y", color="0.84", alpha=0.92, lw=0.82, zorder=0)
        ax.set_axisbelow(True)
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
            full_idx,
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
        bracket_y_top = -0.040
        bracket_y_bot = -0.077
        text_y = -0.102
        for label, start, end in groups:
            ax.plot(
                [start - 0.35, start - 0.35, end + 0.35, end + 0.35],
                [bracket_y_top, bracket_y_bot, bracket_y_bot, bracket_y_top],
                transform=trans,
                color="#000000",
                lw=1.05,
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
                fontsize=5.9,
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
                linewidths=0.36,
                zorder=3,
            )
            ax.scatter([xpos], [np.median(vals)], marker="_", s=210, color="#000000", linewidth=2.35, zorder=4)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["baseline", "full sym."], fontsize=6.5, fontweight="normal")
        ax.set_xlim(-0.50, 1.50)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
        ax.grid(axis="y", color="0.84", alpha=0.92, lw=0.82, zorder=0)
        ax.set_axisbelow(True)

    with plt.rc_context(rc):
        fig, axes = plt.subplots(
            2,
            3,
            figsize=(4.85, 3.12),
            gridspec_kw=dict(
                hspace=0.400,
                wspace=0.260,
                height_ratios=[1.0, 1.0],
                left=0.112,
                right=0.992,
                bottom=0.118,
                top=0.905,
            ),
            facecolor="white",
        )
        for idx, dataset_key in enumerate(datasets):
            ax_bar = axes[0, idx]
            ax_dist = axes[1, idx]
            draw_bars(ax_bar, dataset_key)
            draw_distributions(ax_dist, dataset_key)
            panel_label(ax_bar, chr(ord("a") + idx), x=-0.165, y=1.045, fontsize=13.2)
            ax_bar.set_box_aspect(1.0)
            ax_dist.set_box_aspect(1.0)
            if idx == 0:
                ax_bar.set_ylabel("Gain vs baseline (%)", labelpad=2.0)
                ax_dist.set_ylabel("NRMSE", labelpad=2.0)

        name = "fig-exp1-k6-extra-juicy"
        for ext in ("pdf", "png"):
            fig.savefig(
                OUT_DIR / f"{name}.{ext}",
                facecolor="white",
                edgecolor="none",
                bbox_inches="tight",
                pad_inches=0.012,
                dpi=700 if ext == "png" else None,
            )
        try:
            pgf_path = OUT_DIR / f"{name}.pgf"
            fig.savefig(pgf_path, facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.012)
            pgf_path.write_text("\n".join(line.rstrip() for line in pgf_path.read_text().splitlines()) + "\n")
        except Exception as exc:
            print(f"  (PGF skipped for {name}: {exc})")
        plt.close(fig)
    print("wrote fig-exp1-k6-extra-juicy")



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
    swarm_rc = {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "figure.dpi": 350,
        "savefig.dpi": 700,
        "font.size": 10.4,
        "axes.titlesize": 12.0,
        "axes.labelsize": 9.4,
        "xtick.labelsize": 10.0,
        "ytick.labelsize": 9.6,
        "axes.linewidth": 2.25,
        "xtick.major.width": 2.10,
        "ytick.major.width": 2.10,
        "xtick.major.size": 5.2,
        "ytick.major.size": 5.2,
        "lines.linewidth": 3.35,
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
            fig.add_axes([0.155, 0.155, panel_w, panel_h]),
            fig.add_axes([0.620, 0.155, panel_w, panel_h]),
        ]
        fig.text(0.040, 0.360, "NRMSE", rotation=90, ha="center", va="center", fontsize=11.4, color="0.02")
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
                    s=31,
                    color=colors[label],
                    alpha=0.78,
                    linewidths=0,
                    zorder=3,
                )
                mean = float(np.mean(vals))
                ax.plot(
                    [xpos - 0.33, xpos + 0.33],
                    [mean, mean],
                    color="0.04",
                    linewidth=3.35,
                    solid_capstyle="butt",
                    zorder=5,
                )

            vals_all = panel["nrmse"].to_numpy(dtype=float)
            y_min = float(np.min(vals_all))
            y_max = float(np.max(vals_all))
            y_pad = max(0.009, 0.115 * (y_max - y_min))
            ax.set_ylim(y_min - y_pad, y_max + y_pad)
            panel_label(ax, chr(ord("a") + panel_idx), x=-0.155, y=1.015, fontsize=15.5)
            ax.set_xlim(-0.45, len(model_order) - 0.55)
            ax.set_xticks(np.arange(len(model_order)))
            if panel_idx in (2, 3):
                ax.set_xticklabels([label for _, label in model_order], rotation=42, ha="right", rotation_mode="anchor")
            else:
                ax.set_xticklabels([])
            ax.grid(axis="y", color="0.84", linewidth=1.25, zorder=0)
            ax.tick_params(axis="both", which="major", pad=2.0)
            for spine in ("top", "right"):
                ax.spines[spine].set_visible(False)
            ax.spines["left"].set_color("0.06")
            ax.spines["bottom"].set_color("0.06")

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


def plot_exp2_lowdata_gain_curves_b() -> None:
    df = pd.read_csv(EXP2 / "exp2_best_esn.csv")
    present = set(df["dataset_key"].unique())
    order = [key for key in cross.MAIN_DATASETS if key in present]
    curve_rc = {
        "font.family": "serif",
        "font.serif": ["Computer Modern Roman", "DejaVu Serif", "Times New Roman"],
        "mathtext.fontset": "cm",
        "figure.dpi": 350,
        "savefig.dpi": 700,
        "font.size": 8.8,
        "axes.labelsize": 9.2,
        "xtick.labelsize": 8.0,
        "ytick.labelsize": 8.0,
        "legend.fontsize": 5.2,
        "axes.linewidth": 1.15,
        "xtick.major.width": 1.05,
        "ytick.major.width": 1.05,
        "xtick.major.size": 3.2,
        "ytick.major.size": 3.2,
        "lines.linewidth": 1.75,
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
                markeredgewidth=0,
                solid_capstyle="round",
                label=dataset_label(key, compact=True),
                zorder=3,
            )

        ax.axhline(0, color="0.10", lw=0.90, zorder=2)
        ax.set_xlim(9, 108)
        ax.set_ylim(-410, 105)
        ax.set_yscale("symlog", linthresh=20, linscale=0.72, base=10)
        ax.set_xticks([10, 25, 50, 75, 100])
        ax.set_xticks(np.arange(10, 101, 10), minor=True)
        yticks = [-400, -100, -20, 0, 20, 100]
        ax.set_yticks(yticks)
        ax.set_yticklabels([f"{v:+d}%" if v > 0 else "0" if v == 0 else f"{v:d}%" for v in yticks])
        ax.set_xlabel("Training samples", fontweight="bold", labelpad=0.5)
        ax.set_ylabel("Gain (%)", fontweight="bold", labelpad=0.5)
        ax.tick_params(axis="both", which="major", pad=1.0)
        ax.tick_params(axis="x", which="minor", width=0.55, length=1.4)
        ax.grid(False)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)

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


def plot_exp2_gain_overview_with_detail() -> None:
    best = pd.read_csv(EXP2 / "exp2_best_esn.csv")
    trials = pd.read_csv(EXP2 / "exp2_trials.csv")
    present = set(best["dataset_key"].unique())
    order = [key for key in cross.MAIN_DATASETS if key in present]
    detail_key = "Lorenz96_K6"
    qrc_color = dataset_color(detail_key)
    esn_models = [
        ("esn_feature_matched", "ESN-61", "#9ECAE1", 1.95),
        ("esn_strong_200", "ESN-200", "#FDB863", 1.95),
        ("esn_strong_500", "ESN-500", "#F57C00", 2.05),
        ("esn_strong_1000", "ESN-1000", "#C5B0D5", 1.95),
        ("esn_strong_2000", "ESN-2000", "#6A3D9A", 2.05),
        ("esn_strong_5000", "ESN-5000", "#A65628", 2.15),
    ]
    curve_rc = {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "mathtext.fontset": "dejavusans",
        "figure.dpi": 350,
        "savefig.dpi": 700,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "font.size": 10.4,
        "axes.labelsize": 10.8,
        "xtick.labelsize": 10.0,
        "ytick.labelsize": 9.6,
        "legend.fontsize": 6.0,
        "font.weight": "normal",
        "axes.labelweight": "normal",
        "axes.linewidth": 2.05,
        "xtick.major.width": 1.90,
        "ytick.major.width": 1.90,
        "xtick.major.size": 4.9,
        "ytick.major.size": 4.9,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "lines.linewidth": 2.85,
        "savefig.bbox": None,
        "savefig.pad_inches": 0.0,
    }
    with plt.rc_context(curve_rc):
        common_spine_lw = 2.05
        common_axis_lw = 1.90
        common_line_lw = 2.85
        common_marker_size = 4.05
        common_legend_marker = 3.20
        fig = plt.figure(figsize=(4.25, 2.18), dpi=350, facecolor="white")
        gs = fig.add_gridspec(
            1,
            2,
            left=0.178,
            right=0.992,
            top=0.865,
            bottom=0.225,
            wspace=0.405,
            width_ratios=[1.00, 1.00],
        )
        ax = fig.add_subplot(gs[0, 0])
        ax_detail = fig.add_subplot(gs[0, 1])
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
                markeredgewidth=0,
                linewidth=linewidth,
                alpha=alpha,
                solid_capstyle="round",
                label=dataset_label(key, compact=True).replace("Advection", "Adv."),
                zorder=4 if key == detail_key else 3,
            )

        ax.axhline(0, color="0.10", lw=common_spine_lw, zorder=2)
        ax.set_xlim(8, 104)
        ax.set_ylim(-410, 105)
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
        ax.set_xlabel("Training samples", labelpad=1.0, fontweight="normal")
        ax.set_ylabel("Gain (%)", labelpad=1.0, fontweight="normal")
        panel_label(ax, "a", x=-0.130, y=1.035, fontsize=13.2)
        ax.tick_params(axis="both", which="major", pad=1.2)
        ax.tick_params(axis="x", which="minor", width=common_axis_lw * 0.75, length=3.3)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        for spine in ("left", "bottom"):
            ax.spines[spine].set_linewidth(common_spine_lw)
        legend = ax.legend(
            loc="lower left",
            bbox_to_anchor=(0.025, 0.025),
            ncol=3,
            frameon=True,
            fancybox=False,
            framealpha=0.90,
            facecolor="white",
            edgecolor="#BDBDBD",
            handlelength=0.18,
            handletextpad=0.18,
            columnspacing=0.18,
            borderaxespad=0.00,
            borderpad=0.12,
            labelspacing=0.06,
        )
        legend.get_frame().set_linewidth(0.80)
        for line in legend.get_lines():
            line.set_linestyle("None")
            line.set_linewidth(0.0)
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

        best_detail = best[best["dataset_key"] == detail_key].sort_values("train_size")
        best_gain = dict(zip(best_detail["train_size"].astype(int), best_detail["relative_gain"].astype(float), strict=False))
        edges = [train_sizes[0] - 0.5 * (train_sizes[1] - train_sizes[0])]
        edges += [0.5 * (a + b) for a, b in zip(train_sizes[:-1], train_sizes[1:], strict=False)]
        edges += [train_sizes[-1] + 0.5 * (train_sizes[-1] - train_sizes[-2])]
        for idx, train_size in enumerate(train_sizes):
            qrc_wins = best_gain.get(int(train_size), 0.0) > 0.0
            ax_detail.axvspan(
                max(9.0, edges[idx]),
                min(104.0, edges[idx + 1]),
                color="#EAF3FA" if qrc_wins else "#FCEEEE",
                alpha=0.95 if qrc_wins else 0.90,
                zorder=0,
            )
        for _, label, color, lw, x, y, lo, hi in detail_curves:
            ax_detail.fill_between(x, lo, hi, color=color, alpha=0.135, linewidth=0, zorder=1)
            ax_detail.plot(
                x,
                y,
                color=color,
                marker="o",
                markersize=common_marker_size,
                markeredgewidth=0,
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
            markeredgewidth=0,
            linewidth=common_line_lw,
            solid_capstyle="round",
            label="QRC L96 K=6",
            zorder=5,
        )
        ax_detail.set_xlim(8, 104)
        ax_detail.set_xticks([10, 25, 50, 75, 100])
        ax_detail.set_xticks(np.arange(10, 101, 10), minor=True)
        ax_detail.set_xlabel("Training samples", labelpad=1.0, fontweight="normal")
        ax_detail.set_ylabel("NRMSE", labelpad=1.0, fontweight="normal")
        panel_label(ax_detail, "b", x=-0.130, y=1.035, fontsize=13.2)
        ax_detail.tick_params(axis="both", which="major", pad=1.2)
        ax_detail.tick_params(axis="x", which="minor", width=common_axis_lw * 0.75, length=3.3)
        ax_detail.set_axisbelow(True)
        ax_detail.grid(which="major", axis="both", **grid_major)
        ax_detail.grid(which="minor", axis="x", **grid_minor)
        ax_detail.text(0.455, 0.930, "QRC better", transform=ax_detail.transAxes, ha="center", va="top", fontsize=5.8, color="#0B4F84", fontweight="normal")
        ax_detail.text(0.945, 0.835, "ESN better", transform=ax_detail.transAxes, ha="right", va="top", fontsize=5.8, color="#8F1D1D", fontweight="normal")
        detail_legend = ax_detail.legend(
            loc="lower left",
            bbox_to_anchor=(0.025, 0.025),
            ncol=2,
            frameon=True,
            fancybox=False,
            framealpha=0.90,
            facecolor="white",
            edgecolor="#BDBDBD",
            fontsize=5.85,
            handlelength=0.18,
            handletextpad=0.18,
            columnspacing=0.22,
            borderaxespad=0.00,
            borderpad=0.14,
            labelspacing=0.08,
        )
        for line in detail_legend.get_lines():
            line.set_linestyle("None")
            line.set_linewidth(0.0)
            line.set_markersize(common_legend_marker)
        for spine in ("top", "right"):
            ax_detail.spines[spine].set_visible(False)
        for spine in ("left", "bottom"):
            ax_detail.spines[spine].set_linewidth(common_spine_lw)

        name = "fig-exp2-overview-detail"
        for ext in ("pdf", "png"):
            fig.savefig(
                OUT_DIR / f"{name}.{ext}",
                facecolor="white",
                edgecolor="none",
                bbox_inches="tight",
                pad_inches=0.012,
                dpi=700 if ext == "png" else None,
            )
        try:
            pgf_path = OUT_DIR / f"{name}.pgf"
            fig.savefig(pgf_path, facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.012)
            pgf_path.write_text("\n".join(line.rstrip() for line in pgf_path.read_text().splitlines()) + "\n")
        except Exception as exc:
            print(f"  (PGF skipped for {name}: {exc})")
        plt.close(fig)
    print("wrote fig-exp2-overview-detail")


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
    panel_label(card_ax, panel, x=0.018, y=0.945, fontsize=11.8)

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
    ax.tick_params(axis="both", labelsize=6.8, length=0)
    ax.set_xticks(np.arange(-0.5, len(horizons), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(trains), 1), minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=0.30, alpha=0.60)
    ax.tick_params(which="minor", bottom=False, left=False)
    for spine in ax.spines.values():
        spine.set_visible(False)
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
    line_rc = {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "mathtext.fontset": "dejavusans",
        "figure.dpi": 350,
        "savefig.dpi": 700,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "font.size": 10.4,
        "axes.titlesize": 12.0,
        "axes.labelsize": 10.8,
        "xtick.labelsize": 10.0,
        "ytick.labelsize": 9.6,
        "axes.linewidth": 2.05,
        "xtick.major.width": 1.90,
        "ytick.major.width": 1.90,
        "xtick.major.size": 4.9,
        "ytick.major.size": 4.9,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "lines.linewidth": 2.85,
        "savefig.bbox": None,
        "savefig.pad_inches": 0.0,
    }

    with plt.rc_context(line_rc):
        fig = plt.figure(figsize=(3.95, 3.95), dpi=350, facecolor="white")
        gs = fig.add_gridspec(2, 2, left=0.122, right=0.972, top=0.948, bottom=0.115, hspace=0.380, wspace=0.430)

        panel_a = fig.add_subplot(gs[0, 0])
        panel_a.set_axis_off()
        ax_a = panel_a.inset_axes([0.000, 0.000, 1.000, 0.915])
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
        ax_a.grid(which="minor", color="white", linewidth=0.48, alpha=0.86)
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
        for spine in ("top", "right"):
            ax_a.spines[spine].set_visible(False)
        for spine in ("left", "bottom"):
            ax_a.spines[spine].set_visible(True)
            ax_a.spines[spine].set_linewidth(2.05)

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
                ax.fill_between(x_vals, lo, hi, color=color, alpha=0.22, linewidth=0, zorder=1)
                ax.plot(x_vals, y_vals, color=color, marker="o", markersize=3.85, markeredgewidth=0, linewidth=2.85, label=label, zorder=3)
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
            ax.grid(True, which="both", color=grid_color, linewidth=0.76, alpha=0.94)
            ax.set_xlabel("train", labelpad=1.0)
            ax.set_ylabel("NRMSE", labelpad=1.0)
            ax.text(
                0.085,
                1.020,
                f"h={horizon}",
                transform=ax.transAxes,
                ha="left",
                va="bottom",
                fontsize=10.4,
                fontweight="normal",
                color="#000000",
                clip_on=False,
            )
            ax.legend(
                loc="lower right",
                bbox_to_anchor=(0.970, 0.030),
                frameon=True,
                fontsize=6.8,
                handlelength=0.82,
                handletextpad=0.22,
                borderpad=0.18,
                borderaxespad=0.0,
                labelspacing=0.12,
                facecolor="white",
                edgecolor="0.72",
                framealpha=0.92,
                fancybox=False,
            )
            for spine in ("top", "right"):
                ax.spines[spine].set_visible(False)
            for spine in ("left", "bottom"):
                ax.spines[spine].set_linewidth(2.05)

        ax_c = fig.add_subplot(gs[1, 0])
        draw_horizon_curves(ax_c, 14, "c")

        ax_b = fig.add_subplot(gs[0, 1])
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
        ax_b.axhline(0, color="0.12", linewidth=1.90, zorder=2)
        ax_b.plot(x, y, color=qrc_color, marker="o", markersize=4.05, markeredgewidth=0, linewidth=2.95, zorder=3)
        ax_b.set_xlim(0.5, 31.5)
        ax_b.set_ylim(float(np.nanmin(y)) - 2.5, float(np.nanmax(y)) + 1.6)
        ax_b.set_xticks([1, 5, 10, 15, 20, 25, 30])
        ax_b.set_xlabel("horizon", labelpad=1.0)
        ax_b.set_ylabel("max gain (%)", labelpad=1.0)
        ax_b.yaxis.set_label_coords(-0.255, 0.5)
        ax_b.grid(True, color=grid_color, linewidth=0.76, alpha=0.94)
        for spine in ("top", "right"):
            ax_b.spines[spine].set_visible(False)
        for spine in ("left", "bottom"):
            ax_b.spines[spine].set_linewidth(2.05)

        ax_d = fig.add_subplot(gs[1, 1])
        draw_horizon_curves(ax_d, 3, "d")
        ax_d.set_ylabel("")

        for label, anchor_ax in [
            ("a", panel_a),
            ("b", ax_b),
            ("c", ax_c),
            ("d", ax_d),
        ]:
            bbox = anchor_ax.get_position()
            fig.text(
                bbox.x0 - 0.010,
                bbox.y1 + 0.006,
                label,
                ha="left",
                va="bottom",
                fontsize=13.2,
                fontweight="bold",
                color="#000000",
            )

        name = "fig-exp3-lorenz96-k10-composite"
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
    print("wrote fig-exp3-lorenz96-k10-composite")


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
    rc = {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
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
    plot_exp1_single_factor_vs_full()
    plot_exp1_k6_ehor_distributions()
    plot_exp2_lowdata_vs_best_esn()
    plot_exp2_lowdata_gain_curves_b()
    plot_exp2_gain_overview_with_detail()
    plot_heatmap_cards_2x2()
    plot_exp3_lorenz96_k10_composite()
    plot_exp4_static_timeseries_copies()
    print(f"\nAll publication figures saved to: {OUT_DIR}")


if __name__ == "__main__":
    main()
