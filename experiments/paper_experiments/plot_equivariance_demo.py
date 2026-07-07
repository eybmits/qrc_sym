from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import datasets as cross
import ehor_factorial_features as ehor
import qrc_experiment_utils as rev
from run_exp6_measurement_budget_control import apply_observable_scramble, make_scramble_plans


ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "publication_figures"
OUT_DIR.mkdir(exist_ok=True)

DATASET_KEY = "Advection_K8"
SEED = 0
TRAIN_SIZE = 100
TRAIN_SIZES = [100, 200, 400]
N_VAL = 220
N_TEST = 420
BATCH_SIZE = 240
SCRAMBLE_SEED = 20260624
SHIFT = 3

COLORS = {
    "truth": "#20201F",
    "input": "#20201F",
    "QRC": "#E24B4A",
    "Sym-QRC": "#1D9E75",
}

MEDIUM_RC = {
    "font.family": "serif",
    "font.serif": ["Computer Modern Roman", "Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "cm",
    "font.size": 8.2,
    "axes.labelsize": 8.6,
    "xtick.labelsize": 7.4,
    "ytick.labelsize": 7.4,
    "axes.linewidth": 0.95,
    "lines.linewidth": 1.45,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "figure.dpi": 350,
    "savefig.dpi": 700,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.002,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
}

mpl.rcParams.update(MEDIUM_RC)


def _boxed(ax: plt.Axes) -> None:
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("0.15")
        spine.set_linewidth(0.95)
    ax.tick_params(axis="both", which="both", top=True, right=True)
    ax.set_axisbelow(True)


def _compute() -> dict[str, np.ndarray]:
    display, K, maker = cross.DATASETS[DATASET_KEY]
    need = max(TRAIN_SIZES) + N_VAL + N_TEST
    X_raw, Y_raw, _ = maker(need)
    X, Y, _ = cross.normalize_xy(X_raw[:need], Y_raw[:need], max(TRAIN_SIZES))

    cfg = rev.make_base_args(K, TRAIN_SIZES, N_VAL, N_TEST, BATCH_SIZE)
    tr = np.arange(TRAIN_SIZE)
    val = np.arange(max(TRAIN_SIZES), max(TRAIN_SIZES) + N_VAL)
    test = np.arange(max(TRAIN_SIZES) + N_VAL, max(TRAIN_SIZES) + N_VAL + N_TEST)
    alphas = np.logspace(cfg.alpha_min_exp, cfg.alpha_max_exp, cfg.n_alphas)

    X_rot = np.roll(X, SHIFT, axis=1)
    Y_rot = np.roll(Y, SHIFT, axis=1)

    # Baseline 0000: untied encoding/Hamiltonian, scrambled observable channels,
    # site-wise readout (same construction as run_exp1_fixed61_ehor_pilot.py).
    qfm0 = ehor.DecoupledEHQFM(
        K,
        cfg.patch_offsets,
        depth=cfg.ham_depth,
        seed=SEED,
        encoding_tied=False,
        hamiltonian_tied=False,
        observable_orbits=True,
    )
    F0 = qfm0.transform_site(X, batch_size=cfg.batch_size)
    plan_seed = SCRAMBLE_SEED + 100_000 * SEED + K
    plan = make_scramble_plans(k=K, feature_dim=F0.shape[-1], n_scrambles=1, seed=plan_seed)[0]
    F0s = apply_observable_scramble(F0, plan)
    _, W0 = rev.base.select_untied(F0s, Y - X, tr, val, alphas)
    F0r = apply_observable_scramble(qfm0.transform_site(X_rot, batch_size=cfg.batch_size), plan)

    # Aligned 1111: tied encoding/Hamiltonian, orbit observables, shared readout.
    qfm1 = ehor.DecoupledEHQFM(
        K,
        cfg.patch_offsets,
        depth=cfg.ham_depth,
        seed=SEED + 10_000 + 1_000,
        encoding_tied=True,
        hamiltonian_tied=True,
        observable_orbits=True,
    )
    F1 = qfm1.transform_site(X, batch_size=cfg.batch_size)
    _, w1 = rev.base.select_shared(F1, Y - X, tr, val, alphas)
    F1r = qfm1.transform_site(X_rot, batch_size=cfg.batch_size)

    def pred_untied(F: np.ndarray, Xin: np.ndarray, t: int) -> np.ndarray:
        return Xin[t] + np.array([F[t, i, :] @ W0[i] for i in range(K)])

    def pred_shared(F: np.ndarray, Xin: np.ndarray, t: int) -> np.ndarray:
        return Xin[t] + (F[t] @ w1)[:, 0]

    def snap_err(pred: np.ndarray, truth: np.ndarray) -> float:
        return float(np.sqrt(np.mean((pred - truth) ** 2)) / (np.std(truth) + 1e-12))

    # Deterministic snapshot choice: the test step where the baseline is
    # accurate on the original input but fails on the rotated copy, while the
    # aligned model stays accurate on both. This makes the figure's point
    # (rotation alone breaks the untied model) visually unambiguous.
    gaps = []
    for t in test:
        e_base = snap_err(pred_untied(F0s, X, t), Y[t])
        e_base_rot = snap_err(pred_untied(F0r, X_rot, t), Y_rot[t])
        e_sym = snap_err(pred_shared(F1, X, t), Y[t])
        e_sym_rot = snap_err(pred_shared(F1r, X_rot, t), Y_rot[t])
        gaps.append(e_base_rot - 4.0 * e_base - 4.0 * (e_sym + e_sym_rot))
    t_star = int(test[int(np.argmax(gaps))])

    # Equivariance gap over the full test set: || predict(R x) - R predict(x) ||,
    # normalized per step, for both models.
    def full_untied(F: np.ndarray, Xin: np.ndarray) -> np.ndarray:
        out = np.empty((len(test), K))
        for i in range(K):
            out[:, i] = F[test, i, :] @ W0[i]
        return Xin[test] + out

    def full_shared(F: np.ndarray, Xin: np.ndarray) -> np.ndarray:
        return Xin[test] + (F[test].reshape(-1, F.shape[-1]) @ w1).reshape(len(test), K)

    def gap_series(rp: np.ndarray, pr: np.ndarray) -> np.ndarray:
        return np.sqrt(np.mean((rp - pr) ** 2, axis=1)) / (np.std(pr, axis=1) + 1e-12)

    base_gaps = gap_series(full_untied(F0r, X_rot), np.roll(full_untied(F0s, X), SHIFT, axis=1))
    sym_gaps = gap_series(full_shared(F1r, X_rot), np.roll(full_shared(F1, X), SHIFT, axis=1))
    nrmse_base = rev.base.nrmse(full_untied(F0s, X), Y[test])
    nrmse_sym = rev.base.nrmse(full_shared(F1, X), Y[test])
    pd.DataFrame(
        {
            "model": ["baseline_0000", "aligned_1111"],
            "mean_gap": [float(base_gaps.mean()), float(sym_gaps.mean())],
            "median_gap": [float(np.median(base_gaps)), float(np.median(sym_gaps))],
            "max_gap": [float(base_gaps.max()), float(sym_gaps.max())],
            "test_nrmse": [float(nrmse_base), float(nrmse_sym)],
            "n_test": [len(test)] * 2,
            "shift": [SHIFT] * 2,
        }
    ).to_csv(OUT_DIR / "fig_equivariance_summary.csv", index=False)
    print(
        f"mean equivariance gap over {len(test)} test steps: "
        f"baseline {base_gaps.mean():.3f}, aligned {sym_gaps.mean():.4f}; "
        f"test NRMSE baseline {nrmse_base:.3f}, aligned {nrmse_sym:.3f}"
    )

    return {
        "mean_gap_base": float(base_gaps.mean()),
        "mean_gap_sym": float(sym_gaps.mean()),
        "nrmse_base": float(nrmse_base),
        "nrmse_sym": float(nrmse_sym),
        "K": K,
        "t_star": t_star,
        "x": X[t_star],
        "x_rot": X_rot[t_star],
        "truth": Y[t_star],
        "truth_rot": Y_rot[t_star],
        "base": pred_untied(F0s, X, t_star),
        "base_rot": pred_untied(F0r, X_rot, t_star),
        "sym": pred_shared(F1, X, t_star),
        "sym_rot": pred_shared(F1r, X_rot, t_star),
    }


def _load_cached() -> dict[str, np.ndarray] | None:
    path = OUT_DIR / "fig_equivariance_data.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path)
    d: dict[str, np.ndarray] = {}
    for key, group in df.groupby("series"):
        d[key] = group.sort_values("site")["value"].to_numpy()
    d["K"] = len(d["x"])
    d["t_star"] = int(df["t_star"].iloc[0])
    summary_path = OUT_DIR / "fig_equivariance_summary.csv"
    if not summary_path.exists():
        return None
    summary = pd.read_csv(summary_path).set_index("model")
    if "test_nrmse" not in summary.columns:
        return None
    d["mean_gap_base"] = float(summary.loc["baseline_0000", "mean_gap"])
    d["mean_gap_sym"] = float(summary.loc["aligned_1111", "mean_gap"])
    d["nrmse_base"] = float(summary.loc["baseline_0000", "test_nrmse"])
    d["nrmse_sym"] = float(summary.loc["aligned_1111", "test_nrmse"])
    return d


def plot_equivariance_demo(output_name: str = "fig-equivariance", use_cache: bool = False) -> None:
    d = (_load_cached() if use_cache else None) or _compute()
    K = int(d["K"])
    sites = np.arange(K)

    rows = []
    for key in ["x", "x_rot", "truth", "truth_rot", "base", "base_rot", "sym", "sym_rot"]:
        for k in range(K):
            rows.append({"series": key, "site": k, "value": float(d[key][k]), "t_star": d["t_star"]})
    pd.DataFrame(rows).to_csv(OUT_DIR / "fig_equivariance_data.csv", index=False)

    # The equivariance test itself: do "predict, then rotate" and
    # "rotate, then predict" commute?
    base_pr = np.roll(d["base"], SHIFT)  # predict original, then rotate
    sym_pr = np.roll(d["sym"], SHIFT)
    base_rp = d["base_rot"]  # rotate input, then predict
    sym_rp = d["sym_rot"]

    def gap(a: np.ndarray, b: np.ndarray) -> float:
        return float(np.sqrt(np.mean((a - b) ** 2)) / (np.std(b) + 1e-12))

    with plt.rc_context(MEDIUM_RC):
        fig = plt.figure(figsize=(3.45, 1.42), dpi=350, facecolor="white")
        gs = fig.add_gridspec(1, 3, left=0.020, right=0.995, top=0.800, bottom=0.185, wspace=0.140)
        ax_ring = fig.add_subplot(gs[0, 0], projection="polar")
        ax_base = fig.add_subplot(gs[0, 1])
        ax_sym = fig.add_subplot(gs[0, 2])

        # Panel 1: the rotation, on the actual sensor ring.
        in_vals = np.concatenate([d["x"], d["x_rot"]])
        v_lo, v_hi = float(in_vals.min()), float(in_vals.max())

        def to_radius(v: np.ndarray) -> np.ndarray:
            return 0.42 + 0.60 * (np.asarray(v) - v_lo) / (v_hi - v_lo + 1e-12)

        theta = 2.0 * np.pi * sites / K
        theta_closed = np.r_[theta, theta[:1]]
        ax_ring.set_theta_zero_location("N")
        ax_ring.set_theta_direction(-1)
        rad_orig = to_radius(d["x"])
        rad_rot = to_radius(d["x_rot"])
        ax_ring.plot(theta_closed, np.r_[rad_orig, rad_orig[:1]], color="0.74", lw=1.00, zorder=2)
        ax_ring.plot(theta_closed, np.r_[rad_rot, rad_rot[:1]], color=COLORS["input"], lw=1.30, solid_capstyle="round", zorder=3)
        ids = (sites - SHIFT) % K
        ax_ring.scatter(theta, rad_rot, c=plt.cm.viridis(ids / (K - 1)), s=11.0, zorder=5, edgecolors="white", linewidths=0.4)
        ax_ring.scatter(theta, rad_orig, c=plt.cm.viridis(sites / (K - 1)), s=6.0, zorder=4, alpha=0.55, edgecolors="none")
        p = int(np.argmax(d["x"]))
        arc_t = np.linspace(theta[p] + 0.16, theta[p] + SHIFT * 2.0 * np.pi / K - 0.16, 40)
        ax_ring.plot(arc_t[:-1], np.full(arc_t.size - 1, 0.55), color="0.40", lw=0.85, zorder=4)
        ax_ring.annotate(
            "",
            xy=(arc_t[-1], 0.55),
            xytext=(arc_t[-3], 0.55),
            arrowprops=dict(arrowstyle="-|>", color="0.40", lw=0.85, shrinkA=0, shrinkB=0),
            zorder=4,
        )
        ax_ring.set_ylim(0, 1.14)
        ax_ring.set_xticks([])
        ax_ring.set_yticks([])
        ax_ring.spines["polar"].set_color("0.15")
        ax_ring.spines["polar"].set_linewidth(0.95)
        ax_ring.grid(False)
        ax_ring.set_title(f"Rotate input by {SHIFT}", fontsize=7.4, pad=4.0)
        ax_ring.set_xlabel("sensor ring", fontsize=7.0, labelpad=2.5, color="0.30")

        # Panels 2-3: overlay of the two operation orders per model.
        pred_vals = np.concatenate([base_pr, base_rp, sym_pr, sym_rp])
        pad = 0.12 * (pred_vals.max() - pred_vals.min())
        ylim = (pred_vals.min() - pad, pred_vals.max() + pad)
        for ax, rp, pr, mean_gap, model, title in [
            (ax_base, base_rp, base_pr, d["mean_gap_base"], "QRC", "Baseline (0000)"),
            (ax_sym, sym_rp, sym_pr, d["mean_gap_sym"], "Sym-QRC", "Aligned (1111)"),
        ]:
            ax.plot(
                sites,
                rp,
                color=COLORS[model],
                lw=1.45,
                marker="o",
                markersize=2.6,
                markerfacecolor=COLORS[model],
                markeredgewidth=0,
                solid_capstyle="round",
                zorder=3,
            )
            ax.plot(sites, pr, color="0.25", lw=1.05, ls=(0, (2.4, 1.5)), zorder=4)
            ax.set_xlim(-0.35, K - 0.65)
            ax.set_ylim(*ylim)
            ax.set_xticks([])
            ax.set_yticks([])
            _boxed(ax)
            ax.set_title(title, fontsize=7.4, pad=4.0)
            ax.set_xlabel(f"gap {gap(rp, pr):.3f} (mean {mean_gap:.3f})", fontsize=6.8, labelpad=2.5, color="0.30")

        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"{output_name}.{ext}", facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.002, dpi=700 if ext == "png" else None)
        plt.close(fig)
    print(f"wrote {OUT_DIR / f'{output_name}.pdf'} (snapshot t={d['t_star']})")


def _input_window(n_steps: int) -> tuple[np.ndarray, np.ndarray, int, int]:
    display, K, maker = cross.DATASETS[DATASET_KEY]
    need = max(TRAIN_SIZES) + N_VAL + N_TEST
    X_raw, Y_raw, _ = maker(need)
    X, _, _ = cross.normalize_xy(X_raw[:need], Y_raw[:need], max(TRAIN_SIZES))
    d = _load_cached()
    t_star = int(d["t_star"]) if d else need - 1
    lo = t_star - n_steps + 1
    return X[lo : t_star + 1], np.roll(X, SHIFT, axis=1)[lo : t_star + 1], K, t_star


def _fourier_interp(v: np.ndarray, dense: np.ndarray) -> np.ndarray:
    K = len(v)
    c = np.fft.rfft(v)
    vals = np.full_like(dense, c[0].real / K)
    for m in range(1, len(c)):
        if 2 * m == K:
            vals += (c[m].real * np.cos(m * dense)) / K
        else:
            vals += 2.0 * (c[m].real * np.cos(m * dense) - c[m].imag * np.sin(m * dense)) / K
    return vals


def _crest(Xw: np.ndarray, v_lo: float, v_hi: float) -> np.ndarray:
    dense = np.linspace(0.0, 2.0 * np.pi, 257)[:-1]
    pts = []
    for t in range(Xw.shape[0]):
        vals = _fourier_interp(Xw[t], dense)
        a = float(dense[int(np.argmax(vals))])
        r = 0.72 + 0.55 * (float(vals.max()) - v_lo) / (v_hi - v_lo + 1e-12)
        pts.append((r * np.cos(a), r * np.sin(a), float(t)))
    return np.asarray(pts)


def _draw_cylinder(ax, Xw: np.ndarray, K: int, ids: np.ndarray, crest_color: str, v_lo: float, v_hi: float, ghost: np.ndarray | None = None, highlight_pos: int | None = None) -> None:
    T = Xw.shape[0]
    theta = 2.0 * np.pi * np.arange(K) / K
    th_closed = np.r_[theta, theta[:1]]

    def radius(v: np.ndarray) -> np.ndarray:
        return 0.72 + 0.55 * (np.asarray(v) - v_lo) / (v_hi - v_lo + 1e-12)

    for t in range(0, T - 1, 4):
        r = np.r_[radius(Xw[t]), radius(Xw[t])[:1]]
        ax.plot(r * np.cos(th_closed), r * np.sin(th_closed), float(t) * np.ones(K + 1), color="0.62", lw=0.50, alpha=0.70, zorder=1)

    if ghost is not None:
        ax.plot(ghost[:, 0], ghost[:, 1], ghost[:, 2], color="0.70", lw=1.10, solid_capstyle="round", zorder=2)
    if highlight_pos is not None:
        # World-line of one sensor: its full time series as a radial wiggle.
        # Under rotation the identical series reappears SHIFT positions on.
        r_wl = radius(Xw[:, highlight_pos])
        zs = np.arange(T, dtype=float)
        ax.plot(r_wl * np.cos(theta[highlight_pos]), r_wl * np.sin(theta[highlight_pos]), zs, color="#D97A21", lw=1.55, solid_capstyle="round", zorder=3)
    # Crest helix: angle of the interpolated field maximum at every step.
    P = _crest(Xw, v_lo, v_hi)
    ax.plot(P[:, 0], P[:, 1], P[:, 2], color=crest_color, lw=1.7, solid_capstyle="round", zorder=3)

    # Final ring = the snapshot that enters the models, with sensor-identity dots.
    r_last = radius(Xw[-1])
    r_closed = np.r_[r_last, r_last[:1]]
    ax.plot(r_closed * np.cos(th_closed), r_closed * np.sin(th_closed), float(T - 1) * np.ones(K + 1), color="#20201F", lw=1.35, zorder=4)
    ax.scatter(
        r_last * np.cos(theta),
        r_last * np.sin(theta),
        np.full(K, float(T - 1)),
        c=plt.cm.viridis(ids / (K - 1)),
        s=11.0,
        edgecolors="white",
        linewidths=0.4,
        zorder=5,
        depthshade=False,
    )
    ax.set_box_aspect((1.0, 1.0, 1.30))
    ax.view_init(elev=16, azim=-62)
    ax.set_axis_off()
    lim = 1.16
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_zlim(0, T - 1)


def plot_equivariance_demo_cylinder(output_name: str = "fig-equivariance", n_steps: int = 60) -> None:
    d = _load_cached() or _compute()
    K = int(d["K"])
    sites = np.arange(K)
    Xw, Xw_rot, _, t_star = _input_window(n_steps)
    v_lo = float(min(Xw.min(), Xw_rot.min()))
    v_hi = float(max(Xw.max(), Xw_rot.max()))

    base_pr = np.roll(d["base"], SHIFT)
    sym_pr = np.roll(d["sym"], SHIFT)
    base_rp = d["base_rot"]
    sym_rp = d["sym_rot"]

    def gap(a: np.ndarray, b: np.ndarray) -> float:
        return float(np.sqrt(np.mean((a - b) ** 2)) / (np.std(b) + 1e-12))

    with plt.rc_context(MEDIUM_RC):
        fig = plt.figure(figsize=(3.45, 2.60), dpi=350, facecolor="white")
        gs = fig.add_gridspec(
            2, 2, left=0.045, right=0.990, top=0.905, bottom=0.105,
            hspace=0.315, wspace=0.180, height_ratios=[1.30, 1.00],
        )
        ax_orig = fig.add_subplot(gs[0, 0], projection="3d")
        ax_rot = fig.add_subplot(gs[0, 1], projection="3d")
        ax_base = fig.add_subplot(gs[1, 0])
        ax_sym = fig.add_subplot(gs[1, 1])

        H = 5  # highlighted sensor identity; sits side-on in both views
        _draw_cylinder(ax_orig, Xw, K, sites, "#4A6FA5", v_lo, v_hi, highlight_pos=H)
        _draw_cylinder(ax_rot, Xw_rot, K, (sites - SHIFT) % K, "#4A6FA5", v_lo, v_hi, ghost=_crest(Xw, v_lo, v_hi), highlight_pos=(H + SHIFT) % K)
        ax_orig.set_title("Input over time", fontsize=7.4, pad=-1.0)
        ax_rot.set_title(f"Rotated by {SHIFT} sensors", fontsize=7.4, pad=-1.0)
        ax_orig.text2D(0.03, 0.16, "time", transform=ax_orig.transAxes, fontsize=6.4, color="0.35", rotation=76)
        fig.text(
            0.500,
            0.760,
            "$\\circlearrowright$",
            ha="center",
            va="center",
            fontsize=13,
            color="0.30",
        )
        # Sparkline: the highlighted sensor's series (orange, left cylinder)
        # is identical to the series at its rotated position (right cylinder).
        ax_spark = fig.add_axes([0.428, 0.560, 0.146, 0.105])
        ts = np.arange(Xw.shape[0])
        ax_spark.plot(ts, Xw[:, H], color="#D97A21", lw=1.15, solid_capstyle="round")
        ax_spark.plot(ts, Xw_rot[:, (H + SHIFT) % K], color="0.15", lw=0.75, ls=(0, (2.0, 1.6)))
        ax_spark.set_xticks([])
        ax_spark.set_yticks([])
        for spine in ax_spark.spines.values():
            spine.set_color("0.60")
            spine.set_linewidth(0.6)
        ax_spark.set_title("same series", fontsize=5.9, color="0.30", pad=1.5)

        pred_vals = np.concatenate([base_pr, base_rp, sym_pr, sym_rp])
        pad = 0.12 * (pred_vals.max() - pred_vals.min())
        ylim = (pred_vals.min() - pad, pred_vals.max() + pad)
        for ax, rp, pr, mean_gap, model, title in [
            (ax_base, base_rp, base_pr, d["mean_gap_base"], "QRC", "Baseline (0000)"),
            (ax_sym, sym_rp, sym_pr, d["mean_gap_sym"], "Sym-QRC", "Aligned (1111)"),
        ]:
            ax.plot(
                sites,
                rp,
                color=COLORS[model],
                lw=1.45,
                marker="o",
                markersize=2.6,
                markerfacecolor=COLORS[model],
                markeredgewidth=0,
                solid_capstyle="round",
                zorder=3,
            )
            ax.plot(sites, pr, color="0.25", lw=1.05, ls=(0, (2.4, 1.5)), zorder=4)
            ax.set_xlim(-0.35, K - 0.65)
            ax.set_ylim(*ylim)
            ax.set_xticks([])
            ax.set_yticks([])
            _boxed(ax)
            ax.set_title(title, fontsize=7.4, pad=3.0)
            ax.set_xlabel(f"gap {gap(rp, pr):.3f} (mean {mean_gap:.3f})", fontsize=6.8, labelpad=2.5, color="0.30")

        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"{output_name}.{ext}", facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.002, dpi=700 if ext == "png" else None)
        plt.close(fig)
    print(f"wrote {OUT_DIR / f'{output_name}.pdf'} (window ends at snapshot t={t_star})")


def _draw_strand_cylinder(ax, Xw: np.ndarray, K: int, active: dict[int, str], v_abs: float, pred: np.ndarray | None = None, pred_label: str = "", alt_pred: tuple[int, float] | None = None, label_ang_deg: float = -38.0, label_ha: str = "left") -> None:
    from mpl_toolkits.mplot3d.art3d import Line3DCollection

    T = Xw.shape[0]
    # Rendering phase: places the active sensors (s3 original, s6 rotated)
    # near the cylinder's silhouette edges for the fixed camera azimuth.
    theta = 2.0 * np.pi * np.arange(K) / K + np.deg2rad(95.5)
    R = 1.0
    norm = plt.Normalize(-v_abs, v_abs)
    cmap = plt.cm.RdBu_r

    # Guide rings at fixed radius (the sensors do not move).
    th_dense = np.linspace(0, 2 * np.pi, 121)
    for z in (0, T // 3, 2 * T // 3, T - 1):
        lw = 1.15 if z == T - 1 else 0.45
        col = "#20201F" if z == T - 1 else "0.80"
        ax.plot(R * np.cos(th_dense), R * np.sin(th_dense), float(z) * np.ones_like(th_dense), color=col, lw=lw, zorder=4 if z == T - 1 else 1)

    # Two active sensors carry the color-coded reading; the rest are scaffold.
    zs = np.arange(T, dtype=float)
    for k in range(K):
        x0, y0 = R * np.cos(theta[k]), R * np.sin(theta[k])
        if k in active:
            pts = np.column_stack([np.full(T, x0), np.full(T, y0), zs])
            segs = np.stack([pts[:-1], pts[1:]], axis=1)
            vals = 0.5 * (Xw[:-1, k] + Xw[1:, k])
            ax.plot(np.full(T, x0), np.full(T, y0), zs, color="#20201F", lw=4.3, zorder=2, solid_capstyle="round")
            lc = Line3DCollection(segs, cmap=cmap, norm=norm, capstyle="round")
            lc.set_array(vals)
            lc.set_linewidth(3.1)
            lc.set_zorder(3)
            ax.add_collection3d(lc)
            # Label at the strand's base, where nothing else lives.
            ax.text(1.38 * x0, 1.38 * y0, -T * 0.10, active[k], fontsize=6.6, ha="center", va="top", color="#20201F")
        else:
            # Inactive sensors: just a dot on the top ring.
            ax.scatter([x0], [y0], [float(T - 1)], color="0.45", s=4.5, zorder=5, depthshade=False)

    if pred is not None:
        # The predicted next slice, floating above the cylinder: under input
        # rotation the predicted ring rotates along.
        z_p = T * 1.30
        ax.plot(R * np.cos(th_dense), R * np.sin(th_dense), z_p * np.ones_like(th_dense), color="0.62", lw=0.55, ls=(0, (2.6, 2.2)), zorder=4)
        ax.scatter(
            R * np.cos(theta),
            R * np.sin(theta),
            np.full(K, z_p),
            c=plt.cm.RdBu_r(norm(pred)),
            s=15.0,
            edgecolors="0.20",
            linewidths=0.45,
            zorder=6,
            depthshade=False,
        )
        for k in active:
            x0, y0 = R * np.cos(theta[k]), R * np.sin(theta[k])
            ax.plot([x0, x0], [y0, y0], [float(T - 1), z_p], color="0.45", lw=0.65, ls=(0, (1.6, 1.6)), zorder=5)
        if alt_pred is not None:
            k_alt, v_alt = alt_pred
            xa, ya = 1.14 * R * np.cos(theta[k_alt]), 1.14 * R * np.sin(theta[k_alt])
            ax.scatter([xa], [ya], [z_p], marker="X", c=[plt.cm.RdBu_r(norm(v_alt))], s=17.0, edgecolors="#E24B4A", linewidths=0.75, zorder=7, depthshade=False)
        ang_l = np.deg2rad(label_ang_deg)
        ax.text(1.58 * np.cos(ang_l), 1.58 * np.sin(ang_l), z_p, pred_label, fontsize=6.8, ha=label_ha, va="center", color="#20201F")

    ax.set_box_aspect((1.0, 1.0, 1.42))
    ax.view_init(elev=16, azim=-62)
    ax.set_axis_off()
    lim = 1.24
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_zlim(-T * 0.06, T * 1.36)


def plot_equivariance_demo_showcase(output_name: str = "fig-equivariance", n_steps: int = 60) -> None:
    d = _load_cached() or _compute()
    Xw, Xw_rot, K, t_star = _input_window(n_steps)
    v_abs = float(max(abs(Xw).max(), abs(Xw_rot).max()))
    H = 3  # active sensor; its relabeled copy shows the largest baseline error
    H_rot = (H + SHIFT) % K

    with plt.rc_context(MEDIUM_RC):
        fig = plt.figure(figsize=(3.45, 2.65), dpi=350, facecolor="white")
        gs = fig.add_gridspec(
            2, 2, left=0.095, right=0.985, top=0.910, bottom=0.130,
            hspace=0.090, wspace=0.240, height_ratios=[2.10, 0.62],
        )
        ax_orig = fig.add_subplot(gs[0, 0], projection="3d")
        ax_rot = fig.add_subplot(gs[0, 1], projection="3d")
        ax_ts_o = fig.add_subplot(gs[1, 0])
        ax_ts_r = fig.add_subplot(gs[1, 1])

        _draw_strand_cylinder(
            ax_orig, Xw, K, {H: f"$s_{H}$"}, v_abs,
            pred=d["sym"], pred_label="$\\hat{y}$",
        )
        _draw_strand_cylinder(
            ax_rot, Xw_rot, K, {H_rot: f"$s_{H_rot}$"}, v_abs,
            pred=d["sym_rot"], pred_label=f"$R_{{{SHIFT}}}\\,\\hat{{y}}$",
            alt_pred=(H_rot, float(d["base_rot"][H_rot])),
            label_ang_deg=208.0, label_ha="right",
        )
        ax_orig.set_title("Input field on the sensor ring", fontsize=7.3, pad=1.0)
        ax_rot.set_title(f"Rotated by {SHIFT} sensors", fontsize=7.3, pad=1.0)
        fig.text(0.505, 0.800, "$\\circlearrowright$", ha="center", va="center", fontsize=11, color="0.30")
        fig.text(0.505, 0.754, f"$R_{{{SHIFT}}}$", ha="center", va="center", fontsize=6.4, color="0.30")

        # Comparison inset: prediction at the relabeled sensor. The shared
        # model reproduces yhat_H exactly; the untied baseline does not.
        y_orig = float(d["sym"][H])
        y_al = float(d["sym_rot"][H_rot])
        y_bl = float(d["base_rot"][H_rot])
        y_tr = float(d["truth_rot"][H_rot])
        ax_c = fig.add_axes([0.448, 0.440, 0.114, 0.225])
        ax_c.plot([0.35], [y_orig], marker="o", mfc="none", mec="#20201F", ms=6.0, mew=0.9, ls="none", zorder=3)
        ax_c.plot([0.35], [y_al], marker="o", color="#1D9E75", ms=3.0, ls="none", zorder=4)
        ax_c.plot([0.35], [y_bl], marker="X", color="#E24B4A", ms=5.0, ls="none", zorder=3)
        span = abs(y_orig - y_bl)
        lo, hi = min(y_orig, y_bl) - 0.55 * span, max(y_orig, y_bl) + 0.55 * span
        ax_c.set_xlim(0, 2.1)
        ax_c.set_ylim(lo, hi)
        ax_c.set_xticks([])
        ax_c.set_yticks([])
        for name, spine in ax_c.spines.items():
            spine.set_visible(name == "left")
            spine.set_color("0.45")
            spine.set_linewidth(0.6)
        ax_c.set_title(f"pred. at $s_{H_rot}$", fontsize=5.9, color="0.30", pad=2.0)
        ax_c.text(0.62, y_al, "1111 $=\\hat{y}_" + str(H) + "$", fontsize=5.4, va="center", ha="left", color="#1D9E75")
        ax_c.text(0.62, y_bl, "0000", fontsize=5.4, va="center", ha="left", color="#E24B4A")
        fig.text(
            0.505,
            0.408,
            f"NRMSE {d['nrmse_base']:.3f} $\\to$ {d['nrmse_sym']:.3f}",
            ha="center",
            va="center",
            fontsize=5.9,
            color="#1D9E75",
        )

        # Flat 2D time arrow beside the left cylinder.
        from matplotlib.patches import FancyArrowPatch

        arrow = FancyArrowPatch(
            (0.052, 0.400), (0.052, 0.830),
            transform=fig.transFigure, arrowstyle="-|>", mutation_scale=6,
            lw=0.85, color="0.35",
        )
        fig.add_artist(arrow)
        fig.text(0.033, 0.615, "time", rotation=90, ha="center", va="center", fontsize=6.6, color="0.35")

        # The active sensor's actual time series, below each cylinder.
        ts = np.arange(Xw.shape[0])
        for ax, series, ghost, label in [
            (ax_ts_o, Xw[:, H], None, f"$x_{{{H}}}(t)$"),
            (ax_ts_r, Xw_rot[:, H_rot], Xw[:, H], f"$x_{{{H_rot}}}^{{\\mathrm{{rot}}}}(t)$"),
        ]:
            ax.plot(ts, series, color="#20201F", lw=1.15, solid_capstyle="round", zorder=3)
            if ghost is not None:
                ax.plot(ts, ghost, color="#D97A21", lw=0.85, ls=(0, (2.2, 1.5)), zorder=4)
            ax.set_xlim(0, 60)
            pad = 0.16 * (2 * v_abs)
            ax.set_ylim(-v_abs - pad, v_abs + pad)
            ax.set_xticks([0, 30, 60])
            ax.set_yticks([])
            ax.tick_params(axis="x", labelsize=5.8, pad=1.5, length=2.0)
            ax.set_xlabel("time step", fontsize=6.2, labelpad=0.8)
            ax.text(0.03, 0.84, label, transform=ax.transAxes, fontsize=6.6, ha="left", va="center")
            _boxed(ax)
        ax_ts_r.text(0.97, 0.84, f"$= x_{{{H}}}(t)$", transform=ax_ts_r.transAxes, fontsize=6.6, ha="right", va="center", color="#D97A21")

        # Shared colorbar for the field value.
        cax = fig.add_axes([0.945, 0.450, 0.015, 0.340])
        sm = plt.cm.ScalarMappable(cmap=plt.cm.RdBu_r, norm=plt.Normalize(-v_abs, v_abs))
        cb = fig.colorbar(sm, cax=cax)
        cb.set_ticks([])
        cb.outline.set_linewidth(0.5)
        cax.set_title("$x$", fontsize=6.4, pad=2.0)

        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"{output_name}.{ext}", facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.002, dpi=700 if ext == "png" else None)
        plt.close(fig)
    print(f"wrote {OUT_DIR / f'{output_name}.pdf'} (window ends at snapshot t={t_star})")


def _draw_slice_stack(ax, layers: np.ndarray, K: int, ref: int, ref_label: str, g_lo: float, g_hi: float, pred: np.ndarray, p_abs: float, flag: np.ndarray | None = None) -> None:
    """Stacked horizontal slices: gray history layers below, colored
    next-step prediction slice on top."""
    theta = 2.0 * np.pi * np.arange(K) / K + np.deg2rad(95.5)
    th_dense = np.linspace(0, 2 * np.pi, 121)
    R = 1.0
    n_hist = layers.shape[0]
    z_pred = n_hist + 1.15

    for i in range(n_hist):
        ax.plot(R * np.cos(th_dense), R * np.sin(th_dense), float(i) * np.ones_like(th_dense), color="0.86", lw=0.55, zorder=1)
        shade = 0.22 + 0.62 * (layers[i] - g_lo) / (g_hi - g_lo + 1e-12)
        edge = ["#20201F" if k == ref else "white" for k in range(K)]
        lw = [0.85 if k == ref else 0.35 for k in range(K)]
        ax.scatter(
            R * np.cos(theta), R * np.sin(theta), np.full(K, float(i)),
            c=plt.cm.Greys(shade), s=12.0, edgecolors=edge, linewidths=lw,
            zorder=3, depthshade=False,
        )
    ax.text(1.52 * np.cos(theta[ref]), 1.52 * np.sin(theta[ref]), float(n_hist - 1), ref_label, fontsize=6.2, ha="center", va="center", color="#20201F")

    # Prediction slice.
    ax.plot(R * np.cos(th_dense), R * np.sin(th_dense), z_pred * np.ones_like(th_dense), color="0.62", lw=0.55, ls=(0, (2.6, 2.2)), zorder=4)
    pnorm = plt.Normalize(-p_abs, p_abs)
    edge = ["#E24B4A" if flag is not None and flag[k] else "0.25" for k in range(K)]
    lw = [1.1 if flag is not None and flag[k] else 0.45 for k in range(K)]
    ax.scatter(
        R * np.cos(theta), R * np.sin(theta), np.full(K, z_pred),
        c=plt.cm.RdBu_r(pnorm(pred)), s=17.0, edgecolors=edge, linewidths=lw,
        zorder=6, depthshade=False,
    )

    ax.set_box_aspect((1.0, 1.0, 1.12))
    ax.view_init(elev=24, azim=-62)
    ax.set_axis_off()
    lim = 1.30
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_zlim(-0.6, z_pred + 0.75)


def plot_equivariance_demo_slices(output_name: str = "fig-equivariance", n_hist: int = 3) -> None:
    d = _load_cached() or _compute()
    K = int(d["K"])
    Xw, Xw_rot, _, t_star = _input_window(n_hist)
    g_lo, g_hi = float(min(Xw.min(), Xw_rot.min())), float(max(Xw.max(), Xw_rot.max()))
    p_abs = float(max(abs(d["sym"]).max(), abs(d["sym_rot"]).max(), abs(d["base_rot"]).max()))
    H, H_rot = 3, (3 + SHIFT) % K
    mismatch = np.abs(d["base_rot"] - d["sym_rot"]) > 0.10

    with plt.rc_context(MEDIUM_RC):
        fig = plt.figure(figsize=(3.45, 1.72), dpi=350, facecolor="white")
        gs = fig.add_gridspec(1, 3, left=0.060, right=0.930, top=0.840, bottom=0.120, wspace=0.060)
        axes = [fig.add_subplot(gs[0, c], projection="3d") for c in range(3)]

        _draw_slice_stack(axes[0], Xw, K, H, f"$s_{H}$", g_lo, g_hi, d["sym"], p_abs)
        _draw_slice_stack(axes[1], Xw_rot, K, H_rot, f"$s_{H_rot}$", g_lo, g_hi, d["sym_rot"], p_abs)
        _draw_slice_stack(axes[2], Xw_rot, K, H_rot, f"$s_{H_rot}$", g_lo, g_hi, d["base_rot"], p_abs, flag=mismatch)

        axes[0].set_title("Input $x$", fontsize=7.2, pad=-2.0)
        axes[1].set_title("Aligned (1111)", fontsize=7.2, pad=-2.0)
        axes[2].set_title("Baseline (0000)", fontsize=7.2, pad=-2.0)

        axes[0].text2D(0.500, -0.055, "$\\hat{y}$ on top", transform=axes[0].transAxes, ha="center", va="top", fontsize=6.4, color="0.30")
        axes[1].text2D(0.500, -0.055, "$=R_3\\hat{y}$  \\checkmark".replace("\\checkmark", "$\\checkmark$"), transform=axes[1].transAxes, ha="center", va="top", fontsize=6.4, color="#1D9E75")
        axes[2].text2D(0.500, -0.055, "$\\neq R_3\\hat{y}$  $\\times$", transform=axes[2].transAxes, ha="center", va="top", fontsize=6.4, color="#E24B4A")

        # Rotation marker in the gap between the original and rotated stacks.
        fig.text(0.372, 0.620, "$\\circlearrowright$", ha="center", va="center", fontsize=10, color="0.30")
        fig.text(0.372, 0.535, f"$R_{{{SHIFT}}}$", ha="center", va="center", fontsize=6.4, color="0.30")

        # Time arrow.
        from matplotlib.patches import FancyArrowPatch

        arrow = FancyArrowPatch(
            (0.035, 0.200), (0.035, 0.700),
            transform=fig.transFigure, arrowstyle="-|>", mutation_scale=5,
            lw=0.8, color="0.35",
        )
        fig.add_artist(arrow)
        fig.text(0.019, 0.450, "time", rotation=90, ha="center", va="center", fontsize=6.2, color="0.35")

        # Shared colorbar for the prediction values.
        cax = fig.add_axes([0.950, 0.240, 0.014, 0.520])
        sm = plt.cm.ScalarMappable(cmap=plt.cm.RdBu_r, norm=plt.Normalize(-p_abs, p_abs))
        cb = fig.colorbar(sm, cax=cax)
        cb.set_ticks([])
        cb.outline.set_linewidth(0.5)
        cax.set_title("$\\hat{y}$", fontsize=6.2, pad=2.0)

        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"{output_name}.{ext}", facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.002, dpi=700 if ext == "png" else None)
        plt.close(fig)
    print(f"wrote {OUT_DIR / f'{output_name}.pdf'} (snapshot t={t_star})")


def _draw_pattern_stack(
    ax,
    K: int,
    pattern: dict[int, float],
    p_lo: float,
    p_hi: float,
    ref: int,
    ref_label: str,
    pred_val: float,
    g_lo: float,
    g_hi: float,
    expected_val: float | None = None,
    show_target_marker: bool = False,
    n_ctx: int = 2,
    recurrence: bool = False,
    orig_pattern: dict[int, float] | None = None,
    orig_ref: int | None = None,
    orig_pred: float | None = None,
) -> None:
    """Gray context rings, one input ring with a colored local pattern
    (warm colors), and a prediction ring on top with the tracked sensor's
    prediction in green. `show_target_marker` draws the shifted target
    reference; `expected_val` makes the baseline's actual prediction visible
    next to that target."""
    theta = 2.0 * np.pi * np.arange(K) / K + np.deg2rad(95.5)
    th_dense = np.linspace(0, 2 * np.pi, 121)
    R = 1.0
    # `recurrence` lifts the pattern (and its prediction) higher so it reads as the
    # SAME pattern seen at a LATER time; a vertical ellipsis below hints it recurred
    # earlier. A SHARED z-limit (below) pins every column's base ring to the same
    # on-page height -- so the bottoms align while the lifted columns reach higher.
    SHIFT = 3.2
    shift = SHIFT if recurrence else 0.0
    z_in = float(n_ctx) * 1.85 + 0.70 + shift
    pred_gap = 3.1 if recurrence else 2.70  # wider gap separates the top rings
    z_pred = z_in + pred_gap
    z_top_shared = float(n_ctx) * 1.85 + 0.70 + SHIFT + 3.10  # max z_pred across columns

    def warm(v: float) -> tuple:
        # the pattern NEIGHBORS of the tracked sensor stay orange (spatial context)
        return plt.cm.Oranges(0.45 + 0.42 * (v - p_lo) / (p_hi - p_lo + 1e-12))

    GREEN_REF = plt.cm.viridis(6.0 / 7.0)  # EXACT second-to-last time-stack color

    def cool(v: float) -> tuple:
        return plt.cm.Greens(0.45 + 0.50 * (v - g_lo) / (g_hi - g_lo + 1e-12))

    # Context slices: uniform gray, just showing that history exists.
    for i in range(n_ctx):
        ax.plot(R * np.cos(th_dense), R * np.sin(th_dense), float(i) * 1.85 * np.ones_like(th_dense), color="0.90", lw=0.5, zorder=1)
        front = np.cos(theta - np.deg2rad(-62.0)) > 0
        ax.scatter(R * np.cos(theta[front]), R * np.sin(theta[front]), np.full(int(front.sum()), float(i) * 1.85), c="0.84", s=12.0, edgecolors="none", zorder=2, depthshade=False)
        ax.scatter(R * np.cos(theta[~front]), R * np.sin(theta[~front]), np.full(int((~front).sum()), float(i) * 1.85), c="0.91", s=7.5, edgecolors="none", zorder=2, depthshade=False)

    # Input slice: gray everywhere except the tracked local pattern.
    ax.plot(R * np.cos(th_dense), R * np.sin(th_dense), z_in * np.ones_like(th_dense), color="0.76", lw=0.6, zorder=2)
    for k in range(K):
        if k == ref:
            # the tracked sensor: green (same greenish as in the time-stack)
            ax.scatter([R * np.cos(theta[k])], [R * np.sin(theta[k])], [z_in], c=[GREEN_REF], s=28.0, edgecolors="#20201F", linewidths=0.5, zorder=4, depthshade=False)
        elif k in pattern:
            ax.scatter([R * np.cos(theta[k])], [R * np.sin(theta[k])], [z_in], c=[warm(pattern[k])], s=28.0, edgecolors="#20201F", linewidths=0.5, zorder=4, depthshade=False)
        else:
            is_front = np.cos(theta[k] - np.deg2rad(-62.0)) > 0
            ax.scatter([R * np.cos(theta[k])], [R * np.sin(theta[k])], [z_in], c="0.62" if is_front else "0.85", s=12.0 if is_front else 7.5, edgecolors="none", zorder=3, depthshade=False)
    ax.text(1.60 * np.cos(theta[ref]), 1.60 * np.sin(theta[ref]), z_in - 0.95, ref_label, fontsize=6.8, ha="center", va="center", color="#20201F")

    if recurrence:
        # A prominent vertical ellipsis, centered in a clear gap below the lifted
        # pattern, marks that the SAME pattern recurred at earlier times -- so the
        # pattern ring reads as a LATER point in time. A clearly vertical ellipsis
        # glyph in the gap reads unambiguously as "...".
        z_ctx_top = float(n_ctx - 1) * 1.85
        ax.text(0.0, 0.0, 0.5 * (z_ctx_top + z_in), r"$\vdots$", fontsize=17, ha="center", va="center",
                color="0.26", zorder=7)

    # Prediction slice: only the tracked sensor's prediction is colored.
    ax.plot(R * np.cos(th_dense), R * np.sin(th_dense), z_pred * np.ones_like(th_dense), color="0.62", lw=0.55, ls=(0, (2.6, 2.2)), zorder=4)
    for k in range(K):
        if k != ref:
            ax.scatter([R * np.cos(theta[k])], [R * np.sin(theta[k])], [z_pred], facecolors="white", s=13.0, edgecolors="0.68", linewidths=0.5, zorder=5, depthshade=False)
    x0, y0 = R * np.cos(theta[ref]), R * np.sin(theta[ref])
    ax.plot([x0, x0], [y0, y0], [z_in, z_pred], color="0.45", lw=0.80, ls=(0, (1.6, 1.6)), zorder=5)
    target_color = plt.cm.viridis(1.0)
    if show_target_marker and expected_val is None:
        ax.scatter([x0], [y0], [z_pred], facecolors="none", edgecolors=[target_color],
                   s=58.0, linewidths=1.15, zorder=7, depthshade=False)
    if expected_val is not None:
        # Baseline panel: the yellow halo marks the shifted target at this
        # sensor site, while the blue fill marks the untied-readout prediction.
        # Keeping both concentric avoids a misleading geometric offset; the
        # mismatch is the predicted value/color, not the station location.
        ax.scatter([x0], [y0], [z_pred + 0.02], c=["#2E6FB2"], s=30.0,
                   edgecolors="#20201F", linewidths=0.6, zorder=8, depthshade=False)
        ax.scatter([x0], [y0], [z_pred + 0.03], facecolors="none", edgecolors=[target_color],
                   s=58.0, linewidths=1.15, zorder=9, depthshade=False)
    else:
        # Correct prediction, EXACT top time-stack yellow (the next time step).
        ax.scatter([x0], [y0], [z_pred + 0.02], c=[target_color], s=30.0,
                   edgecolors="#20201F", linewidths=0.6, zorder=8, depthshade=False)

    # All three right-hand panels use the same 3D box and limits, so the ring
    # size and the two lower gray context rings align exactly across columns.
    ax.set_box_aspect((1.0, 1.0, 1.58))
    ax.view_init(elev=24, azim=-62)
    ax.set_axis_off()
    lim = 1.06
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_zlim(-1.0, z_top_shared + 1.35)


def _draw_time_stack(ax, K, n_rings, ref, ts_cmap, dz: float = 1.72) -> None:
    """The film-strip snapshots folded into one 3D column: grey rings with only
    the tracked sensor colored by the time colormap (viridis), matching the
    film-strip style, so the reader sees the snapshots stacked in time."""
    theta = 2.0 * np.pi * np.arange(K) / K + np.deg2rad(95.5)
    th_dense = np.linspace(0, 2 * np.pi, 121)
    R = 1.0
    for i in range(n_rings):
        z = i * dz
        col = ts_cmap(i / (n_rings - 1))
        ax.plot(R * np.cos(th_dense), R * np.sin(th_dense), z * np.ones_like(th_dense),
                color="0.80", lw=0.7, alpha=0.9, zorder=2 + 2 * i)
        for k in range(K):
            if k == ref:
                ax.scatter([R * np.cos(theta[k])], [R * np.sin(theta[k])], [z], c=[col], s=26.0,
                           edgecolors="#20201F", linewidths=0.5, zorder=3 + 2 * i, depthshade=False)
            else:
                if i == n_rings - 1:
                    ax.scatter([R * np.cos(theta[k])], [R * np.sin(theta[k])], [z],
                               facecolors="white", s=13.0, edgecolors="0.68", linewidths=0.5,
                               zorder=2 + 2 * i, depthshade=False)
                else:
                    is_front = np.cos(theta[k] - np.deg2rad(-62.0)) > 0
                    ax.scatter([R * np.cos(theta[k])], [R * np.sin(theta[k])], [z],
                               c="0.62" if is_front else "0.85", s=12.0 if is_front else 7.5,
                               edgecolors="none", zorder=2 + 2 * i, depthshade=False)
    # sensor labels: keep only s3 and s6 (all other sensor numbers removed)
    z_top = (n_rings - 1) * dz
    for k in (3, 6):
        lx = 1.17 * np.cos(theta[k])
        ly = 1.17 * np.sin(theta[k])
        # spread the two labels apart: s3 further left, s6 further right
        if k == 3:
            lx -= 0.50
            ly += 0.06
        elif k == 6:
            lx += 0.38
        ax.text(lx, ly, z_top, f"$s_{k}$", fontsize=8.0, ha="center", va="center", color="#20201F", zorder=100)
    ax.set_box_aspect((1.0, 1.0, 2.9))
    ax.view_init(elev=22, azim=-62)
    ax.set_axis_off()
    lim = 1.06
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_zlim(-0.55, (n_rings - 1) * dz + 0.55)


def plot_equivariance_demo_pattern(output_name: str = "fig-equivariance") -> None:
    d = _load_cached() or _compute()
    K = int(d["K"])
    x, x_rot = d["x"], d["x_rot"]

    # Local pattern: the advecting hot spot and its two trailing neighbors.
    p = int(np.argmax(x))
    pat = [p, (p + 1) % K, (p + 2) % K]
    ref = (p + 1) % K  # the sensor the hot spot advects onto; also where the baseline fails
    ref_rot = (ref + SHIFT) % K
    pat_rot = [(k + SHIFT) % K for k in pat]
    pattern = {k: float(x[k]) for k in pat}
    pattern_rot = {k: float(x_rot[k]) for k in pat_rot}
    p_lo, p_hi = min(pattern.values()), max(pattern.values())
    y_ref = float(d["sym"][ref])
    y_al = float(d["sym_rot"][ref_rot])
    y_bl = float(d["base_rot"][ref_rot])
    g_lo, g_hi = min(y_bl, y_al) - 0.15, max(y_bl, y_al) + 0.15

    with plt.rc_context(MEDIUM_RC):
        # Smaller canvas than \columnwidth so everything scales up on the page.
        fig = plt.figure(figsize=(3.05, 1.52), dpi=350, facecolor="white")
        gs = fig.add_gridspec(1, 3, left=0.150, right=0.995, top=0.840, bottom=0.135, wspace=0.060)
        axes = [fig.add_subplot(gs[0, c], projection="3d") for c in range(3)]

        _draw_pattern_stack(axes[0], K, pattern, p_lo, p_hi, ref, f"$s_{ref}$", y_ref, g_lo, g_hi)
        _draw_pattern_stack(axes[1], K, pattern_rot, p_lo, p_hi, ref_rot, f"$s_{ref_rot}$", y_al, g_lo, g_hi, show_target_marker=True)
        _draw_pattern_stack(axes[2], K, pattern_rot, p_lo, p_hi, ref_rot, f"$s_{ref_rot}$", y_bl, g_lo, g_hi, expected_val=y_al)

        axes[0].set_title("Input $x$", fontsize=7.2, pad=-2.0)
        axes[1].set_title("Aligned (1111)", fontsize=7.2, pad=-2.0)
        axes[2].set_title("Baseline (0000)", fontsize=7.2, pad=-2.0)

        # Point out what the rings are: top dashed = our prediction.
        axes[0].text2D(-0.075, 0.810, "prediction\n$\\hat{y}_{t+1}$", transform=axes[0].transAxes, fontsize=5.9, color="0.30", ha="right", va="center", linespacing=1.25)
        axes[0].text2D(-0.075, 0.530, "input $x_t$", transform=axes[0].transAxes, fontsize=5.9, color="0.30", ha="right", va="center")

        axes[0].text2D(0.500, -0.055, "$\\hat{y}=F(x)$", transform=axes[0].transAxes, ha="center", va="top", fontsize=6.4, color="0.30")
        axes[1].text2D(0.500, -0.055, "$F(R_3x)=R_3F(x)$  $\\checkmark$", transform=axes[1].transAxes, ha="center", va="top", fontsize=6.4, color="#1D9E75")
        axes[2].text2D(0.500, -0.055, "$F(R_3x)\\neq R_3F(x)$  $\\times$", transform=axes[2].transAxes, ha="center", va="top", fontsize=6.4, color="#E24B4A")

        # Horizontal (perspective) rotation arrow between the stacks.
        ax_r = fig.add_axes([0.388, 0.600, 0.078, 0.100])
        ax_r.axis("off")
        t_arc = np.linspace(np.deg2rad(-215), np.deg2rad(115), 60)
        ax_r.plot(np.cos(t_arc), 0.38 * np.sin(t_arc), color="0.30", lw=0.95, solid_capstyle="round")
        ax_r.annotate(
            "",
            xy=(np.cos(t_arc[-1]), 0.38 * np.sin(t_arc[-1])),
            xytext=(np.cos(t_arc[-4]), 0.38 * np.sin(t_arc[-4])),
            arrowprops=dict(arrowstyle="-|>", color="0.30", lw=0.95, shrinkA=0, shrinkB=0),
        )
        ax_r.set_xlim(-1.45, 1.45)
        ax_r.set_ylim(-1.15, 1.15)
        fig.text(0.427, 0.545, f"$R_{{{SHIFT}}}$", ha="center", va="center", fontsize=6.4, color="0.30")

        from matplotlib.patches import FancyArrowPatch

        arrow = FancyArrowPatch(
            (0.013, 0.200), (0.013, 0.700),
            transform=fig.transFigure, arrowstyle="-|>", mutation_scale=5,
            lw=0.8, color="0.35",
        )
        fig.add_artist(arrow)
        fig.text(-0.003, 0.450, "time", rotation=90, ha="center", va="center", fontsize=6.2, color="0.35")

        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"{output_name}.{ext}", facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.002, dpi=700 if ext == "png" else None)
        plt.close(fig)
    print(f"wrote {OUT_DIR / f'{output_name}.pdf'} (pattern at s{p}-s{pat[-1]}, ref s{ref} -> s{ref_rot})")


def plot_ring_timeseries_explainer(output_name: str = "fig-ring-timeseries", n_rings: int = 8, stride: int = 8, sensor: int = 3) -> None:
    """Companion explainer for the equivariance figure: one sensor marked on
    every time slice (colored by time), mapped to its real time series."""
    from mpl_toolkits.mplot3d import proj3d

    span = (n_rings - 1) * stride + 1
    Xw, _, K, t_star = _input_window(span)
    series = Xw[:, sensor]
    sample_idx = np.arange(0, span, stride)
    cmap = plt.cm.viridis

    # Rendering phase: put the marked sensor on the right silhouette edge so
    # the connectors to the series panel stay short.
    phase = np.deg2rad(28.0) - 2.0 * np.pi * sensor / K
    theta = 2.0 * np.pi * np.arange(K) / K + phase
    th_dense = np.linspace(0, 2 * np.pi, 121)
    R = 1.0

    with plt.rc_context(MEDIUM_RC):
        fig = plt.figure(figsize=(3.05, 1.80), dpi=350, facecolor="white")
        gs = fig.add_gridspec(1, 2, left=0.075, right=0.985, top=0.900, bottom=0.170, wspace=0.30, width_ratios=[1.0, 0.92])
        ax3 = fig.add_subplot(gs[0, 0], projection="3d")
        ax2 = fig.add_subplot(gs[0, 1])

        marked_pts = []
        for i, t_idx in enumerate(sample_idx):
            z = float(t_idx)
            ax3.plot(R * np.cos(th_dense), R * np.sin(th_dense), z * np.ones_like(th_dense), color="0.88", lw=0.5, zorder=1)
            others = [k for k in range(K) if k != sensor]
            ax3.scatter(
                R * np.cos(theta[others]), R * np.sin(theta[others]), np.full(len(others), z),
                c="0.82", s=6.5, edgecolors="none", zorder=2, depthshade=False,
            )
            ax3.scatter(
                [R * np.cos(theta[sensor])], [R * np.sin(theta[sensor])], [z],
                c=[cmap(i / (n_rings - 1))], s=17.0, edgecolors="#20201F", linewidths=0.5,
                zorder=4, depthshade=False,
            )
            marked_pts.append((R * np.cos(theta[sensor]), R * np.sin(theta[sensor]), z))
        ax3.text(
            1.42 * np.cos(theta[sensor]), 1.42 * np.sin(theta[sensor]), -0.16 * span,
            f"$s_{sensor}$", fontsize=6.6, ha="center", va="top", color="#20201F",
        )
        ax3.set_box_aspect((1.0, 1.0, 2.05))
        ax3.view_init(elev=13, azim=-62)
        ax3.set_axis_off()
        lim = 1.18
        ax3.set_xlim(-lim, lim)
        ax3.set_ylim(-lim, lim)
        ax3.set_zlim(-0.05 * span, 1.05 * span)

        # The same sensor's real time series, time running upward.
        ax2.plot(series, np.arange(span), color="#20201F", lw=1.10, solid_capstyle="round", zorder=3)
        ax2.scatter(
            series[sample_idx], sample_idx,
            c=cmap(np.arange(n_rings) / (n_rings - 1)), s=17.0,
            edgecolors="#20201F", linewidths=0.5, zorder=4,
        )
        ax2.set_ylim(-0.05 * span, 1.05 * span)
        pad = 0.18 * (series.max() - series.min())
        ax2.set_xlim(series.min() - pad, series.max() + pad)
        ax2.set_yticks([])
        ax2.set_xticks([])
        ax2.set_xlabel(f"reading $x_{{s_{sensor}}}(t)$", fontsize=6.6, labelpad=2.0)
        _boxed(ax2)

        # Dotted connectors: each marked ring dot maps to its series sample.
        fig.canvas.draw()
        inv = fig.transFigure.inverted()
        proj = ax3.get_proj()
        for i, ((mx, my, mz), t_idx) in enumerate(zip(marked_pts, sample_idx)):
            px, py, _ = proj3d.proj_transform(mx, my, mz, proj)
            f0 = inv.transform(ax3.transData.transform((px, py)))
            f1 = inv.transform(ax2.transData.transform((float(series[t_idx]), float(t_idx))))
            fig.add_artist(
                mpl.lines.Line2D(
                    [f0[0] + 0.008, f1[0] - 0.006],
                    [f0[1], f1[1]],
                    transform=fig.transFigure,
                    color=cmap(i / (n_rings - 1)),
                    lw=0.55,
                    ls=(0, (1.8, 1.8)),
                    alpha=0.65,
                    zorder=1,
                )
            )

        from matplotlib.patches import FancyArrowPatch

        arrow = FancyArrowPatch(
            (0.030, 0.200), (0.030, 0.830),
            transform=fig.transFigure, arrowstyle="-|>", mutation_scale=5,
            lw=0.8, color="0.35",
        )
        fig.add_artist(arrow)
        fig.text(0.014, 0.520, "time", rotation=90, ha="center", va="center", fontsize=6.2, color="0.35")

        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"{output_name}.{ext}", facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.002, dpi=700 if ext == "png" else None)
        plt.close(fig)
    print(f"wrote {OUT_DIR / f'{output_name}.pdf'} (sensor s{sensor}, {n_rings} slices, stride {stride})")


def plot_data_and_equivariance(output_name: str = "fig-ring-equivariance", n_rings: int = 8, stride: int = 8, ts_sensor: int = 3) -> None:
    """Two-column combined figure: data layout (ring stack + one sensor's
    series, time on x) on the left, the three-panel equivariance/pattern
    demonstration on the right."""
    d = _load_cached() or _compute()
    K = int(d["K"])
    x, x_rot = d["x"], d["x_rot"]

    span = (n_rings - 1) * stride + 1
    Xw_long, _, _, _ = _input_window(span)
    series = Xw_long[:, ts_sensor]
    sample_idx = np.arange(0, span, stride)
    ts_cmap = plt.cm.viridis

    # Pattern-demo data (same construction as plot_equivariance_demo_pattern).
    p = int(np.argmax(x))
    pat = [p, (p + 1) % K, (p + 2) % K]
    ref = (p + 1) % K
    ref_rot = (ref + SHIFT) % K
    pat_rot = [(k + SHIFT) % K for k in pat]
    pattern = {k: float(x[k]) for k in pat}
    pattern_rot = {k: float(x_rot[k]) for k in pat_rot}
    p_lo, p_hi = min(pattern.values()), max(pattern.values())
    y_ref = float(d["sym"][ref])
    y_al = float(d["sym_rot"][ref_rot])
    y_bl = float(d["base_rot"][ref_rot])
    g_lo, g_hi = min(y_bl, y_al) - 0.15, max(y_bl, y_al) + 0.15

    with plt.rc_context(MEDIUM_RC):
        # Canvas smaller than \textwidth so everything scales up on the page.
        # No far-right key any more, so the stacks use the full width.
        fig = plt.figure(figsize=(6.05, 1.62), dpi=350, facecolor="white")
        gs = fig.add_gridspec(
            1, 5, left=0.045, right=0.955, top=0.910, bottom=0.205,
            wspace=0.130, width_ratios=[1.72, 1.40, 0.84, 0.84, 0.84],
        )
        gs_left = gs[0, 0].subgridspec(2, 1, height_ratios=[0.52, 1.00], hspace=0.10)
        ax_rings = fig.add_subplot(gs_left[0, 0])
        ax_ts = fig.add_subplot(gs_left[1, 0], sharex=ax_rings)
        ax_stack = fig.add_subplot(gs[0, 1], projection="3d")
        axes = [fig.add_subplot(gs[0, c], projection="3d") for c in (2, 3, 4)]

        # -- (left, top) film strip of ring snapshots sharing the time axis.
        # Phase chosen so the tracked sensor sits at the bottom of each ring,
        # giving straight vertical connectors to the series below.
        theta_k = 2.0 * np.pi * np.arange(K) / K + np.deg2rad(135.0)
        th_dense = np.linspace(0, 2 * np.pi, 121)
        # Draw the rings as TRUE circles: pick the x-radius, then derive the
        # y-radius from the axis's physical width:height so a unit in x and a
        # unit in y map to the same on-page distance. tight bbox preserves the
        # axis inch dimensions, so this holds in the saved PDF too.
        rx = 3.20
        y_lo, y_hi = -1.30, 1.30
        x_lo, x_hi = -rx - 1.0, span + rx + 1.0
        ax_rings.set_xlim(x_lo, x_hi)
        ax_rings.set_ylim(y_lo, y_hi)
        _pos = ax_rings.get_position()
        _fig_w, _fig_h = fig.get_size_inches()
        _ax_ratio = (_pos.width * _fig_w) / (_pos.height * _fig_h)
        ry = rx * _ax_ratio * ((y_hi - y_lo) / (x_hi - x_lo))
        for i, t_idx in enumerate(sample_idx):
            cxr = float(t_idx)
            ax_rings.plot(cxr + rx * np.cos(th_dense), ry * np.sin(th_dense), color="0.80", lw=0.55, zorder=1)
            for k in range(K):
                px = cxr + rx * np.cos(theta_k[k])
                py = ry * np.sin(theta_k[k])
                if k == ts_sensor:
                    continue
                ax_rings.scatter([px], [py], c="0.80", s=6.0, edgecolors="none", zorder=2)
            # The tracked sensor: fixed position on every ring, colored by time.
            mx = cxr + rx * np.cos(theta_k[ts_sensor])
            my = ry * np.sin(theta_k[ts_sensor])
            ax_rings.scatter([mx], [my], c=[ts_cmap(i / (n_rings - 1))], s=24.0,
                             edgecolors="#20201F", linewidths=0.55, zorder=4)
        ax_rings.text(float(sample_idx[0]) - rx - 1.6, ry * np.sin(theta_k[ts_sensor]), f"$s_{ts_sensor}$", fontsize=6.8, ha="right", va="center", color="#20201F")
        ax_rings.axis("off")

        # -- (left, bottom) that sensor's series, conventional orientation.
        ts = np.arange(span)
        ax_ts.plot(ts, series, color="#20201F", lw=1.35, solid_capstyle="round", zorder=3)
        ax_ts.scatter(sample_idx, series[sample_idx], c=ts_cmap(np.arange(n_rings) / (n_rings - 1)), s=24.0, edgecolors="#20201F", linewidths=0.55, zorder=4)
        ax_ts.set_xlim(x_lo, x_hi)
        pad = 0.16 * (series.max() - series.min())
        ax_ts.set_ylim(series.min() - pad, series.max() + pad)
        ax_ts.set_xticks([0, 28, 56])
        ax_ts.set_yticks([])
        ax_ts.tick_params(axis="x", labelsize=6.2, pad=1.5, length=2.0)
        ax_ts.set_xlabel("time step", fontsize=6.8, labelpad=1.2)
        ax_ts.set_ylabel(f"reading $x_{{s_{ts_sensor}}}(t)$", fontsize=6.8, labelpad=1.5)
        _boxed(ax_ts)

        # Straight dotted connectors: each snapshot marker points to its matching
        # time-series dot and stops there.
        from matplotlib.patches import ConnectionPatch

        my = ry * np.sin(theta_k[ts_sensor])
        for i, t_idx in enumerate(sample_idx):
            mx = float(t_idx) + rx * np.cos(theta_k[ts_sensor])
            con = ConnectionPatch(
                xyA=(mx, my - 0.10),
                coordsA=ax_rings.transData,
                xyB=(float(t_idx), float(series[t_idx])),
                coordsB=ax_ts.transData,
                color=ts_cmap(i / (n_rings - 1)),
                lw=0.70,
                linestyle=(0, (1.8, 1.8)),
                alpha=0.65,
                zorder=1,
            )
            fig.add_artist(con)

        # -- (middle) the same snapshots folded into one 3D time-stack, sized to
        # look like the prediction stacks (full height, large rings).
        _draw_time_stack(ax_stack, K, n_rings, ts_sensor, ts_cmap)
        _stack_pos = ax_stack.get_position()
        _stack_w = _stack_pos.width * 1.00
        ax_stack.set_position([
            _stack_pos.x0 + 0.50 * (_stack_pos.width - _stack_w),
            _stack_pos.y0 - 0.075,
            _stack_w,
            _stack_pos.height,
        ])
        _stack_pos = ax_stack.get_position()
        _left_pos = ax_rings.get_position()
        _title_y = _left_pos.y1 + 0.017
        fig.text(
            _left_pos.x0 + 0.5 * _left_pos.width,
            _title_y,
            "Sensor ring over time $\\rightarrow$ one sensor's time series",
            ha="center",
            va="bottom",
            fontsize=6.8,
            color="#20201F",
        )
        fig.text(
            _stack_pos.x0 + 0.5 * _stack_pos.width,
            _title_y,
            "stacked in time",
            ha="center",
            va="bottom",
            fontsize=6.8,
            color="#20201F",
        )

        # A single global time axis just right of the "stacked in time" column: the
        # stack runs early (bottom) to late (top), so one upward arrow labelled
        # "time" tells the reader that time increases upward across the whole figure.
        _sp = ax_stack.get_position()
        ax_time = fig.add_axes([_sp.x1 + 0.018, _sp.y0 - 0.005, 0.02, _sp.height + 0.010])
        ax_time.axis("off")
        ax_time.annotate("", xy=(0.5, 1.0), xytext=(0.5, 0.0), xycoords="axes fraction",
                         arrowprops=dict(arrowstyle="-|>", color="#000000", lw=1.25))
        ax_time.text(-0.12, 0.5, "time", rotation=90, ha="center", va="center", fontsize=6.2, color="#000000")

        # Copy the input pattern (green tracked sensor + orange neighbors) onto the
        # second-to-last ring, so the reader sees the Input panel is that slice.
        _theta_st = 2.0 * np.pi * np.arange(K) / K + np.deg2rad(95.5)
        _z6 = 6 * 1.72  # second-to-last level (dz in _draw_time_stack)
        for k in pat:
            _cc = plt.cm.viridis(6.0 / 7.0) if k == ref else plt.cm.Oranges(0.45 + 0.42 * (pattern[k] - p_lo) / (p_hi - p_lo + 1e-12))
            ax_stack.scatter([np.cos(_theta_st[k])], [np.sin(_theta_st[k])], [_z6], c=[_cc], s=24.0,
                             edgecolors="#20201F", linewidths=0.5, zorder=50, depthshade=False)

        # -- (right) the three pattern stacks. Aligned/Baseline lift the pattern
        # one time-layer (with a vertical ellipsis below) so it reads as the same
        # pattern recurring at a later time; Input stays at its base layer.
        _draw_pattern_stack(axes[0], K, pattern, p_lo, p_hi, ref, f"$s_{ref}$", y_ref, g_lo, g_hi)
        _draw_pattern_stack(axes[1], K, pattern_rot, p_lo, p_hi, ref_rot, f"$s_{ref_rot}$", y_al, g_lo, g_hi, show_target_marker=True, recurrence=True)
        _draw_pattern_stack(axes[2], K, pattern_rot, p_lo, p_hi, ref_rot, f"$s_{ref_rot}$", y_bl, g_lo, g_hi, expected_val=y_al, recurrence=True)
        axes[0].set_title("Input $x$", fontsize=6.8, pad=-1.0)
        axes[1].set_title("Aligned", fontsize=6.8, pad=-1.0)
        axes[2].set_title("Baseline", fontsize=6.8, pad=-1.0)
        # Bottom description labels drawn at FIGURE level on a COMMON baseline, so
        # they stay aligned across the three columns even though Aligned/Baseline
        # sit higher; baseline y taken from the (unlifted) Input axes.
        p0 = axes[0].get_position()
        y_w = p0.y0 - 0.045 * p0.height
        y_note = p0.y0 - 0.140 * p0.height
        y_m = p0.y0 - 0.235 * p0.height
        _words = ["input $x_t$", "matches target", "misses target"]
        # Aligned/Baseline predictions are the recurred pattern's forecast, i.e. at
        # a different (later) time step than the Input slice.
        _notes = ["", "", ""]
        _math = ["$\\hat{y}=F(x_t)$", "$\\hat{y}_{t+1}=R_3F(x_t)$", "$\\hat{y}_{t+1}\\neq R_3F(x_t)$"]
        for a, w, note, m in zip(axes, _words, _notes, _math):
            q = a.get_position(); cx = 0.5 * (q.x0 + q.x1)
            fig.text(cx, y_w, w, ha="center", va="top", fontsize=6.6, color="black")
            if note:
                fig.text(cx, y_note, note, ha="center", va="top", fontsize=6.6, color="black")
            fig.text(cx, y_m, m, ha="center", va="top", fontsize=6.6, color="black")

        # rotation arc between input and aligned stacks.
        pos_a = axes[0].get_position()
        pos_b = axes[1].get_position()
        cx = 0.5 * (pos_a.x1 + pos_b.x0)
        ax_r = fig.add_axes([cx - 0.027, 0.615, 0.054, 0.170])
        ax_r.axis("off")
        t_arc = np.linspace(np.deg2rad(-215), np.deg2rad(115), 60)
        ax_r.plot(np.cos(t_arc[:-6]), 0.38 * np.sin(t_arc[:-6]), color="#000000", lw=1.20, solid_capstyle="round")
        # Arrowhead capping the arc end, continuing its tangent.
        x0h, y0h = np.cos(t_arc[-8]), 0.38 * np.sin(t_arc[-8])
        x1h, y1h = np.cos(t_arc[-1]), 0.38 * np.sin(t_arc[-1])
        ax_r.annotate(
            "",
            xy=(x1h, y1h),
            xytext=(x0h, y0h),
            arrowprops=dict(arrowstyle="-|>,head_width=0.30,head_length=0.55", color="#000000", lw=1.20, shrinkA=0, shrinkB=0),
        )
        ax_r.set_xlim(-1.45, 1.45)
        ax_r.set_ylim(-1.15, 1.15)
        fig.text(cx, 0.555, f"$R_{{{SHIFT}}}$", ha="center", va="center", fontsize=6.8, color="#000000")

        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"{output_name}.{ext}", facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.002, dpi=700 if ext == "png" else None)
        plt.close(fig)
    print(f"wrote {OUT_DIR / f'{output_name}.pdf'}")


if __name__ == "__main__":
    import sys

    if "--flat" in sys.argv:
        plot_equivariance_demo(use_cache="--cached" in sys.argv)
    elif "--tube" in sys.argv:
        plot_equivariance_demo_cylinder()
    elif "--showcase" in sys.argv:
        plot_equivariance_demo_showcase()
    elif "--slices" in sys.argv:
        plot_equivariance_demo_slices()
    elif "--ring-ts" in sys.argv:
        plot_ring_timeseries_explainer()
    else:
        plot_data_and_equivariance()
