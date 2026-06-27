from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import datasets as cross
import ehor_factorial_features as ehor
import esn_baselines as esn
import qrc_experiment_utils as rev
import run_exp2_low_data_qrc_vs_esn as exp2


ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "publication_figures"
OUT_DIR.mkdir(exist_ok=True)


MEDIUM_RC = {
    "font.family": "serif",
    "font.serif": ["Computer Modern Roman", "Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "cm",
    "font.size": 8.8,
    "axes.labelsize": 9.2,
    "xtick.labelsize": 8.1,
    "ytick.labelsize": 8.1,
    "axes.linewidth": 0.95,
    "lines.linewidth": 1.55,
    "lines.markersize": 3.3,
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
    "figure.dpi": 350,
    "savefig.dpi": 700,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.002,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
}

mpl.rcParams.update(MEDIUM_RC)


def panel_label(
    ax: plt.Axes,
    label: str,
    *,
    x: float = -0.080,
    y: float = 0.72,
    fontsize: float = 9.6,
    ha: str = "left",
    va: str = "center",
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


def _boxed_axes(ax: plt.Axes, *, grid: bool = True) -> None:
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("0.15")
        spine.set_linewidth(float(mpl.rcParams.get("axes.linewidth", 0.95)))
    ax.tick_params(axis="both", which="both", top=True, right=True)
    if grid:
        ax.grid(which="major", axis="both", color="0.83", linestyle="--", linewidth=0.65, alpha=0.80)
        ax.grid(which="minor", axis="both", color="0.90", linestyle="--", linewidth=0.45, alpha=0.75)
    ax.set_axisbelow(True)


@dataclass(frozen=True)
class TraceCase:
    dataset_key: str
    title: str
    seed: int
    train_size: int
    site: int
    esn_profile: str


CASES = [
    TraceCase("Advection_K6", "Advection $K=6$", seed=6, train_size=50, site=0, esn_profile="strong_500"),
    TraceCase("Lorenz96_K6", "Lorenz-96 $K=6$", seed=16, train_size=50, site=0, esn_profile="strong_1000"),
]

COLORS = {
    "truth": "#20201F",
    "ESN": "#E24B4A",
    "QRC": "#E24B4A",
    "Sym-QRC": "#1D9E75",
}

MATCHED_STYLE_COLORS = {
    "truth": "#20201F",
    "QRC": "#E24B4A",
    "Sym-QRC": "#1D9E75",
}

TRACE_MODELS = ["QRC", "Sym-QRC"]
TRACE_STEPS = 601


def _selected_esn_candidate(dataset_key: str, seed: int, train_size: int, profile: str) -> tuple[esn.EsnCandidate, int]:
    trials = pd.read_csv(ROOT / "exp2_low_data_qrc_vs_esn" / "exp2_trials.csv")
    row = trials[
        (trials["dataset_key"] == dataset_key)
        & (trials["seed"] == seed)
        & (trials["train_size"] == train_size)
        & (trials["model"] == f"esn_{profile}")
    ]
    if row.empty:
        raise ValueError(f"No selected ESN row for {dataset_key}, seed={seed}, train={train_size}, profile={profile}")
    r = row.iloc[0]
    display, K, _ = cross.DATASETS[dataset_key]
    candidates = exp2.esn_candidates_for_k(profile, K, "quick")
    for idx, candidate in enumerate(candidates):
        if (
            int(candidate.reservoir_size) == int(r["reservoir_size"])
            and np.isclose(candidate.spectral_radius, float(r["spectral_radius"]))
            and np.isclose(candidate.input_scale, float(r["input_scale"]))
            and np.isclose(candidate.leak, float(r["leak"]))
            and np.isclose(candidate.density, float(r["density"]))
        ):
            return candidate, idx
    raise ValueError(f"Could not map selected ESN row to candidate grid for {display}")


def _compute_case(case: TraceCase) -> tuple[pd.DataFrame, dict[str, float]]:
    display, K, maker = cross.DATASETS[case.dataset_key]
    train_grid = list(range(10, 101, 10))
    n_val = 220
    n_test = max(640, TRACE_STEPS)
    need = max(train_grid) + n_val + n_test
    X_raw, Y_raw, _ = maker(need)
    X, Y, _ = cross.normalize_xy(X_raw[:need], Y_raw[:need], max(train_grid))

    cfg_args = rev.make_base_args(K, train_grid, n_val, n_test, 180)
    tr = np.arange(case.train_size)
    val = np.arange(max(train_grid), max(train_grid) + n_val)
    test = np.arange(max(train_grid) + n_val, max(train_grid) + n_val + n_test)
    alphas = np.logspace(cfg_args.alpha_min_exp, cfg_args.alpha_max_exp, cfg_args.n_alphas)

    qrc_base = ehor.DecoupledEHQFM(
        K,
        cfg_args.patch_offsets,
        depth=cfg_args.ham_depth,
        seed=case.seed,
        encoding_tied=False,
        hamiltonian_tied=False,
        observable_orbits=False,
    )
    F_base = qrc_base.transform_site(X, batch_size=cfg_args.batch_size)
    pred_qrc, alpha_qrc = rev.fit_untied_prediction(F_base, X, Y, tr, val, test, alphas)

    qrc_sym = ehor.DecoupledEHQFM(
        K,
        cfg_args.patch_offsets,
        depth=cfg_args.ham_depth,
        seed=case.seed + 11100,
        encoding_tied=True,
        hamiltonian_tied=True,
        observable_orbits=True,
    )
    F_sym = qrc_sym.transform_site(X, batch_size=cfg_args.batch_size)
    pred_sym, alpha_sym = rev.fit_shared_prediction(F_sym, X, Y, tr, val, test, alphas)

    candidate, c_idx = _selected_esn_candidate(case.dataset_key, case.seed, case.train_size, case.esn_profile)
    F_esn = esn.esn_features(
        X,
        candidate,
        seed=20260508 + 100_000 * case.seed + 1000 * K + c_idx,
        washout=0,
    )
    pred_esn, alpha_esn, _ = esn.fit_esn_prediction(F_esn, X, Y, tr, val, test, alphas)

    true = Y[test]
    site = case.site
    metrics = {
        "ESN": esn.nrmse(pred_esn, true),
        "QRC": rev.base.nrmse(pred_qrc, true),
        "Sym-QRC": rev.base.nrmse(pred_sym, true),
        "alpha_ESN": float(alpha_esn),
        "alpha_QRC": float(alpha_qrc),
        "alpha_Sym-QRC": float(alpha_sym),
    }
    steps = np.arange(TRACE_STEPS)
    frame = pd.DataFrame(
        {
            "dataset_key": case.dataset_key,
            "dataset": display,
            "K": K,
            "seed": case.seed,
            "train_size": case.train_size,
            "site": site,
            "test_step": steps,
            "truth": true[:TRACE_STEPS, site],
            "ESN": pred_esn[:TRACE_STEPS, site],
            "QRC": pred_qrc[:TRACE_STEPS, site],
            "Sym-QRC": pred_sym[:TRACE_STEPS, site],
        }
    )
    for name in ["ESN", "QRC", "Sym-QRC"]:
        frame[f"abs_error_{name}"] = np.abs(frame[name] - frame["truth"])
    return frame, metrics


def _save_all(fig: plt.Figure, name: str) -> None:
    for ext in ("pdf", "png"):
        fig.savefig(OUT_DIR / f"{name}.{ext}", facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.002, dpi=700 if ext == "png" else None)
    try:
        pgf_path = OUT_DIR / f"{name}.pgf"
        fig.savefig(pgf_path, facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.002)
        pgf_path.write_text("\n".join(line.rstrip() for line in pgf_path.read_text().splitlines()) + "\n")
    except Exception as exc:
        print(f"  (PGF skipped for {name}: {exc})")


def _window_nrmse(truth: np.ndarray, pred: np.ndarray) -> float:
    denom = float(np.std(truth))
    if denom <= 1e-12:
        return float("nan")
    return float(np.sqrt(np.mean((pred - truth) ** 2)) / denom)


def plot_prediction_traces(start_step: int = 0, max_step: int = 100, output_name: str = "fig-timeseries") -> None:
    computed = [_compute_case(case) for case in CASES]
    trace_data = pd.concat([item[0] for item in computed], ignore_index=True)
    trace_data.to_csv(OUT_DIR / "fig_timeseries_trace_data.csv", index=False)
    start_step = int(max(0, start_step))
    max_step = int(max(start_step + 1, min(max_step, int(trace_data["test_step"].max()))))
    if max_step - start_step <= 60:
        tick_start = int(np.ceil(start_step / 10.0) * 10)
        step = 5 if max_step - start_step <= 30 else 10
        x_ticks = sorted(set([start_step, *range(tick_start, max_step + 1, step), max_step]))
    else:
        x_ticks = list(range(0, max_step + 1, 20))

    summary_rows = []
    for case, (_, metrics) in zip(CASES, computed):
        for model in ["ESN", "QRC", "Sym-QRC"]:
            summary_rows.append(
                {
                    "dataset_key": case.dataset_key,
                    "seed": case.seed,
                    "train_size": case.train_size,
                    "site": case.site,
                    "model": model,
                    "nrmse": metrics[model],
                    "alpha": metrics[f"alpha_{model}"],
                }
            )
    pd.DataFrame(summary_rows).to_csv(OUT_DIR / "fig_timeseries_summary.csv", index=False)

    with plt.rc_context(MEDIUM_RC):
        fig = plt.figure(figsize=(6.30, 3.00), dpi=350, facecolor="white")
        gs = fig.add_gridspec(
            4,
            2,
            height_ratios=[0.30, 0.48, 2.45, 0.74],
            left=0.060,
            right=0.990,
            top=0.982,
            bottom=0.120,
            hspace=0.060,
            wspace=0.120,
        )
        legend_ax = fig.add_subplot(gs[0, :])
        legend_ax.axis("off")
        header_axes = [fig.add_subplot(gs[1, i]) for i in range(2)]
        pred_axes = [fig.add_subplot(gs[2, i]) for i in range(2)]
        err_axes = [fig.add_subplot(gs[3, i], sharex=pred_axes[i]) for i in range(2)]

        handles = []
        labels = []
        for idx, (case, (frame, metrics), head_ax, ax, err_ax) in enumerate(zip(CASES, computed, header_axes, pred_axes, err_axes)):
            plot_frame = frame[(frame["test_step"] >= start_step) & (frame["test_step"] <= max_step)].copy()
            x = plot_frame["test_step"].to_numpy()
            lines = [
                ax.plot(x, plot_frame["truth"], color=COLORS["truth"], lw=1.75, solid_capstyle="round", label="truth", zorder=2)[0],
                ax.plot(x, plot_frame["QRC"], color=COLORS["QRC"], lw=1.25, alpha=0.82, solid_capstyle="round", label="QRC", zorder=3)[0],
                ax.plot(x, plot_frame["Sym-QRC"], color=COLORS["Sym-QRC"], lw=1.45, alpha=0.90, solid_capstyle="round", label="Sym-QRC", zorder=5)[0],
            ]
            if not handles:
                handles = lines
                labels = [line.get_label() for line in lines]

            head_ax.axis("off")
            panel_label(head_ax, chr(ord("a") + idx), x=-0.070, y=0.72, fontsize=9.8)
            head_ax.text(0.000, 0.72, case.title, transform=head_ax.transAxes, ha="left", va="center", fontsize=8.50, fontweight="normal")
            window_metrics = {
                model: _window_nrmse(plot_frame["truth"].to_numpy(), plot_frame[model].to_numpy())
                for model in TRACE_MODELS
            }
            metric_text = (
                f"NRMSE: QRC {window_metrics['QRC']:.3f}   "
                f"Sym {window_metrics['Sym-QRC']:.3f}"
            )
            head_ax.text(0.000, 0.17, metric_text, transform=head_ax.transAxes, ha="left", va="center", fontsize=7.00, color="0.32")

            y_cols = ["truth", *TRACE_MODELS]
            y_min = min(float(plot_frame[col].min()) for col in y_cols)
            y_max = max(float(plot_frame[col].max()) for col in y_cols)
            y_pad = 0.060 * (y_max - y_min + 1e-12)
            ax.set_ylim(y_min - y_pad, y_max + y_pad)
            ax.grid(False)
            ax.set_xlim(start_step, max_step)
            ax.set_xticks(x_ticks)
            ax.tick_params(axis="x", labelbottom=False)
            ax.tick_params(axis="y", pad=2)
            _boxed_axes(ax, grid=False)

            for model in TRACE_MODELS:
                err = plot_frame[f"abs_error_{model}"].to_numpy()
                err_ax.fill_between(x, err, 0, color=COLORS[model], alpha=0.12 if model != "Sym-QRC" else 0.10, lw=0)
                err_ax.plot(x, err, color=COLORS[model], lw=0.95, alpha=0.78 if model != "Sym-QRC" else 0.86)
            err_ax.grid(False)
            max_err = max(float(plot_frame[f"abs_error_{model}"].max()) for model in TRACE_MODELS)
            err_ax.set_ylim(0, max_err * 1.14 + 1e-12)
            err_ax.set_xlim(start_step, max_step)
            err_ax.set_xticks(x_ticks)
            err_ax.set_xlabel("test step", fontweight="normal", labelpad=1.0)
            err_ax.tick_params(axis="both", pad=2)
            _boxed_axes(err_ax, grid=False)

        pred_axes[0].set_ylabel("target", fontweight="normal", labelpad=4)
        err_axes[0].set_ylabel(r"$|\mathrm{err}|$", fontweight="normal", labelpad=3)
        pred_axes[1].set_yticklabels([])
        err_axes[1].set_yticklabels([])

        legend = legend_ax.legend(
            handles,
            labels,
            loc="center",
            ncol=4,
            frameon=False,
            handlelength=1.55,
            columnspacing=1.10,
            handletextpad=0.35,
        )
        for line in legend.get_lines():
            line.set_linewidth(2.00)

        _save_all(fig, output_name)
        plt.close(fig)
    print(f"wrote {OUT_DIR / f'{output_name}.pdf'}")


def _long_trace_ticks(start_step: int, max_step: int) -> list[int]:
    span = max_step - start_step
    if span >= 500:
        step = 200
    elif span >= 240:
        step = 100
    elif span > 60:
        step = 20
    else:
        step = 10
    tick_start = int(np.ceil(start_step / float(step)) * step)
    return sorted(set([start_step, *range(tick_start, max_step + 1, step), max_step]))


def plot_prediction_traces_offset_ladder(start_step: int = 0, max_step: int = 600, output_name: str = "fig-timeseries") -> None:
    computed = [_compute_case(case) for case in CASES]
    trace_data = pd.concat([item[0] for item in computed], ignore_index=True)
    trace_data.to_csv(OUT_DIR / "fig_timeseries_trace_data.csv", index=False)
    start_step = int(max(0, start_step))
    max_step = int(max(start_step + 1, min(max_step, int(trace_data["test_step"].max()))))
    x_ticks = _long_trace_ticks(start_step, max_step)

    summary_rows = []
    for case, (_, metrics) in zip(CASES, computed):
        for model in ["ESN", "QRC", "Sym-QRC"]:
            summary_rows.append(
                {
                    "dataset_key": case.dataset_key,
                    "seed": case.seed,
                    "train_size": case.train_size,
                    "site": case.site,
                    "model": model,
                    "nrmse": metrics[model],
                    "alpha": metrics[f"alpha_{model}"],
                }
            )
    pd.DataFrame(summary_rows).to_csv(OUT_DIR / "fig_timeseries_summary.csv", index=False)

    ladder_rc = MEDIUM_RC | {
        "font.size": 8.6,
        "axes.labelsize": 9.1,
        "xtick.labelsize": 7.3,
        "ytick.labelsize": 7.8,
        "legend.fontsize": 7.8,
        "axes.linewidth": 0.95,
        "xtick.major.width": 0.95,
        "ytick.major.width": 0.95,
        "xtick.minor.width": 0.70,
        "ytick.minor.width": 0.70,
        "xtick.major.size": 3.3,
        "ytick.major.size": 3.3,
        "xtick.minor.size": 2.0,
        "ytick.minor.size": 2.0,
        "lines.linewidth": 1.55,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.002,
    }

    with plt.rc_context(ladder_rc):
        fig = plt.figure(figsize=(3.48, 3.72), dpi=350, facecolor="white")
        gs = fig.add_gridspec(
            6,
            1,
            height_ratios=[0.20, 1.10, 0.38, 0.20, 1.10, 0.38],
            left=0.155,
            right=0.992,
            top=0.956,
            bottom=0.104,
            hspace=0.070,
        )
        lane_offsets = {"truth": 1.12, "QRC": 0.0, "Sym-QRC": -1.12}
        lane_styles = {
            "truth": dict(color=MATCHED_STYLE_COLORS["truth"], lw=1.28, ls="-", alpha=0.98),
            "truth_overlay": dict(color=MATCHED_STYLE_COLORS["truth"], lw=0.78, ls="-", alpha=0.72),
            "QRC": dict(color=MATCHED_STYLE_COLORS["QRC"], lw=1.18, ls=(0, (4.2, 1.7)), alpha=0.94),
            "Sym-QRC": dict(color=MATCHED_STYLE_COLORS["Sym-QRC"], lw=1.18, ls=(0, (4.2, 1.7)), alpha=0.96),
        }
        lane_labels = {"truth": "truth", "QRC": "QRC", "Sym-QRC": "Sym-QRC"}

        for idx, (case, (frame, _metrics)) in enumerate(zip(CASES, computed)):
            head_ax = fig.add_subplot(gs[3 * idx, 0])
            ax = fig.add_subplot(gs[3 * idx + 1, 0])
            err_ax = fig.add_subplot(gs[3 * idx + 2, 0], sharex=ax)
            head_ax.axis("off")
            plot_frame = frame[(frame["test_step"] >= start_step) & (frame["test_step"] <= max_step)].copy()
            x = plot_frame["test_step"].to_numpy()
            values = plot_frame[["truth", "QRC", "Sym-QRC"]].to_numpy(dtype=float)
            center = float(np.mean(plot_frame["truth"]))
            deviations = np.abs(values - center)
            scale = float(np.nanpercentile(deviations, 96.0))
            if scale <= 1e-12:
                scale = float(np.nanmax(deviations))
            if scale <= 1e-12:
                scale = 1.0

            window_metrics = {
                model: _window_nrmse(plot_frame["truth"].to_numpy(), plot_frame[model].to_numpy())
                for model in TRACE_MODELS
            }
            panel_label(head_ax, chr(ord("a") + idx), x=-0.130, y=0.54, fontsize=11.0)
            head_ax.text(
                0.020,
                0.54,
                case.title,
                transform=head_ax.transAxes,
                ha="left",
                va="center",
                fontsize=7.9,
                fontweight="bold",
                color="0.18",
                clip_on=False,
            )
            head_ax.text(
                0.405,
                0.54,
                f"NRMSE: QRC {window_metrics['QRC']:.3f}; Sym-QRC {window_metrics['Sym-QRC']:.3f}",
                transform=head_ax.transAxes,
                ha="left",
                va="center",
                fontsize=7.8,
                color="0.22",
                clip_on=False,
            )

            lane_gain = 0.46
            truth_lane = lane_gain * (plot_frame["truth"].to_numpy(dtype=float) - center) / scale
            ax.plot(x, truth_lane + lane_offsets["truth"], **lane_styles["truth"])
            for model in TRACE_MODELS:
                ax.plot(x, truth_lane + lane_offsets[model], **lane_styles["truth_overlay"])
                y = lane_gain * (plot_frame[model].to_numpy(dtype=float) - center) / scale + lane_offsets[model]
                ax.plot(x, y, **lane_styles[model])

            label_idx = min(len(x) - 1, max(0, int(round(0.135 * len(x)))))
            label_offsets = (
                {"truth": 0.175, "QRC": 0.185, "Sym-QRC": 0.185}
                if idx == 0
                else {"truth": -0.220, "QRC": -0.275, "Sym-QRC": 0.215}
            )
            for model in ["truth", "QRC", "Sym-QRC"]:
                y_ref = truth_lane + lane_offsets[model] if model == "truth" else lane_gain * (plot_frame[model].to_numpy(dtype=float) - center) / scale + lane_offsets[model]
                ax.text(
                    float(x[label_idx]) + 6.0,
                    float(y_ref[label_idx]) + label_offsets[model],
                    lane_labels[model],
                    fontsize=7.0,
                    color=lane_styles["truth"]["color"] if model == "truth" else lane_styles[model]["color"],
                    ha="left",
                    va="center",
                    bbox=dict(facecolor="white", edgecolor="none", alpha=0.72, pad=0.12),
                    zorder=10,
                )

            ax.set_ylim(-1.78, 1.78)
            ax.set_yticks([-1.12, 0.0, 1.12])
            ax.set_yticklabels([])
            ax.set_ylabel("target", fontweight="normal", labelpad=2.0)
            ax.tick_params(axis="x", labelbottom=False)
            ax.set_xlim(start_step, max_step)
            ax.set_xticks(x_ticks)
            _boxed_axes(ax, grid=False)
            ax.grid(which="major", axis="both", color="#D7D7D7", linewidth=0.78, alpha=0.82, linestyle=(0, (2.2, 2.2)), zorder=0)
            ax.grid(which="minor", axis="x", color="#E7E7E7", linewidth=0.54, alpha=0.60, linestyle=(0, (1.5, 2.4)), zorder=0)

            qrc_delta = (plot_frame["QRC"].to_numpy(dtype=float) - plot_frame["truth"].to_numpy(dtype=float)) / scale
            sym_delta = (plot_frame["Sym-QRC"].to_numpy(dtype=float) - plot_frame["truth"].to_numpy(dtype=float)) / scale
            err_ax.axhline(0.0, color="0.10", lw=0.90, zorder=1)
            err_ax.plot(x, qrc_delta, color=MATCHED_STYLE_COLORS["QRC"], lw=1.12, ls=(0, (4.2, 1.7)), alpha=0.94, zorder=3)
            err_ax.plot(x, sym_delta, color=MATCHED_STYLE_COLORS["Sym-QRC"], lw=1.12, ls=(0, (4.2, 1.7)), alpha=0.96, zorder=4)
            max_abs = max(0.05, float(np.nanmax(np.abs(np.r_[qrc_delta, sym_delta]))))
            preferred_tick = 0.2 if idx == 0 else 1.0
            tick = preferred_tick if preferred_tick >= max_abs else next(value for value in (0.2, 0.5, 1.0, 2.0, 5.0) if value >= max_abs)
            err_ax.set_ylim(-1.12 * tick, 1.12 * tick)
            err_ax.set_yticks([-tick, 0.0, tick])
            if tick < 1.0:
                err_ax.set_yticklabels([f"-{tick:.1f}", "0", f"{tick:.1f}"])
            else:
                err_ax.set_yticklabels([f"-{tick:.0f}", "0", f"{tick:.0f}"])
            err_ax.set_ylabel(r"$\Delta$", fontweight="normal", labelpad=2.5)
            err_ax.set_xlim(start_step, max_step)
            err_ax.set_xticks(x_ticks)
            if idx == len(CASES) - 1:
                err_ax.set_xlabel("test step", fontweight="normal", labelpad=1.0)
            else:
                err_ax.tick_params(axis="x", labelbottom=False)
            _boxed_axes(err_ax, grid=False)
            err_ax.grid(which="major", axis="both", color="#D7D7D7", linewidth=0.78, alpha=0.82, linestyle=(0, (2.2, 2.2)), zorder=0)
            err_ax.grid(which="minor", axis="x", color="#E7E7E7", linewidth=0.54, alpha=0.60, linestyle=(0, (1.5, 2.4)), zorder=0)

        _save_all(fig, output_name)
        plt.close(fig)
    print(f"wrote {OUT_DIR / f'{output_name}.pdf'}")


def plot_prediction_traces_overlay_error(start_step: int = 0, max_step: int = 240, output_name: str = "fig-timeseries") -> None:
    computed = [_compute_case(case) for case in CASES]
    trace_data = pd.concat([item[0] for item in computed], ignore_index=True)
    trace_data.to_csv(OUT_DIR / "fig_timeseries_trace_data.csv", index=False)
    start_step = int(max(0, start_step))
    max_step = int(max(start_step + 1, min(max_step, int(trace_data["test_step"].max()))))
    x_ticks = _long_trace_ticks(start_step, max_step)

    summary_rows = []
    full_metrics_by_case: dict[str, dict[str, float]] = {}
    for case, (_, metrics) in zip(CASES, computed):
        full_metrics_by_case[case.dataset_key] = metrics
        for model in ["ESN", "QRC", "Sym-QRC"]:
            summary_rows.append(
                {
                    "dataset_key": case.dataset_key,
                    "seed": case.seed,
                    "train_size": case.train_size,
                    "site": case.site,
                    "model": model,
                    "nrmse": metrics[model],
                    "alpha": metrics[f"alpha_{model}"],
                }
            )
    pd.DataFrame(summary_rows).to_csv(OUT_DIR / "fig_timeseries_summary.csv", index=False)

    overlay_rc = MEDIUM_RC | {
        "font.size": 6.8,
        "axes.labelsize": 7.2,
        "axes.titlesize": 7.0,
        "xtick.labelsize": 6.0,
        "ytick.labelsize": 6.0,
        "legend.fontsize": 6.1,
        "axes.linewidth": 0.86,
        "xtick.major.width": 0.86,
        "ytick.major.width": 0.86,
        "xtick.major.size": 2.9,
        "ytick.major.size": 2.9,
        "lines.linewidth": 1.10,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.002,
    }

    with plt.rc_context(overlay_rc):
        fig = plt.figure(figsize=(3.48, 3.50), dpi=350, facecolor="white")
        gs = fig.add_gridspec(
            5,
            1,
            height_ratios=[1.18, 0.43, 0.18, 1.18, 0.43],
            left=0.155,
            right=0.992,
            top=0.948,
            bottom=0.075,
            hspace=0.105,
        )
        line_styles = {
            "truth": dict(color=MATCHED_STYLE_COLORS["truth"], lw=1.40, ls="-", alpha=0.98),
            "QRC": dict(color=MATCHED_STYLE_COLORS["QRC"], lw=1.04, ls=(0, (4.0, 1.65)), alpha=0.94),
            "Sym-QRC": dict(color=MATCHED_STYLE_COLORS["Sym-QRC"], lw=1.08, ls="-", alpha=0.98),
        }

        for idx, (case, (frame, _metrics)) in enumerate(zip(CASES, computed)):
            row_offset = 0 if idx == 0 else 3
            ax = fig.add_subplot(gs[row_offset, 0])
            err_ax = fig.add_subplot(gs[row_offset + 1, 0], sharex=ax)
            plot_frame = frame[(frame["test_step"] >= start_step) & (frame["test_step"] <= max_step)].copy()
            x = plot_frame["test_step"].to_numpy()
            truth = plot_frame["truth"].to_numpy(dtype=float)
            qrc = plot_frame["QRC"].to_numpy(dtype=float)
            sym = plot_frame["Sym-QRC"].to_numpy(dtype=float)
            metrics = full_metrics_by_case[case.dataset_key]

            ax.plot(x, truth, label="truth", **line_styles["truth"], zorder=4)
            ax.plot(x, qrc, label="QRC", **line_styles["QRC"], zorder=3)
            ax.plot(x, sym, label="Sym-QRC", **line_styles["Sym-QRC"], zorder=5)
            ax.fill_between(x, truth, qrc, color=MATCHED_STYLE_COLORS["QRC"], alpha=0.10, lw=0, zorder=1)
            ax.fill_between(x, truth, sym, color=MATCHED_STYLE_COLORS["Sym-QRC"], alpha=0.10, lw=0, zorder=2)
            ax.text(
                0.000,
                1.030,
                f"({chr(ord('a') + idx)})",
                transform=ax.transAxes,
                ha="left",
                va="bottom",
                fontsize=9.2,
                fontweight="normal",
                color="black",
                clip_on=False,
            )
            ax.text(
                0.075,
                1.042,
                f"{case.title}; NRMSE QRC {metrics['QRC']:.3f}, Sym-QRC {metrics['Sym-QRC']:.3f}",
                transform=ax.transAxes,
                ha="left",
                va="bottom",
                fontsize=7.1,
                fontweight="normal",
                color="black",
                clip_on=False,
            )
            ax.set_ylabel("target", fontweight="normal", labelpad=2.0)
            ax.set_xlim(start_step, max_step)
            ax.set_xticks(x_ticks)
            ax.tick_params(axis="x", labelbottom=False)
            _boxed_axes(ax, grid=False)
            ax.grid(which="major", axis="both", color="#DADADA", linewidth=0.55, alpha=0.72, linestyle=(0, (2.0, 2.2)), zorder=0)
            ax.legend(
                loc="upper right",
                ncol=3,
                frameon=True,
                facecolor="white",
                edgecolor="none",
                framealpha=0.82,
                handlelength=1.55,
                borderpad=0.13,
                columnspacing=0.55,
                handletextpad=0.34,
            )

            abs_qrc = np.abs(qrc - truth)
            abs_sym = np.abs(sym - truth)
            err_ax.plot(x, abs_qrc, color=MATCHED_STYLE_COLORS["QRC"], lw=0.96, ls=(0, (4.0, 1.65)), alpha=0.94, label="|QRC err|")
            err_ax.plot(x, abs_sym, color=MATCHED_STYLE_COLORS["Sym-QRC"], lw=1.02, ls="-", alpha=0.98, label="|Sym err|")
            err_ax.fill_between(x, 0, abs_qrc, color=MATCHED_STYLE_COLORS["QRC"], alpha=0.12, lw=0)
            err_ax.fill_between(x, 0, abs_sym, color=MATCHED_STYLE_COLORS["Sym-QRC"], alpha=0.18, lw=0)
            ymax = max(float(np.nanmax(abs_qrc)), float(np.nanmax(abs_sym)), 1e-12)
            err_ax.set_ylim(0.0, 1.22 * ymax)
            err_ax.set_ylabel("|err|", fontweight="normal", labelpad=2.2)
            err_ax.set_xlim(start_step, max_step)
            err_ax.set_xticks(x_ticks)
            if idx == len(CASES) - 1:
                err_ax.set_xlabel("test step", fontweight="normal", labelpad=1.0)
            else:
                err_ax.tick_params(axis="x", labelbottom=False)
            _boxed_axes(err_ax, grid=False)
            err_ax.grid(which="major", axis="both", color="#DADADA", linewidth=0.55, alpha=0.72, linestyle=(0, (2.0, 2.2)), zorder=0)
            err_ax.legend(
                loc="upper right",
                ncol=2,
                frameon=True,
                facecolor="white",
                edgecolor="none",
                framealpha=0.82,
                handlelength=1.55,
                borderpad=0.12,
                columnspacing=0.55,
                handletextpad=0.34,
            )

        _save_all(fig, output_name)
        plt.close(fig)
    print(f"wrote {OUT_DIR / f'{output_name}.pdf'}")


def plot_prediction_traces_column(start_step: int = 0, max_step: int = 100, output_name: str = "fig-timeseries-column") -> None:
    computed = [_compute_case(case) for case in CASES]
    trace_data = pd.concat([item[0] for item in computed], ignore_index=True)
    start_step = int(max(0, start_step))
    max_step = int(max(start_step + 1, min(max_step, int(trace_data["test_step"].max()))))
    tick_step = 5 if max_step - start_step <= 30 else 20
    tick_start = int(np.ceil(start_step / float(tick_step)) * tick_step)
    x_ticks = sorted(set([start_step, *range(tick_start, max_step + 1, tick_step), max_step]))

    with plt.rc_context(MEDIUM_RC):
        fig = plt.figure(figsize=(3.15, 3.15), dpi=350, facecolor="white")
        gs = fig.add_gridspec(
            6,
            1,
            height_ratios=[0.30, 1.12, 0.32, 0.50, 1.12, 0.32],
            left=0.175,
            right=0.955,
            top=0.968,
            bottom=0.125,
            hspace=0.155,
        )

        for idx, (case, (frame, _metrics)) in enumerate(zip(CASES, computed)):
            header_ax = fig.add_subplot(gs[3 * idx, 0])
            pred_ax = fig.add_subplot(gs[1 + 3 * idx, 0])
            err_ax = fig.add_subplot(gs[2 + 3 * idx, 0], sharex=pred_ax)

            plot_frame = frame[(frame["test_step"] >= start_step) & (frame["test_step"] <= max_step)].copy()
            x = plot_frame["test_step"].to_numpy()
            lines = [
                pred_ax.plot(x, plot_frame["truth"], color=COLORS["truth"], lw=1.75, solid_capstyle="round", label="truth", zorder=2)[0],
                pred_ax.plot(x, plot_frame["QRC"], color=COLORS["QRC"], lw=1.25, alpha=0.82, solid_capstyle="round", label="QRC", zorder=3)[0],
                pred_ax.plot(x, plot_frame["Sym-QRC"], color=COLORS["Sym-QRC"], lw=1.45, alpha=0.90, solid_capstyle="round", label="Sym-QRC", zorder=5)[0],
            ]
            if idx == 0:
                legend = pred_ax.legend(
                    lines,
                    [line.get_label() for line in lines],
                    loc="upper right",
                    bbox_to_anchor=(0.988, 0.985),
                    frameon=True,
                    fancybox=False,
                    framealpha=0.88,
                    facecolor="white",
                    edgecolor="white",
                    handlelength=1.10,
                    handletextpad=0.30,
                    borderpad=0.18,
                    labelspacing=0.16,
                    fontsize=6.80,
                )
                for line in legend.get_lines():
                    line.set_linewidth(1.55)

            window_metrics = {
                model: _window_nrmse(plot_frame["truth"].to_numpy(), plot_frame[model].to_numpy())
                for model in TRACE_MODELS
            }
            header_ax.axis("off")
            panel_label(header_ax, chr(ord("a") + idx), x=-0.145, y=0.70, fontsize=9.4)
            header_ax.text(0.000, 0.70, case.title, transform=header_ax.transAxes, ha="left", va="center", fontsize=8.20, fontweight="normal")
            header_ax.text(
                0.000,
                0.10,
                f"NRMSE: QRC {window_metrics['QRC']:.3f}   Sym {window_metrics['Sym-QRC']:.3f}",
                transform=header_ax.transAxes,
                ha="left",
                va="center",
                fontsize=6.20,
                color="0.32",
            )

            y_cols = ["truth", *TRACE_MODELS]
            y_min = min(float(plot_frame[col].min()) for col in y_cols)
            y_max = max(float(plot_frame[col].max()) for col in y_cols)
            y_pad = 0.060 * (y_max - y_min + 1e-12)
            pred_ax.set_ylim(y_min - y_pad, y_max + y_pad)
            pred_ax.set_xlim(start_step, max_step)
            pred_ax.set_xticks(x_ticks)
            pred_ax.tick_params(axis="x", labelbottom=False)
            pred_ax.tick_params(axis="y", pad=1.4)
            pred_ax.grid(False)
            pred_ax.set_ylabel("target", fontweight="normal", labelpad=3.0)
            _boxed_axes(pred_ax, grid=False)

            for model in TRACE_MODELS:
                err = plot_frame[f"abs_error_{model}"].to_numpy()
                err_ax.fill_between(x, err, 0, color=COLORS[model], alpha=0.12 if model != "Sym-QRC" else 0.10, lw=0)
                err_ax.plot(x, err, color=COLORS[model], lw=0.95, alpha=0.78 if model != "Sym-QRC" else 0.86)
            max_err = max(float(plot_frame[f"abs_error_{model}"].max()) for model in TRACE_MODELS)
            err_ax.set_ylim(0, max_err * 1.14 + 1e-12)
            err_ax.set_xlim(start_step, max_step)
            err_ax.set_xticks(x_ticks)
            if idx == len(CASES) - 1:
                err_ax.set_xlabel("test step", fontweight="normal", labelpad=1.0)
            else:
                err_ax.tick_params(axis="x", labelbottom=False)
            err_ax.set_ylabel(r"$|\mathrm{err}|$", fontweight="normal", labelpad=2.0)
            err_ax.tick_params(axis="both", pad=1.4)
            err_ax.grid(False)
            _boxed_axes(err_ax, grid=False)

        with plt.rc_context({"savefig.bbox": None, "savefig.pad_inches": 0.0}):
            for ext in ("pdf", "png"):
                fig.savefig(
                    OUT_DIR / f"{output_name}.{ext}",
                    facecolor="white",
                    edgecolor="none",
                    bbox_inches=None,
                    pad_inches=0.0,
                    dpi=700 if ext == "png" else None,
                )
            try:
                pgf_path = OUT_DIR / f"{output_name}.pgf"
                fig.savefig(pgf_path, facecolor="white", edgecolor="none", bbox_inches=None, pad_inches=0.0)
                pgf_path.write_text("\n".join(line.rstrip() for line in pgf_path.read_text().splitlines()) + "\n")
            except Exception as exc:
                print(f"  (PGF skipped for {output_name}: {exc})")
        plt.close(fig)
    print(f"wrote {OUT_DIR / f'{output_name}.pdf'}")


def _save_timeseries_variant(fig: plt.Figure, name: str) -> None:
    for ext in ("pdf", "png"):
        fig.savefig(
            OUT_DIR / f"{name}.{ext}",
            facecolor="white",
            edgecolor="none",
            bbox_inches="tight",
            pad_inches=0.05,
            dpi=700 if ext == "png" else None,
        )
    try:
        pgf_path = OUT_DIR / f"{name}.pgf"
        fig.savefig(pgf_path, facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.05)
        pgf_path.write_text("\n".join(line.rstrip() for line in pgf_path.read_text().splitlines()) + "\n")
    except Exception as exc:
        print(f"  (PGF skipped for {name}: {exc})")
    plt.close(fig)
    print(f"wrote {OUT_DIR / f'{name}.pdf'}")


def _timeseries_style_axes(figsize: tuple[float, float]) -> tuple[plt.Figure, dict[str, plt.Axes]]:
    fig = plt.figure(figsize=figsize, dpi=350, facecolor="white")
    gs = fig.add_gridspec(
        5,
        1,
        height_ratios=[3.55, 1.02, 0.48, 3.55, 1.02],
        hspace=0.13,
        left=0.105,
        right=0.988,
        top=0.958,
        bottom=0.068,
    )
    return fig, {
        "adv_main": fig.add_subplot(gs[0]),
        "adv_err": fig.add_subplot(gs[1]),
        "lor_main": fig.add_subplot(gs[3]),
        "lor_err": fig.add_subplot(gs[4]),
    }


def _variant_plot_frame(frame: pd.DataFrame, start_step: int, max_step: int) -> pd.DataFrame:
    return frame[(frame["test_step"] >= start_step) & (frame["test_step"] <= max_step)].copy()


def plot_prediction_traces_style02_juicy(
    start_step: int = 0,
    max_step: int = 100,
    output_name: str = "fig-timeseries-style02-juicy",
) -> None:
    computed = [_compute_case(case) for case in CASES]
    rc = MEDIUM_RC | {
        "font.size": 8.35,
        "axes.labelsize": 8.75,
        "xtick.labelsize": 7.55,
        "ytick.labelsize": 7.55,
        "legend.fontsize": 6.55,
    }
    with plt.rc_context(rc):
        fig = plt.figure(figsize=(3.35, 3.50), dpi=350, facecolor="white")
        gs = fig.add_gridspec(
            7,
            1,
            height_ratios=[0.30, 2.90, 0.74, 0.32, 0.30, 2.90, 0.74],
            hspace=0.055,
            left=0.060,
            right=0.988,
            top=0.965,
            bottom=0.100,
        )
        axes = {
            "adv_header": fig.add_subplot(gs[0]),
            "adv_main": fig.add_subplot(gs[1]),
            "adv_err": fig.add_subplot(gs[2]),
            "lor_header": fig.add_subplot(gs[4]),
            "lor_main": fig.add_subplot(gs[5]),
            "lor_err": fig.add_subplot(gs[6]),
        }
        handles: list[plt.Line2D] = []
        labels: list[str] = []
        for idx, (case, (frame, _metrics)) in enumerate(zip(CASES, computed)):
            prefix = "adv" if case.dataset_key == "Advection_K6" else "lor"
            header_ax = axes[f"{prefix}_header"]
            main_ax = axes[f"{prefix}_main"]
            err_ax = axes[f"{prefix}_err"]
            plot_frame = _variant_plot_frame(frame, start_step, max_step)
            x = plot_frame["test_step"].to_numpy()
            truth = plot_frame["truth"].to_numpy()
            qrc = plot_frame["QRC"].to_numpy()
            sym = plot_frame["Sym-QRC"].to_numpy()
            lines = [
                main_ax.plot(x, truth, color="#20201F", lw=1.45, alpha=1.00, label="truth", zorder=5, solid_capstyle="round")[0],
                main_ax.plot(x, qrc, color="#E24B4A", lw=1.05, alpha=0.64, label="QRC", zorder=3, solid_capstyle="round")[0],
                main_ax.plot(x, sym, color="#1D9E75", lw=1.25, alpha=0.88, label="Sym-QRC", zorder=6, solid_capstyle="round")[0],
            ]
            if not handles:
                handles = lines
                labels = [line.get_label() for line in lines]
            header_ax.set_xlim(0, 1)
            header_ax.set_ylim(0, 1)
            header_ax.axis("off")
            panel_label(header_ax, chr(ord("a") + idx), x=-0.070, y=0.50, fontsize=10.0)
            header_ax.text(
                0.000,
                0.50,
                f"NRMSE: QRC {_window_nrmse(truth, qrc):.3f}   Sym {_window_nrmse(truth, sym):.3f}",
                transform=header_ax.transAxes,
                fontsize=7.25,
                color="0.25",
                ha="left",
                va="center",
            )
            y_min = min(float(plot_frame[col].min()) for col in ["truth", "QRC", "Sym-QRC"])
            y_max = max(float(plot_frame[col].max()) for col in ["truth", "QRC", "Sym-QRC"])
            y_pad = 0.055 * (y_max - y_min + 1e-12)
            main_ax.set_ylim(y_min - y_pad, y_max + y_pad)
            main_ax.set_xlim(start_step, max_step)
            main_ax.tick_params(axis="x", labelbottom=False)
            main_ax.tick_params(axis="y", labelleft=False, pad=1.0)
            main_ax.tick_params(axis="x", pad=1.8)
            _boxed_axes(main_ax, grid=True)

            err_qrc = np.abs(truth - qrc)
            err_sym = np.abs(truth - sym)
            err_ax.fill_between(x, 0, err_qrc, color="#E24B4A", alpha=0.19, linewidth=0)
            err_ax.fill_between(x, 0, err_sym, color="#1D9E75", alpha=0.24, linewidth=0)
            err_ax.plot(x, err_qrc, color="#E24B4A", lw=0.70, alpha=0.82)
            err_ax.plot(x, err_sym, color="#1D9E75", lw=0.78, alpha=0.88)
            err_ax.set_ylim(0, max(float(err_qrc.max()), float(err_sym.max())) * 1.18 + 1e-12)
            err_ax.set_xlim(start_step, max_step)
            if idx == len(CASES) - 1:
                err_ax.set_xlabel("test step", labelpad=1.0)
            else:
                err_ax.tick_params(axis="x", labelbottom=False)
            err_ax.tick_params(axis="y", labelleft=False, pad=1.0)
            err_ax.tick_params(axis="x", pad=1.8)
            _boxed_axes(err_ax, grid=True)

        legend = axes["adv_main"].legend(
            handles,
            labels,
            loc="upper right",
            frameon=True,
            fancybox=False,
            framealpha=0.88,
            facecolor="white",
            edgecolor="0.70",
            handlelength=1.12,
            handletextpad=0.34,
            borderaxespad=0.18,
            borderpad=0.18,
            labelspacing=0.18,
        )
        legend.get_frame().set_linewidth(0.48)
        for line in legend.get_lines():
            line.set_linewidth(1.25)
        _save_timeseries_variant(fig, output_name)


TIMESERIES_STYLE03_PALETTES = [
    {
        "slug": "emerald",
        "outfile": "fig-timeseries-style03-minimal-accent",
        "truth": "#000000",
        "qrc": "#9E9E9E",
        "qrc_fill": "#CCCCCC",
        "sym": "#0B6E4F",
        "text": "#4A4A4A",
        "err_label": "#888888",
    },
    {
        "slug": "teal",
        "outfile": "fig-timeseries-style03-teal",
        "truth": "#000000",
        "qrc": "#8E9A9E",
        "qrc_fill": "#C7D0D2",
        "sym": "#007C89",
        "text": "#3F4A4D",
        "err_label": "#7C878A",
    },
    {
        "slug": "blue",
        "outfile": "fig-timeseries-style03-blue",
        "truth": "#000000",
        "qrc": "#9AA2B2",
        "qrc_fill": "#CBD0DA",
        "sym": "#2458A7",
        "text": "#3D4658",
        "err_label": "#7D8493",
    },
    {
        "slug": "violet",
        "outfile": "fig-timeseries-style03-violet",
        "truth": "#000000",
        "qrc": "#A8A0B2",
        "qrc_fill": "#D0CAD8",
        "sym": "#6E40AA",
        "text": "#4A4258",
        "err_label": "#81778E",
    },
    {
        "slug": "copper",
        "outfile": "fig-timeseries-style03-copper",
        "truth": "#000000",
        "qrc": "#A59A92",
        "qrc_fill": "#D1C9C2",
        "sym": "#B45A2B",
        "text": "#56463E",
        "err_label": "#887C74",
    },
]


CREATIVE_TIMESERIES_STYLES = [
    dict(name="v01 glass emerald", outfile="fig-timeseries-creative-01-glass-emerald", truth="#111111", qrc="#9EA4A6", sym="#087455", qrc_fill="#C9CED0", sym_fill="#087455", qrc_ls=(0, (4, 2)), sym_ls="-", truth_alpha=0.82, qrc_alpha=0.72, sym_alpha=0.98, glow=True, markers=False, bg="#FFFFFF", grid="#DFDFDF", err="wash"),
    dict(name="v02 coral mint", outfile="fig-timeseries-creative-02-coral-mint", truth="#222222", qrc="#F05A56", sym="#26A77A", qrc_fill="#F7B3B0", sym_fill="#26A77A", qrc_ls=(0, (2, 1.8)), sym_ls="-", truth_alpha=0.74, qrc_alpha=0.78, sym_alpha=0.98, glow=False, markers=True, bg="#FFFFFF", grid="#E6E0DC", err="ribbon"),
    dict(name="v03 indigo amber", outfile="fig-timeseries-creative-03-indigo-amber", truth="#171A22", qrc="#D79B2E", sym="#3454A4", qrc_fill="#ECD6A7", sym_fill="#3454A4", qrc_ls=(0, (5, 2)), sym_ls="-", truth_alpha=0.78, qrc_alpha=0.78, sym_alpha=0.98, glow=True, markers=True, bg="#FBFBFF", grid="#DDE1EC", err="outline"),
    dict(name="v04 ink rose", outfile="fig-timeseries-creative-04-ink-rose", truth="#121212", qrc="#C95B7A", sym="#274C77", qrc_fill="#E7B5C4", sym_fill="#274C77", qrc_ls=(0, (1.2, 1.2)), sym_ls="-", truth_alpha=0.86, qrc_alpha=0.72, sym_alpha=0.96, glow=False, markers=False, bg="#FEFEFD", grid="#E3E0DC", err="stripe"),
    dict(name="v05 graphite lime", outfile="fig-timeseries-creative-05-graphite-lime", truth="#1C1C1C", qrc="#8E8E8E", sym="#77A832", qrc_fill="#CBCBCB", sym_fill="#77A832", qrc_ls="--", sym_ls="-", truth_alpha=0.78, qrc_alpha=0.74, sym_alpha=1.0, glow=True, markers=False, bg="#FFFFFF", grid="#E1E1E1", err="wash"),
    dict(name="v06 ocean vermilion", outfile="fig-timeseries-creative-06-ocean-vermilion", truth="#202020", qrc="#D84A36", sym="#006D77", qrc_fill="#F0B3AA", sym_fill="#006D77", qrc_ls=(0, (6, 2)), sym_ls="-", truth_alpha=0.80, qrc_alpha=0.80, sym_alpha=0.98, glow=False, markers=True, bg="#FCFEFF", grid="#DDE8EA", err="ribbon"),
    dict(name="v07 royal moss", outfile="fig-timeseries-creative-07-royal-moss", truth="#111111", qrc="#7D5BA6", sym="#446A46", qrc_fill="#CDBFDB", sym_fill="#446A46", qrc_ls=(0, (3, 2, 1, 2)), sym_ls="-", truth_alpha=0.82, qrc_alpha=0.75, sym_alpha=0.98, glow=True, markers=True, bg="#FFFEFF", grid="#E5E0E8", err="outline"),
    dict(name="v08 slate apricot", outfile="fig-timeseries-creative-08-slate-apricot", truth="#222222", qrc="#F4A261", sym="#2A6F97", qrc_fill="#F6D4B6", sym_fill="#2A6F97", qrc_ls=":", sym_ls="-", truth_alpha=0.82, qrc_alpha=0.82, sym_alpha=1.0, glow=False, markers=False, bg="#FFFFFF", grid="#E2E6E8", err="stripe"),
    dict(name="v09 black gold teal", outfile="fig-timeseries-creative-09-black-gold-teal", truth="#000000", qrc="#C9A227", sym="#00897B", qrc_fill="#E9DDA5", sym_fill="#00897B", qrc_ls=(0, (4.5, 1.5)), sym_ls="-", truth_alpha=0.76, qrc_alpha=0.78, sym_alpha=0.98, glow=True, markers=False, bg="#FFFDF7", grid="#E9E0C8", err="wash"),
    dict(name="v10 blueberry ash", outfile="fig-timeseries-creative-10-blueberry-ash", truth="#181818", qrc="#A9B0BA", sym="#2F5CAA", qrc_fill="#D7DCE3", sym_fill="#2F5CAA", qrc_ls="--", sym_ls="-", truth_alpha=0.84, qrc_alpha=0.80, sym_alpha=0.98, glow=False, markers=True, bg="#FFFFFF", grid="#DDE2EA", err="ribbon"),
    dict(name="v11 ruby pine", outfile="fig-timeseries-creative-11-ruby-pine", truth="#1A1A1A", qrc="#B23A48", sym="#136F63", qrc_fill="#E2A4AA", sym_fill="#136F63", qrc_ls=(0, (2, 2)), sym_ls="-", truth_alpha=0.78, qrc_alpha=0.76, sym_alpha=1.0, glow=True, markers=True, bg="#FFFDFD", grid="#E6DDDD", err="outline"),
    dict(name="v12 cyan charcoal", outfile="fig-timeseries-creative-12-cyan-charcoal", truth="#292929", qrc="#A0A6AA", sym="#00A6A6", qrc_fill="#D5D9DB", sym_fill="#00A6A6", qrc_ls=(0, (5, 1.5, 1, 1.5)), sym_ls="-", truth_alpha=0.72, qrc_alpha=0.72, sym_alpha=0.98, glow=True, markers=False, bg="#FAFFFF", grid="#DAE7E7", err="stripe"),
    dict(name="v13 aubergine jade", outfile="fig-timeseries-creative-13-aubergine-jade", truth="#151515", qrc="#8B3A62", sym="#2BB673", qrc_fill="#D8AFC4", sym_fill="#2BB673", qrc_ls="--", sym_ls="-", truth_alpha=0.84, qrc_alpha=0.78, sym_alpha=0.98, glow=False, markers=True, bg="#FFFFFF", grid="#E4DCE1", err="wash"),
    dict(name="v14 denim clay", outfile="fig-timeseries-creative-14-denim-clay", truth="#242424", qrc="#A65A3F", sym="#1F6F8B", qrc_fill="#D9B4A7", sym_fill="#1F6F8B", qrc_ls=(0, (3, 1.4)), sym_ls="-", truth_alpha=0.78, qrc_alpha=0.80, sym_alpha=0.98, glow=True, markers=False, bg="#FEFEFC", grid="#DFE4E5", err="ribbon"),
    dict(name="v15 neon scientific", outfile="fig-timeseries-creative-15-neon-scientific", truth="#111111", qrc="#FF5A5F", sym="#00A878", qrc_fill="#FFC5C7", sym_fill="#00A878", qrc_ls=(0, (6, 2)), sym_ls="-", truth_alpha=0.80, qrc_alpha=0.76, sym_alpha=1.0, glow=True, markers=True, bg="#FFFFFF", grid="#E2E2E2", err="outline"),
    dict(name="v16 sepia green", outfile="fig-timeseries-creative-16-sepia-green", truth="#281F1B", qrc="#9C8174", sym="#52796F", qrc_fill="#D1C3BD", sym_fill="#52796F", qrc_ls=(0, (2.5, 1.5)), sym_ls="-", truth_alpha=0.78, qrc_alpha=0.80, sym_alpha=0.98, glow=False, markers=False, bg="#FFFDF9", grid="#E6DED7", err="stripe"),
    dict(name="v17 lavender forest", outfile="fig-timeseries-creative-17-lavender-forest", truth="#171717", qrc="#9A8C98", sym="#386641", qrc_fill="#D1CAD0", sym_fill="#386641", qrc_ls=":", sym_ls="-", truth_alpha=0.82, qrc_alpha=0.76, sym_alpha=1.0, glow=True, markers=True, bg="#FFFEFF", grid="#E4E0E6", err="wash"),
    dict(name="v18 electric blue red", outfile="fig-timeseries-creative-18-electric-blue-red", truth="#000000", qrc="#E63946", sym="#0077B6", qrc_fill="#F4A3AA", sym_fill="#0077B6", qrc_ls=(0, (4, 1.2)), sym_ls="-", truth_alpha=0.75, qrc_alpha=0.78, sym_alpha=0.98, glow=True, markers=False, bg="#FFFFFF", grid="#DDE6EF", err="ribbon"),
    dict(name="v19 olive crimson", outfile="fig-timeseries-creative-19-olive-crimson", truth="#1D1D1B", qrc="#B0413E", sym="#6B8E23", qrc_fill="#E0AAA8", sym_fill="#6B8E23", qrc_ls="--", sym_ls="-", truth_alpha=0.82, qrc_alpha=0.80, sym_alpha=0.98, glow=False, markers=True, bg="#FFFFFB", grid="#E3E2D8", err="outline"),
    dict(name="v20 mono accent", outfile="fig-timeseries-creative-20-mono-accent", truth="#101010", qrc="#777777", sym="#0B6E4F", qrc_fill="#C7C7C7", sym_fill="#0B6E4F", qrc_ls=(0, (2, 1.2)), sym_ls="-", truth_alpha=0.88, qrc_alpha=0.70, sym_alpha=1.0, glow=False, markers=False, bg="#FFFFFF", grid="#E0E0E0", err="stripe"),
]


RADICAL_TIMESERIES_STYLES = [
    dict(name="r01 gap ribbons", outfile="fig-timeseries-radical-01-gap-ribbons", mode="gap", err="signed", truth="#111111", qrc="#E24B4A", sym="#0B6E4F", bg="#FFFFFF", grid="#E2E2E2"),
    dict(name="r02 model lanes", outfile="fig-timeseries-radical-02-model-lanes", mode="lanes", err="zero_deviation", truth="#222222", qrc="#E24B4A", sym="#008F6A", bg="#FFFFFF", grid="#E6E6E6"),
    dict(name="r03 residual skyline", outfile="fig-timeseries-radical-03-residual-skyline", mode="shadow", err="stems", truth="#111111", qrc="#A8A8A8", sym="#0F766E", bg="#FFFFFF", grid="#E1E1E1"),
    dict(name="r04 heat strip", outfile="fig-timeseries-radical-04-heat-strip", mode="minimal", err="heatstrip", truth="#121212", qrc="#C0C0C0", sym="#2458A7", bg="#FFFFFF", grid="#E5E7EE"),
    dict(name="r05 highlighter", outfile="fig-timeseries-radical-05-highlighter", mode="highlighter", err="wash", truth="#151515", qrc="#FFB703", sym="#087455", bg="#FFFDF6", grid="#EEE7D5"),
    dict(name="r06 neon dark", outfile="fig-timeseries-radical-06-neon-dark", mode="neon", err="barcode", truth="#F6F6F6", qrc="#FF4D6D", sym="#00DFA2", bg="#111217", grid="#2C2F38"),
    dict(name="r07 blueprint", outfile="fig-timeseries-radical-07-blueprint", mode="gap", err="signed", truth="#0B1D2A", qrc="#6BAED6", sym="#1D4ED8", bg="#F7FBFF", grid="#BFD7EA"),
    dict(name="r08 newspaper", outfile="fig-timeseries-radical-08-newspaper", mode="lanes", err="stems", truth="#000000", qrc="#8A8A8A", sym="#333333", bg="#FFFFFC", grid="#DDDDDD"),
    dict(name="r09 target spotlight", outfile="fig-timeseries-radical-09-target-spotlight", mode="spotlight", err="wash", truth="#111111", qrc="#D95F02", sym="#1B9E77", bg="#FFFFFF", grid="#E0E0E0"),
    dict(name="r10 signed delta", outfile="fig-timeseries-radical-10-signed-delta", mode="minimal", err="signed", truth="#151515", qrc="#B0413E", sym="#00897B", bg="#FFFFFF", grid="#E0E0E0"),
    dict(name="r11 offset traces", outfile="fig-timeseries-radical-11-offset-traces", mode="offset", err="barcode", truth="#111111", qrc="#8D99AE", sym="#2A9D8F", bg="#FFFFFF", grid="#E4E8EA"),
    dict(name="r12 confidence bands", outfile="fig-timeseries-radical-12-confidence-bands", mode="bands", err="wash", truth="#111111", qrc="#7D5BA6", sym="#00A878", bg="#FFFFFF", grid="#E6E2EA"),
    dict(name="r13 red vs green", outfile="fig-timeseries-radical-13-red-vs-green", mode="gap", err="stems", truth="#000000", qrc="#D62828", sym="#2A9D8F", bg="#FFFFFF", grid="#E6E6E6"),
    dict(name="r14 sand ink", outfile="fig-timeseries-radical-14-sand-ink", mode="highlighter", err="heatstrip", truth="#2B2118", qrc="#C08457", sym="#52796F", bg="#FFFCF5", grid="#E6DCCE"),
    dict(name="r15 lab notes", outfile="fig-timeseries-radical-15-lab-notes", mode="dots", err="signed", truth="#222222", qrc="#A0A0A0", sym="#0B6E4F", bg="#FFFFFF", grid="#D9D9D9"),
    dict(name="r16 ocean pulse", outfile="fig-timeseries-radical-16-ocean-pulse", mode="neon", err="wash", truth="#061A23", qrc="#FF6B6B", sym="#00A6A6", bg="#F8FEFF", grid="#D4EEF2"),
    dict(name="r17 amber forest", outfile="fig-timeseries-radical-17-amber-forest", mode="spotlight", err="barcode", truth="#171717", qrc="#D69F2A", sym="#386641", bg="#FFFFFF", grid="#E8E0CB"),
    dict(name="r18 split horizon", outfile="fig-timeseries-radical-18-split-horizon", mode="offset", err="signed", truth="#111111", qrc="#C95B7A", sym="#2F5CAA", bg="#FFFFFF", grid="#E8E1E8"),
    dict(name="r19 clean poster", outfile="fig-timeseries-radical-19-clean-poster", mode="minimal", err="stems", truth="#111111", qrc="#A7A7A7", sym="#00A878", bg="#FFFFFF", grid="#F0F0F0"),
    dict(name="r20 matrix strip", outfile="fig-timeseries-radical-20-matrix-strip", mode="shadow", err="heatstrip", truth="#111111", qrc="#888888", sym="#0B6E4F", bg="#FFFFFF", grid="#E0E0E0"),
]


def _plot_prediction_traces_style03_palette(
    computed: list[tuple[pd.DataFrame, dict[str, float]]],
    *,
    start_step: int,
    max_step: int,
    palette: dict[str, str],
) -> None:
    rc = MEDIUM_RC | {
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
    }
    with plt.rc_context(rc):
        fig, axes = _timeseries_style_axes((3.48, 4.45))
        handles = []
        labels: list[str] = []
        for idx, (case, (frame, _metrics)) in enumerate(zip(CASES, computed)):
            prefix = "adv" if case.dataset_key == "Advection_K6" else "lor"
            main_ax = axes[f"{prefix}_main"]
            err_ax = axes[f"{prefix}_err"]
            plot_frame = _variant_plot_frame(frame, start_step, max_step)
            x = plot_frame["test_step"].to_numpy()
            truth = plot_frame["truth"].to_numpy()
            qrc = plot_frame["QRC"].to_numpy()
            sym = plot_frame["Sym-QRC"].to_numpy()
            lines = [
                main_ax.plot(
                    x,
                    truth,
                    color=palette["truth"],
                    lw=1.46,
                    alpha=0.82,
                    label="truth",
                    zorder=4,
                    solid_capstyle="round",
                )[0],
                main_ax.plot(
                    x,
                    qrc,
                    color=palette["qrc"],
                    lw=1.10,
                    alpha=0.76,
                    linestyle="--",
                    label="QRC",
                    zorder=2,
                    solid_capstyle="round",
                )[0],
                main_ax.plot(
                    x,
                    sym,
                    color=palette["sym"],
                    lw=1.62,
                    alpha=0.98,
                    label="Sym-QRC",
                    zorder=6,
                    solid_capstyle="round",
                )[0],
            ]
            if not handles:
                handles = lines
                labels = [line.get_label() for line in lines]
            panel_label(main_ax, chr(ord("a") + idx), x=-0.105, y=1.075, fontsize=8.9)
            main_ax.text(
                0.020,
                1.060,
                f"NRMSE: QRC {_window_nrmse(truth, qrc):.3f}; Sym-QRC {_window_nrmse(truth, sym):.3f}",
                transform=main_ax.transAxes,
                fontsize=6.9,
                color=palette["text"],
                ha="left",
                va="bottom",
            )
            y_min = min(float(plot_frame[col].min()) for col in ["truth", "QRC", "Sym-QRC"])
            y_max = max(float(plot_frame[col].max()) for col in ["truth", "QRC", "Sym-QRC"])
            y_pad = 0.085 * (y_max - y_min + 1e-12)
            main_ax.set_ylim(y_min - y_pad, y_max + y_pad)
            main_ax.set_xlim(start_step, max_step)
            main_ax.set_ylabel("target")
            main_ax.tick_params(axis="x", labelbottom=False)
            _boxed_axes(main_ax, grid=True)

            err_qrc = np.abs(truth - qrc)
            err_sym = np.abs(truth - sym)
            err_ax.fill_between(x, 0, err_qrc, color=palette["qrc_fill"], alpha=0.50, linewidth=0)
            err_ax.fill_between(x, 0, err_sym, color=palette["sym"], alpha=0.50, linewidth=0)
            err_ax.plot(x, err_qrc, color=palette["qrc"], lw=0.86, alpha=0.76)
            err_ax.plot(x, err_sym, color=palette["sym"], lw=1.02, alpha=0.94)
            err_ax.set_ylim(0, max(float(err_qrc.max()), float(err_sym.max())) * 1.18 + 1e-12)
            err_ax.set_xlim(start_step, max_step)
            err_ax.set_ylabel(r"$|\mathrm{err}|$", color=palette["err_label"])
            _boxed_axes(err_ax, grid=True)
            if idx == len(CASES) - 1:
                err_ax.set_xlabel("test step")
            else:
                err_ax.tick_params(axis="x", labelbottom=False)

        axes["adv_main"].legend(
            handles,
            labels,
            loc="upper right",
            frameon=True,
            fancybox=False,
            framealpha=0.92,
            facecolor="white",
            edgecolor="0.72",
            fontsize=6.8,
            handlelength=1.05,
            handletextpad=0.30,
            borderpad=0.16,
            labelspacing=0.12,
        )
        _save_timeseries_variant(fig, str(palette["outfile"]))


def plot_prediction_traces_style03_minimal_accent(start_step: int = 0, max_step: int = 100) -> None:
    computed = [_compute_case(case) for case in CASES]
    _plot_prediction_traces_style03_palette(
        computed,
        start_step=start_step,
        max_step=max_step,
        palette=TIMESERIES_STYLE03_PALETTES[0],
    )


def _creative_boxed_axes(ax: plt.Axes, spec: dict[str, object]) -> None:
    ax.set_facecolor(str(spec.get("bg", "#FFFFFF")))
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("#1F1F1F")
        spine.set_linewidth(0.92)
    ax.tick_params(axis="both", which="both", top=True, right=True)
    grid_color = str(spec.get("grid", "#E0E0E0"))
    ax.grid(which="major", axis="both", color=grid_color, linestyle="--", linewidth=0.58, alpha=0.82)
    ax.set_axisbelow(True)


def _creative_line(
    ax: plt.Axes,
    x: np.ndarray,
    y: np.ndarray,
    *,
    color: str,
    lw: float,
    alpha: float,
    linestyle: object = "-",
    label: str | None = None,
    zorder: int = 3,
    glow: bool = False,
    markers: bool = False,
    marker: str = "o",
) -> plt.Line2D:
    if glow:
        ax.plot(
            x,
            y,
            color=color,
            lw=lw + 2.4,
            alpha=0.16,
            linestyle=linestyle,
            solid_capstyle="round",
            dash_capstyle="round",
            zorder=zorder - 1,
        )
    return ax.plot(
        x,
        y,
        color=color,
        lw=lw,
        alpha=alpha,
        linestyle=linestyle,
        label=label,
        marker=marker if markers else None,
        markevery=12 if markers else None,
        markersize=2.4 if markers else None,
        markerfacecolor="white" if markers else None,
        markeredgewidth=0.55 if markers else None,
        markeredgecolor=color if markers else None,
        solid_capstyle="round",
        dash_capstyle="round",
        zorder=zorder,
    )[0]


def _draw_creative_error_panel(
    ax: plt.Axes,
    x: np.ndarray,
    err_qrc: np.ndarray,
    err_sym: np.ndarray,
    spec: dict[str, object],
) -> None:
    qrc_color = str(spec["qrc"])
    sym_color = str(spec["sym"])
    qrc_fill = str(spec["qrc_fill"])
    err_mode = str(spec.get("err", "wash"))
    if err_mode == "stripe":
        ax.fill_between(x, 0, err_qrc, color=qrc_fill, alpha=0.22, linewidth=0)
        ax.vlines(x[::5], 0, err_sym[::5], color=sym_color, linewidth=0.60, alpha=0.55)
        ax.plot(x, err_qrc, color=qrc_color, lw=0.72, alpha=0.58)
        ax.plot(x, err_sym, color=sym_color, lw=1.02, alpha=0.96)
    elif err_mode == "outline":
        ax.fill_between(x, 0, err_qrc, color=qrc_fill, alpha=0.18, linewidth=0)
        ax.fill_between(x, 0, err_sym, color=sym_color, alpha=0.16, linewidth=0)
        ax.plot(x, err_qrc, color=qrc_color, lw=0.98, alpha=0.72, linestyle=spec.get("qrc_ls", "--"))
        ax.plot(x, err_sym, color=sym_color, lw=1.16, alpha=0.98)
    elif err_mode == "ribbon":
        ax.fill_between(x, 0, err_qrc, color=qrc_fill, alpha=0.36, linewidth=0)
        ax.fill_between(x, 0, err_sym, color=sym_color, alpha=0.30, linewidth=0)
        ax.plot(x, err_qrc, color=qrc_color, lw=0.86, alpha=0.78)
        ax.plot(x, err_sym, color=sym_color, lw=1.08, alpha=0.98)
    else:
        ax.fill_between(x, 0, err_qrc, color=qrc_fill, alpha=0.46, linewidth=0)
        ax.fill_between(x, 0, err_sym, color=sym_color, alpha=0.42, linewidth=0)
        ax.plot(x, err_qrc, color=qrc_color, lw=0.78, alpha=0.70)
        ax.plot(x, err_sym, color=sym_color, lw=1.02, alpha=0.96)


def _plot_prediction_traces_creative_style(
    computed: list[tuple[pd.DataFrame, dict[str, float]]],
    *,
    start_step: int,
    max_step: int,
    spec: dict[str, object],
) -> None:
    rc = MEDIUM_RC | {
        "font.size": 8.7,
        "axes.labelsize": 9.0,
        "xtick.labelsize": 7.9,
        "ytick.labelsize": 7.9,
        "legend.fontsize": 6.8,
        "axes.linewidth": 0.92,
        "lines.linewidth": 1.50,
        "xtick.major.width": 0.92,
        "ytick.major.width": 0.92,
        "xtick.major.size": 3.2,
        "ytick.major.size": 3.2,
    }
    with plt.rc_context(rc):
        fig, axes = _timeseries_style_axes((3.48, 4.45))
        handles: list[plt.Line2D] = []
        labels: list[str] = []
        for idx, (case, (frame, _metrics)) in enumerate(zip(CASES, computed)):
            prefix = "adv" if case.dataset_key == "Advection_K6" else "lor"
            main_ax = axes[f"{prefix}_main"]
            err_ax = axes[f"{prefix}_err"]
            plot_frame = _variant_plot_frame(frame, start_step, max_step)
            x = plot_frame["test_step"].to_numpy()
            truth = plot_frame["truth"].to_numpy()
            qrc = plot_frame["QRC"].to_numpy()
            sym = plot_frame["Sym-QRC"].to_numpy()

            lines = [
                _creative_line(
                    main_ax,
                    x,
                    truth,
                    color=str(spec["truth"]),
                    lw=1.55,
                    alpha=float(spec.get("truth_alpha", 0.80)),
                    label="truth",
                    zorder=4,
                    glow=False,
                    markers=False,
                ),
                _creative_line(
                    main_ax,
                    x,
                    qrc,
                    color=str(spec["qrc"]),
                    lw=1.13,
                    alpha=float(spec.get("qrc_alpha", 0.76)),
                    linestyle=spec.get("qrc_ls", "--"),
                    label="QRC",
                    zorder=2,
                    glow=False,
                    markers=False,
                ),
                _creative_line(
                    main_ax,
                    x,
                    sym,
                    color=str(spec["sym"]),
                    lw=1.70,
                    alpha=float(spec.get("sym_alpha", 0.98)),
                    linestyle=spec.get("sym_ls", "-"),
                    label="Sym-QRC",
                    zorder=6,
                    glow=bool(spec.get("glow", False)),
                    markers=bool(spec.get("markers", False)),
                    marker="o",
                ),
            ]
            if not handles:
                handles = lines
                labels = [line.get_label() for line in lines]

            panel_label(main_ax, chr(ord("a") + idx), x=-0.105, y=1.075, fontsize=8.9)
            main_ax.text(
                0.020,
                1.060,
                f"NRMSE: QRC {_window_nrmse(truth, qrc):.3f}; Sym-QRC {_window_nrmse(truth, sym):.3f}",
                transform=main_ax.transAxes,
                fontsize=6.9,
                color=str(spec.get("truth", "#333333")),
                alpha=0.72,
                ha="left",
                va="bottom",
            )
            y_min = min(float(plot_frame[col].min()) for col in ["truth", "QRC", "Sym-QRC"])
            y_max = max(float(plot_frame[col].max()) for col in ["truth", "QRC", "Sym-QRC"])
            y_pad = 0.085 * (y_max - y_min + 1e-12)
            main_ax.set_ylim(y_min - y_pad, y_max + y_pad)
            main_ax.set_xlim(start_step, max_step)
            main_ax.set_ylabel("target")
            main_ax.tick_params(axis="x", labelbottom=False)
            _creative_boxed_axes(main_ax, spec)

            err_qrc = np.abs(truth - qrc)
            err_sym = np.abs(truth - sym)
            _draw_creative_error_panel(err_ax, x, err_qrc, err_sym, spec)
            err_ax.set_ylim(0, max(float(err_qrc.max()), float(err_sym.max())) * 1.18 + 1e-12)
            err_ax.set_xlim(start_step, max_step)
            err_ax.set_ylabel(r"$|\mathrm{err}|$", color=str(spec.get("qrc", "#888888")), alpha=0.70)
            _creative_boxed_axes(err_ax, spec)
            if idx == len(CASES) - 1:
                err_ax.set_xlabel("test step")
            else:
                err_ax.tick_params(axis="x", labelbottom=False)

        legend = axes["adv_main"].legend(
            handles,
            labels,
            loc="upper right",
            frameon=True,
            fancybox=False,
            framealpha=0.88,
            facecolor="white",
            edgecolor="0.72",
            fontsize=6.8,
            handlelength=1.05,
            handletextpad=0.30,
            borderpad=0.16,
            labelspacing=0.12,
        )
        legend.get_frame().set_linewidth(0.52)
        _save_timeseries_variant(fig, str(spec["outfile"]))


def plot_prediction_traces_creative_twenty(start_step: int = 0, max_step: int = 100) -> None:
    computed = [_compute_case(case) for case in CASES]
    for spec in CREATIVE_TIMESERIES_STYLES:
        _plot_prediction_traces_creative_style(
            computed,
            start_step=start_step,
            max_step=max_step,
            spec=spec,
        )
    preview_paths = [OUT_DIR / f"{spec['outfile']}.png" for spec in CREATIVE_TIMESERIES_STYLES]
    with plt.rc_context(MEDIUM_RC | {"font.size": 7.2, "axes.linewidth": 0.0}):
        fig, axes = plt.subplots(5, 4, figsize=(12.0, 20.5), dpi=220, facecolor="white")
        for ax, spec, path in zip(axes.flat, CREATIVE_TIMESERIES_STYLES, preview_paths):
            ax.imshow(plt.imread(path))
            ax.set_title(str(spec["name"]), loc="left", fontsize=9.0, pad=2.0)
            ax.axis("off")
        for ax in axes.flat[len(CREATIVE_TIMESERIES_STYLES) :]:
            ax.axis("off")
        fig.subplots_adjust(left=0.010, right=0.990, top=0.985, bottom=0.010, wspace=0.080, hspace=0.135)
        fig.savefig(
            OUT_DIR / "fig-timeseries-creative-20-overview.png",
            facecolor="white",
            edgecolor="none",
            bbox_inches="tight",
            pad_inches=0.04,
            dpi=350,
        )
        fig.savefig(
            OUT_DIR / "fig-timeseries-creative-20-overview.pdf",
            facecolor="white",
            edgecolor="none",
            bbox_inches="tight",
            pad_inches=0.04,
        )
        plt.close(fig)
    print(f"wrote {OUT_DIR / 'fig-timeseries-creative-20-overview.png'}")


def _radical_axes(figsize: tuple[float, float], *, bg: str) -> tuple[plt.Figure, dict[str, plt.Axes]]:
    fig = plt.figure(figsize=figsize, dpi=350, facecolor=bg)
    gs = fig.add_gridspec(
        5,
        1,
        height_ratios=[3.55, 1.02, 0.48, 3.55, 1.02],
        hspace=0.13,
        left=0.105,
        right=0.988,
        top=0.958,
        bottom=0.068,
    )
    return fig, {
        "adv_main": fig.add_subplot(gs[0]),
        "adv_err": fig.add_subplot(gs[1]),
        "lor_main": fig.add_subplot(gs[3]),
        "lor_err": fig.add_subplot(gs[4]),
    }


def _radical_box(ax: plt.Axes, spec: dict[str, object], *, grid: bool = True) -> None:
    bg = str(spec.get("bg", "#FFFFFF"))
    edge = "#F4F4F4" if bg.startswith("#11") else "#171717"
    grid_color = str(spec.get("grid", "#E0E0E0"))
    ax.set_facecolor(bg)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(0.90)
        spine.set_color(edge)
    ax.tick_params(axis="both", which="both", top=True, right=True, colors=edge)
    if grid:
        ax.grid(which="major", axis="both", color=grid_color, linestyle="--", linewidth=0.60, alpha=0.86)
    ax.set_axisbelow(True)


def _draw_radical_main(
    ax: plt.Axes,
    x: np.ndarray,
    truth: np.ndarray,
    qrc: np.ndarray,
    sym: np.ndarray,
    spec: dict[str, object],
) -> list[plt.Line2D]:
    mode = str(spec.get("mode", "minimal"))
    truth_c = str(spec["truth"])
    qrc_c = str(spec["qrc"])
    sym_c = str(spec["sym"])
    handles: list[plt.Line2D] = []

    if mode == "lanes":
        span = max(np.ptp(truth), 1e-6)
        shift = 1.35 * span
        lanes = [
            ("truth", truth, truth_c, 2 * shift, "-"),
            ("QRC", qrc, qrc_c, shift, (0, (3.0, 2.0))),
            ("Sym-QRC", sym, sym_c, 0.0, (0, (3.0, 2.0))),
        ]
        label_x = min(max(float(x.min()) + 22.0, float(x.min()) + 8.0), float(x.max()) - 18.0)
        label_idx = int(np.argmin(np.abs(x - label_x)))
        extra_label_down = float(spec.get("lane_label_extra_down", 0.0)) * span
        label_down = {
            "truth": 0.22 * span + extra_label_down,
            "QRC": 0.20 * span + extra_label_down,
            "Sym-QRC": 0.18 * span + extra_label_down,
        }
        for label, y, color, offset, ls in lanes:
            truth_alpha = 0.94 if label == "truth" else 0.82
            truth_lw = 1.55
            ax.plot(
                x,
                truth + offset,
                color=truth_c,
                lw=truth_lw,
                alpha=truth_alpha,
                zorder=2,
                solid_capstyle="round",
            )
            model_lw = 1.55
            line = ax.plot(x, y + offset, color=color, lw=model_lw, alpha=0.96, linestyle=ls, zorder=4, label=label)[0]
            handles.append(line)
            ax.text(
                label_x,
                float(y[label_idx] + offset - label_down[label]),
                label,
                ha="left",
                va="center",
                fontsize=5.8,
                color=color,
                zorder=9,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.78, pad=0.25),
            )
        ax.set_yticks([])
        return handles

    if mode == "offset":
        span = max(np.ptp(truth), 1e-6)
        ax.plot(x, truth + 0.34 * span, color=truth_c, lw=1.18, alpha=0.75, label="truth")
        ax.plot(x, qrc, color=qrc_c, lw=1.18, alpha=0.82, linestyle="--", label="QRC")
        ax.plot(x, sym - 0.34 * span, color=sym_c, lw=1.66, alpha=0.98, label="Sym-QRC")
        ax.text(0.018, 0.84, "truth", transform=ax.transAxes, fontsize=5.8, color=truth_c)
        ax.text(0.018, 0.52, "QRC", transform=ax.transAxes, fontsize=5.8, color=qrc_c)
        ax.text(0.018, 0.20, "Sym-QRC", transform=ax.transAxes, fontsize=5.8, color=sym_c)
        return ax.get_lines()[-3:]

    if mode == "gap":
        ax.fill_between(x, truth, qrc, color=qrc_c, alpha=0.13, linewidth=0)
        ax.fill_between(x, truth, sym, color=sym_c, alpha=0.18, linewidth=0)
    elif mode == "shadow":
        ax.plot(x, qrc, color=qrc_c, lw=5.0, alpha=0.18, solid_capstyle="round", zorder=1)
    elif mode == "highlighter":
        ax.plot(x, qrc, color=qrc_c, lw=6.0, alpha=0.20, solid_capstyle="round", zorder=1)
        ax.plot(x, sym, color=sym_c, lw=6.4, alpha=0.14, solid_capstyle="round", zorder=2)
    elif mode == "neon":
        ax.plot(x, qrc, color=qrc_c, lw=4.8, alpha=0.16, solid_capstyle="round", zorder=1)
        ax.plot(x, sym, color=sym_c, lw=5.6, alpha=0.18, solid_capstyle="round", zorder=2)
    elif mode == "spotlight":
        ax.axvspan(28, 55, color=sym_c, alpha=0.07, linewidth=0)
        ax.axvspan(70, 98, color=qrc_c, alpha=0.06, linewidth=0)
    elif mode == "bands":
        ax.fill_between(x, qrc, qrc + np.std(truth) * 0.055, color=qrc_c, alpha=0.14, linewidth=0)
        ax.fill_between(x, sym, sym - np.std(truth) * 0.055, color=sym_c, alpha=0.18, linewidth=0)
    elif mode == "dots":
        ax.scatter(x[::6], qrc[::6], s=7, color=qrc_c, alpha=0.52, zorder=3)
        ax.scatter(x[::6], sym[::6], s=9, color=sym_c, alpha=0.74, zorder=5)

    truth_line = ax.plot(x, truth, color=truth_c, lw=1.48, alpha=0.82, label="truth", zorder=4, solid_capstyle="round")[0]
    qrc_line = ax.plot(x, qrc, color=qrc_c, lw=1.06, alpha=0.78, linestyle=(0, (4, 2)), label="QRC", zorder=3, solid_capstyle="round", dash_capstyle="round")[0]
    sym_line = ax.plot(x, sym, color=sym_c, lw=1.78, alpha=0.99, label="Sym-QRC", zorder=6, solid_capstyle="round")[0]
    return [truth_line, qrc_line, sym_line]


def _draw_radical_err(
    ax: plt.Axes,
    x: np.ndarray,
    truth: np.ndarray,
    qrc: np.ndarray,
    sym: np.ndarray,
    spec: dict[str, object],
) -> None:
    err_mode = str(spec.get("err", "wash"))
    qrc_c = str(spec["qrc"])
    sym_c = str(spec["sym"])
    qrc_err = np.abs(truth - qrc)
    sym_err = np.abs(truth - sym)
    signed_qrc = qrc - truth
    signed_sym = sym - truth

    if err_mode == "signed":
        lim = 1.12 * max(float(np.max(np.abs(signed_qrc))), float(np.max(np.abs(signed_sym))), 1e-12)
        ax.axhline(0, color="#111111", lw=0.52, alpha=0.72)
        ax.fill_between(x, 0, signed_qrc, color=qrc_c, alpha=0.20, linewidth=0)
        ax.fill_between(x, 0, signed_sym, color=sym_c, alpha=0.25, linewidth=0)
        ax.plot(x, signed_qrc, color=qrc_c, lw=0.82, alpha=0.76)
        ax.plot(x, signed_sym, color=sym_c, lw=1.04, alpha=0.95)
        ax.set_ylim(-lim, lim)
        ax.set_ylabel("delta", color="0.35")
    elif err_mode == "stems":
        scale = max(float(qrc_err.max()), float(sym_err.max()), 1e-12)
        ax.vlines(x[::4], 0, qrc_err[::4], color=qrc_c, alpha=0.24, linewidth=0.52)
        ax.vlines(x[::4], 0, sym_err[::4], color=sym_c, alpha=0.58, linewidth=0.74)
        ax.plot(x, qrc_err, color=qrc_c, lw=0.62, alpha=0.46)
        ax.plot(x, sym_err, color=sym_c, lw=1.02, alpha=0.94)
        ax.set_ylim(0, scale * 1.18)
        ax.set_ylabel(r"$|\mathrm{err}|$", color="0.45")
    elif err_mode == "heatstrip":
        scale = max(float(qrc_err.max()), float(sym_err.max()), 1e-12)
        image = np.vstack([qrc_err / scale, sym_err / scale])
        cmap = mpl.colors.LinearSegmentedColormap.from_list("err_strip", ["#FFFFFF", qrc_c, sym_c], N=128)
        ax.imshow(image, aspect="auto", extent=[x.min(), x.max(), 0, 1], origin="lower", cmap=cmap, alpha=0.82, interpolation="nearest")
        ax.plot(x, np.full_like(x, 0.50), color="white", lw=0.80, alpha=0.9)
        ax.text(x.min() + 1.0, 0.75, "QRC err", fontsize=5.7, color="#222222", va="center")
        ax.text(x.min() + 1.0, 0.25, "Sym err", fontsize=5.7, color="#222222", va="center")
        ax.set_ylim(0, 1)
        ax.set_yticks([])
    elif err_mode == "barcode":
        scale = max(float(qrc_err.max()), float(sym_err.max()), 1e-12)
        ax.bar(x[::2], qrc_err[::2], width=1.25, color=qrc_c, alpha=0.18, linewidth=0)
        ax.bar(x[::2], sym_err[::2], width=1.25, color=sym_c, alpha=0.42, linewidth=0)
        ax.plot(x, sym_err, color=sym_c, lw=0.88, alpha=0.86)
        ax.set_ylim(0, scale * 1.18)
        ax.set_ylabel(r"$|\mathrm{err}|$", color="0.45")
    elif err_mode == "delta_gap":
        delta = qrc_err - sym_err
        lim = 1.15 * max(float(np.max(np.abs(delta))), 1e-12)
        ax.axhline(0, color="#111111", lw=0.70, alpha=0.80)
        ax.bar(
            x[::2],
            delta[::2],
            width=1.12,
            color=np.where(delta[::2] >= 0, sym_c, qrc_c),
            alpha=0.22,
            linewidth=0,
        )
        ax.fill_between(x, 0, delta, where=delta >= 0, color=sym_c, alpha=0.26, interpolate=True, linewidth=0)
        ax.fill_between(x, 0, delta, where=delta < 0, color=qrc_c, alpha=0.24, interpolate=True, linewidth=0)
        ax.plot(x, delta, color=sym_c, lw=1.08, alpha=0.96, solid_capstyle="round")
        ax.set_ylim(-lim, lim)
        ax.set_ylabel(r"$\Delta|\mathrm{err}|$", color="0.35")
    elif err_mode == "zero_deviation":
        dev_qrc = qrc - truth
        dev_sym = sym - truth
        lim = 1.15 * max(float(np.max(np.abs(dev_qrc))), float(np.max(np.abs(dev_sym))), 1e-12)
        ax.axhline(0, color="#111111", lw=0.92, alpha=0.84)
        ax.fill_between(x, 0, dev_qrc, color=qrc_c, alpha=0.16, linewidth=0)
        ax.fill_between(x, 0, dev_sym, color=sym_c, alpha=0.24, linewidth=0)
        ax.plot(
            x,
            dev_qrc,
            color=qrc_c,
            lw=1.55,
            alpha=0.86,
            linestyle=(0, (3.0, 2.0)),
            dash_capstyle="round",
            solid_capstyle="round",
        )
        ax.plot(
            x,
            dev_sym,
            color=sym_c,
            lw=1.55,
            alpha=0.98,
            linestyle=(0, (3.0, 2.0)),
            dash_capstyle="round",
            solid_capstyle="round",
        )
        ax.set_ylim(-lim, lim)
        ax.set_ylabel(r"$\Delta$", color="0.35")
    else:
        scale = max(float(qrc_err.max()), float(sym_err.max()), 1e-12)
        ax.fill_between(x, 0, qrc_err, color=qrc_c, alpha=0.18, linewidth=0)
        ax.fill_between(x, 0, sym_err, color=sym_c, alpha=0.34, linewidth=0)
        ax.plot(x, qrc_err, color=qrc_c, lw=0.78, alpha=0.58)
        ax.plot(x, sym_err, color=sym_c, lw=1.08, alpha=0.92)
        ax.set_ylim(0, scale * 1.18)
        ax.set_ylabel(r"$|\mathrm{err}|$", color="0.45")


def _plot_prediction_traces_radical_style(
    computed: list[tuple[pd.DataFrame, dict[str, float]]],
    *,
    start_step: int,
    max_step: int,
    spec: dict[str, object],
) -> None:
    bg = str(spec.get("bg", "#FFFFFF"))
    text_color = "#F6F6F6" if bg.startswith("#11") else "#111111"
    rc = MEDIUM_RC | {
        "font.size": 8.4,
        "axes.labelsize": 8.8,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5,
        "legend.fontsize": 6.4,
        "axes.linewidth": 0.90,
        "xtick.major.width": 0.90,
        "ytick.major.width": 0.90,
        "xtick.major.size": 3.0,
        "ytick.major.size": 3.0,
    }
    with plt.rc_context(rc):
        fig, axes = _radical_axes((3.48, 4.45), bg=bg)
        handles: list[plt.Line2D] = []
        labels: list[str] = []
        for idx, (case, (frame, _metrics)) in enumerate(zip(CASES, computed)):
            prefix = "adv" if case.dataset_key == "Advection_K6" else "lor"
            main_ax = axes[f"{prefix}_main"]
            err_ax = axes[f"{prefix}_err"]
            plot_frame = _variant_plot_frame(frame, start_step, max_step)
            x = plot_frame["test_step"].to_numpy()
            truth = plot_frame["truth"].to_numpy()
            qrc = plot_frame["QRC"].to_numpy()
            sym = plot_frame["Sym-QRC"].to_numpy()

            panel_spec = dict(spec)
            if idx == 1 and str(spec.get("mode")) == "lanes":
                panel_spec["lane_label_extra_down"] = 0.07
            case_handles = _draw_radical_main(main_ax, x, truth, qrc, sym, panel_spec)
            if not handles:
                handles = case_handles[:3]
                labels = [h.get_label() for h in handles]
            panel_label(main_ax, chr(ord("a") + idx), x=-0.105, y=1.075, fontsize=8.7)
            main_ax.text(
                0.020,
                1.060,
                f"NRMSE: QRC {_window_nrmse(truth, qrc):.3f}; Sym-QRC {_window_nrmse(truth, sym):.3f}",
                transform=main_ax.transAxes,
                fontsize=6.6,
                color=text_color,
                alpha=0.74,
                ha="left",
                va="bottom",
            )
            if str(spec.get("mode")) != "lanes":
                y_min = min(float(plot_frame[col].min()) for col in ["truth", "QRC", "Sym-QRC"])
                y_max = max(float(plot_frame[col].max()) for col in ["truth", "QRC", "Sym-QRC"])
                y_pad = 0.085 * (y_max - y_min + 1e-12)
                main_ax.set_ylim(y_min - y_pad, y_max + y_pad)
            main_ax.set_xlim(start_step, max_step)
            main_ax.set_ylabel("target")
            main_ax.tick_params(axis="x", labelbottom=False)
            _radical_box(main_ax, spec)

            _draw_radical_err(err_ax, x, truth, qrc, sym, spec)
            err_ax.set_xlim(start_step, max_step)
            _radical_box(err_ax, spec)
            if idx == len(CASES) - 1:
                err_ax.set_xlabel("test step")
            else:
                err_ax.tick_params(axis="x", labelbottom=False)

        if handles and str(spec.get("mode")) not in {"lanes", "offset"}:
            leg = axes["adv_main"].legend(
                handles,
                labels,
                loc="upper right",
                frameon=True,
                fancybox=False,
                framealpha=0.86,
                facecolor="#FFFFFF",
                edgecolor="0.72",
                handlelength=1.10,
                handletextpad=0.30,
                borderpad=0.16,
                labelspacing=0.12,
            )
            leg.get_frame().set_linewidth(0.48)
        _save_timeseries_variant(fig, str(spec["outfile"]))


def plot_prediction_traces_radical_twenty(start_step: int = 0, max_step: int = 100) -> None:
    computed = [_compute_case(case) for case in CASES]
    for spec in RADICAL_TIMESERIES_STYLES:
        _plot_prediction_traces_radical_style(
            computed,
            start_step=start_step,
            max_step=max_step,
            spec=spec,
        )
    preview_paths = [OUT_DIR / f"{spec['outfile']}.png" for spec in RADICAL_TIMESERIES_STYLES]
    with plt.rc_context(MEDIUM_RC | {"font.size": 7.2, "axes.linewidth": 0.0}):
        fig, axes = plt.subplots(5, 4, figsize=(12.0, 20.5), dpi=220, facecolor="white")
        for ax, spec, path in zip(axes.flat, RADICAL_TIMESERIES_STYLES, preview_paths):
            ax.imshow(plt.imread(path))
            ax.set_title(str(spec["name"]), loc="left", fontsize=9.0, pad=2.0)
            ax.axis("off")
        for ax in axes.flat[len(RADICAL_TIMESERIES_STYLES) :]:
            ax.axis("off")
        fig.subplots_adjust(left=0.010, right=0.990, top=0.985, bottom=0.010, wspace=0.080, hspace=0.135)
        fig.savefig(
            OUT_DIR / "fig-timeseries-radical-20-overview.png",
            facecolor="white",
            edgecolor="none",
            bbox_inches="tight",
            pad_inches=0.04,
            dpi=350,
        )
        fig.savefig(
            OUT_DIR / "fig-timeseries-radical-20-overview.pdf",
            facecolor="white",
            edgecolor="none",
            bbox_inches="tight",
            pad_inches=0.04,
        )
        plt.close(fig)
    print(f"wrote {OUT_DIR / 'fig-timeseries-radical-20-overview.png'}")


def plot_prediction_traces_model_lanes(start_step: int = 0, max_step: int = 100) -> None:
    """Render the selected publication model-lane prediction-trace variant."""
    computed = [_compute_case(case) for case in CASES]
    _plot_prediction_traces_radical_style(
        computed,
        start_step=start_step,
        max_step=max_step,
        spec=RADICAL_TIMESERIES_STYLES[1],
    )


def _style_3d_axis(ax: plt.Axes) -> None:
    ax.set_facecolor("white")
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor((1.0, 1.0, 1.0, 1.0))
        axis.pane.set_edgecolor("#D9D5CC")
        axis._axinfo["grid"]["color"] = "#D9D5CC"
        axis._axinfo["grid"]["linewidth"] = 0.45
        axis._axinfo["tick"]["inward_factor"] = 0.0
        axis._axinfo["tick"]["outward_factor"] = 0.22
    ax.tick_params(axis="both", which="major", pad=1.5, labelsize=7.0)


def plot_prediction_traces_3d() -> None:
    data_path = OUT_DIR / "fig_timeseries_trace_data.csv"
    if not data_path.exists():
        plot_prediction_traces()
    data = pd.read_csv(data_path)

    model_order = ["ESN", "QRC", "Sym-QRC"]
    y_positions = dict(zip(model_order, [0.0, 3.0, 6.0]))
    case_titles = {
        "Advection_K6": "Advection $K=6$",
        "Lorenz96_K6": "Lorenz-96 $K=6$",
    }

    fig = plt.figure(figsize=(7.0, 3.95), facecolor="white")
    axes = [
        fig.add_subplot(1, 2, 1, projection="3d"),
        fig.add_subplot(1, 2, 2, projection="3d"),
    ]

    for ax, dataset_key in zip(axes, ["Advection_K6", "Lorenz96_K6"]):
        frame = data[data["dataset_key"] == dataset_key].sort_values("test_step")
        x = frame["test_step"].to_numpy()
        truth = frame["truth"].to_numpy()

        z_min = min(float(frame[col].min()) for col in ["truth", *model_order])
        z_max = max(float(frame[col].max()) for col in ["truth", *model_order])
        z_range = z_max - z_min + 1e-12
        z_floor = z_min - 0.23 * z_range
        z_pad = 0.08 * z_range
        max_err = max(float(frame[f"abs_error_{model}"].max()) for model in model_order) + 1e-12

        for model in model_order:
            y_center = y_positions[model]
            y_truth = np.full_like(x, y_center - 0.32, dtype=float)
            y_model = np.full_like(x, y_center + 0.32, dtype=float)
            err = frame[f"abs_error_{model}"].to_numpy()
            rgba = np.array(mpl.colors.to_rgba(COLORS[model]))
            strip_alpha = 0.12 + 0.58 * np.clip(err / max_err, 0.0, 1.0)
            face = np.zeros((2, len(x), 4), dtype=float)
            face[..., :3] = rgba[:3]
            face[..., 3] = strip_alpha[None, :]
            strip_half_width = 0.180
            Xs = np.vstack([x, x])
            Ys = np.vstack(
                [
                    np.full_like(x, y_center - strip_half_width, dtype=float),
                    np.full_like(x, y_center + strip_half_width, dtype=float),
                ]
            )
            Zs = np.full_like(Xs, z_floor, dtype=float)
            ax.plot_surface(
                Xs,
                Ys,
                Zs,
                facecolors=face,
                shade=False,
                linewidth=0,
                antialiased=False,
                zorder=1,
            )
            ax.plot(
                x,
                y_truth,
                truth,
                color=COLORS["truth"],
                lw=1.05,
                alpha=0.70,
                linestyle=(0, (3.0, 2.0)),
                solid_capstyle="round",
                zorder=2,
            )
            ax.plot(
                x,
                y_model,
                frame[model].to_numpy(),
                color=COLORS[model],
                lw=1.30 if model != "Sym-QRC" else 1.48,
                alpha=0.96,
                solid_capstyle="round",
                zorder=3,
            )

        ax.text2D(0.02, 0.96, case_titles[dataset_key], transform=ax.transAxes, ha="left", va="top", fontsize=9.4, fontweight="bold")
        ax.set_xlim(0, 149)
        ax.set_ylim(-1.15, 7.15)
        ax.set_zlim(z_floor, z_max + z_pad)
        ax.set_xticks([0, 50, 100, 150])
        ax.set_yticks([y_positions[m] for m in model_order])
        ax.set_yticklabels(model_order)
        ax.set_xlabel("")
        ax.set_ylabel("", labelpad=0)
        ax.set_zlabel("")
        ax.text2D(0.42, -0.050, "test step", transform=ax.transAxes, ha="center", va="top", fontsize=8.0)
        ax.view_init(elev=30, azim=-55)
        ax.dist = 9.0
        _style_3d_axis(ax)

    legend_lines = [
        plt.Line2D([0], [0], color=COLORS["truth"], lw=1.5, linestyle=(0, (3.0, 2.0)), label="truth"),
        plt.Line2D([0], [0], color=COLORS["ESN"], lw=1.4, label="ESN"),
        plt.Line2D([0], [0], color=COLORS["QRC"], lw=1.4, label="QRC"),
        plt.Line2D([0], [0], color=COLORS["Sym-QRC"], lw=1.6, label="Sym-QRC"),
    ]
    fig.legend(
        handles=legend_lines,
        loc="upper center",
        ncol=4,
        frameon=False,
        bbox_to_anchor=(0.55, 0.985),
        handlelength=1.75,
        columnspacing=1.80,
        handletextpad=0.45,
    )

    fig.subplots_adjust(left=0.025, right=0.985, bottom=0.085, top=0.830, wspace=0.050)
    for ext in ("pdf", "png"):
        fig.savefig(OUT_DIR / f"fig-timeseries-3d.{ext}", facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.02)
    try:
        pgf_path = OUT_DIR / "fig-timeseries-3d.pgf"
        fig.savefig(pgf_path, facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.02)
        pgf_path.write_text("\n".join(line.rstrip() for line in pgf_path.read_text().splitlines()) + "\n")
    except Exception as exc:
        print(f"  (PGF skipped for fig-timeseries-3d: {exc})")
    plt.close(fig)
    print(f"wrote {OUT_DIR / 'fig-timeseries-3d.pdf'}")


if __name__ == "__main__":
    plot_prediction_traces_overlay_error(start_step=0, max_step=240, output_name="fig-timeseries")
