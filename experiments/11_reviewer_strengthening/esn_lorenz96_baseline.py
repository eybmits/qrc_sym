from __future__ import annotations

import argparse
import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.sparse as sps

import reviewer_strengthening_experiments as rev


@dataclass(frozen=True)
class EsnCandidate:
    reservoir_size: int
    spectral_radius: float
    input_scale: float
    leak: float
    density: float


def nrmse(pred: np.ndarray, target: np.ndarray) -> float:
    return float(np.sqrt(np.mean((pred - target) ** 2)) / (np.std(target) + 1e-12))


def ridge_fit(X: np.ndarray, Y: np.ndarray, alpha: float) -> np.ndarray:
    if X.shape[1] > 300 and X.shape[0] < X.shape[1]:
        # Dual ridge is much faster for the large ESN stress tests. The bias
        # term is regularized in this branch; this is conservative for ESNs and
        # avoids cubic solves in feature dimension.
        K = X @ X.T + alpha * np.eye(X.shape[0])
        return X.T @ np.linalg.solve(K, Y)
    A = X.T @ X + alpha * np.eye(X.shape[1])
    A[0, 0] -= alpha
    return np.linalg.solve(A, X.T @ Y)


def make_sparse_reservoir(
    rng: np.random.Generator,
    size: int,
    density: float,
    spectral_radius: float,
) -> np.ndarray | sps.csr_matrix:
    if size >= 1500:
        # Large ESN stress tests need actual sparse algebra. Keeping a dense
        # 5000x5000 matrix with zeros would make the classical stress test
        # compute-bound for no scientific reason.
        rs = np.random.RandomState(int(rng.integers(0, 2**31 - 1)))
        W_sparse = sps.random(
            size,
            size,
            density=density,
            format="csr",
            random_state=rs,
            data_rvs=rs.standard_normal,
        )
        if W_sparse.nnz == 0:
            raise ValueError("Empty ESN reservoir matrix")
        v = rng.normal(size=size)
        v /= np.linalg.norm(v) + 1e-12
        radius = 0.0
        for _ in range(80):
            wv = W_sparse @ v
            radius = float(np.linalg.norm(wv))
            if radius <= 1e-12:
                break
            v = wv / radius
        if radius <= 1e-12:
            raise ValueError("Degenerate ESN reservoir matrix")
        return W_sparse.multiply(spectral_radius / radius).tocsr()

    W = rng.normal(size=(size, size))
    W *= rng.random(size=(size, size)) < density
    if not np.any(W):
        raise ValueError("Empty ESN reservoir matrix")
    if size <= 250:
        radius = float(np.max(np.abs(np.linalg.eigvals(W))))
    else:
        v = rng.normal(size=size)
        v /= np.linalg.norm(v) + 1e-12
        radius = 0.0
        for _ in range(80):
            wv = W @ v
            radius = float(np.linalg.norm(wv))
            if radius <= 1e-12:
                break
            v = wv / radius
    if radius <= 1e-12:
        raise ValueError("Degenerate ESN reservoir matrix")
    return W * (spectral_radius / radius)


def esn_features(X: np.ndarray, candidate: EsnCandidate, seed: int, washout: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    T, K = X.shape
    W = make_sparse_reservoir(
        rng,
        candidate.reservoir_size,
        candidate.density,
        candidate.spectral_radius,
    )
    Win = rng.normal(scale=candidate.input_scale, size=(candidate.reservoir_size, K + 1))
    h = np.zeros(candidate.reservoir_size, dtype=float)
    H = np.zeros((T, candidate.reservoir_size), dtype=float)
    for t in range(T):
        u = np.concatenate(([1.0], X[t]))
        pre = Win @ u + W @ h
        h = (1.0 - candidate.leak) * h + candidate.leak * np.tanh(pre)
        H[t] = h
    if washout > 0:
        H[:washout] = H[washout]
    return np.concatenate([np.ones((T, 1)), X, H], axis=1)


def standardize_features(F: np.ndarray, train_index: np.ndarray) -> np.ndarray:
    G = F.copy()
    if G.shape[1] <= 1:
        return G
    mean = G[train_index, 1:].mean(axis=0, keepdims=True)
    std = G[train_index, 1:].std(axis=0, keepdims=True)
    G[:, 1:] = (G[:, 1:] - mean) / np.maximum(std, 1e-8)
    G[:, 1:] = np.clip(G[:, 1:], -8.0, 8.0)
    return G


def fit_esn_prediction(
    F: np.ndarray,
    X: np.ndarray,
    Y: np.ndarray,
    train_index: np.ndarray,
    val_index: np.ndarray,
    test_index: np.ndarray,
    alphas: np.ndarray,
) -> Tuple[np.ndarray, float, float]:
    Yres = Y - X
    F_scaled = standardize_features(F, train_index)
    best: Tuple[float, float, np.ndarray] | None = None
    for alpha in alphas:
        Wout = ridge_fit(F_scaled[train_index], Yres[train_index], float(alpha))
        val_pred = X[val_index] + F_scaled[val_index] @ Wout
        err = nrmse(val_pred, Y[val_index])
        if best is None or err < best[0]:
            best = (err, float(alpha), Wout)
    assert best is not None
    pred = X[test_index] + F_scaled[test_index] @ best[2]
    return pred, best[1], best[0]


def candidate_grid(profile: str, grid: str) -> List[EsnCandidate]:
    if profile == "feature_matched":
        sizes = [54]  # bias + K inputs + 54 hidden states = 61 readout features for K=6.
    elif profile == "hidden61":
        sizes = [61]
    elif profile == "strong_200":
        sizes = [200]
    elif profile == "strong_500":
        sizes = [500]
    elif profile == "strong_1000":
        sizes = [1000]
    elif profile == "strong_2000":
        sizes = [2000]
    elif profile == "strong_5000":
        sizes = [5000]
    else:
        raise ValueError(f"Unknown ESN profile: {profile}")

    if grid == "quick":
        spectral = [0.6, 0.9]
        input_scales = [0.3, 0.7]
        leaks = [0.5, 1.0]
        densities = [0.15]
    elif grid == "full":
        spectral = [0.3, 0.6, 0.9, 1.2]
        input_scales = [0.15, 0.35, 0.7, 1.1]
        leaks = [0.25, 0.5, 0.8, 1.0]
        densities = [0.10, 0.20]
    else:
        raise ValueError(f"Unknown grid: {grid}")

    return [
        EsnCandidate(size, sr, scale, leak, density)
        for size in sizes
        for sr in spectral
        for scale in input_scales
        for leak in leaks
        for density in densities
    ]


def run_esn_trials(args: argparse.Namespace) -> pd.DataFrame:
    base_args = rev.make_base_args(args.K, args.train_sizes, args.n_val, args.n_test, args.batch_size)
    X, Y, norm = rev.base.prepare_data(base_args)
    max_train = max(args.train_sizes)
    val = np.arange(max_train, max_train + args.n_val)
    test = np.arange(max_train + args.n_val, max_train + args.n_val + args.n_test)
    alphas = np.logspace(base_args.alpha_min_exp, base_args.alpha_max_exp, base_args.n_alphas)
    rows: List[Dict[str, object]] = []

    for profile in args.profiles:
        candidates = candidate_grid(profile, args.grid)
        print(f"[esn] profile={profile} candidates={len(candidates)}", flush=True)
        for seed in range(args.n_seeds):
            print(f"[esn] {profile} seed {seed + 1}/{args.n_seeds}", flush=True)
            feature_cache: Dict[int, np.ndarray] = {}
            for train_size in args.train_sizes:
                tr = np.arange(train_size)
                best_row: Dict[str, object] | None = None
                best_pred: np.ndarray | None = None
                for c_idx, candidate in enumerate(candidates):
                    if c_idx not in feature_cache:
                        feature_cache[c_idx] = esn_features(
                            X,
                            candidate,
                            seed=args.seed_offset + 100_000 * seed + c_idx,
                            washout=args.washout,
                        )
                    pred, alpha, val_nrmse = fit_esn_prediction(
                        feature_cache[c_idx],
                        X,
                        Y,
                        tr,
                        val,
                        test,
                        alphas,
                    )
                    test_nrmse = nrmse(pred, Y[test])
                    row = {
                        "dataset_key": f"Lorenz96_K{args.K}",
                        "dataset": "Lorenz-96",
                        "K": args.K,
                        "seed": seed,
                        "train_size": train_size,
                        "noise_condition": "exact",
                        "model": f"esn_{profile}",
                        "nrmse": test_nrmse,
                        "val_nrmse": val_nrmse,
                        "alpha": alpha,
                        "feature_dim": feature_cache[c_idx].shape[1],
                        "readout_params": feature_cache[c_idx].shape[1] * args.K,
                        "fixed_random_params": candidate.reservoir_size * (args.K + 1)
                        + int(candidate.density * candidate.reservoir_size * candidate.reservoir_size),
                        "reservoir_size": candidate.reservoir_size,
                        "spectral_radius": candidate.spectral_radius,
                        "input_scale": candidate.input_scale,
                        "leak": candidate.leak,
                        "density": candidate.density,
                        "measurement_groups": 0,
                        "depth_native_rzz": 0,
                        "depth_cnot_decomposed": 0,
                    }
                    if best_row is None or val_nrmse < float(best_row["val_nrmse"]):
                        best_row = row
                        best_pred = pred
                assert best_row is not None and best_pred is not None
                rows.append(best_row)
                if args.save_predictions and seed == args.plot_seed and train_size == args.plot_train_size:
                    save_prediction_csv(args, profile, test, Y[test], best_pred)

    out = pd.DataFrame(rows)
    out["normalization_mean"] = norm["mean"]
    out["normalization_std"] = norm["std"]
    return out


def save_prediction_csv(
    args: argparse.Namespace,
    profile: str,
    test: np.ndarray,
    target: np.ndarray,
    pred: np.ndarray,
) -> None:
    out_dir = Path(args.out_dir)
    frame = pd.DataFrame(
        {
            "test_step": np.arange(len(test)),
            "absolute_index": test,
            "model": f"esn_{profile}",
            "label": f"ESN {profile}",
            "seed": args.plot_seed,
            "train_size": args.plot_train_size,
        }
    )
    for site in range(target.shape[1]):
        frame[f"true_site{site}"] = target[:, site]
        frame[f"pred_site{site}"] = pred[:, site]
        frame[f"abs_error_site{site}"] = np.abs(pred[:, site] - target[:, site])
    frame.to_csv(out_dir / f"lorenz96_esn_prediction_K{args.K}_seed{args.plot_seed}_train{args.plot_train_size}_{profile}.csv", index=False)


def compare_against_qrc(out_dir: Path, esn_trials: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    qrc_path = out_dir / "experiment_2_cross_dataset_lowdata_trials.csv"
    if not qrc_path.exists():
        raise FileNotFoundError(qrc_path)
    qrc = pd.read_csv(qrc_path)
    keep_models = [
        "local_untied_qrc",
        "readout_shared_sym_qrc",
        "ham_cyclic_rich_context_qrc",
        "full_symmetry_1111_qrc",
    ]
    qrc = qrc[
        (qrc["dataset_key"] == "Lorenz96_K6")
        & (qrc["noise_condition"] == "exact")
        & (qrc["model"].isin(keep_models))
    ].copy()
    combined = pd.concat([qrc, esn_trials], ignore_index=True, sort=False)
    combined.to_csv(out_dir / "lorenz96_esn_vs_qrc_trials.csv", index=False)

    rows = []
    for (model, train_size), group in combined.groupby(["model", "train_size"]):
        rows.append(
            {
                "model": model,
                "train_size": int(train_size),
                "mean_nrmse": float(group["nrmse"].mean()),
                "std_nrmse": float(group["nrmse"].std(ddof=1)),
                "seeds": int(group["seed"].nunique()),
                "mean_feature_dim": float(group["feature_dim"].mean()),
                "mean_readout_params": float(group["readout_params"].mean()),
            }
        )
    summary = pd.DataFrame(rows).sort_values(["train_size", "mean_nrmse"])
    summary.to_csv(out_dir / "lorenz96_esn_vs_qrc_summary.csv", index=False)

    paired_rows = []
    baselines = ["local_untied_qrc", "ham_cyclic_rich_context_qrc"]
    for train_size, group in combined.groupby("train_size"):
        for baseline in baselines:
            b = group[group["model"] == baseline].set_index("seed")["nrmse"]
            if b.empty:
                continue
            for model in sorted(group["model"].unique()):
                if model == baseline:
                    continue
                m = group[group["model"] == model].set_index("seed")["nrmse"]
                seeds = sorted(set(b.index) & set(m.index))
                if not seeds:
                    continue
                bv = b.loc[seeds].to_numpy()
                mv = m.loc[seeds].to_numpy()
                rel = (bv - mv) / np.maximum(np.abs(bv), 1e-12)
                paired_rows.append(
                    {
                        "train_size": int(train_size),
                        "baseline": baseline,
                        "model": model,
                        "n_pairs": len(seeds),
                        "mean_baseline": float(bv.mean()),
                        "mean_model": float(mv.mean()),
                        "mean_relative_gain": float(rel.mean()),
                        "win_rate": float(np.mean(mv < bv)),
                    }
                )
    paired = pd.DataFrame(paired_rows)
    paired.to_csv(out_dir / "lorenz96_esn_vs_qrc_paired.csv", index=False)
    return summary, paired


def load_prediction_block(path: Path, model: str, length: int) -> pd.DataFrame:
    frame = pd.read_csv(path)
    if "model" in frame.columns:
        frame = frame[frame["model"] == model]
    return frame.head(length).copy()


def plot_overlay(args: argparse.Namespace, paired: pd.DataFrame) -> None:
    out_dir = Path(args.out_dir)
    qrc_path = out_dir / "lorenz96_prediction_ladder_K6_seed0_train400_stage.csv"
    esn_path = out_dir / f"lorenz96_esn_prediction_K{args.K}_seed{args.plot_seed}_train{args.plot_train_size}_feature_matched.csv"
    if not qrc_path.exists() or not esn_path.exists():
        return

    plot_len = args.plot_len
    site = args.plot_site
    normal = load_prediction_block(qrc_path, "local_untied_qrc", plot_len)
    sym = load_prediction_block(qrc_path, "ham_cyclic_rich_context_qrc", plot_len)
    esn = load_prediction_block(esn_path, "esn_feature_matched", plot_len)
    true = normal[f"true_site{site}"].to_numpy()
    pred_normal = normal[f"pred_site{site}"].to_numpy()
    pred_sym = sym[f"pred_site{site}"].to_numpy()
    pred_esn = esn[f"pred_site{site}"].to_numpy()
    x = np.arange(plot_len)

    def block_nrmse(frame: pd.DataFrame) -> float:
        y_cols = [f"true_site{i}" for i in range(args.K)]
        p_cols = [f"pred_site{i}" for i in range(args.K)]
        return nrmse(frame[p_cols].to_numpy(), frame[y_cols].to_numpy())

    full_qrc = pd.read_csv(qrc_path)
    normal_full = block_nrmse(full_qrc[full_qrc["model"] == "local_untied_qrc"])
    sym_full = block_nrmse(full_qrc[full_qrc["model"] == "ham_cyclic_rich_context_qrc"])
    esn_full = block_nrmse(pd.read_csv(esn_path))

    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.linewidth": 0.8,
            "figure.dpi": 170,
        }
    )
    fig, (ax, err_ax) = plt.subplots(
        2,
        1,
        figsize=(7.4, 5.0),
        sharex=True,
        gridspec_kw={"height_ratios": [2.7, 1.0]},
    )
    fig.suptitle("Lorenz-96 K=6: QRC symmetry ladder vs feature-matched ESN", fontsize=12, fontweight="bold", y=0.99)
    ax.plot(x, true, color="#111111", lw=1.8, label="target")
    ax.plot(x, pred_normal, color="#8b949e", lw=1.2, ls="--", label=f"normal QRC ({normal_full:.3f})")
    ax.plot(x, pred_esn, color="#2f6f9f", lw=1.35, label=f"ESN feature-matched ({esn_full:.3f})")
    ax.plot(x, pred_sym, color="#b6423c", lw=1.45, label=f"Sym-QRC HamRich ({sym_full:.3f})")
    ax.set_ylabel("standardized x0(t+1)")
    ax.grid(True, color="#d9d9d9", lw=0.45, alpha=0.75)
    ax.legend(loc="upper right", frameon=False)

    esn_gain_vs_sym = (sym_full - esn_full) / max(abs(sym_full), 1e-12)
    ax.text(
        0.012,
        0.045,
        f"seed=0, train=400, exact features\nfeature-matched ESN gain vs Sym-QRC: {100 * esn_gain_vs_sym:+.1f}%",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=8.6,
        bbox=dict(facecolor="white", edgecolor="none", alpha=0.82, pad=3.0),
    )

    err_ax.plot(x, np.abs(pred_normal - true), color="#8b949e", lw=1.0, ls="--", label="normal QRC error")
    err_ax.plot(x, np.abs(pred_esn - true), color="#2f6f9f", lw=1.0, label="ESN error")
    err_ax.plot(x, np.abs(pred_sym - true), color="#b6423c", lw=1.0, label="Sym-QRC error")
    err_ax.set_ylabel("abs. error")
    err_ax.set_xlabel("test time step")
    err_ax.grid(True, color="#d9d9d9", lw=0.45, alpha=0.75)
    err_ax.legend(loc="upper right", frameon=False, ncol=3)
    fig.tight_layout(rect=(0, 0, 1, 0.955))
    out_path = out_dir / "lorenz96_k6_qrc_vs_esn_overlay.png"
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)

    paper_path = (
        Path(args.paper_gfx_dir)
        / "lorenz96_k6_qrc_vs_esn_overlay.png"
    )
    paper_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(out_path, paper_path)


def write_report(out_dir: Path, summary: pd.DataFrame, paired: pd.DataFrame) -> None:
    lines = [
        "# Lorenz-96 ESN baseline\n\n",
        "Classical echo-state networks are run on the same Lorenz-96 K=6 train/validation/test split as the reviewer-strengthening QRC tables. ",
        "`esn_feature_matched` uses 54 recurrent states, so bias + 6 inputs + 54 reservoir states gives 61 readout features, matching HamRich's feature count. ",
        "`esn_strong_200` is a larger reference ESN and is not parameter matched.\n\n",
        "## Mean NRMSE\n\n",
        summary.to_markdown(index=False),
        "\n\n## Paired Gains\n\n",
        "Positive gain means the listed model has lower NRMSE than the baseline.\n\n",
        paired.to_markdown(index=False),
        "\n\n## Files\n\n",
        "- `lorenz96_esn_trials.csv`\n",
        "- `lorenz96_esn_vs_qrc_trials.csv`\n",
        "- `lorenz96_esn_vs_qrc_summary.csv`\n",
        "- `lorenz96_esn_vs_qrc_paired.csv`\n",
        "- `lorenz96_k6_qrc_vs_esn_overlay.png`\n",
    ]
    (out_dir / "README_lorenz96_esn_baseline.md").write_text("".join(lines))


def parse_args() -> argparse.Namespace:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--K", type=int, default=6)
    parser.add_argument("--n_seeds", type=int, default=20)
    parser.add_argument("--train_sizes", type=int, nargs="+", default=[100, 200, 400])
    parser.add_argument("--n_val", type=int, default=220)
    parser.add_argument("--n_test", type=int, default=420)
    parser.add_argument("--batch_size", type=int, default=180)
    parser.add_argument(
        "--profiles",
        nargs="+",
        default=["feature_matched", "strong_200"],
        choices=[
            "feature_matched",
            "hidden61",
            "strong_200",
            "strong_500",
            "strong_1000",
            "strong_2000",
            "strong_5000",
        ],
    )
    parser.add_argument("--grid", choices=["quick", "full"], default="quick")
    parser.add_argument("--washout", type=int, default=0)
    parser.add_argument("--seed_offset", type=int, default=20260508)
    parser.add_argument("--save_predictions", action="store_true", default=True)
    parser.add_argument("--plot_seed", type=int, default=0)
    parser.add_argument("--plot_train_size", type=int, default=400)
    parser.add_argument("--plot_site", type=int, default=0)
    parser.add_argument("--plot_len", type=int, default=180)
    parser.add_argument(
        "--out_dir",
        default=str(root / "experiment_2_cross_dataset_lowdata_fullsym_vs_esn"),
    )
    parser.add_argument(
        "--paper_gfx_dir",
        default=str(
            Path(__file__).resolve().parents[2]
            / "paper"
            / "v3_final"
            / "symqrc_paper_v3"
            / "gfx"
            / "results"
        ),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    trials = run_esn_trials(args)
    trials.to_csv(out_dir / "lorenz96_esn_trials.csv", index=False)
    summary, paired = compare_against_qrc(out_dir, trials)
    plot_overlay(args, paired)
    write_report(out_dir, summary, paired)
    metadata = {
        "K": args.K,
        "n_seeds": args.n_seeds,
        "train_sizes": args.train_sizes,
        "n_val": args.n_val,
        "n_test": args.n_test,
        "profiles": args.profiles,
        "grid": args.grid,
        "washout": args.washout,
    }
    (out_dir / "lorenz96_esn_metadata.json").write_text(json.dumps(metadata, indent=2))
    print(summary.to_string(index=False))
    print(paired.to_string(index=False))
    print(f"wrote {out_dir / 'lorenz96_esn_trials.csv'}")


if __name__ == "__main__":
    main()
