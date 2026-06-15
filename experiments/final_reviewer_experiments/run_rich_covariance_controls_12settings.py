"""Run and plot the 12-setting rich covariant observable-control study.

The control compares the orbit-complete 61-feature measurement layer against a
matched non-covariant reassignment with the same Pauli feature tensor. Scope:
Lorenz-96, Advection, and Kuramoto-Sivashinsky at K=6,8,10,12.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from types import SimpleNamespace

import matplotlib

matplotlib.use("Agg")

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

import run_exp4_measurement_visible_symmetry as exp4


ROOT = Path(__file__).resolve().parent
OUT_ROOT = ROOT / "rich_covariance_controls_12settings"
FIG_ROOT = ROOT / "publication_figures"
FIG_ROOT.mkdir(exist_ok=True)

DATASET_KEYS = [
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

LABELS = {
    "Lorenz96_K6": "L96 K=6",
    "Lorenz96_K8": "L96 K=8",
    "Lorenz96_K10": "L96 K=10",
    "Lorenz96_K12": "L96 K=12",
    "Advection_K6": "Adv. K=6",
    "Advection_K8": "Adv. K=8",
    "Advection_K10": "Adv. K=10",
    "Advection_K12": "Adv. K=12",
    "KuramotoSivashinsky_K6": "KS K=6",
    "KuramotoSivashinsky_K8": "KS K=8",
    "KuramotoSivashinsky_K10": "KS K=10",
    "KuramotoSivashinsky_K12": "KS K=12",
}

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
    "legend.fontsize": 7.0,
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
GRID = "#D9D9D9"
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


def make_heatmap_cmap() -> LinearSegmentedColormap:
    positions = (HEAT_POSITIONS - HEAT_POSITIONS[0]) / (HEAT_POSITIONS[-1] - HEAT_POSITIONS[0])
    return LinearSegmentedColormap.from_list("symqrc_div", list(zip(positions, HEAT_COLORS)), N=512)


def boxed(ax: plt.Axes, *, grid: bool = True) -> None:
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("0.15")
        spine.set_linewidth(0.95)
    ax.tick_params(axis="both", which="both", top=True, right=True)
    if grid:
        ax.grid(True, which="major", color=GRID, linestyle="--", linewidth=0.70, alpha=0.85)
        ax.grid(True, which="minor", color="#ECECEC", linestyle=":", linewidth=0.50, alpha=0.70)
        ax.set_axisbelow(True)


def panel_label(ax: plt.Axes, label: str) -> None:
    ax.text(-0.095, 1.025, f"({label})", transform=ax.transAxes, ha="left", va="bottom", fontsize=10.0, clip_on=False)


def run_one(dataset_key: str, args: argparse.Namespace) -> None:
    out_dir = OUT_ROOT / dataset_key
    done = out_dir / "exp4_paired_aligned_vs_scrambled_mean.csv"
    if done.exists() and not args.force:
        print(f"[rich-control] skip existing {dataset_key}", flush=True)
        return
    exp4.run(
        SimpleNamespace(
            out_dir=str(out_dir),
            dataset=dataset_key,
            n_seeds=args.n_seeds,
            train_sizes=args.train_sizes,
            n_val=args.n_val,
            n_test=args.n_test,
            batch_size=args.batch_size,
            noise_conditions=["exact"],
            n_scrambles=args.n_scrambles,
            cyclic_shift=args.cyclic_shift,
            scramble_seed=args.scramble_seed,
            qrc_seed_offset=args.qrc_seed_offset,
            noise_seed_offset=args.noise_seed_offset,
        )
    )


def aggregate_outputs() -> tuple[pd.DataFrame, pd.DataFrame]:
    overall_parts = []
    train_parts = []
    summary_parts = []
    for key in DATASET_KEYS:
        folder = OUT_ROOT / key
        overall_parts.append(pd.read_csv(folder / "exp4_paired_aligned_vs_scrambled_mean.csv"))
        train_parts.append(pd.read_csv(folder / "exp4_by_train_statistics.csv"))
        summary_parts.append(pd.read_csv(folder / "exp4_summary.csv"))
    overall = pd.concat(overall_parts, ignore_index=True)
    by_train = pd.concat(train_parts, ignore_index=True)
    summary = pd.concat(summary_parts, ignore_index=True)
    order = {key: i for i, key in enumerate(DATASET_KEYS)}
    for df in (overall, by_train, summary):
        df["dataset_order"] = df["dataset_key"].map(order)
        df.sort_values(["dataset_order", "train_size"] if "train_size" in df.columns else ["dataset_order"], inplace=True)
        df.drop(columns=["dataset_order"], inplace=True)
    OUT_ROOT.mkdir(exist_ok=True)
    overall.to_csv(OUT_ROOT / "rich_covariant_vs_noncovariant_overall.csv", index=False)
    by_train.to_csv(OUT_ROOT / "rich_covariant_vs_noncovariant_by_train.csv", index=False)
    summary.to_csv(OUT_ROOT / "rich_covariant_model_summary.csv", index=False)

    paper = overall.copy()
    paper["dataset_label"] = paper["dataset_key"].map(LABELS)
    paper["feature_dim"] = 61
    paper["readout_params"] = 61
    paper = paper[
        [
            "dataset_label",
            "dataset_key",
            "dataset",
            "K",
            "n_pairs",
            "baseline_mean_nrmse",
            "model_mean_nrmse",
            "relative_gain",
            "gain_pct",
            "ci95_pct",
            "win_rate",
            "p_wilcoxon",
            "q_value",
            "robust_positive",
            "feature_dim",
            "readout_params",
        ]
    ]
    paper.rename(
        columns={
            "baseline_mean_nrmse": "rich_noncovariant_mean_nrmse",
            "model_mean_nrmse": "rich_covariant_mean_nrmse",
            "relative_gain": "relative_gain_covariant_vs_noncovariant",
        },
        inplace=True,
    )
    paper.to_csv(OUT_ROOT / "rich_covariant_vs_noncovariant_paper_table.csv", index=False)
    return overall, by_train


def save_figure(fig: plt.Figure, name: str) -> None:
    for folder in (OUT_ROOT / "plots", FIG_ROOT):
        folder.mkdir(parents=True, exist_ok=True)
        fig.savefig(folder / f"{name}.pdf", bbox_inches="tight", pad_inches=0.012)
        fig.savefig(folder / f"{name}.png", bbox_inches="tight", pad_inches=0.012, dpi=700)
        try:
            fig.savefig(folder / f"{name}.pgf", bbox_inches="tight", pad_inches=0.012)
        except Exception as exc:
            print(f"PGF skipped for {folder / name}: {exc}", flush=True)


def plot(overall: pd.DataFrame, by_train: pd.DataFrame) -> None:
    overall = overall.set_index("dataset_key").loc[DATASET_KEYS].reset_index()

    gains = overall["relative_gain"].to_numpy(dtype=float) * 100.0
    ci_low = overall["relative_ci95_low"].to_numpy(dtype=float) * 100.0
    ci_high = overall["relative_ci95_high"].to_numpy(dtype=float) * 100.0
    labels = [LABELS[k] for k in overall["dataset_key"]]
    y = np.arange(len(labels))
    colors = [GREEN if g > 0 else RED for g in gains]

    with plt.rc_context(RC):
        fig = plt.figure(figsize=(4.85, 4.65))
        gs = fig.add_gridspec(1, 1, left=0.225, right=0.985, bottom=0.115, top=0.945)
        ax0 = fig.add_subplot(gs[0, 0])

        ax0.barh(y, gains, color=colors, edgecolor="0.15", linewidth=0.45, height=0.62, zorder=3)
        ax0.errorbar(
            gains,
            y,
            xerr=np.vstack([gains - ci_low, ci_high - gains]),
            fmt="none",
            ecolor="0.20",
            elinewidth=0.75,
            capsize=2.0,
            capthick=0.75,
            zorder=4,
        )
        for yi, g in zip(y, gains):
            if g >= 90.0:
                x_text = g - 1.8
                ha = "right"
                color = "white"
                bbox = None
            elif g >= 0:
                x_text = g + 1.2
                ha = "left"
                color = "0.10"
                bbox = None
            else:
                x_text = g * 0.52
                ha = "center"
                color = "white"
                bbox = dict(facecolor=RED, edgecolor="none", pad=0.05, alpha=0.92)
            ax0.text(
                x_text,
                yi,
                f"{g:+.1f}%",
                va="center",
                ha=ha,
                fontsize=8.0,
                color=color,
                zorder=9,
                bbox=bbox,
            )
        ax0.axvline(0, color="0.15", linewidth=0.95)
        ax0.set_yticks(y, labels)
        ax0.invert_yaxis()
        ax0.set_xlabel("Covariant gain vs non-covariant (%)")
        ax0.set_xlim(min(-24.0, ci_low.min() - 4.0), max(108.0, ci_high.max() + 10.0))
        ax0.minorticks_on()
        boxed(ax0)
        save_figure(fig, "fig-rich-covariant-control-12settings")
        plt.close(fig)


def write_readme(overall: pd.DataFrame) -> None:
    n = len(overall)
    robust = int(overall["robust_positive"].sum())
    positive = int((overall["relative_gain"] > 0).sum())
    mean_gain = float(overall["relative_gain"].mean() * 100.0)
    best = overall.loc[overall["relative_gain"].idxmax()]
    text = f"""# Rich Covariant Observable-Assignment Control

This folder contains the 12-setting matched control for measurement-visible
covariance. Scope: Lorenz-96, Advection, and Kuramoto-Sivashinsky at K=6, 8,
10, and 12.

Both models use the same symmetric Hamiltonian QRC, the same orbit-complete
61-dimensional Pauli feature tensor, the same readout parameter count, and the
same train/validation/test protocol. The control changes only whether the rich
observable channels remain in covariant cyclic order or are reassigned through
fixed non-cyclic site derangements.

Protocol:

- Seeds: 20 paired reservoir seeds.
- Train sizes: 100, 200, 400.
- Validation/test: 220/420.
- Noise condition: exact expectation values.
- Scrambles: 5 fixed non-cyclic derangements per non-bias feature channel.
- Feature dimension/readout parameters: 61/61.

Summary:

- Positive overall settings: {positive}/{n}.
- Strict robust-positive overall settings: {robust}/{n}.
- Mean overall covariant gain: {mean_gain:+.2f}%.
- Largest overall gain: {best['dataset_key']} with {best['gain_pct']} ({best['ci95_pct']}).

Files:

- `rich_covariant_vs_noncovariant_overall.csv`: 12-row paired overall table.
- `rich_covariant_vs_noncovariant_by_train.csv`: 36-row train-size table.
- `rich_covariant_vs_noncovariant_paper_table.csv`: compact paper-facing table.
- `rich_covariant_model_summary.csv`: model-level NRMSE summary.
- `plots/fig-rich-covariant-control-12settings.*`: paper-style summary figure.
- Per-dataset folders contain full `exp4_*` trial/statistical files and fixed scramble plans.

Claim boundary: this is not a hardware or quantum-advantage experiment. It is a
matched observable-assignment control showing whether the symmetry-compatible
orbit order remains useful after feature count, Pauli content, locality,
Hamiltonian, and readout are held fixed.
"""
    (OUT_ROOT / "README.md").write_text(text)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run 12-setting rich covariance controls.")
    parser.add_argument("--datasets", nargs="+", default=DATASET_KEYS, choices=DATASET_KEYS)
    parser.add_argument("--n_seeds", type=int, default=20)
    parser.add_argument("--train_sizes", nargs="+", type=int, default=[100, 200, 400])
    parser.add_argument("--n_val", type=int, default=220)
    parser.add_argument("--n_test", type=int, default=420)
    parser.add_argument("--batch_size", type=int, default=180)
    parser.add_argument("--n_scrambles", type=int, default=5)
    parser.add_argument("--cyclic_shift", type=int, default=1)
    parser.add_argument("--scramble_seed", type=int, default=20260514)
    parser.add_argument("--qrc_seed_offset", type=int, default=11100)
    parser.add_argument("--noise_seed_offset", type=int, default=20260514)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--plot_only", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    if not args.plot_only:
        for dataset_key in args.datasets:
            run_one(dataset_key, args)
    overall, by_train = aggregate_outputs()
    plot(overall, by_train)
    write_readme(overall)
    print(f"[rich-control] wrote {OUT_ROOT}", flush=True)


if __name__ == "__main__":
    main()
