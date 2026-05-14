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
OUT_DIR = ROOT / "publication_figures"
OUT_DIR.mkdir(exist_ok=True)


def make_heatmap_cmap() -> LinearSegmentedColormap:
    positions = (HEAT_POSITIONS - HEAT_POSITIONS[0]) / (HEAT_POSITIONS[-1] - HEAT_POSITIONS[0])
    return LinearSegmentedColormap.from_list("symqrc_div", list(zip(positions, HEAT_COLORS)), N=512)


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



def plot_exp1_advection_landscape_ieee_column() -> None:
    rows = _config_rows("Advection_K6")
    fig = plt.figure(figsize=(3.15, 3.15), dpi=350, facecolor="white")
    fig.patch.set_alpha(1.0)

    card_ax = fig.add_axes([0.000, 0.000, 1.000, 1.000])
    card_ax.set_axis_off()

    dot_ax = card_ax.inset_axes([0.030, 0.180, 0.150, 0.725])
    label_ax = card_ax.inset_axes([0.188, 0.180, 0.140, 0.725], sharey=dot_ax)
    bar_ax = card_ax.inset_axes([0.340, 0.180, 0.475, 0.725], sharey=dot_ax)
    gain_ax = card_ax.inset_axes([0.866, 0.180, 0.116, 0.725], sharey=dot_ax)
    axes = [dot_ax, label_ax, bar_ax, gain_ax]
    n = len(rows)
    y = np.arange(n)
    for ax in axes:
        ax.set_ylim(n - 0.5, -0.85)

    dot_ax.set_xlim(-0.5, 3.5)
    for ci, col in enumerate(["E", "H", "O", "R"]):
        dot_ax.text(ci, -0.48, col, ha="center", va="bottom", fontsize=6.60, fontweight="bold", color="0.16")
        for yi, row in zip(y, rows):
            active = int(row[col]) == 1
            dot_ax.scatter(
                ci,
                yi,
                s=10.5 if active else 7.0,
                c="#222222" if active else "white",
                edgecolors="#222222" if active else "0.72",
                linewidths=0.52,
                zorder=4,
                clip_on=False,
            )
    dot_ax.set_axis_off()

    label_ax.set_xlim(0, 1)
    for yi, row in zip(y, rows):
        label = _compact_configuration_label(str(row["label"]))
        if label == "Full E+H+O+R":
            label = "Full"
        weight = "bold" if row["baseline"] or str(row["label"]) == "Full symmetry" else "normal"
        label_ax.text(0.0, yi, label, ha="left", va="center", fontsize=5.85, fontweight=weight, color="0.16")
    label_ax.set_axis_off()

    bar_ax.set_xlim(-8, 94)
    for xpos in [0, 20, 40, 60, 80]:
        bar_ax.axvline(xpos, linestyle=":", linewidth=0.44, color="0.72", zorder=0)
    bar_ax.axvline(0, color="black", linewidth=0.88, zorder=1)
    for yi, row in zip(y, rows):
        gain = float(row["gain"])
        if row["baseline"]:
            bar_ax.scatter(0, yi, s=11.0, color="#3A3A36", zorder=5)
            continue
        color = "#1D9E75" if gain > 0 else "#E24B4A"
        edge = "#0F6E56" if gain > 0 else "#A32D2D"
        bar_ax.barh(yi, gain, height=0.43, color=color, edgecolor=edge, linewidth=0.42, alpha=0.94, zorder=2)
        bar_ax.errorbar(
            gain,
            yi,
            xerr=[[gain - float(row["ci_lo"])], [float(row["ci_hi"]) - gain]],
            fmt="none",
            ecolor=edge,
            elinewidth=0.70,
            capsize=1.10,
            capthick=0.70,
            zorder=3,
        )
    bar_ax.set_xticks([0, 20, 40, 60, 80])
    bar_ax.set_xticklabels(["0", "20", "40", "60", "80"], fontsize=5.85)
    bar_ax.set_yticks([])
    bar_ax.set_xlabel("NRMSE gain against baseline (%)", fontsize=9.10, fontweight="bold", labelpad=4.0)
    for spine in ("left", "right", "top"):
        bar_ax.spines[spine].set_visible(False)
    bar_ax.spines["bottom"].set_linewidth(1.25)
    bar_ax.tick_params(axis="x", length=3.1, width=1.10, pad=1.0)

    gain_ax.set_xlim(0, 1)
    gain_ax.text(0.82, -0.48, "gain", ha="right", va="bottom", fontsize=6.60, fontweight="bold", color="0.16")
    for yi, row in zip(y, rows):
        if row["baseline"]:
            gain_ax.text(0.82, yi, "ref.", ha="right", va="center", fontsize=5.80, style="italic", color="0.34")
            continue
        gain = float(row["gain"])
        gain_ax.text(
            0.82,
            yi,
            f"{gain:+.1f}%",
            ha="right",
            va="center",
            fontsize=5.80,
            fontweight="bold" if row["robust"] else "normal",
            color="0.16",
        )
        if row["robust"]:
            gain_ax.scatter(0.96, yi, s=8.2, color="#0F6E56", zorder=4, clip_on=False)
    gain_ax.set_axis_off()

    name = "fig-exp1"
    with plt.rc_context({"savefig.bbox": None, "savefig.pad_inches": 0.0}):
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
    print("wrote fig-exp1")



def plot_exp2_lowdata_vs_best_esn() -> None:
    df = pd.read_csv(EXP2 / "exp2_best_esn.csv")
    present = set(df["dataset_key"].unique())
    order = [key for key in cross.MAIN_DATASETS if key in present]
    ultra_rc = {
        "figure.dpi": 350,
        "savefig.dpi": 700,
        "lines.linewidth": 2.15,
        "axes.linewidth": 1.25,
        "font.size": 9.1,
        "axes.labelsize": 9.1,
        "xtick.labelsize": 7.7,
        "ytick.labelsize": 7.7,
        "legend.fontsize": 5.30,
        "xtick.major.width": 1.10,
        "ytick.major.width": 1.10,
        "xtick.major.size": 3.1,
        "ytick.major.size": 3.1,
    }
    with plt.rc_context(ultra_rc):
        fig, ax = plt.subplots(figsize=(3.15, 2.35), dpi=350, facecolor="white")

        for key in order:
            sub = df[df["dataset_key"] == key].sort_values("train_size")
            if sub.empty:
                continue
            x = sub["train_size"].to_numpy(dtype=float)
            gain = 100.0 * sub["relative_gain"].to_numpy(dtype=float)
            lo = 100.0 * sub["relative_ci95_low"].to_numpy(dtype=float)
            hi = 100.0 * sub["relative_ci95_high"].to_numpy(dtype=float)
            color = dataset_color(key)
            ax.fill_between(x, lo, hi, color=color, alpha=0.090, linewidth=0, zorder=1)
            ax.plot(
                x,
                gain,
                color=color,
                marker="o",
                markersize=1.75,
                markeredgewidth=0,
                markevery=1,
                solid_capstyle="round",
                label=dataset_label(key, compact=True),
                zorder=3,
            )

        ax.axhline(0, color="0.12", lw=1.05, zorder=2)
        ax.set_xlim(9, 101.0)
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
            bbox_to_anchor=(0.025, 0.055),
            ncol=3,
            frameon=True,
            fancybox=False,
            framealpha=0.92,
            facecolor="white",
            edgecolor="#BDBDBD",
            handlelength=1.05,
            handletextpad=0.28,
            columnspacing=0.46,
            borderpad=0.22,
            labelspacing=0.20,
        )
        legend.get_frame().set_linewidth(0.55)
        for line in legend.get_lines():
            line.set_linewidth(1.55)
            line.set_markersize(1.9)

        fig.tight_layout(pad=0.18)
        name = "fig-exp2"
        fig.savefig(OUT_DIR / f"{name}.pdf", facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.002)
        fig.savefig(OUT_DIR / f"{name}.png", facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.002, dpi=700)
        try:
            pgf_path = OUT_DIR / f"{name}.pgf"
            fig.savefig(pgf_path, facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.002)
            pgf_path.write_text("\n".join(line.rstrip() for line in pgf_path.read_text().splitlines()) + "\n")
        except Exception as exc:
            print(f"  (PGF skipped for {name}: {exc})")
        plt.close(fig)
    print("wrote fig-exp2")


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
) -> mpl.image.AxesImage:
    grid = gain.T
    mask = robust.T
    robust_count = int(mask.sum())
    total = int(mask.size)

    card_ax.set_axis_off()
    card_ax.text(0.025, 0.900, title, ha="left", va="center", fontsize=8.15, fontweight="bold", color="0.06")
    card_ax.text(
        0.975,
        0.900,
        f"{robust_count}/{total}",
        ha="right",
        va="center",
        fontsize=7.85,
        color="#1F5E29",
        fontweight="bold",
    )

    ax = card_ax.inset_axes([0.108, 0.130, 0.860, 0.680])
    im = ax.imshow(grid, aspect="auto", cmap=cmap, vmin=-1, vmax=1, interpolation="nearest", origin="upper")
    rr, cc = np.where(mask)
    for r, c in zip(rr, cc):
        ax.plot(c, r, marker=".", color="#111111", markersize=1.55, markeredgewidth=0, linestyle="None")

    h_ticks = [i for i, _ in enumerate(horizons) if i % 5 == 0]
    if len(horizons) - 1 not in h_ticks:
        h_ticks.append(len(horizons) - 1)
    ax.set_xticks(h_ticks)
    ax.set_xticklabels([horizons[i] for i in h_ticks])
    ax.set_yticks(range(len(trains)))
    ax.set_yticklabels(trains)
    ax.set_xlabel("Forecast horizon", fontsize=6.30, fontweight="bold", labelpad=0.8)
    ax.set_ylabel("Train size", fontsize=6.30, fontweight="bold", labelpad=0.8)
    ax.tick_params(axis="both", labelsize=5.95, length=0)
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
    cmap = make_heatmap_cmap()
    preferred = ["Advection_K12", "Advection_K6", "Advection_K10", "Lorenz96_K10"]
    keys = [key for key in preferred if key in datasets]
    if len(keys) < 4:
        ranked = sorted(datasets, key=lambda key: int(datasets[key]["robust"].sum()), reverse=True)
        keys.extend(key for key in ranked if key not in keys)
    keys = keys[:4]

    fig = plt.figure(figsize=(6.30, 3.70), dpi=350, facecolor="white")
    legend_ax = fig.add_axes([0.040, 0.900, 0.920, 0.075])
    legend_ax.set_axis_off()
    legend_ax.set_xlim(0, 1)
    legend_ax.set_ylim(0, 1)
    legend_ax.text(0.000, 0.66, "QRC worse", ha="left", va="center", fontsize=7.70, fontweight="bold", color="0.18")
    legend_ax.imshow(np.linspace(-1, 1, 256)[None, :], cmap=cmap, vmin=-1, vmax=1, extent=[0.138, 0.325, 0.54, 0.81], aspect="auto")
    legend_ax.text(0.344, 0.66, "QRC better", ha="left", va="center", fontsize=7.70, fontweight="bold", color="0.18")
    legend_ax.text(0.138, 0.18, "-100%", ha="left", va="center", fontsize=6.90, color="0.20")
    legend_ax.text(0.232, 0.18, "0", ha="center", va="center", fontsize=6.90, color="0.20")
    legend_ax.text(0.325, 0.18, "+100%", ha="right", va="center", fontsize=6.90, color="0.20")
    legend_ax.scatter(0.716, 0.66, s=16, color="#2C2C2A")
    legend_ax.text(0.731, 0.66, "robust positive (q<0.05, CI>0)", ha="left", va="center", fontsize=7.70, fontweight="bold", color="0.18")

    gs = fig.add_gridspec(2, 2, left=0.040, right=0.990, top=0.862, bottom=0.060, hspace=0.105, wspace=0.060)
    ims = []
    for idx, key in enumerate(keys):
        ax = fig.add_subplot(gs[idx // 2, idx % 2])
        info = datasets[key]
        ims.append(_draw_card_heatmap(ax, horizons, trains, info["gain"], info["robust"], cmap, dataset_label(key, compact=False)))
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



def main() -> None:
    plot_exp1_advection_landscape_ieee_column()
    plot_exp2_lowdata_vs_best_esn()
    plot_heatmap_cards_2x2()
    print(f"\nAll publication figures saved to: {OUT_DIR}")


if __name__ == "__main__":
    main()
