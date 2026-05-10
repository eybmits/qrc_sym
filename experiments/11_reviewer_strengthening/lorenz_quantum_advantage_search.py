from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import classical_equivariant_rf_ablation as rf
import cross_dataset_20seed_experiments as cross
import reviewer_strengthening_experiments as rev


QUANTUM_MODEL = "ham_cyclic_rich_context_qrc"
BEST_RF_MODEL = "classical_equiv_rf_best_61"
CLASSICAL_MODELS = [
    "classical_equiv_tanh_rf_61",
    "classical_equiv_rff_61",
    "classical_equiv_poly_rf_61",
    BEST_RF_MODEL,
]
MODEL_LABELS = {
    QUANTUM_MODEL: "HAM-RICH Sym-QRC",
    BEST_RF_MODEL: "best cyclic RF-61",
    "classical_equiv_tanh_rf_61": "tanh RF-61",
    "classical_equiv_rff_61": "RFF-61",
    "classical_equiv_poly_rf_61": "poly RF-61",
    "readout_shared_sym_qrc": "shared local QRC",
    "persistence": "persistence",
}


def make_lorenz_horizon_data(
    K: int,
    horizon: int,
    total_len: int,
    n_train_norm: int,
    data_seed: int,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, object]]:
    raw = rev.base.integrate_l96(
        K,
        steps=total_len + horizon + 8,
        dt=0.01,
        F=8.0,
        seed=data_seed,
        sample_stride=5,
        burn_in=1500,
    )
    X_raw = raw[:total_len]
    Y_raw = raw[horizon : horizon + total_len]
    X, Y, norm = cross.normalize_xy(X_raw, Y_raw, n_train_norm)
    meta = {
        "generator": "Lorenz-96 F=8, RK4, cyclic Zn symmetry",
        "horizon": int(horizon),
        "data_seed": int(data_seed),
        **norm,
    }
    return X, Y, meta


def fit_persistence(
    X: np.ndarray,
    Y: np.ndarray,
    test: np.ndarray,
) -> float:
    return rev.base.nrmse(X[test], Y[test])


def fit_shared_row(
    F: np.ndarray,
    X: np.ndarray,
    Y: np.ndarray,
    tr: np.ndarray,
    val: np.ndarray,
    test: np.ndarray,
    alphas: np.ndarray,
) -> Tuple[float, float]:
    pred, alpha = rev.fit_shared_prediction(F, X, Y, tr, val, test, alphas)
    return rev.base.nrmse(pred, Y[test]), float(alpha)


def compute_quantum_features(
    X: np.ndarray,
    K: int,
    offsets: Sequence[int],
    ham_depth: int,
    seed: int,
    batch_size: int,
) -> Tuple[np.ndarray, int]:
    qfm = rev.base.CyclicHamiltonianQFM(
        K,
        offsets,
        depth=ham_depth,
        seed=seed + 3000,
        mode="cyclic",
        obs_set="rich_context",
    )
    return qfm.transform_site(X, batch_size=batch_size), rev.fixed_random_param_count(qfm)


def compute_shared_local_features(
    X: np.ndarray,
    K: int,
    offsets: Sequence[int],
    local_qubits: int,
    local_depth: int,
    seed: int,
) -> Tuple[np.ndarray, int]:
    patches = rev.base.make_local_patches(X, offsets)
    local_qfm = rev.base.LocalPatchQFM(
        patches.shape[-1],
        n_qubits=local_qubits,
        depth=local_depth,
        seed=seed,
    )
    F = local_qfm.transform(patches.reshape(-1, patches.shape[-1])).reshape(len(X), K, -1)
    return F, rev.fixed_random_param_count(local_qfm)


def compute_rf_features(
    patches: np.ndarray,
    candidates: Sequence[rf.RFCandidate],
    seed: int,
    seed_offset: int,
) -> Dict[str, Tuple[rf.RFCandidate, np.ndarray, int]]:
    out: Dict[str, Tuple[rf.RFCandidate, np.ndarray, int]] = {}
    for idx, candidate in enumerate(candidates):
        feature_seed = int(seed_offset) + 100_000 * seed + 10_000 * candidate.rep + 100 * idx
        F, fixed_params = rf.transform_candidate(patches, candidate, feature_seed)
        out[candidate.candidate_id] = (candidate, F, fixed_params)
    return out


def selected_rf_specs(
    candidate_features: Dict[str, Tuple[rf.RFCandidate, np.ndarray, int]],
) -> List[Tuple[str, List[str]]]:
    family_to_ids: Dict[str, List[str]] = {"tanh": [], "rff": [], "poly": []}
    for cid, (candidate, _, _) in candidate_features.items():
        family_to_ids[candidate.family].append(cid)
    specs: List[Tuple[str, List[str]]] = []
    for family, ids in family_to_ids.items():
        specs.append((rf.RFCandidate(family=family, scale=0.0, rep=-1).model, ids))
    specs.append((BEST_RF_MODEL, list(candidate_features.keys())))
    return specs


def paired_ham_vs_best_rf(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    group_cols = ["K", "horizon", "train_size"]
    for keys, group in df.groupby(group_cols):
        q = group[group["model"] == QUANTUM_MODEL].set_index("seed")
        c = group[group["model"] == BEST_RF_MODEL].set_index("seed")
        seeds = sorted(set(q.index) & set(c.index))
        if not seeds:
            continue
        qv = q.loc[seeds, "nrmse"].to_numpy()
        cv = c.loc[seeds, "nrmse"].to_numpy()
        rel = (cv - qv) / np.maximum(np.abs(cv), 1e-12)
        abs_gain = cv - qv
        rng = np.random.default_rng(20260509)
        if len(seeds) > 1:
            rel_boot = [rel[rng.integers(0, len(rel), len(rel))].mean() for _ in range(2000)]
            abs_boot = [abs_gain[rng.integers(0, len(abs_gain), len(abs_gain))].mean() for _ in range(2000)]
            rel_lo, rel_hi = np.percentile(rel_boot, [2.5, 97.5])
            abs_lo, abs_hi = np.percentile(abs_boot, [2.5, 97.5])
            try:
                from scipy.stats import wilcoxon

                p_wilcoxon = float(wilcoxon(cv, qv, zero_method="wilcox", alternative="two-sided").pvalue)
            except Exception:
                p_wilcoxon = np.nan
        else:
            rel_lo = rel_hi = float(rel.mean())
            abs_lo = abs_hi = float(abs_gain.mean())
            p_wilcoxon = np.nan
        row = {col: val for col, val in zip(group_cols, keys if isinstance(keys, tuple) else (keys,))}
        row.update(
            {
                "n_pairs": int(len(seeds)),
                "hamrich_nrmse": float(qv.mean()),
                "best_rf_nrmse": float(cv.mean()),
                "abs_gain": float(abs_gain.mean()),
                "abs_ci95_low": float(abs_lo),
                "abs_ci95_high": float(abs_hi),
                "relative_gain": float(rel.mean()),
                "relative_ci95_low": float(rel_lo),
                "relative_ci95_high": float(rel_hi),
                "hamrich_win_rate": float(np.mean(qv < cv)),
                "p_wilcoxon": p_wilcoxon,
            }
        )
        rows.append(row)
    out = pd.DataFrame(rows)
    if len(out):
        out["candidate_positive"] = (
            (out["abs_gain"] > 0.0)
            & (out["abs_ci95_low"] > 0.0)
            & (out["hamrich_win_rate"] >= 0.70)
            & (out["p_wilcoxon"] < 0.05)
        )
    return out.sort_values(group_cols) if len(out) else out


def write_report(out_dir: Path, paired: pd.DataFrame, trials: pd.DataFrame, metadata: Dict[str, object]) -> None:
    positives = paired[paired["candidate_positive"]] if len(paired) else pd.DataFrame()
    if len(positives):
        best = positives.sort_values(["relative_gain", "abs_gain"], ascending=False).iloc[0]
        verdict = (
            "A bounded Lorenz-96 quantum-feature-map candidate was found under the hard cyclic RF control. "
            f"The strongest cell is K={int(best.K)}, horizon={int(best.horizon)}, train={int(best.train_size)}: "
            f"HAM-RICH {best.hamrich_nrmse:.6f} vs best RF {best.best_rf_nrmse:.6f}, "
            f"relative gain {100.0 * best.relative_gain:+.2f}%."
        )
    else:
        verdict = (
            "No robust Lorenz-96 quantum-specific advantage was found against the matched cyclic 61-feature RF control. "
            "For Lorenz-96, the current evidence supports the symmetry/observable-design claim, not a quantum-specific performance-advantage claim."
        )
    lines = [
        "# Lorenz-96 quantum-feature-map advantage search\n\n",
        "This search keeps the task fixed to Lorenz-96 and compares HAM-RICH Sym-QRC against cyclic/equivariant classical random-feature maps with the same local cyclic patches, shared readout, ridge grid, train/test protocol, and 61 readout features. ",
        "The only change relative to the main one-step setting is the forecast horizon and low-data split.\n\n",
        "## Verdict\n\n",
        verdict,
        "\n\n## HAM-RICH vs best cyclic RF\n\n",
    ]
    if len(paired):
        table = paired.copy()
        table["relative_gain_pct"] = 100.0 * table["relative_gain"]
        keep = [
            "K",
            "horizon",
            "train_size",
            "n_pairs",
            "hamrich_nrmse",
            "best_rf_nrmse",
            "relative_gain_pct",
            "hamrich_win_rate",
            "p_wilcoxon",
            "candidate_positive",
        ]
        lines.append(table[keep].to_markdown(index=False, floatfmt=".6f"))
    else:
        lines.append("No paired rows were generated.")
    lines.extend(
        [
            "\n\n## Protocol\n\n",
            f"- K values: {metadata['K_values']}\n",
            f"- Horizons: {metadata['horizons']}\n",
            f"- Train sizes: {metadata['train_sizes']}\n",
            f"- Seeds: {metadata['n_seeds']}\n",
            f"- Validation/test: {metadata['n_val']}/{metadata['n_test']}\n",
            f"- Classical RF candidates per seed: {metadata['candidate_count_total']}\n",
            "\n## Files\n\n",
            "- `lorenz_quantum_advantage_trials.csv`\n",
            "- `lorenz_quantum_advantage_summary.csv`\n",
            "- `lorenz_quantum_advantage_paired_ham_vs_best_rf.csv`\n",
            "- `lorenz_quantum_advantage_heatmap.png`\n",
            "- `metadata.json`\n",
        ]
    )
    (out_dir / "README_lorenz_quantum_advantage_search.md").write_text("".join(lines))


def plot_heatmap(paired: pd.DataFrame, out_path: Path) -> None:
    if paired.empty:
        return
    k_values = sorted(paired["K"].unique())
    fig, axes = plt.subplots(
        1,
        len(k_values),
        figsize=(4.9 * len(k_values), 3.7),
        squeeze=False,
        constrained_layout=True,
    )
    for ax, K in zip(axes.ravel(), k_values):
        sub = paired[paired["K"] == K]
        pivot = sub.pivot(index="horizon", columns="train_size", values="relative_gain") * 100.0
        im = ax.imshow(pivot.to_numpy(), cmap="RdBu_r", vmin=-50, vmax=50, aspect="auto")
        ax.set_title(f"Lorenz-96 K={K}", fontweight="bold")
        ax.set_xlabel("training samples")
        ax.set_ylabel("forecast horizon")
        ax.set_xticks(range(len(pivot.columns)))
        ax.set_xticklabels([str(v) for v in pivot.columns])
        ax.set_yticks(range(len(pivot.index)))
        ax.set_yticklabels([str(v) for v in pivot.index])
        for i, h in enumerate(pivot.index):
            for j, tr in enumerate(pivot.columns):
                val = pivot.loc[h, tr]
                ax.text(j, i, f"{val:+.1f}", ha="center", va="center", fontsize=7.5)
    cbar = fig.colorbar(im, ax=axes.ravel().tolist(), shrink=0.86)
    cbar.set_label("HAM-RICH gain vs best cyclic RF (%)")
    fig.savefig(out_path, bbox_inches="tight", dpi=170)
    plt.close(fig)


def aggregate_trials(trials: pd.DataFrame) -> pd.DataFrame:
    rows = []
    cols = ["K", "horizon", "train_size", "model"]
    for keys, group in trials.groupby(cols):
        vals = group["nrmse"].to_numpy()
        rows.append(
            {
                **{col: val for col, val in zip(cols, keys)},
                "mean_nrmse": float(vals.mean()),
                "std_nrmse": float(vals.std(ddof=1)) if len(vals) > 1 else 0.0,
                "n": int(len(vals)),
                "mean_feature_dim": float(group["feature_dim"].mean()),
                "mean_readout_params": float(group["readout_params"].mean()),
                "mean_fixed_random_params": float(group["fixed_random_params"].mean()),
            }
        )
    return pd.DataFrame(rows).sort_values(cols)


def run_search(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    K_values = [int(v) for v in args.K_values]
    horizons = [int(v) for v in args.horizons]
    train_sizes = [int(v) for v in args.train_sizes]
    n_seeds = int(args.n_seeds)
    n_val = int(args.n_val)
    n_test = int(args.n_test)
    max_train = max(train_sizes)
    total_len = max_train + n_val + n_test
    candidates = rf.candidate_grid([float(v) for v in args.scales], int(args.n_reps))
    rows: List[Dict[str, object]] = []
    metadata: Dict[str, object] = {
        "K_values": K_values,
        "horizons": horizons,
        "train_sizes": train_sizes,
        "n_seeds": n_seeds,
        "n_val": n_val,
        "n_test": n_test,
        "feature_dim": 61,
        "candidate_count_total": len(candidates),
        "candidate_scales": [float(v) for v in args.scales],
        "candidate_reps": int(args.n_reps),
        "seed_offset": int(args.seed_offset),
    }

    for K in K_values:
        cfg = rev.make_base_args(K, train_sizes, n_val, n_test, int(args.batch_size))
        offsets = tuple(cfg.patch_offsets)
        val = np.arange(max_train, max_train + n_val)
        test = np.arange(max_train + n_val, max_train + n_val + n_test)
        alphas = np.logspace(cfg.alpha_min_exp, cfg.alpha_max_exp, cfg.n_alphas)
        resource = rev.resource_estimate(K, "rich_context")

        by_horizon: Dict[int, Tuple[np.ndarray, np.ndarray, Dict[str, object]]] = {}
        for horizon in horizons:
            X, Y, meta = make_lorenz_horizon_data(
                K=K,
                horizon=horizon,
                total_len=total_len,
                n_train_norm=max_train,
                data_seed=int(args.data_seed),
            )
            by_horizon[horizon] = (X, Y, meta)
            metadata[f"K{K}_h{horizon}"] = meta

        for seed in range(n_seeds):
            print(f"[lorenz-qa] K={K} seed {seed + 1}/{n_seeds}", flush=True)
            # X is identical across horizons after normalization because the
            # normalization uses only the common input block.
            X0 = by_horizon[horizons[0]][0]
            patches = rev.base.make_local_patches(X0, offsets)
            F_ham, ham_fixed = compute_quantum_features(
                X0,
                K=K,
                offsets=offsets,
                ham_depth=int(args.ham_depth),
                seed=seed,
                batch_size=int(args.batch_size),
            )
            F_shared, shared_fixed = compute_shared_local_features(
                X0,
                K=K,
                offsets=offsets,
                local_qubits=int(args.local_qubits),
                local_depth=int(args.local_depth),
                seed=seed,
            )
            candidate_features = compute_rf_features(
                patches,
                candidates,
                seed=seed,
                seed_offset=int(args.seed_offset),
            )
            rf_specs = selected_rf_specs(candidate_features)

            for horizon in horizons:
                X, Y, _ = by_horizon[horizon]
                for train_size in train_sizes:
                    tr = np.arange(train_size)
                    rows.append(
                        {
                            "dataset_key": f"Lorenz96_K{K}_h{horizon}",
                            "dataset": "Lorenz-96",
                            "K": K,
                            "horizon": horizon,
                            "seed": seed,
                            "train_size": train_size,
                            "noise_condition": "exact",
                            "model": "persistence",
                            "nrmse": fit_persistence(X, Y, test),
                            "alpha": np.nan,
                            "feature_dim": 0,
                            "readout_params": 0,
                            "fixed_random_params": 0,
                            "measurement_groups": 0,
                            "depth_native_rzz": 0,
                            "depth_cnot_decomposed": 0,
                        }
                    )
                    err, alpha = fit_shared_row(F_shared, X, Y, tr, val, test, alphas)
                    rows.append(
                        {
                            "dataset_key": f"Lorenz96_K{K}_h{horizon}",
                            "dataset": "Lorenz-96",
                            "K": K,
                            "horizon": horizon,
                            "seed": seed,
                            "train_size": train_size,
                            "noise_condition": "exact",
                            "model": "readout_shared_sym_qrc",
                            "nrmse": err,
                            "alpha": alpha,
                            "feature_dim": int(F_shared.shape[-1]),
                            "readout_params": int(F_shared.shape[-1]),
                            "fixed_random_params": int(shared_fixed),
                            "measurement_groups": 0,
                            "depth_native_rzz": 0,
                            "depth_cnot_decomposed": 0,
                        }
                    )
                    err, alpha = fit_shared_row(F_ham, X, Y, tr, val, test, alphas)
                    rows.append(
                        {
                            "dataset_key": f"Lorenz96_K{K}_h{horizon}",
                            "dataset": "Lorenz-96",
                            "K": K,
                            "horizon": horizon,
                            "seed": seed,
                            "train_size": train_size,
                            "noise_condition": "exact",
                            "model": QUANTUM_MODEL,
                            "nrmse": err,
                            "alpha": alpha,
                            "feature_dim": int(F_ham.shape[-1]),
                            "readout_params": int(F_ham.shape[-1]),
                            "fixed_random_params": int(ham_fixed),
                            "measurement_groups": resource["measurement_groups"],
                            "depth_native_rzz": resource["depth_native_rzz"],
                            "depth_cnot_decomposed": resource["depth_cnot_decomposed"],
                        }
                    )
                    for model, ids in rf_specs:
                        best = rf.select_best_candidates(candidate_features, X, Y, tr, val, test, alphas, ids)
                        candidate = best["candidate"]
                        F = best["F"]
                        rows.append(
                            {
                                "dataset_key": f"Lorenz96_K{K}_h{horizon}",
                                "dataset": "Lorenz-96",
                                "K": K,
                                "horizon": horizon,
                                "seed": seed,
                                "train_size": train_size,
                                "noise_condition": "exact",
                                "model": model,
                                "nrmse": float(best["nrmse"]),
                                "val_nrmse": float(best["val_nrmse"]),
                                "alpha": float(best["alpha"]),
                                "feature_dim": int(F.shape[-1]),
                                "readout_params": int(F.shape[-1]),
                                "fixed_random_params": int(best["fixed_random_params"]),
                                "measurement_groups": 0,
                                "depth_native_rzz": 0,
                                "depth_cnot_decomposed": 0,
                                "selected_family": candidate.family,
                                "selected_scale": float(candidate.scale),
                                "selected_rep": int(candidate.rep),
                                "candidate_count": int(len(ids)),
                            }
                        )

    trials = pd.DataFrame(rows)
    summary = aggregate_trials(trials)
    paired = paired_ham_vs_best_rf(trials)
    trials.to_csv(out_dir / "lorenz_quantum_advantage_trials.csv", index=False)
    summary.to_csv(out_dir / "lorenz_quantum_advantage_summary.csv", index=False)
    paired.to_csv(out_dir / "lorenz_quantum_advantage_paired_ham_vs_best_rf.csv", index=False)
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    plot_heatmap(paired, out_dir / "lorenz_quantum_advantage_heatmap.png")
    write_report(out_dir, paired, trials, metadata)
    if args.paper_gfx_dir and (out_dir / "lorenz_quantum_advantage_heatmap.png").exists():
        paper_dir = Path(args.paper_gfx_dir)
        paper_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(
            out_dir / "lorenz_quantum_advantage_heatmap.png",
            paper_dir / f"{out_dir.name}_lorenz_quantum_advantage_heatmap.png",
        )
    print(paired.to_string(index=False))
    print(f"wrote {out_dir / 'lorenz_quantum_advantage_paired_ham_vs_best_rf.csv'}")


def parse_args() -> argparse.Namespace:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--out_dir", default=str(root / "results_lorenz_quantum_advantage_search"))
    parser.add_argument("--K_values", type=int, nargs="+", default=[6])
    parser.add_argument("--horizons", type=int, nargs="+", default=[1, 2, 4, 8, 16])
    parser.add_argument("--n_seeds", type=int, default=20)
    parser.add_argument("--train_sizes", type=int, nargs="+", default=[10, 20, 50, 100, 200])
    parser.add_argument("--n_val", type=int, default=220)
    parser.add_argument("--n_test", type=int, default=420)
    parser.add_argument("--batch_size", type=int, default=180)
    parser.add_argument("--ham_depth", type=int, default=2)
    parser.add_argument("--local_qubits", type=int, default=4)
    parser.add_argument("--local_depth", type=int, default=2)
    parser.add_argument("--scales", type=float, nargs="+", default=[0.5, 1.0, 2.0, 4.0])
    parser.add_argument("--n_reps", type=int, default=3)
    parser.add_argument("--seed_offset", type=int, default=20260509)
    parser.add_argument("--data_seed", type=int, default=123)
    parser.add_argument(
        "--paper_gfx_dir",
        default=str(root.parents[1] / "paper" / "v3_final" / "symqrc_paper_v3" / "gfx" / "results"),
    )
    return parser.parse_args()


def main() -> None:
    run_search(parse_args())


if __name__ == "__main__":
    main()
