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
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 8.5,
    "axes.labelsize": 8.5,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "axes.linewidth": 1.05,
    "lines.linewidth": 2.0,
    "lines.markersize": 3.0,
    "xtick.major.width": 1.0,
    "ytick.major.width": 1.0,
    "xtick.major.size": 3.2,
    "ytick.major.size": 3.2,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "figure.dpi": 350,
    "savefig.dpi": 700,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.002,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
}

mpl.rcParams.update(MEDIUM_RC)


def panel_label(ax: plt.Axes, label: str, *, x: float = -0.080, y: float = 0.72, fontsize: float = 9.6) -> None:
    ax.text(
        x,
        y,
        label.lower(),
        transform=ax.transAxes,
        ha="left",
        va="center",
        fontsize=fontsize,
        fontweight="bold",
        color="#000000",
        clip_on=False,
    )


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

TRACE_MODELS = ["QRC", "Sym-QRC"]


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
    n_test = 420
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
    steps = np.arange(150)
    frame = pd.DataFrame(
        {
            "dataset_key": case.dataset_key,
            "dataset": display,
            "K": K,
            "seed": case.seed,
            "train_size": case.train_size,
            "site": site,
            "test_step": steps,
            "truth": true[:150, site],
            "ESN": pred_esn[:150, site],
            "QRC": pred_qrc[:150, site],
            "Sym-QRC": pred_sym[:150, site],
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
                ax.plot(x, plot_frame["truth"], color=COLORS["truth"], lw=2.00, solid_capstyle="round", label="truth", zorder=2)[0],
                ax.plot(x, plot_frame["QRC"], color=COLORS["QRC"], lw=1.45, alpha=0.78, solid_capstyle="round", label="QRC", zorder=3)[0],
                ax.plot(x, plot_frame["Sym-QRC"], color=COLORS["Sym-QRC"], lw=1.65, alpha=0.86, solid_capstyle="round", label="Sym-QRC", zorder=5)[0],
            ]
            if not handles:
                handles = lines
                labels = [line.get_label() for line in lines]

            head_ax.axis("off")
            panel_label(head_ax, chr(ord("a") + idx), x=-0.070, y=0.72, fontsize=9.8)
            head_ax.text(0.000, 0.72, case.title, transform=head_ax.transAxes, ha="left", va="center", fontsize=8.50, fontweight="bold")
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
            for spine in ("top", "right"):
                ax.spines[spine].set_visible(False)
            ax.spines["left"].set_color("#8F8A80")
            ax.spines["bottom"].set_color("#8F8A80")
            ax.spines["left"].set_linewidth(1.05)
            ax.spines["bottom"].set_linewidth(1.05)

            for model in TRACE_MODELS:
                err = plot_frame[f"abs_error_{model}"].to_numpy()
                err_ax.fill_between(x, err, 0, color=COLORS[model], alpha=0.12 if model != "Sym-QRC" else 0.10, lw=0)
                err_ax.plot(x, err, color=COLORS[model], lw=1.00, alpha=0.78 if model != "Sym-QRC" else 0.86)
            err_ax.grid(False)
            max_err = max(float(plot_frame[f"abs_error_{model}"].max()) for model in TRACE_MODELS)
            err_ax.set_ylim(0, max_err * 1.14 + 1e-12)
            err_ax.set_xlim(start_step, max_step)
            err_ax.set_xticks(x_ticks)
            err_ax.set_xlabel("test step", fontweight="bold", labelpad=1.0)
            err_ax.tick_params(axis="both", pad=2)
            for spine in ("top", "right"):
                err_ax.spines[spine].set_visible(False)
            err_ax.spines["left"].set_color("#8F8A80")
            err_ax.spines["bottom"].set_color("#8F8A80")
            err_ax.spines["left"].set_linewidth(1.05)
            err_ax.spines["bottom"].set_linewidth(1.05)

        pred_axes[0].set_ylabel("target", fontweight="bold", labelpad=4)
        err_axes[0].set_ylabel(r"$|\mathrm{err}|$", fontweight="bold", labelpad=3)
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
                pred_ax.plot(x, plot_frame["truth"], color=COLORS["truth"], lw=2.00, solid_capstyle="round", label="truth", zorder=2)[0],
                pred_ax.plot(x, plot_frame["QRC"], color=COLORS["QRC"], lw=1.45, alpha=0.78, solid_capstyle="round", label="QRC", zorder=3)[0],
                pred_ax.plot(x, plot_frame["Sym-QRC"], color=COLORS["Sym-QRC"], lw=1.65, alpha=0.86, solid_capstyle="round", label="Sym-QRC", zorder=5)[0],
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
                    line.set_linewidth(2.00)

            window_metrics = {
                model: _window_nrmse(plot_frame["truth"].to_numpy(), plot_frame[model].to_numpy())
                for model in TRACE_MODELS
            }
            header_ax.axis("off")
            panel_label(header_ax, chr(ord("a") + idx), x=-0.145, y=0.70, fontsize=9.4)
            header_ax.text(0.000, 0.70, case.title, transform=header_ax.transAxes, ha="left", va="center", fontsize=8.20, fontweight="bold")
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
            pred_ax.set_ylabel("target", fontweight="bold", labelpad=3.0)

            for model in TRACE_MODELS:
                err = plot_frame[f"abs_error_{model}"].to_numpy()
                err_ax.fill_between(x, err, 0, color=COLORS[model], alpha=0.12 if model != "Sym-QRC" else 0.10, lw=0)
                err_ax.plot(x, err, color=COLORS[model], lw=1.00, alpha=0.78 if model != "Sym-QRC" else 0.86)
            max_err = max(float(plot_frame[f"abs_error_{model}"].max()) for model in TRACE_MODELS)
            err_ax.set_ylim(0, max_err * 1.14 + 1e-12)
            err_ax.set_xlim(start_step, max_step)
            err_ax.set_xticks(x_ticks)
            if idx == len(CASES) - 1:
                err_ax.set_xlabel("test step", fontweight="bold", labelpad=1.0)
            else:
                err_ax.tick_params(axis="x", labelbottom=False)
            err_ax.set_ylabel(r"$|\mathrm{err}|$", fontweight="bold", labelpad=2.0)
            err_ax.tick_params(axis="both", pad=1.4)
            err_ax.grid(False)

            for ax in (pred_ax, err_ax):
                for spine in ("top", "right"):
                    ax.spines[spine].set_visible(False)
                ax.spines["left"].set_color("#8F8A80")
                ax.spines["bottom"].set_color("#8F8A80")
                ax.spines["left"].set_linewidth(1.05)
                ax.spines["bottom"].set_linewidth(1.05)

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
        height_ratios=[3.2, 1.0, 0.62, 3.2, 1.0],
        hspace=0.18,
        left=0.13,
        right=0.97,
        top=0.94,
        bottom=0.08,
    )
    return fig, {
        "adv_main": fig.add_subplot(gs[0]),
        "adv_err": fig.add_subplot(gs[1]),
        "lor_main": fig.add_subplot(gs[3]),
        "lor_err": fig.add_subplot(gs[4]),
    }


def _variant_plot_frame(frame: pd.DataFrame, start_step: int, max_step: int) -> pd.DataFrame:
    return frame[(frame["test_step"] >= start_step) & (frame["test_step"] <= max_step)].copy()


def plot_prediction_traces_style02_juicy(start_step: int = 0, max_step: int = 100) -> None:
    computed = [_compute_case(case) for case in CASES]
    rc = {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": 9.6,
        "axes.labelsize": 10.2,
        "xtick.labelsize": 8.8,
        "ytick.labelsize": 8.8,
        "axes.linewidth": 1.75,
        "lines.linewidth": 2.95,
        "patch.linewidth": 1.0,
        "xtick.major.width": 1.55,
        "ytick.major.width": 1.55,
        "xtick.major.size": 4.2,
        "ytick.major.size": 4.2,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "axes.labelweight": "normal",
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    }
    with plt.rc_context(rc):
        fig = plt.figure(figsize=(4.16, 4.62), dpi=350, facecolor="white")
        gs = fig.add_gridspec(
            7,
            1,
            height_ratios=[0.30, 2.90, 0.74, 0.32, 0.30, 2.90, 0.74],
            hspace=0.050,
            left=0.070,
            right=0.985,
            top=0.968,
            bottom=0.090,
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
                main_ax.plot(x, truth, color="#000000", lw=3.20, alpha=1.00, label="truth", zorder=5, solid_capstyle="round")[0],
                main_ax.plot(x, qrc, color="#E24B4A", lw=2.05, alpha=0.58, label="QRC", zorder=3, solid_capstyle="round")[0],
                main_ax.plot(x, sym, color="#1D9E75", lw=2.45, alpha=0.86, label="Sym-QRC", zorder=6, solid_capstyle="round")[0],
            ]
            if not handles:
                handles = lines
                labels = [line.get_label() for line in lines]
            header_ax.set_xlim(0, 1)
            header_ax.set_ylim(0, 1)
            header_ax.axis("off")
            panel_label(header_ax, chr(ord("a") + idx), x=-0.075, y=0.50, fontsize=13.6)
            header_ax.text(
                0.000,
                0.50,
                f"NRMSE: QRC {_window_nrmse(truth, qrc):.3f}   Sym {_window_nrmse(truth, sym):.3f}",
                transform=header_ax.transAxes,
                fontsize=8.2,
                color="#333333",
                ha="left",
                va="center",
            )
            y_min = min(float(plot_frame[col].min()) for col in ["truth", "QRC", "Sym-QRC"])
            y_max = max(float(plot_frame[col].max()) for col in ["truth", "QRC", "Sym-QRC"])
            y_pad = 0.055 * (y_max - y_min + 1e-12)
            main_ax.set_ylim(y_min - y_pad, y_max + y_pad)
            main_ax.set_xlim(start_step, max_step)
            main_ax.tick_params(axis="x", labelbottom=False)
            main_ax.tick_params(axis="y", left=False, labelleft=False)
            main_ax.tick_params(axis="x", pad=1.8)
            main_ax.spines["left"].set_visible(False)
            main_ax.grid(False)

            err_qrc = np.abs(truth - qrc)
            err_sym = np.abs(truth - sym)
            err_ax.fill_between(x, 0, err_qrc, color="#E24B4A", alpha=0.30, linewidth=0)
            err_ax.fill_between(x, 0, err_sym, color="#1D9E75", alpha=0.44, linewidth=0)
            err_ax.plot(x, err_qrc, color="#E24B4A", lw=0.95, alpha=0.86)
            err_ax.plot(x, err_sym, color="#1D9E75", lw=1.05, alpha=0.94)
            err_ax.set_ylim(0, max(float(err_qrc.max()), float(err_sym.max())) * 1.18 + 1e-12)
            err_ax.set_xlim(start_step, max_step)
            if idx == len(CASES) - 1:
                err_ax.set_xlabel("test step", labelpad=1.0)
            else:
                err_ax.tick_params(axis="x", labelbottom=False)
            err_ax.tick_params(axis="y", left=False, labelleft=False)
            err_ax.tick_params(axis="x", pad=1.8)
            err_ax.spines["left"].set_visible(False)
            err_ax.grid(False)

        axes["adv_main"].legend(
            handles,
            labels,
            loc="upper right",
            frameon=False,
            fontsize=8.1,
            handlelength=1.25,
            handletextpad=0.28,
            borderaxespad=0.10,
            labelspacing=0.25,
        )
        _save_timeseries_variant(fig, "fig-timeseries-style02-juicy")


def plot_prediction_traces_style03_minimal_accent(start_step: int = 0, max_step: int = 100) -> None:
    computed = [_compute_case(case) for case in CASES]
    rc = {
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
        "font.size": 9.0,
        "axes.labelsize": 9.0,
        "xtick.labelsize": 8.0,
        "ytick.labelsize": 8.0,
        "axes.linewidth": 0.6,
        "lines.linewidth": 1.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    }
    with plt.rc_context(rc):
        fig, axes = _timeseries_style_axes((5.0, 6.0))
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
                main_ax.plot(x, truth, color="#666666", lw=1.8, alpha=0.85, label="truth", zorder=3)[0],
                main_ax.plot(x, qrc, color="#AAAAAA", lw=1.2, linestyle="--", label="QRC", zorder=2)[0],
                main_ax.plot(x, sym, color="#0B6E4F", lw=2.0, label="Sym-QRC", zorder=4)[0],
            ]
            if not handles:
                handles = lines
                labels = [line.get_label() for line in lines]
            panel_label(main_ax, chr(ord("a") + idx), x=-0.105, y=1.070, fontsize=11.5)
            main_ax.text(0.020, 1.060, case.title, transform=main_ax.transAxes, fontsize=9.5, fontweight="bold", color="#222222", ha="left", va="bottom")
            main_ax.text(
                0.990,
                1.060,
                f"QRC {_window_nrmse(truth, qrc):.3f}  ·  Sym {_window_nrmse(truth, sym):.3f}",
                transform=main_ax.transAxes,
                fontsize=7.5,
                color="#888888",
                ha="right",
                va="bottom",
            )
            y_min = min(float(plot_frame[col].min()) for col in ["truth", "QRC", "Sym-QRC"])
            y_max = max(float(plot_frame[col].max()) for col in ["truth", "QRC", "Sym-QRC"])
            y_pad = 0.085 * (y_max - y_min + 1e-12)
            main_ax.set_ylim(y_min - y_pad, y_max + y_pad)
            main_ax.set_xlim(start_step, max_step)
            main_ax.set_ylabel("target")
            main_ax.tick_params(axis="x", labelbottom=False)
            main_ax.tick_params(left=False, labelleft=False)

            err_qrc = np.abs(truth - qrc)
            err_sym = np.abs(truth - sym)
            err_ax.fill_between(x, 0, err_qrc, color="#CCCCCC", alpha=0.50, linewidth=0)
            err_ax.fill_between(x, 0, err_sym, color="#0B6E4F", alpha=0.50, linewidth=0)
            err_ax.plot(x, err_qrc, color="#9E9E9E", lw=0.75, alpha=0.70)
            err_ax.plot(x, err_sym, color="#0B6E4F", lw=0.85, alpha=0.88)
            err_ax.set_ylim(0, max(float(err_qrc.max()), float(err_sym.max())) * 1.18 + 1e-12)
            err_ax.set_xlim(start_step, max_step)
            err_ax.set_ylabel(r"$|\mathrm{err}|$", color="#888888")
            err_ax.tick_params(left=False, labelleft=False)
            if idx == len(CASES) - 1:
                err_ax.set_xlabel("test step")
            else:
                err_ax.tick_params(axis="x", labelbottom=False)

        axes["adv_main"].legend(handles, labels, loc="upper right", frameon=False, fontsize=7.5, handlelength=1.4, handletextpad=0.35)
        _save_timeseries_variant(fig, "fig-timeseries-style03-minimal-accent")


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
    plot_prediction_traces_column(start_step=0, max_step=100, output_name="fig-timeseries-column")
    plot_prediction_traces_column(start_step=0, max_step=20, output_name="fig-timeseries-column-0-20")
    plot_prediction_traces_style02_juicy(start_step=0, max_step=100)
    plot_prediction_traces_style03_minimal_accent(start_step=0, max_step=100)
