from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import classical_equivariant_rf_ablation as rf
import cross_dataset_20seed_experiments as cross
import lorenz_quantum_grid_vs_rf_search as qgrid
import reviewer_strengthening_experiments as rev
import statistical_evidence as stats


DEFAULT_DATASETS = [
    "Lorenz96_K6",
    "Lorenz96_K8",
    "Lorenz96_K10",
    "Lorenz96_K12",
    "CoupledMapLattice_K6",
    "Advection_K6",
    "KuramotoSivashinsky_K8",
]


def make_horizon_data(
    dataset_key: str,
    max_horizon: int,
    total_len: int,
    n_train_norm: int,
) -> tuple[np.ndarray, Dict[int, np.ndarray], dict[str, object]]:
    display, K, maker = cross.DATASETS[dataset_key]
    raw_x, _, meta = maker(total_len + max_horizon + 2)
    raw = raw_x[: total_len + max_horizon]
    mean = float(raw[:n_train_norm].mean())
    std = float(raw[:n_train_norm].std() + 1e-12)
    X = (raw[:total_len] - mean) / std
    by_horizon = {
        int(h): (raw[int(h) : int(h) + total_len] - mean) / std for h in range(1, int(max_horizon) + 1)
    }
    meta = {
        "dataset_key": dataset_key,
        "dataset": display,
        "K": int(K),
        "normalization_mean": mean,
        "normalization_std": std,
        **meta,
    }
    return X, by_horizon, meta


def existing_keys(trials: pd.DataFrame) -> set[tuple[str, int, int, int, str]]:
    if trials.empty:
        return set()
    return {
        (str(r.dataset_key), int(r.seed), int(r.horizon), int(r.train_size), str(r.model))
        for r in trials[["dataset_key", "seed", "horizon", "train_size", "model"]].itertuples(index=False)
    }


def aggregate_trials(trials: pd.DataFrame) -> pd.DataFrame:
    rows = []
    group_cols = ["dataset_key", "dataset", "K", "horizon", "train_size", "model"]
    for keys, group in trials.groupby(group_cols):
        vals = group["nrmse"].to_numpy()
        row = dict(zip(group_cols, keys))
        row.update(
            {
                "mean_nrmse": float(vals.mean()),
                "std_nrmse": float(vals.std(ddof=1)) if len(vals) > 1 else 0.0,
                "n": int(len(vals)),
                "mean_feature_dim": float(group["feature_dim"].mean()),
                "mean_readout_params": float(group["readout_params"].mean()),
                "mean_fixed_random_params": float(group["fixed_random_params"].mean()),
                "mean_candidate_count": float(group["candidate_count"].mean()),
            }
        )
        rows.append(row)
    return pd.DataFrame(rows).sort_values(group_cols) if rows else pd.DataFrame()


def paired_grid_vs_rf(trials: pd.DataFrame) -> pd.DataFrame:
    key_cols = ["dataset_key", "dataset", "K", "seed", "horizon", "train_size"]
    q = trials[trials["model"] == qgrid.GRID_MODEL][key_cols + ["nrmse"]].rename(
        columns={"nrmse": "quantum_nrmse"}
    )
    rows = []
    for keys, group in trials[trials["model"] == qgrid.RF_MODEL].groupby(
        ["dataset_key", "dataset", "K", "horizon", "train_size"]
    ):
        dataset_key, dataset, K, horizon, train_size = keys
        c = group[key_cols + ["nrmse"]].rename(columns={"nrmse": "rf_nrmse"})
        merged = q.merge(c, on=key_cols)
        if merged.empty:
            continue
        s = stats.paired_stats(
            merged["rf_nrmse"],
            merged["quantum_nrmse"],
            seed=20260511 + int(K) * 100_000 + int(horizon) * 1000 + int(train_size),
        )
        rows.append(
            {
                "dataset_key": dataset_key,
                "dataset": dataset,
                "K": int(K),
                "horizon": int(horizon),
                "train_size": int(train_size),
                "baseline_model": qgrid.RF_MODEL,
                "model": qgrid.GRID_MODEL,
                **s,
            }
        )
    out = pd.DataFrame(rows)
    if len(out):
        out = stats.add_q_values(out)
        out = stats.add_robust_flag(out)
        out["gain_pct"] = out["relative_gain"].map(stats.format_pct)
        out["ci95_pct"] = out.apply(
            lambda r: f"[{stats.format_pct(r.relative_ci95_low)}, {stats.format_pct(r.relative_ci95_high)}]",
            axis=1,
        )
    return out.sort_values(["dataset_key", "horizon", "train_size"]) if len(out) else out


def dataset_summary(paired: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (dataset_key, dataset, K), group in paired.groupby(["dataset_key", "dataset", "K"]):
        positive = group[group["relative_gain"] > 0]
        robust = group[group["robust_positive"]]
        best = group.sort_values("relative_gain", ascending=False).iloc[0]
        rows.append(
            {
                "dataset_key": dataset_key,
                "dataset": dataset,
                "K": int(K),
                "cells": int(len(group)),
                "positive_cells": int(len(positive)),
                "robust_positive_cells": int(len(robust)),
                "mean_gain": float(group["relative_gain"].mean()),
                "max_gain": float(group["relative_gain"].max()),
                "min_gain": float(group["relative_gain"].min()),
                "mean_win_rate": float(group["win_rate"].mean()),
                "best_horizon": int(best["horizon"]),
                "best_train_size": int(best["train_size"]),
                "best_gain": float(best["relative_gain"]),
                "best_q_value": float(best["q_value"]),
            }
        )
    out = pd.DataFrame(rows)
    if len(out):
        out["mean_gain_pct"] = out["mean_gain"].map(stats.format_pct)
        out["max_gain_pct"] = out["max_gain"].map(stats.format_pct)
        out["best_gain_pct"] = out["best_gain"].map(stats.format_pct)
    return out.sort_values(["dataset_key"]) if len(out) else out


def plot_dataset_heatmaps(paired: pd.DataFrame, out_dir: Path) -> None:
    if paired.empty:
        return
    plot_dir = out_dir / "plots"
    plot_dir.mkdir(parents=True, exist_ok=True)
    for dataset_key, group in paired.groupby("dataset_key"):
        pivot = group.pivot(index="horizon", columns="train_size", values="relative_gain") * 100.0
        robust = group.pivot(index="horizon", columns="train_size", values="robust_positive")
        vmax = max(10.0, float(np.nanmax(np.abs(pivot.to_numpy()))))
        vmax = min(80.0, vmax)
        fig, ax = plt.subplots(figsize=(8.6, 5.6), constrained_layout=True)
        im = ax.imshow(pivot.to_numpy(), cmap="RdBu_r", vmin=-vmax, vmax=vmax, aspect="auto")
        ax.set_title(f"Experiment 3: {dataset_key} quantum-grid gain vs best cyclic RF", loc="left", fontweight="bold")
        ax.set_xlabel("training samples")
        ax.set_ylabel("forecast horizon")
        ax.set_xticks(range(len(pivot.columns)))
        ax.set_xticklabels([str(v) for v in pivot.columns], rotation=35, ha="right")
        ax.set_yticks(range(len(pivot.index)))
        ax.set_yticklabels([str(v) for v in pivot.index])
        for i, h in enumerate(pivot.index):
            for j, tr in enumerate(pivot.columns):
                value = pivot.loc[h, tr]
                marker = "*" if bool(robust.loc[h, tr]) else ""
                ax.text(j, i, f"{value:+.1f}{marker}", ha="center", va="center", fontsize=7.2)
        cbar = fig.colorbar(im, ax=ax)
        cbar.set_label("best quantum-grid gain vs best RF (%)")
        fig.savefig(plot_dir / f"experiment_3_{dataset_key.lower()}_gain_heatmap_ci.png", dpi=180)
        plt.close(fig)


def write_report(out_dir: Path, paired: pd.DataFrame, summary: pd.DataFrame, args: argparse.Namespace) -> None:
    robust = paired[paired["robust_positive"]] if len(paired) else pd.DataFrame()
    if len(robust):
        best = robust.sort_values("relative_gain", ascending=False).iloc[0]
        verdict = (
            "At least one robust bounded quantum feature-map gain cell survives the matched cyclic RF control. "
            f"Best robust cell: {best.dataset_key}, horizon={int(best.horizon)}, train={int(best.train_size)}, "
            f"gain={stats.format_pct(best.relative_gain)}, q={best.q_value:.4g}."
        )
    else:
        verdict = (
            "No robust quantum feature-map gain cell survives the matched cyclic RF control under the current grid. "
            "Positive mean cells, if any, should be treated as diagnostics rather than paper-grade advantage evidence."
        )
    lines = [
        "# Experiment 3: Cross-dataset quantum feature-map gain versus matched cyclic RF\n\n",
        "This experiment repeats the horizon/train quantum-feature-map control for every dataset/K setting used in Experiment 1. ",
        "Both sides use cyclic local patches, shared readout, the same ridge protocol, paired seeds and splits, 61 readout features, and equal validation-selected candidate counts. ",
        "Positive gain means the validation-selected Hamiltonian quantum feature map has lower NRMSE than the best cyclic classical random-feature baseline.\n\n",
        "## Verdict\n\n",
        verdict,
        "\n\n## Dataset summary\n\n",
        summary.to_markdown(index=False) if len(summary) else "No completed rows.",
        "\n\n## Robust positive cells\n\n",
    ]
    if len(robust):
        table = robust.copy()
        table["gain_pct"] = table["relative_gain"].map(stats.format_pct)
        keep = [
            "dataset_key",
            "dataset",
            "K",
            "horizon",
            "train_size",
            "n_pairs",
            "baseline_mean_nrmse",
            "model_mean_nrmse",
            "gain_pct",
            "relative_ci95_low",
            "relative_ci95_high",
            "win_rate",
            "p_wilcoxon",
            "q_value",
        ]
        lines.append(table[keep].to_markdown(index=False, floatfmt=".6f"))
    else:
        lines.append("No robust positive cells.")
    lines.extend(
        [
            "\n\n## Protocol\n\n",
            f"- Datasets: {', '.join(args.datasets)}\n",
            f"- Seeds: {args.n_seeds}\n",
            f"- Horizons: {', '.join(map(str, args.horizons))}\n",
            f"- Train sizes: {', '.join(map(str, args.train_sizes))}\n",
            f"- Quantum candidates: {len(qgrid.quantum_candidate_grid(args.depths, args.enc_scales, args.ham_scales, args.quantum_reps))}\n",
            f"- RF candidates: {len(rf.candidate_grid(args.rf_scales, args.rf_reps))}\n",
            "- Statistics: paired bootstrap 95% CI, standard error, Wilcoxon signed-rank p-value, Benjamini-Hochberg q-value, win-rate, paired Cohen dz.\n\n",
            "## Files\n\n",
            "- `experiment_3_cross_dataset_quantum_vs_best_rf_trials.csv`\n",
            "- `experiment_3_cross_dataset_quantum_vs_best_rf_summary.csv`\n",
            "- `experiment_3_cross_dataset_quantum_vs_best_rf_paired.csv`\n",
            "- `experiment_3_cross_dataset_quantum_vs_best_rf_robust_positive_cells.csv`\n",
            "- `experiment_3_cross_dataset_quantum_vs_best_rf_dataset_summary.csv`\n",
            "- `plots/`\n",
            "- `metadata.json`\n",
        ]
    )
    (out_dir / "README.md").write_text("".join(lines))


def build_outputs(out_dir: Path, args: argparse.Namespace) -> None:
    trials = pd.read_csv(out_dir / "experiment_3_cross_dataset_quantum_vs_best_rf_trials.csv")
    summary = aggregate_trials(trials)
    paired = paired_grid_vs_rf(trials)
    dataset = dataset_summary(paired)
    robust = paired[paired["robust_positive"]].copy() if len(paired) else pd.DataFrame()
    summary.to_csv(out_dir / "experiment_3_cross_dataset_quantum_vs_best_rf_summary.csv", index=False)
    paired.to_csv(out_dir / "experiment_3_cross_dataset_quantum_vs_best_rf_paired.csv", index=False)
    robust.to_csv(out_dir / "experiment_3_cross_dataset_quantum_vs_best_rf_robust_positive_cells.csv", index=False)
    dataset.to_csv(out_dir / "experiment_3_cross_dataset_quantum_vs_best_rf_dataset_summary.csv", index=False)
    plot_dataset_heatmaps(paired, out_dir)
    write_report(out_dir, paired, dataset, args)


def compute_dataset_seed_rows(
    dataset_key: str,
    seed: int,
    horizons: Sequence[int],
    train_sizes: Sequence[int],
    n_val: int,
    n_test: int,
    batch_size: int,
    q_candidates: Sequence[qgrid.QuantumCandidate],
    rf_candidates: Sequence[rf.RFCandidate],
    quantum_seed_offset: int,
    rf_seed_offset: int,
    skip: set[tuple[str, int, int, int, str]],
) -> list[dict[str, object]]:
    display, K, _ = cross.DATASETS[dataset_key]
    max_horizon = max(int(h) for h in horizons)
    max_train = max(int(v) for v in train_sizes)
    total_len = max_train + int(n_val) + int(n_test)
    X, by_horizon, meta = make_horizon_data(dataset_key, max_horizon, total_len, max_train)
    cfg = rev.make_base_args(K, train_sizes, int(n_val), int(n_test), int(batch_size))
    offsets = tuple(cfg.patch_offsets)
    val = np.arange(max_train, max_train + int(n_val))
    test = np.arange(max_train + int(n_val), max_train + int(n_val) + int(n_test))
    alphas = np.logspace(cfg.alpha_min_exp, cfg.alpha_max_exp, cfg.n_alphas)

    quantum_features: Dict[str, Tuple[qgrid.QuantumCandidate, np.ndarray, int]] = {}
    if any(
        (dataset_key, seed, int(h), int(tr), qgrid.GRID_MODEL) not in skip
        or (dataset_key, seed, int(h), int(tr), qgrid.SINGLE_MODEL) not in skip
        for h in horizons
        for tr in train_sizes
    ):
        for candidate in q_candidates:
            F, fixed_params = qgrid.transform_quantum_candidate(
                X,
                K,
                offsets,
                seed,
                candidate,
                int(batch_size),
                int(quantum_seed_offset),
            )
            quantum_features[candidate.candidate_id] = (candidate, F, fixed_params)

    rf_features: Dict[str, Tuple[rf.RFCandidate, np.ndarray, int]] = {}
    if any((dataset_key, seed, int(h), int(tr), qgrid.RF_MODEL) not in skip for h in horizons for tr in train_sizes):
        patches = rev.base.make_local_patches(X, offsets)
        for idx, candidate in enumerate(rf_candidates):
            feature_seed = int(rf_seed_offset) + 100_000 * int(seed) + 10_000 * int(candidate.rep) + 100 * idx
            F, fixed_params = rf.transform_candidate(patches, candidate, feature_seed)
            rf_features[candidate.candidate_id] = (candidate, F, fixed_params)

    rf_ids = list(rf_features.keys())
    single_candidate_id = "d2_enc1_ham1_rep0"
    if quantum_features and single_candidate_id not in quantum_features:
        single_candidate_id = next(iter(quantum_features))
    rows: list[dict[str, object]] = []

    for horizon in horizons:
        Y = by_horizon[int(horizon)]
        for train_size in train_sizes:
            tr = np.arange(int(train_size))
            if (dataset_key, seed, int(horizon), int(train_size), qgrid.SINGLE_MODEL) not in skip and quantum_features:
                single_candidate, F_single, single_fixed = quantum_features[single_candidate_id]
                single_nrmse, single_val, single_alpha = qgrid.fit_shared_candidate(
                    F_single, X, Y, tr, val, test, alphas
                )
                rows.append(
                    {
                        "dataset_key": dataset_key,
                        "dataset": display,
                        "K": int(K),
                        "horizon": int(horizon),
                        "seed": int(seed),
                        "train_size": int(train_size),
                        "noise_condition": "exact",
                        "model": qgrid.SINGLE_MODEL,
                        "nrmse": float(single_nrmse),
                        "val_nrmse": float(single_val),
                        "alpha": float(single_alpha),
                        "feature_dim": int(F_single.shape[-1]),
                        "readout_params": int(F_single.shape[-1]),
                        "fixed_random_params": int(single_fixed),
                        "candidate_count": 1,
                        "selected_candidate_id": single_candidate_id,
                        "selected_depth": int(single_candidate.depth),
                        "selected_enc_scale": float(single_candidate.enc_scale),
                        "selected_ham_scale": float(single_candidate.ham_scale),
                        "generator": str(meta.get("generator", "")),
                        "normalization_mean": float(meta["normalization_mean"]),
                        "normalization_std": float(meta["normalization_std"]),
                    }
                )
            if (dataset_key, seed, int(horizon), int(train_size), qgrid.GRID_MODEL) not in skip and quantum_features:
                best_q = qgrid.select_best_quantum(quantum_features, X, Y, tr, val, test, alphas)
                cq = best_q["candidate"]
                Fq = best_q["F"]
                rows.append(
                    {
                        "dataset_key": dataset_key,
                        "dataset": display,
                        "K": int(K),
                        "horizon": int(horizon),
                        "seed": int(seed),
                        "train_size": int(train_size),
                        "noise_condition": "exact",
                        "model": qgrid.GRID_MODEL,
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
                        "generator": str(meta.get("generator", "")),
                        "normalization_mean": float(meta["normalization_mean"]),
                        "normalization_std": float(meta["normalization_std"]),
                    }
                )
            if (dataset_key, seed, int(horizon), int(train_size), qgrid.RF_MODEL) not in skip and rf_features:
                best_rf = rf.select_best_candidates(rf_features, X, Y, tr, val, test, alphas, rf_ids)
                crf = best_rf["candidate"]
                Fr = best_rf["F"]
                rows.append(
                    {
                        "dataset_key": dataset_key,
                        "dataset": display,
                        "K": int(K),
                        "horizon": int(horizon),
                        "seed": int(seed),
                        "train_size": int(train_size),
                        "noise_condition": "exact",
                        "model": qgrid.RF_MODEL,
                        "nrmse": float(best_rf["nrmse"]),
                        "val_nrmse": float(best_rf["val_nrmse"]),
                        "alpha": float(best_rf["alpha"]),
                        "feature_dim": int(Fr.shape[-1]),
                        "readout_params": int(Fr.shape[-1]),
                        "fixed_random_params": int(best_rf["fixed_random_params"]),
                        "candidate_count": int(len(rf_ids)),
                        "selected_candidate_id": crf.candidate_id,
                        "selected_family": crf.family,
                        "selected_scale": float(crf.scale),
                        "selected_rep": int(crf.rep),
                        "generator": str(meta.get("generator", "")),
                        "normalization_mean": float(meta["normalization_mean"]),
                        "normalization_std": float(meta["normalization_std"]),
                    }
                )
    return rows


def run(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    horizons = [int(v) for v in args.horizons]
    train_sizes = [int(v) for v in args.train_sizes]
    q_candidates = qgrid.quantum_candidate_grid(args.depths, args.enc_scales, args.ham_scales, int(args.quantum_reps))
    rf_candidates = rf.candidate_grid([float(v) for v in args.rf_scales], int(args.rf_reps))
    if len(q_candidates) != len(rf_candidates):
        raise ValueError(f"candidate-count mismatch: quantum={len(q_candidates)} RF={len(rf_candidates)}")
    trials_path = out_dir / "experiment_3_cross_dataset_quantum_vs_best_rf_trials.csv"
    trials = pd.read_csv(trials_path) if trials_path.exists() else pd.DataFrame()
    for dataset_key in args.datasets:
        for seed in range(int(args.n_seeds)):
            skip = existing_keys(trials)
            required = [
                (dataset_key, seed, h, tr, model)
                for h in horizons
                for tr in train_sizes
                for model in [qgrid.SINGLE_MODEL, qgrid.GRID_MODEL, qgrid.RF_MODEL]
            ]
            if all(item in skip for item in required):
                continue
            print(f"[exp3] {dataset_key} seed {seed + 1}/{args.n_seeds}", flush=True)
            rows = compute_dataset_seed_rows(
                dataset_key,
                seed,
                horizons,
                train_sizes,
                int(args.n_val),
                int(args.n_test),
                int(args.batch_size),
                q_candidates,
                rf_candidates,
                int(args.quantum_seed_offset),
                int(args.rf_seed_offset),
                skip,
            )
            if rows:
                trials = pd.concat([trials, pd.DataFrame(rows)], ignore_index=True)
                trials = trials.sort_values(["dataset_key", "seed", "horizon", "train_size", "model"])
                trials.to_csv(trials_path, index=False)
    metadata = vars(args).copy()
    metadata["quantum_candidate_count"] = len(q_candidates)
    metadata["rf_candidate_count"] = len(rf_candidates)
    metadata["elapsed_sec"] = time.time() - t0
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    build_outputs(out_dir, args)
    print(f"[exp3] wrote {out_dir}", flush=True)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Cross-dataset horizon/train quantum feature-map vs best cyclic RF.")
    parser.add_argument("--out_dir", default=str(root / "experiment_3_cross_dataset_h_train_quantum_featuremap_vs_best_rf"))
    parser.add_argument("--datasets", nargs="+", default=DEFAULT_DATASETS, choices=sorted(cross.DATASETS.keys()))
    parser.add_argument("--n_seeds", type=int, default=20)
    parser.add_argument("--horizons", type=int, nargs="+", default=list(range(1, 31)))
    parser.add_argument("--train_sizes", type=int, nargs="+", default=[10, 20, 50, 100, 200, 400, 800, 1000, 1200])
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
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    run(parse_args(argv))


if __name__ == "__main__":
    main()
