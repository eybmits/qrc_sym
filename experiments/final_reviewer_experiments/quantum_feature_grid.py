from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import cyclic_rf_baselines as rf
import qrc_experiment_utils as rev


SINGLE_MODEL = "ham_cyclic_rich_context_qrc_single"
GRID_MODEL = "ham_cyclic_rich_context_qrc_best_grid"
RF_MODEL = "classical_equiv_rf_best_61"


@dataclass(frozen=True)
class QuantumCandidate:
    depth: int
    enc_scale: float
    ham_scale: float
    rep: int

    @property
    def candidate_id(self) -> str:
        return f"d{self.depth}_enc{self.enc_scale:g}_ham{self.ham_scale:g}_rep{self.rep}"


def quantum_candidate_grid(
    depths: Sequence[int],
    enc_scales: Sequence[float],
    ham_scales: Sequence[float],
    reps: int,
) -> List[QuantumCandidate]:
    return [
        QuantumCandidate(int(depth), float(enc), float(ham), int(rep))
        for rep in range(int(reps))
        for depth in depths
        for enc in enc_scales
        for ham in ham_scales
    ]


def make_lorenz_horizon_data(
    K: int,
    horizon: int,
    total_len: int,
    n_train_norm: int,
    data_seed: int,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, object]]:
    raw = rev.base.integrate_l96(
        int(K),
        steps=int(total_len) + int(horizon) + 5,
        dt=0.01,
        F=8.0,
        seed=int(data_seed),
        sample_stride=5,
        burn_in=1500,
    )
    mean = float(raw[:n_train_norm].mean())
    std = float(raw[:n_train_norm].std() + 1e-12)
    X = (raw[:total_len] - mean) / std
    Y = (raw[int(horizon) : int(horizon) + int(total_len)] - mean) / std
    return X, Y, {
        "dataset": "Lorenz-96",
        "K": int(K),
        "horizon": int(horizon),
        "normalization_mean": mean,
        "normalization_std": std,
        "generator": "Lorenz-96 F=8, RK4, cyclic Zn symmetry",
    }


def compute_rf_features(
    patches: np.ndarray,
    candidates: Sequence[rf.RFCandidate],
    seed: int,
    seed_offset: int,
) -> Dict[str, Tuple[rf.RFCandidate, np.ndarray, int]]:
    features: Dict[str, Tuple[rf.RFCandidate, np.ndarray, int]] = {}
    for idx, candidate in enumerate(candidates):
        feature_seed = int(seed_offset) + 100_000 * int(seed) + 10_000 * int(candidate.rep) + 100 * idx
        F, fixed_params = rf.transform_candidate(patches, candidate, feature_seed)
        features[candidate.candidate_id] = (candidate, F, fixed_params)
    return features


def apply_candidate_scales(qfm: object, candidate: QuantumCandidate) -> None:
    for name in ["Wy", "Wz", "Wx"]:
        setattr(qfm, name, np.asarray(getattr(qfm, name)) * candidate.enc_scale)
    for name in ["hx", "hy", "hz", "J1", "J2"]:
        setattr(qfm, name, np.asarray(getattr(qfm, name)) * candidate.ham_scale)


def transform_quantum_candidate(
    X: np.ndarray,
    K: int,
    offsets: Sequence[int],
    seed: int,
    candidate: QuantumCandidate,
    batch_size: int,
    seed_offset: int,
) -> Tuple[np.ndarray, int]:
    q_seed = int(seed_offset) + 100_000 * int(seed) + 10_000 * int(candidate.rep)
    q_seed += 1000 * int(candidate.depth) + int(round(100 * candidate.enc_scale)) + int(round(10 * candidate.ham_scale))
    qfm = rev.base.CyclicHamiltonianQFM(
        K,
        offsets,
        depth=int(candidate.depth),
        seed=q_seed,
        mode="cyclic",
        obs_set="rich_context",
    )
    apply_candidate_scales(qfm, candidate)
    return qfm.transform_site(X, batch_size=batch_size), rev.fixed_random_param_count(qfm)


def fit_shared_candidate(
    F: np.ndarray,
    X: np.ndarray,
    Y: np.ndarray,
    tr: np.ndarray,
    val: np.ndarray,
    test: np.ndarray,
    alphas: np.ndarray,
) -> Tuple[float, float, float]:
    pred, alpha = rev.fit_shared_prediction(F, X, Y, tr, val, test, alphas)
    alpha_val, w_val = rev.base.select_shared(F, Y - X, tr, val, alphas)
    val_pred = X[val] + (F[val].reshape(-1, F.shape[-1]) @ w_val).reshape(len(val), Y.shape[1])
    return rev.base.nrmse(pred, Y[test]), rev.base.nrmse(val_pred, Y[val]), float(alpha)


def select_best_quantum(
    quantum_features: Dict[str, Tuple[QuantumCandidate, np.ndarray, int]],
    X: np.ndarray,
    Y: np.ndarray,
    tr: np.ndarray,
    val: np.ndarray,
    test: np.ndarray,
    alphas: np.ndarray,
) -> Dict[str, object]:
    best: Dict[str, object] | None = None
    for cid, (candidate, F, fixed_params) in quantum_features.items():
        nrmse, val_nrmse, alpha = fit_shared_candidate(F, X, Y, tr, val, test, alphas)
        if best is None or val_nrmse < float(best["val_nrmse"]):
            best = {
                "candidate_id": cid,
                "candidate": candidate,
                "F": F,
                "fixed_random_params": int(fixed_params),
                "nrmse": float(nrmse),
                "val_nrmse": float(val_nrmse),
                "alpha": float(alpha),
            }
    assert best is not None
    return best


def paired_grid_vs_rf(trials: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for keys, group in trials.groupby(["K", "horizon", "train_size"]):
        K, horizon, train_size = keys
        q = group[group["model"] == GRID_MODEL].set_index("seed")
        r = group[group["model"] == RF_MODEL].set_index("seed")
        seeds = sorted(set(q.index) & set(r.index))
        if not seeds:
            continue
        qv = q.loc[seeds, "nrmse"].to_numpy()
        rv = r.loc[seeds, "nrmse"].to_numpy()
        rel = (rv - qv) / np.maximum(np.abs(rv), 1e-12)
        abs_gain = rv - qv
        rng = np.random.default_rng(20260509)
        if len(seeds) > 1:
            rb = [rel[rng.integers(0, len(rel), len(rel))].mean() for _ in range(2000)]
            ab = [abs_gain[rng.integers(0, len(abs_gain), len(abs_gain))].mean() for _ in range(2000)]
            rel_lo, rel_hi = np.percentile(rb, [2.5, 97.5])
            abs_lo, abs_hi = np.percentile(ab, [2.5, 97.5])
            try:
                from scipy.stats import wilcoxon

                p = float(wilcoxon(rv, qv, zero_method="wilcox", alternative="two-sided").pvalue)
            except Exception:
                p = np.nan
        else:
            rel_lo = rel_hi = float(rel.mean())
            abs_lo = abs_hi = float(abs_gain.mean())
            p = np.nan
        rows.append(
            {
                "K": int(K),
                "horizon": int(horizon),
                "train_size": int(train_size),
                "n_pairs": int(len(seeds)),
                "quantum_grid_nrmse": float(qv.mean()),
                "best_rf_nrmse": float(rv.mean()),
                "abs_gain": float(abs_gain.mean()),
                "abs_ci95_low": float(abs_lo),
                "abs_ci95_high": float(abs_hi),
                "relative_gain": float(rel.mean()),
                "relative_ci95_low": float(rel_lo),
                "relative_ci95_high": float(rel_hi),
                "quantum_win_rate": float(np.mean(qv < rv)),
                "p_wilcoxon": p,
            }
        )
    out = pd.DataFrame(rows)
    if len(out):
        out["candidate_positive"] = (
            (out["abs_gain"] > 0.0)
            & (out["abs_ci95_low"] > 0.0)
            & (out["quantum_win_rate"] >= 0.70)
            & (out["p_wilcoxon"] < 0.05)
        )
    return out.sort_values(["K", "horizon", "train_size"]) if len(out) else out


def aggregate_trials(trials: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for keys, group in trials.groupby(["K", "horizon", "train_size", "model"]):
        vals = group["nrmse"].to_numpy()
        rows.append(
            {
                "K": int(keys[0]),
                "horizon": int(keys[1]),
                "train_size": int(keys[2]),
                "model": str(keys[3]),
                "mean_nrmse": float(vals.mean()),
                "std_nrmse": float(vals.std(ddof=1)) if len(vals) > 1 else 0.0,
                "n": int(len(vals)),
                "mean_fixed_random_params": float(group["fixed_random_params"].mean()),
                "mean_candidate_count": float(group["candidate_count"].mean()),
            }
        )
    return pd.DataFrame(rows).sort_values(["K", "horizon", "train_size", "model"])


def plot_grid_gains(paired: pd.DataFrame, out_path: Path) -> None:
    if paired.empty:
        return
    pivot = paired.pivot(index="horizon", columns="train_size", values="relative_gain") * 100.0
    fig, ax = plt.subplots(figsize=(5.8, 3.9), constrained_layout=True)
    im = ax.imshow(pivot.to_numpy(), cmap="RdBu_r", vmin=-50, vmax=50, aspect="auto")
    ax.set_title("Quantum grid vs best cyclic RF", fontweight="bold")
    ax.set_xlabel("training samples")
    ax.set_ylabel("forecast horizon")
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels([str(v) for v in pivot.columns])
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels([str(v) for v in pivot.index])
    for i, h in enumerate(pivot.index):
        for j, tr in enumerate(pivot.columns):
            ax.text(j, i, f"{pivot.loc[h, tr]:+.1f}", ha="center", va="center", fontsize=8)
    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("best quantum-grid gain vs best RF (%)")
    fig.savefig(out_path, bbox_inches="tight", dpi=170)
    plt.close(fig)


def write_report(out_dir: Path, paired: pd.DataFrame, metadata: Dict[str, object]) -> None:
    positives = paired[paired["candidate_positive"]] if len(paired) else pd.DataFrame()
    if len(positives):
        best = positives.sort_values("relative_gain", ascending=False).iloc[0]
        verdict = (
            "A bounded Lorenz-96 quantum-grid candidate was found after matching the RF model-selection budget. "
            f"Best cell: K={int(best.K)}, horizon={int(best.horizon)}, train={int(best.train_size)}, "
            f"gain={100.0 * best.relative_gain:+.2f}%."
        )
    else:
        verdict = (
            "No robust Lorenz-96 advantage was found even after giving HAM-RICH the same validation-selected candidate budget as the classical RF control."
        )
    lines = [
        "# Lorenz-96 quantum-grid vs classical RF search\n\n",
        "This control addresses a fairness gap in the earlier hard RF comparison: classical RF used validation selection over a candidate grid, while HAM-RICH used a single quantum random feature map. ",
        "Here both sides get validation-selected candidate grids with the same 61 readout features and shared cyclic readout.\n\n",
        "## Verdict\n\n",
        verdict,
        "\n\n## Paired Table\n\n",
    ]
    if len(paired):
        table = paired.copy()
        table["relative_gain_pct"] = 100.0 * table["relative_gain"]
        keep = [
            "K",
            "horizon",
            "train_size",
            "n_pairs",
            "quantum_grid_nrmse",
            "best_rf_nrmse",
            "relative_gain_pct",
            "quantum_win_rate",
            "p_wilcoxon",
            "candidate_positive",
        ]
        lines.append(table[keep].to_markdown(index=False, floatfmt=".6f"))
    else:
        lines.append("No rows generated.")
    lines.extend(
        [
            "\n\n## Protocol\n\n",
            f"- Quantum candidates: {metadata['quantum_candidate_count']}\n",
            f"- Classical RF candidates: {metadata['rf_candidate_count']}\n",
            f"- K: {metadata['K']}\n",
            f"- Horizons: {metadata['horizons']}\n",
            f"- Train sizes: {metadata['train_sizes']}\n",
            f"- Seeds: {metadata['n_seeds']}\n",
            f"- Validation/test: {metadata['n_val']}/{metadata['n_test']}\n",
            "\n## Files\n\n",
            "- `quantum_feature_grid_trials.csv`\n",
            "- `quantum_feature_grid_summary.csv`\n",
            "- `quantum_feature_grid_paired.csv`\n",
            "- `quantum_feature_grid_gain_heatmap.png`\n",
            "- `metadata.json`\n",
        ]
    )
    (out_dir / "README_quantum_feature_grid.md").write_text("".join(lines))


def run_search(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    K = int(args.K)
    horizons = [int(v) for v in args.horizons]
    train_sizes = [int(v) for v in args.train_sizes]
    n_val = int(args.n_val)
    n_test = int(args.n_test)
    max_train = max(train_sizes)
    total_len = max_train + n_val + n_test
    cfg = rev.make_base_args(K, train_sizes, n_val, n_test, int(args.batch_size))
    offsets = tuple(cfg.patch_offsets)
    val = np.arange(max_train, max_train + n_val)
    test = np.arange(max_train + n_val, max_train + n_val + n_test)
    alphas = np.logspace(cfg.alpha_min_exp, cfg.alpha_max_exp, cfg.n_alphas)
    q_candidates = quantum_candidate_grid(args.depths, args.enc_scales, args.ham_scales, int(args.quantum_reps))
    rf_candidates = rf.candidate_grid([float(v) for v in args.rf_scales], int(args.rf_reps))
    if len(q_candidates) != len(rf_candidates):
        raise ValueError(f"candidate-count mismatch: quantum={len(q_candidates)} RF={len(rf_candidates)}")

    by_horizon: Dict[int, Tuple[np.ndarray, np.ndarray, Dict[str, object]]] = {}
    for horizon in horizons:
        by_horizon[horizon] = make_lorenz_horizon_data(
            K=K,
            horizon=horizon,
            total_len=total_len,
            n_train_norm=max_train,
            data_seed=int(args.data_seed),
        )

    rows: List[Dict[str, object]] = []
    for seed in range(int(args.n_seeds)):
        print(f"[lorenz-qgrid] K={K} seed {seed + 1}/{int(args.n_seeds)}", flush=True)
        X0 = by_horizon[horizons[0]][0]
        patches = rev.base.make_local_patches(X0, offsets)
        quantum_features: Dict[str, Tuple[QuantumCandidate, np.ndarray, int]] = {}
        for candidate in q_candidates:
            F, fixed_params = transform_quantum_candidate(
                X0,
                K,
                offsets,
                seed,
                candidate,
                int(args.batch_size),
                int(args.quantum_seed_offset),
            )
            quantum_features[candidate.candidate_id] = (candidate, F, fixed_params)
        rf_features = compute_rf_features(
            patches,
            rf_candidates,
            seed=seed,
            seed_offset=int(args.rf_seed_offset),
        )
        rf_specs = [(RF_MODEL, list(rf_features.keys()))]

        single_candidate_id = "d2_enc1_ham1_rep0"
        single_entry = quantum_features.get(single_candidate_id)
        if single_entry is None:
            first = q_candidates[0]
            single_entry = quantum_features[first.candidate_id]
            single_candidate_id = first.candidate_id

        for horizon in horizons:
            X, Y, _ = by_horizon[horizon]
            for train_size in train_sizes:
                tr = np.arange(train_size)
                single_candidate, F_single, single_fixed = single_entry
                single_nrmse, single_val, single_alpha = fit_shared_candidate(
                    F_single, X, Y, tr, val, test, alphas
                )
                rows.append(
                    {
                        "dataset": "Lorenz-96",
                        "K": K,
                        "horizon": horizon,
                        "seed": seed,
                        "train_size": train_size,
                        "noise_condition": "exact",
                        "model": SINGLE_MODEL,
                        "nrmse": single_nrmse,
                        "val_nrmse": single_val,
                        "alpha": single_alpha,
                        "feature_dim": int(F_single.shape[-1]),
                        "readout_params": int(F_single.shape[-1]),
                        "fixed_random_params": int(single_fixed),
                        "candidate_count": 1,
                        "selected_candidate_id": single_candidate_id,
                        "selected_depth": int(single_candidate.depth),
                        "selected_enc_scale": float(single_candidate.enc_scale),
                        "selected_ham_scale": float(single_candidate.ham_scale),
                    }
                )
                best_q = select_best_quantum(quantum_features, X, Y, tr, val, test, alphas)
                cq = best_q["candidate"]
                Fq = best_q["F"]
                rows.append(
                    {
                        "dataset": "Lorenz-96",
                        "K": K,
                        "horizon": horizon,
                        "seed": seed,
                        "train_size": train_size,
                        "noise_condition": "exact",
                        "model": GRID_MODEL,
                        "nrmse": float(best_q["nrmse"]),
                        "val_nrmse": float(best_q["val_nrmse"]),
                        "alpha": float(best_q["alpha"]),
                        "feature_dim": int(Fq.shape[-1]),
                        "readout_params": int(Fq.shape[-1]),
                        "fixed_random_params": int(best_q["fixed_random_params"]),
                        "candidate_count": int(len(q_candidates)),
                        "selected_candidate_id": str(best_q["candidate_id"]),
                        "selected_depth": int(cq.depth),
                        "selected_enc_scale": float(cq.enc_scale),
                        "selected_ham_scale": float(cq.ham_scale),
                    }
                )
                for model, ids in rf_specs:
                    best_rf = rf.select_best_candidates(rf_features, X, Y, tr, val, test, alphas, ids)
                    crf = best_rf["candidate"]
                    Fr = best_rf["F"]
                    rows.append(
                        {
                            "dataset": "Lorenz-96",
                            "K": K,
                            "horizon": horizon,
                            "seed": seed,
                            "train_size": train_size,
                            "noise_condition": "exact",
                            "model": model,
                            "nrmse": float(best_rf["nrmse"]),
                            "val_nrmse": float(best_rf["val_nrmse"]),
                            "alpha": float(best_rf["alpha"]),
                            "feature_dim": int(Fr.shape[-1]),
                            "readout_params": int(Fr.shape[-1]),
                            "fixed_random_params": int(best_rf["fixed_random_params"]),
                            "candidate_count": int(len(ids)),
                            "selected_candidate_id": crf.candidate_id,
                            "selected_family": crf.family,
                            "selected_scale": float(crf.scale),
                            "selected_rep": int(crf.rep),
                        }
                    )

    trials = pd.DataFrame(rows)
    summary = aggregate_trials(trials)
    paired = paired_grid_vs_rf(trials)
    metadata = {
        "K": K,
        "horizons": horizons,
        "train_sizes": train_sizes,
        "n_seeds": int(args.n_seeds),
        "n_val": n_val,
        "n_test": n_test,
        "quantum_candidate_count": len(q_candidates),
        "rf_candidate_count": len(rf_candidates),
        "depths": [int(v) for v in args.depths],
        "enc_scales": [float(v) for v in args.enc_scales],
        "ham_scales": [float(v) for v in args.ham_scales],
        "quantum_reps": int(args.quantum_reps),
        "rf_scales": [float(v) for v in args.rf_scales],
        "rf_reps": int(args.rf_reps),
    }
    trials.to_csv(out_dir / "quantum_feature_grid_trials.csv", index=False)
    summary.to_csv(out_dir / "quantum_feature_grid_summary.csv", index=False)
    paired.to_csv(out_dir / "quantum_feature_grid_paired.csv", index=False)
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    plot_grid_gains(paired, out_dir / "quantum_feature_grid_gain_heatmap.png")
    write_report(out_dir, paired, metadata)
    print(paired.to_string(index=False))
    print(f"wrote {out_dir / 'quantum_feature_grid_paired.csv'}")


def parse_args() -> argparse.Namespace:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--out_dir", default=str(root / "aux_quantum_feature_grid"))
    parser.add_argument("--K", type=int, default=10)
    parser.add_argument("--horizons", type=int, nargs="+", default=[4, 8])
    parser.add_argument("--train_sizes", type=int, nargs="+", default=[10, 20, 50, 100, 200])
    parser.add_argument("--n_seeds", type=int, default=5)
    parser.add_argument("--n_val", type=int, default=220)
    parser.add_argument("--n_test", type=int, default=420)
    parser.add_argument("--batch_size", type=int, default=80)
    parser.add_argument("--depths", type=int, nargs="+", default=[1, 2, 3])
    parser.add_argument("--enc_scales", type=float, nargs="+", default=[0.5, 1.0, 1.5, 2.0])
    parser.add_argument("--ham_scales", type=float, nargs="+", default=[0.5, 1.0, 1.5])
    parser.add_argument("--quantum_reps", type=int, default=1)
    parser.add_argument("--rf_scales", type=float, nargs="+", default=[0.5, 1.0, 2.0, 4.0])
    parser.add_argument("--rf_reps", type=int, default=3)
    parser.add_argument("--quantum_seed_offset", type=int, default=20260601)
    parser.add_argument("--rf_seed_offset", type=int, default=20260509)
    parser.add_argument("--data_seed", type=int, default=123)
    return parser.parse_args()


def main() -> None:
    run_search(parse_args())


if __name__ == "__main__":
    main()
