"""Candidate mechanism plots built from finalized SymQRC paper artifacts.

These figures are intentionally not wired into the paper build. They provide
paper-style alternatives for visual selection, using only existing CSV result
artifacts from the 61-feature experiments.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Circle, Rectangle


ROOT = Path(__file__).resolve().parent
EXP1 = ROOT / "exp1_minimal_orbit_full_61"
EXP6 = ROOT / "exp6_measurement_budget_control"
OUT = ROOT / "publication_figures" / "candidate_mechanism"

NAVY = "#183A5A"
TEAL = "#1D9E75"
DARK_TEAL = "#085041"
MINT = "#DFF3EC"
RED = "#C94B4B"
GRAY = "#6E7781"
LIGHT_GRAY = "#D7DDE2"

FAMILY_COLORS = {
    "Advection": "#1D9E75",
    "Kuramoto-Sivashinsky": "#183A5A",
    "Lorenz-96": "#C94B4B",
}

SCHEMATIC_RC = {
    "font.family": "serif",
    "font.serif": ["Computer Modern Roman", "Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "cm",
    "font.size": 8.0,
    "axes.labelsize": 8.4,
    "axes.titlesize": 9.0,
    "xtick.labelsize": 7.6,
    "ytick.labelsize": 7.6,
    "legend.fontsize": 7.2,
    "axes.linewidth": 0.65,
    "xtick.major.width": 0.65,
    "ytick.major.width": 0.65,
    "xtick.major.size": 3.0,
    "ytick.major.size": 3.0,
    "lines.linewidth": 1.2,
}


def set_style() -> None:
    mpl.rcParams.update(
        {
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
            "font.size": 8.0,
            "axes.labelsize": 8.5,
            "axes.titlesize": 9.0,
            "xtick.labelsize": 7.5,
            "ytick.labelsize": 7.5,
            "legend.fontsize": 7.0,
            "figure.titlesize": 9.0,
            "axes.linewidth": 0.6,
            "xtick.major.width": 0.6,
            "ytick.major.width": 0.6,
            "xtick.major.size": 2.8,
            "ytick.major.size": 2.8,
            "lines.linewidth": 1.1,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.dpi": 180,
            "savefig.dpi": 360,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.025,
        }
    )


def save(fig: plt.Figure, stem: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{stem}.pdf")
    fig.savefig(OUT / f"{stem}.png")
    plt.close(fig)


def finish_axes(ax: plt.Axes, *, grid_axis: str = "y") -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if grid_axis:
        ax.grid(True, axis=grid_axis, color=LIGHT_GRAY, linewidth=0.55, alpha=0.55)
        ax.set_axisbelow(True)


def popcount(bits: str) -> int:
    return bits.count("1")


def is_parent(parent: str, child: str) -> bool:
    if popcount(child) != popcount(parent) + 1:
        return False
    return all(int(a) <= int(b) for a, b in zip(parent, child))


def plot_config_lattice() -> None:
    df = pd.read_csv(EXP1 / "minimal_orbit_ehor_summary.csv", dtype={"EHOR": str})
    df["EHOR"] = df["EHOR"].str.zfill(4)
    df["gain_pct"] = 100.0 * df["mean_gain"].astype(float)
    gain = df.set_index("EHOR")["gain_pct"].to_dict()
    pos = df.set_index("EHOR")["Pos."].to_dict()
    rank = df.set_index("EHOR")["Rank"].to_dict()

    order = {
        0: ["0000"],
        1: ["1000", "0100", "0010", "0001"],
        2: ["1100", "1010", "1001", "0110", "0101", "0011"],
        3: ["1110", "1101", "1011", "0111"],
        4: ["1111"],
    }
    xy: dict[str, tuple[float, float]] = {}
    for level, cfgs in order.items():
        spacing = 1.16
        xs = (np.arange(len(cfgs)) - (len(cfgs) - 1) / 2.0) * spacing
        for x, cfg in zip(xs, cfgs):
            xy[cfg] = (float(x), float(level))

    cmap = LinearSegmentedColormap.from_list("symqrc_gain", ["#F6FBF8", MINT, "#7CD0B5", TEAL, DARK_TEAL])
    norm = Normalize(vmin=0.0, vmax=max(gain.values()))
    highlight_edges = {("1001", "1011"), ("1011", "1111")}

    fig, ax = plt.subplots(figsize=(7.1, 3.35))
    ax.set_facecolor("white")

    cfgs = list(gain)
    for a in cfgs:
        for b in cfgs:
            if not is_parent(a, b):
                continue
            x0, y0 = xy[a]
            x1, y1 = xy[b]
            if (a, b) in highlight_edges:
                ax.plot([x0, x1], [y0, y1], color=TEAL, linewidth=2.0, zorder=1, solid_capstyle="round")
            else:
                ax.plot([x0, x1], [y0, y1], color="#C9D1D9", linewidth=0.7, zorder=0)

    for cfg in cfgs:
        x, y = xy[cfg]
        radius = 0.155 + 0.105 * max(gain[cfg], 0.0) / max(gain.values())
        edge_color = DARK_TEAL if cfg == "1111" else "#203040"
        edge_width = 2.0 if cfg == "1111" else 0.65
        circ = Circle((x, y), radius=radius, facecolor=cmap(norm(max(gain[cfg], 0.0))), edgecolor=edge_color, linewidth=edge_width, zorder=2)
        ax.add_patch(circ)
        ax.text(x, y + 0.012, cfg, ha="center", va="center", fontsize=7.8, color="#101820", fontweight="bold", zorder=3)
        ax.text(
            x,
            y - radius - 0.115,
            f"{gain[cfg]:+.1f}%\n{pos[cfg]}, r={rank[cfg]:.1f}",
            ha="center",
            va="top",
            fontsize=5.8,
            color="#3E4852",
            linespacing=1.05,
        )

    ax.text(-3.45, 4.33, "a", fontsize=10, fontweight="bold", ha="left", va="center")
    ax.text(-3.25, 4.33, "EHOR configuration lattice, 61 features/site", fontsize=9.0, ha="left", va="center", color="#111111")
    ax.text(-3.25, 4.08, "node fill/radius: mean NRMSE gain; labels: positive settings and average rank", fontsize=6.7, color=GRAY)
    ax.text(xy["1001"][0] + 0.12, 2.58, "add O", fontsize=6.5, color=TEAL, rotation=52, ha="left", va="center")
    ax.text(xy["1011"][0] + 0.12, 3.53, "complete", fontsize=6.5, color=TEAL, rotation=35, ha="left", va="center")

    sm = mpl.cm.ScalarMappable(norm=norm, cmap=cmap)
    cbar = fig.colorbar(sm, ax=ax, fraction=0.030, pad=0.015)
    cbar.set_label("mean gain (%)", fontsize=7.5)
    cbar.ax.tick_params(labelsize=7.0, length=2)

    ax.set_xlim(-3.65, 3.75)
    ax.set_ylim(-0.45, 4.52)
    ax.axis("off")
    save(fig, "candidate-config-lattice")


def family_label(name: str) -> str:
    if name == "Kuramoto-Sivashinsky":
        return "KS"
    if name == "Lorenz-96":
        return "L96"
    return name


def plot_budget_span() -> None:
    df = pd.read_csv(EXP6 / "exp6_budget_curve.csv")
    df["gain_pct"] = 100.0 * df["relative_gain"].astype(float)
    budgets = sorted(df["feature_budget_m"].unique())
    xpos = {m: i for i, m in enumerate(budgets)}

    fig, ax = plt.subplots(figsize=(3.45, 2.35))
    for (dataset, k), part in df.groupby(["dataset", "K"], sort=True):
        part = part.sort_values("feature_budget_m")
        color = FAMILY_COLORS[dataset]
        ax.plot(
            [xpos[m] for m in part["feature_budget_m"]],
            part["gain_pct"],
            color=color,
            alpha=0.18,
            linewidth=0.9,
            marker="o",
            markersize=2.2,
        )

    for dataset, part in df.groupby("dataset", sort=False):
        stats = part.groupby("feature_budget_m")["gain_pct"].agg(["mean", "min", "max"]).reindex(budgets)
        x = np.array([xpos[m] for m in budgets])
        color = FAMILY_COLORS[dataset]
        ax.fill_between(x, stats["min"], stats["max"], color=color, alpha=0.08, linewidth=0)
        ax.plot(x, stats["mean"], color=color, linewidth=1.8, marker="o", markersize=3.8, label=family_label(dataset))

    ax.axhline(0.0, color="#9AA2AA", linewidth=0.65)
    ax.set_xticks([xpos[m] for m in budgets])
    ax.set_xticklabels([str(m) for m in budgets])
    ax.set_xlabel("measured features per site")
    ax.set_ylabel("aligned gain over random (%)")
    ax.set_title("b  Measurement-budget control", loc="left", fontweight="bold", pad=4)
    ax.set_ylim(-2, 102)
    ax.legend(frameon=False, loc="upper left", ncol=1, handlelength=1.8, borderpad=0.1, labelspacing=0.35)
    finish_axes(ax)
    save(fig, "candidate-budget-span")


def plot_equivariance_error() -> None:
    df = pd.read_csv(EXP6 / "exp6_equivariance_errors.csv")
    keep = df[
        (df["feature_budget_m"] == 61)
        & (df["model"].isin(["O-aligned-61", "O-scrambled-61", "O-random-61"]))
    ].copy()
    order = ["O-aligned-61", "O-scrambled-61", "O-random-61"]
    labels = ["orbit-\naligned", "scrambled\n61", "random\n61"]
    colors = [TEAL, GRAY, RED]

    fig, ax = plt.subplots(figsize=(3.45, 2.35))
    values = [np.log10(keep.loc[keep["model"] == model, "equivariance_error"].to_numpy()) for model in order]
    bp = ax.boxplot(
        values,
        positions=np.arange(len(order)),
        widths=0.48,
        patch_artist=True,
        showfliers=False,
        medianprops={"color": "#111111", "linewidth": 0.9},
        whiskerprops={"color": "#4A5560", "linewidth": 0.8},
        capprops={"color": "#4A5560", "linewidth": 0.8},
    )
    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.32)
        patch.set_edgecolor(color)
        patch.set_linewidth(1.0)

    rng = np.random.default_rng(7)
    for i, (model, color) in enumerate(zip(order, colors)):
        vals = np.log10(keep.loc[keep["model"] == model, "equivariance_error"].to_numpy())
        if len(vals) > 240:
            vals = rng.choice(vals, size=240, replace=False)
        jitter = rng.normal(0.0, 0.035, size=len(vals))
        ax.scatter(np.full(len(vals), i) + jitter, vals, s=5, color=color, alpha=0.28, linewidths=0, zorder=2)

    medians = [np.median(v) for v in values]
    for i, median in enumerate(medians):
        ax.text(i, median + 0.42, f"{median:.1f}", ha="center", va="bottom", fontsize=6.6, color="#222222")

    ax.set_xticks(np.arange(len(order)))
    ax.set_xticklabels(labels)
    ax.set_ylabel(r"$\log_{10}$ equivariance error")
    ax.set_title("c  Commuting-square error", loc="left", fontweight="bold", pad=4)
    ax.set_ylim(-16.0, 1.0)
    ax.set_yticks([-15, -12, -9, -6, -3, 0])
    finish_axes(ax)
    save(fig, "candidate-equivariance-error")


def plot_overview() -> None:
    """Small contact sheet created from the same functions' source data."""
    df1 = pd.read_csv(EXP1 / "minimal_orbit_ehor_summary.csv", dtype={"EHOR": str})
    df1["EHOR"] = df1["EHOR"].str.zfill(4)
    df1["gain_pct"] = 100.0 * df1["mean_gain"].astype(float)
    top = df1.sort_values("gain_pct", ascending=False).head(8).sort_values("gain_pct")

    budget = pd.read_csv(EXP6 / "exp6_budget_curve.csv")
    budget["gain_pct"] = 100.0 * budget["relative_gain"].astype(float)
    err = pd.read_csv(EXP6 / "exp6_equivariance_errors.csv")
    err = err[(err["feature_budget_m"] == 61) & err["model"].isin(["O-aligned-61", "O-scrambled-61", "O-random-61"])].copy()
    err["log_error"] = np.log10(err["equivariance_error"])

    fig, axes = plt.subplots(1, 3, figsize=(7.1, 2.25), gridspec_kw={"width_ratios": [1.2, 1.3, 1.0]})

    ax = axes[0]
    colors = [TEAL if c == "1111" else "#86CDB9" if "1" in c else "#DDE4E8" for c in top["EHOR"]]
    ax.barh(top["EHOR"], top["gain_pct"], color=colors, edgecolor="none")
    ax.set_xlabel("mean gain (%)")
    ax.set_title("a  strongest EHOR nodes", loc="left", fontweight="bold", pad=3)
    finish_axes(ax)

    ax = axes[1]
    budgets = sorted(budget["feature_budget_m"].unique())
    xpos = {m: i for i, m in enumerate(budgets)}
    for dataset, part in budget.groupby("dataset", sort=False):
        stats = part.groupby("feature_budget_m")["gain_pct"].mean().reindex(budgets)
        ax.plot([xpos[m] for m in budgets], stats, marker="o", markersize=3, linewidth=1.5, color=FAMILY_COLORS[dataset], label=family_label(dataset))
    ax.set_xticks([xpos[m] for m in budgets])
    ax.set_xticklabels([str(m) for m in budgets])
    ax.set_xlabel("features/site")
    ax.set_ylabel("gain (%)")
    ax.set_title("b  budget response", loc="left", fontweight="bold", pad=3)
    ax.legend(frameon=False, loc="upper left")
    finish_axes(ax)

    ax = axes[2]
    order = ["O-aligned-61", "O-scrambled-61", "O-random-61"]
    labels = ["aligned", "scr.", "rand."]
    med = err.groupby("model")["log_error"].median().reindex(order)
    ax.bar(labels, med, color=[TEAL, GRAY, RED], alpha=0.75, edgecolor="none")
    ax.set_ylabel(r"$\log_{10}$ error")
    ax.set_title("c  symmetry error", loc="left", fontweight="bold", pad=3)
    ax.set_ylim(-16, 1)
    finish_axes(ax)

    fig.tight_layout(w_pad=1.0)
    save(fig, "candidate-mechanism-overview")


def plot_count_not_alignment_schematic() -> None:
    with mpl.rc_context(SCHEMATIC_RC):
        x = np.arange(13)
        orbit_channels = np.exp(-0.51 * x)
        random_channels = 1.0 - 0.015 * x

        fig, ax = plt.subplots(figsize=(3.55, 2.45))
        ax.plot(
            x,
            orbit_channels,
            color=TEAL,
            marker="o",
            markersize=3.8,
            linewidth=1.9,
            label="add orbit-related channels",
        )
        ax.plot(
            x,
            random_channels,
            color="#9AA2AA",
            marker="s",
            markersize=3.6,
            linewidth=1.8,
            label="add random channels",
        )
        ax.axhline(0.0, color="#B8BDC2", linestyle=":", linewidth=0.75)
        ax.annotate(
            "orbit closes $\\to$\nchannel becomes visible",
            xy=(12, orbit_channels[-1]),
            xytext=(5.5, 0.27),
            color=TEAL,
            fontsize=7.4,
            arrowprops={"arrowstyle": "->", "color": TEAL, "lw": 0.9},
        )
        ax.set_xlim(0, 12)
        ax.set_ylim(-0.05, 1.05)
        ax.set_xticks(np.arange(0, 13, 2))
        ax.set_xlabel("number of measured channels added")
        ax.set_ylabel(r"projection residual  $\min_w \|\Phi w-c\|^2$")
        ax.set_title(r"Why count $\ne$ alignment  (schematic, Eq. 11)", pad=6)
        ax.legend(frameon=False, loc="upper right", handlelength=2.2)
        finish_axes(ax, grid_axis="")
        save(fig, "candidate-count-vs-alignment-schematic")


def _cyclic_diagonal_field(n_time: int, n_site: int, *, phase: int, rng: np.random.Generator) -> np.ndarray:
    t = np.arange(n_time)[:, None]
    s = np.arange(n_site)[None, :]
    center = (0.82 * t + phase) % n_site
    wrapped = np.minimum(np.abs(s - center), n_site - np.abs(s - center))
    band = np.exp(-(wrapped**2) / (2.0 * 1.75**2))
    side = 0.32 * np.exp(-((wrapped - 4.3) ** 2) / (2.0 * 1.15**2))
    field = band - side + 0.035 * rng.normal(size=(n_time, n_site))
    return field


def plot_commuting_square_schematic() -> None:
    with mpl.rc_context(SCHEMATIC_RC):
        rng = np.random.default_rng(19)
        n_time, n_site = 15, 16
        base = _cyclic_diagonal_field(n_time, n_site, phase=1, rng=rng)
        shift_predict = np.roll(base, 3, axis=1)
        predict_shift = shift_predict.copy()

        broken_shift_predict = np.roll(base, 3, axis=1)
        vertical = 0.65 * np.sin(np.linspace(0.0, 5.0 * np.pi, n_site))[None, :]
        broken_predict_shift = 0.48 * rng.normal(size=(n_time, n_site)) + vertical
        broken_residual = base + 0.08 * rng.normal(size=(n_time, n_site))

        fig, axes = plt.subplots(2, 3, figsize=(4.95, 3.55))
        panels = [
            [base, shift_predict, predict_shift],
            [broken_residual, broken_shift_predict, broken_predict_shift],
        ]
        titles = ["residual  r(x)", "shift $\\circ$ predict", "predict $\\circ$ shift"]
        row_labels = [("ALIGNED", TEAL), ("BROKEN", RED)]

        vmax = max(abs(np.min(p)) for row in panels for p in row)
        vmax = max(vmax, max(abs(np.max(p)) for row in panels for p in row))
        for r in range(2):
            for c in range(3):
                ax = axes[r, c]
                ax.imshow(panels[r][c], cmap="RdBu", vmin=-vmax, vmax=vmax, interpolation="nearest", aspect="auto")
                ax.set_xticks([])
                ax.set_yticks([])
                for spine in ax.spines.values():
                    spine.set_visible(False)
                if r == 0:
                    ax.set_title(titles[c], pad=4)

        for r, (label, color) in enumerate(row_labels):
            axes[r, 0].text(
                -0.08,
                0.50,
                label,
                transform=axes[r, 0].transAxes,
                rotation=90,
                ha="center",
                va="center",
                color=color,
                fontsize=7.4,
            )

        for ax, color in [(axes[0, 2], TEAL), (axes[1, 2], RED)]:
            ax.add_patch(Rectangle((-0.5, -0.5), n_site, n_time, fill=False, edgecolor=color, linewidth=1.7, clip_on=False))

        axes[0, 2].text(
            0.50,
            -0.08,
            r"the two paths agree   ($\Delta=0.00$)",
            transform=axes[0, 2].transAxes,
            ha="center",
            va="top",
            color=TEAL,
            fontsize=6.9,
            fontweight="bold",
        )
        axes[1, 2].text(
            0.50,
            -0.08,
            r"the two paths differ   ($\Delta=0.67$)",
            transform=axes[1, 2].transAxes,
            ha="center",
            va="top",
            color=RED,
            fontsize=6.9,
            fontweight="bold",
        )

        fig.suptitle("Equivariance as a commuting square: shift$\\circ$predict vs predict$\\circ$shift  (schematic)", y=0.985, fontsize=8.8)
        fig.text(
            0.5,
            0.028,
            "rows = time,  columns = sites on the ring;  shift = cyclic rotation of the input field",
            ha="center",
            va="center",
            color="#666666",
            fontsize=6.9,
        )
        fig.tight_layout(rect=(0.02, 0.05, 0.995, 0.94), w_pad=1.1, h_pad=1.15)
        save(fig, "candidate-commuting-square-schematic")


def main() -> None:
    set_style()
    plot_config_lattice()
    plot_budget_span()
    plot_equivariance_error()
    plot_overview()
    plot_count_not_alignment_schematic()
    plot_commuting_square_schematic()


if __name__ == "__main__":
    main()
