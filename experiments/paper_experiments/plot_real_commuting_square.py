"""Real-data commuting-square heatmap for the SymQRC mechanism gallery.

The plot reconstructs a single deterministic 61-feature O-isolation run and
visualizes whether the shared readout commutes with cyclic shifts:

    shift(readout residual(x))  versus  readout residual(shift(x)).

Top row: orbit-aligned 1111 features. Bottom row: same E=H=R but scrambled-O
features (1101). The figure is a visual diagnostic, not an additional aggregate
benchmark.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

import datasets as cross
import ehor_factorial_features as ehor
import qrc_experiment_utils as rev
from run_exp6_measurement_budget_control import apply_observable_scramble, make_scramble_plans


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "publication_figures" / "candidate_mechanism"

FEATURE_DIM = 61
DATASET_KEY = "Advection_K12"
TRAIN_SIZE = 100
N_VAL = 80
N_TEST = 160
N_TIME = 28
SEED = 0
QRC_SEED_OFFSET = 11100
SCRAMBLE_SEED = 20260622
SHIFT = 1

TEAL = "#1D9E75"
DARK_TEAL = "#085041"
RED = "#D64F56"
GRAY = "#666666"


def set_style() -> None:
    mpl.rcParams.update(
        {
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "font.family": "serif",
            "font.serif": ["Computer Modern Roman", "Times New Roman", "DejaVu Serif"],
            "mathtext.fontset": "cm",
            "font.size": 8.0,
            "axes.titlesize": 9.0,
            "axes.labelsize": 8.2,
            "xtick.labelsize": 7.0,
            "ytick.labelsize": 7.0,
            "figure.dpi": 220,
            "savefig.dpi": 440,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.018,
        }
    )


def fit_shared_residual_weights(
    features: np.ndarray,
    X: np.ndarray,
    Y: np.ndarray,
    train_index: np.ndarray,
    val_index: np.ndarray,
    alphas: np.ndarray,
) -> tuple[np.ndarray, float]:
    alpha, weight = rev.base.select_shared(features, Y - X, train_index, val_index, alphas)
    return weight, float(alpha)


def predict_shared_residual(features: np.ndarray, index: np.ndarray, weight: np.ndarray) -> np.ndarray:
    return (features[index].reshape(-1, features.shape[-1]) @ weight).reshape(len(index), features.shape[1])


def best_window(*arrays: np.ndarray, n_time: int) -> np.ndarray:
    total = arrays[0].shape[0]
    if total <= n_time:
        return np.arange(total)
    scores = []
    for start in range(0, total - n_time + 1):
        stop = start + n_time
        score = float(sum(np.var(arr[start:stop]) for arr in arrays))
        scores.append((score, start))
    _, start = max(scores)
    return np.arange(start, start + n_time)


def compute_panels() -> dict[str, object]:
    display, k, maker = cross.DATASETS[DATASET_KEY]
    need = TRAIN_SIZE + N_VAL + N_TEST
    X_raw, Y_raw, meta = maker(need)
    X, Y, norm = cross.normalize_xy(X_raw[:need], Y_raw[:need], TRAIN_SIZE)
    cfg = rev.make_base_args(k, [TRAIN_SIZE], N_VAL, N_TEST, 180)
    train = np.arange(TRAIN_SIZE)
    val = np.arange(TRAIN_SIZE, TRAIN_SIZE + N_VAL)
    test = np.arange(TRAIN_SIZE + N_VAL, TRAIN_SIZE + N_VAL + N_TEST)
    alphas = np.logspace(cfg.alpha_min_exp, cfg.alpha_max_exp, cfg.n_alphas)

    qfm = ehor.DecoupledEHQFM(
        k,
        cfg.patch_offsets,
        depth=cfg.ham_depth,
        seed=QRC_SEED_OFFSET + SEED,
        encoding_tied=True,
        hamiltonian_tied=True,
        observable_orbits=True,
    )
    X_shift = np.roll(X, SHIFT, axis=1)
    aligned = qfm.transform_site(X, batch_size=cfg.batch_size)
    aligned_shift = qfm.transform_site(X_shift, batch_size=cfg.batch_size)
    if int(aligned.shape[-1]) != FEATURE_DIM:
        raise AssertionError(f"expected {FEATURE_DIM} features/site, got {aligned.shape[-1]}")

    plan = make_scramble_plans(
        k=k,
        feature_dim=FEATURE_DIM,
        n_scrambles=1,
        seed=SCRAMBLE_SEED + 1000 * int(k),
    )[0]
    scrambled = apply_observable_scramble(aligned, plan)
    scrambled_shift = apply_observable_scramble(aligned_shift, plan)

    aligned_w, aligned_alpha = fit_shared_residual_weights(aligned, X, Y, train, val, alphas)
    scrambled_w, scrambled_alpha = fit_shared_residual_weights(scrambled, X, Y, train, val, alphas)

    aligned_residual = predict_shared_residual(aligned, test, aligned_w)
    aligned_shift_residual = predict_shared_residual(aligned_shift, test, aligned_w)
    aligned_shift_predict = np.roll(aligned_residual, SHIFT, axis=1)
    aligned_field = X[test] + aligned_residual
    aligned_shift_field = X_shift[test] + aligned_shift_residual
    aligned_shift_predict_field = np.roll(aligned_field, SHIFT, axis=1)

    scrambled_residual = predict_shared_residual(scrambled, test, scrambled_w)
    scrambled_shift_residual = predict_shared_residual(scrambled_shift, test, scrambled_w)
    scrambled_shift_predict = np.roll(scrambled_residual, SHIFT, axis=1)
    scrambled_field = X[test] + scrambled_residual
    scrambled_shift_field = X_shift[test] + scrambled_shift_residual
    scrambled_shift_predict_field = np.roll(scrambled_field, SHIFT, axis=1)

    aligned_delta = float(
        np.linalg.norm(aligned_shift_residual - aligned_shift_predict)
        / (np.linalg.norm(aligned_shift_predict) + 1e-12)
    )
    scrambled_delta = float(
        np.linalg.norm(scrambled_shift_residual - scrambled_shift_predict)
        / (np.linalg.norm(scrambled_shift_predict) + 1e-12)
    )
    aligned_field_delta = float(
        np.linalg.norm(aligned_shift_field - aligned_shift_predict_field)
        / (np.linalg.norm(aligned_shift_predict_field) + 1e-12)
    )
    scrambled_field_delta = float(
        np.linalg.norm(scrambled_shift_field - scrambled_shift_predict_field)
        / (np.linalg.norm(scrambled_shift_predict_field) + 1e-12)
    )

    win = best_window(
        aligned_field,
        aligned_shift_predict_field,
        aligned_shift_field,
        scrambled_field,
        scrambled_shift_predict_field,
        scrambled_shift_field,
        n_time=N_TIME,
    )
    panels = {
        "aligned_residual": [
            aligned_residual[win],
            aligned_shift_predict[win],
            aligned_shift_residual[win],
        ],
        "scrambled_residual": [
            scrambled_residual[win],
            scrambled_shift_predict[win],
            scrambled_shift_residual[win],
        ],
        "aligned_field": [
            aligned_field[win],
            aligned_shift_predict_field[win],
            aligned_shift_field[win],
        ],
        "scrambled_field": [
            scrambled_field[win],
            scrambled_shift_predict_field[win],
            scrambled_shift_field[win],
        ],
        "aligned_delta": aligned_delta,
        "scrambled_delta": scrambled_delta,
        "aligned_field_delta": aligned_field_delta,
        "scrambled_field_delta": scrambled_field_delta,
        "aligned_alpha": aligned_alpha,
        "scrambled_alpha": scrambled_alpha,
        "dataset": display,
        "dataset_key": DATASET_KEY,
        "K": int(k),
        "generator": str(meta.get("generator", "")),
        "normalization_mean": float(norm["mean"]),
        "normalization_std": float(norm["std"]),
    }
    return panels


def plot_real_commuting_square(payload: dict[str, object], *, mode: str) -> Path:
    set_style()
    if mode == "residual":
        aligned = payload["aligned_residual"]
        scrambled = payload["scrambled_residual"]
        delta_keys = ("aligned_delta", "scrambled_delta")
        panel_titles = [r"residual update  $r(x)$", r"shift $\circ$ readout", r"readout $\circ$ shift"]
        title_suffix = "readout residuals"
        stem = "candidate-commuting-square-real-data-residual"
        row_scaled = True
    elif mode == "field":
        aligned = payload["aligned_field"]
        scrambled = payload["scrambled_field"]
        delta_keys = ("aligned_field_delta", "scrambled_field_delta")
        panel_titles = [r"forecast  $\hat y(x)$", r"shift $\circ$ forecast", r"forecast $\circ$ shift"]
        title_suffix = "forecast fields"
        stem = "candidate-commuting-square-real-data-field"
        row_scaled = False
    else:
        raise ValueError(mode)
    assert isinstance(aligned, list)
    assert isinstance(scrambled, list)
    all_values = np.concatenate([arr.ravel() for arr in aligned + scrambled])
    global_vmax = max(float(np.percentile(np.abs(all_values), 98.0)), 1e-6)

    fig, axes = plt.subplots(2, 3, figsize=(5.25, 3.62), facecolor="white")
    rows = [
        ("ORBIT-ALIGNED 1111", TEAL, aligned, float(payload[delta_keys[0]])),
        ("SCRAMBLED-O 1101", RED, scrambled, float(payload[delta_keys[1]])),
    ]

    for r, (row_label, row_color, row_panels, delta) in enumerate(rows):
        row_values = np.concatenate([arr.ravel() for arr in row_panels])
        row_vmax = max(float(np.percentile(np.abs(row_values), 98.0)), 1e-6)
        vmax = row_vmax if row_scaled else global_vmax
        for c, arr in enumerate(row_panels):
            ax = axes[r, c]
            ax.imshow(arr, cmap="RdBu", vmin=-vmax, vmax=vmax, interpolation="nearest", aspect="auto")
            ax.set_xticks([])
            ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_visible(False)
            if r == 0:
                ax.set_title(panel_titles[c], pad=4)
            if c == 0:
                ax.text(
                    -0.080,
                    0.5,
                    row_label,
                    transform=ax.transAxes,
                    rotation=90,
                    ha="center",
                    va="center",
                    fontsize=6.85,
                    color=row_color,
                    fontweight="bold",
                )

        edge_ax = axes[r, 2]
        for spine in edge_ax.spines.values():
            spine.set_visible(True)
            spine.set_color(row_color)
            spine.set_linewidth(1.8)
        edge_ax.text(
            0.50,
            -0.090,
            rf"$\Delta={delta:.2f}$",
            transform=edge_ax.transAxes,
            ha="center",
            va="top",
            color=row_color,
            fontsize=7.4,
            fontweight="bold",
        )
        edge_ax.text(
            0.50,
            -0.185,
            "paths agree" if delta < 0.01 else "paths differ",
            transform=edge_ax.transAxes,
            ha="center",
            va="top",
            color=row_color,
            fontsize=6.6,
        )

    fig.suptitle(
        rf"Equivariance as a commuting square: shift$\circ$readout vs readout$\circ$shift  ({title_suffix}, real data)",
        y=0.985,
        fontsize=8.9,
    )
    fig.text(
        0.5,
        0.020,
        f"{payload['dataset_key']}, train=100, seed=0, 61 features/site; rows = time, columns = ring sites",
        ha="center",
        va="center",
        fontsize=6.7,
        color=GRAY,
    )
    fig.tight_layout(rect=(0.018, 0.052, 0.995, 0.938), w_pad=1.0, h_pad=1.18)

    OUT.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"{stem}.{ext}")
    plt.close(fig)

    np.savez_compressed(
        OUT / f"{stem}.npz",
        aligned_residual=aligned[0],
        aligned_shift_readout=aligned[1],
        aligned_readout_shift=aligned[2],
        scrambled_residual=scrambled[0],
        scrambled_shift_readout=scrambled[1],
        scrambled_readout_shift=scrambled[2],
        aligned_delta=float(payload["aligned_delta"]),
        scrambled_delta=float(payload["scrambled_delta"]),
        aligned_alpha=float(payload["aligned_alpha"]),
        scrambled_alpha=float(payload["scrambled_alpha"]),
    )
    print(
        f"wrote {OUT / (stem + '.pdf')} "
        f"(aligned_delta={float(payload[delta_keys[0]]):.4g}, scrambled_delta={float(payload[delta_keys[1]]):.4g})"
    )
    return OUT / f"{stem}.png"


def main() -> None:
    payload = compute_panels()
    plot_real_commuting_square(payload, mode="residual")
    plot_real_commuting_square(payload, mode="field")


if __name__ == "__main__":
    main()
