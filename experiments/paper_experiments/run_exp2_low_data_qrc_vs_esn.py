from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Dict, List, Sequence

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import datasets as cross
import esn_baselines as esn
import ehor_factorial_features as ehor
import qrc_experiment_utils as rev
import statistics_utils as stats


DEFAULT_DATASETS = list(cross.MAIN_DATASETS)

QRC_MODEL = "full_symmetry_1111_qrc"
UNTIED_QRC_MODEL = "all_untied_0000_qrc"
ESN_PROFILES = [
    "feature_matched",
    "strong_200",
    "strong_500",
    "strong_1000",
    "strong_2000",
    "strong_5000",
]


def esn_candidates_for_k(profile: str, K: int, grid: str) -> list[esn.EsnCandidate]:
    if profile == "feature_matched":
        hidden = max(1, 60 - int(K))
        sizes = [hidden]
        if grid == "quick":
            spectral = [0.6, 0.9]
            input_scales = [0.3, 0.7]
            leaks = [0.5, 1.0]
            densities = [0.15]
        else:
            spectral = [0.3, 0.6, 0.9, 1.2]
            input_scales = [0.15, 0.35, 0.7, 1.1]
            leaks = [0.25, 0.5, 0.8, 1.0]
            densities = [0.10, 0.20]
        return [
            esn.EsnCandidate(size, sr, scale, leak, density)
            for size in sizes
            for sr in spectral
            for scale in input_scales
            for leak in leaks
            for density in densities
        ]
    return esn.candidate_grid(profile, grid)


def existing_keys(trials: pd.DataFrame) -> set[tuple[str, int, int, str]]:
    if trials.empty:
        return set()
    return {
        (str(r.dataset_key), int(r.seed), int(r.train_size), str(r.model))
        for r in trials[["dataset_key", "seed", "train_size", "model"]].itertuples(index=False)
    }


def qrc_fullsym_features(X: np.ndarray, K: int, cfg_args: argparse.Namespace, seed: int) -> tuple[np.ndarray, int]:
    qfm = ehor.DecoupledEHQFM(
        K,
        cfg_args.patch_offsets,
        depth=cfg_args.ham_depth,
        seed=seed + 11100,
        encoding_tied=True,
        hamiltonian_tied=True,
        observable_orbits=True,
    )
    return qfm.transform_site(X, batch_size=cfg_args.batch_size), ehor.fixed_random_param_count(qfm)


def qrc_untied_features(X: np.ndarray, K: int, cfg_args: argparse.Namespace, seed: int) -> tuple[np.ndarray, int]:
    qfm = ehor.DecoupledEHQFM(
        K,
        cfg_args.patch_offsets,
        depth=cfg_args.ham_depth,
        seed=seed,
        encoding_tied=False,
        hamiltonian_tied=False,
        observable_orbits=False,
    )
    return qfm.transform_site(X, batch_size=cfg_args.batch_size), ehor.fixed_random_param_count(qfm)


def compute_dataset_seed_rows(
    dataset_key: str,
    seed: int,
    train_sizes: Sequence[int],
    n_val: int,
    n_test: int,
    batch_size: int,
    profiles: Sequence[str],
    grid: str,
    washout: int,
    seed_offset: int,
    include_untied_qrc: bool,
    skip: set[tuple[str, int, int, str]],
) -> list[dict[str, object]]:
    display, K, maker = cross.DATASETS[dataset_key]
    need = max(train_sizes) + int(n_val) + int(n_test)
    X_raw, Y_raw, meta = maker(need)
    X, Y, norm = cross.normalize_xy(X_raw[:need], Y_raw[:need], max(train_sizes))
    cfg_args = rev.make_base_args(K, train_sizes, int(n_val), int(n_test), int(batch_size))
    val = np.arange(max(train_sizes), max(train_sizes) + int(n_val))
    test = np.arange(max(train_sizes) + int(n_val), max(train_sizes) + int(n_val) + int(n_test))
    alphas = np.logspace(cfg_args.alpha_min_exp, cfg_args.alpha_max_exp, cfg_args.n_alphas)
    rows: list[dict[str, object]] = []

    qrc_needed = any((dataset_key, seed, int(tr), QRC_MODEL) not in skip for tr in train_sizes)
    if qrc_needed:
        Fq, fixed_q = qrc_fullsym_features(X, K, cfg_args, seed)
        for train_size in train_sizes:
            if (dataset_key, seed, int(train_size), QRC_MODEL) in skip:
                continue
            tr = np.arange(int(train_size))
            pred, alpha = rev.fit_shared_prediction(Fq, X, Y, tr, val, test, alphas)
            rows.append(
                {
                    "dataset_key": dataset_key,
                    "dataset": display,
                    "K": int(K),
                    "seed": int(seed),
                    "train_size": int(train_size),
                    "noise_condition": "exact",
                    "model": QRC_MODEL,
                    "nrmse": float(rev.base.nrmse(pred, Y[test])),
                    "alpha": float(alpha),
                    "feature_dim": int(Fq.shape[-1]),
                    "readout_params": int(Fq.shape[-1]),
                    "fixed_random_params": int(fixed_q),
                    "candidate_count": 1,
                    "generator": str(meta.get("generator", "")),
                    "normalization_mean": float(norm["mean"]),
                    "normalization_std": float(norm["std"]),
                }
            )

    untied_needed = include_untied_qrc and any((dataset_key, seed, int(tr), UNTIED_QRC_MODEL) not in skip for tr in train_sizes)
    if untied_needed:
        Fu, fixed_u = qrc_untied_features(X, K, cfg_args, seed)
        for train_size in train_sizes:
            if (dataset_key, seed, int(train_size), UNTIED_QRC_MODEL) in skip:
                continue
            tr = np.arange(int(train_size))
            pred, alpha = rev.fit_untied_prediction(Fu, X, Y, tr, val, test, alphas)
            rows.append(
                {
                    "dataset_key": dataset_key,
                    "dataset": display,
                    "K": int(K),
                    "seed": int(seed),
                    "train_size": int(train_size),
                    "noise_condition": "exact",
                    "model": UNTIED_QRC_MODEL,
                    "nrmse": float(rev.base.nrmse(pred, Y[test])),
                    "alpha": float(alpha),
                    "feature_dim": int(Fu.shape[-1]),
                    "readout_params": int(Fu.shape[-1] * K),
                    "fixed_random_params": int(fixed_u),
                    "candidate_count": 1,
                    "generator": str(meta.get("generator", "")),
                    "normalization_mean": float(norm["mean"]),
                    "normalization_std": float(norm["std"]),
                }
            )

    for profile in profiles:
        model = f"esn_{profile}"
        if not any((dataset_key, seed, int(tr), model) not in skip for tr in train_sizes):
            continue
        candidates = esn_candidates_for_k(profile, K, grid)
        feature_cache: Dict[int, np.ndarray] = {}
        for train_size in train_sizes:
            if (dataset_key, seed, int(train_size), model) in skip:
                continue
            tr = np.arange(int(train_size))
            best_row: dict[str, object] | None = None
            for c_idx, candidate in enumerate(candidates):
                if c_idx not in feature_cache:
                    feature_cache[c_idx] = esn.esn_features(
                        X,
                        candidate,
                        seed=int(seed_offset) + 100_000 * int(seed) + 1000 * int(K) + c_idx,
                        washout=int(washout),
                    )
                pred, alpha, val_nrmse = esn.fit_esn_prediction(
                    feature_cache[c_idx],
                    X,
                    Y,
                    tr,
                    val,
                    test,
                    alphas,
                )
                row = {
                    "dataset_key": dataset_key,
                    "dataset": display,
                    "K": int(K),
                    "seed": int(seed),
                    "train_size": int(train_size),
                    "noise_condition": "exact",
                    "model": model,
                    "nrmse": float(esn.nrmse(pred, Y[test])),
                    "val_nrmse": float(val_nrmse),
                    "alpha": float(alpha),
                    "feature_dim": int(feature_cache[c_idx].shape[1]),
                    "readout_params": int(feature_cache[c_idx].shape[1] * K),
                    "fixed_random_params": int(
                        candidate.reservoir_size * (K + 1)
                        + int(candidate.density * candidate.reservoir_size * candidate.reservoir_size)
                    ),
                    "reservoir_size": int(candidate.reservoir_size),
                    "spectral_radius": float(candidate.spectral_radius),
                    "input_scale": float(candidate.input_scale),
                    "leak": float(candidate.leak),
                    "density": float(candidate.density),
                    "candidate_count": int(len(candidates)),
                    "generator": str(meta.get("generator", "")),
                    "normalization_mean": float(norm["mean"]),
                    "normalization_std": float(norm["std"]),
                }
                if best_row is None or val_nrmse < float(best_row["val_nrmse"]):
                    best_row = row
            assert best_row is not None
            rows.append(best_row)
    return rows


def paired_vs_esn(trials: pd.DataFrame) -> pd.DataFrame:
    key_cols = ["dataset_key", "dataset", "K", "seed", "train_size"]
    qrc = trials[trials["model"] == QRC_MODEL][key_cols + ["nrmse"]].rename(columns={"nrmse": "qrc_nrmse"})
    rows = []
    esn_trials = trials[trials["model"].astype(str).str.startswith("esn_")]
    for (dataset_key, dataset, K, train_size, model), group in esn_trials.groupby(
        ["dataset_key", "dataset", "K", "train_size", "model"]
    ):
        esn_rows = group[key_cols + ["nrmse"]].rename(columns={"nrmse": "esn_nrmse"})
        merged = qrc.merge(esn_rows, on=key_cols)
        s = stats.paired_stats(
            merged["esn_nrmse"],
            merged["qrc_nrmse"],
            seed=20260511 + int(K) * 1000 + int(train_size),
        )
        rows.append(
            {
                "dataset_key": dataset_key,
                "dataset": dataset,
                "K": int(K),
                "train_size": int(train_size),
                "baseline_model": model,
                "model": QRC_MODEL,
                **s,
            }
        )
    out = pd.DataFrame(rows)
    if len(out):
        out = stats.add_q_values(out)
        out = stats.add_robust_flag(out)
        out["gain_pct"] = out["relative_gain"].map(stats.format_pct)
    return out.sort_values(["dataset_key", "train_size", "baseline_model"]) if len(out) else out


def best_esn_summary(paired: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (dataset_key, train_size), group in paired.groupby(["dataset_key", "train_size"]):
        best = group.sort_values("baseline_mean_nrmse").iloc[0]
        rows.append(best.to_dict())
    out = pd.DataFrame(rows)
    if len(out):
        out = out.rename(columns={"baseline_model": "best_esn"})
        out["gain_vs_best_esn_pct"] = out["relative_gain"].map(stats.format_pct)
        out["ci95_pct"] = out.apply(
            lambda r: f"[{stats.format_pct(r.relative_ci95_low)}, {stats.format_pct(r.relative_ci95_high)}]",
            axis=1,
        )
    return out.sort_values(["dataset_key", "train_size"]) if len(out) else out


def dataset_summary(best: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (dataset_key, dataset, K), group in best.groupby(["dataset_key", "dataset", "K"]):
        positive = group[group["relative_gain"] > 0]
        robust = group[group["robust_positive"]]
        rows.append(
            {
                "dataset_key": dataset_key,
                "dataset": dataset,
                "K": int(K),
                "train_sizes": ",".join(str(int(v)) for v in sorted(group["train_size"].unique())),
                "positive_train_sizes": ",".join(str(int(v)) for v in positive["train_size"]),
                "robust_train_sizes": ",".join(str(int(v)) for v in robust["train_size"]),
                "mean_gain_vs_best_esn": float(group["relative_gain"].mean()),
                "max_gain_vs_best_esn": float(group["relative_gain"].max()),
                "min_gain_vs_best_esn": float(group["relative_gain"].min()),
                "mean_win_rate": float(group["win_rate"].mean()),
            }
        )
    out = pd.DataFrame(rows)
    if len(out):
        out["mean_gain_pct"] = out["mean_gain_vs_best_esn"].map(stats.format_pct)
        out["max_gain_pct"] = out["max_gain_vs_best_esn"].map(stats.format_pct)
    return out


def plot_best_esn(best: pd.DataFrame, out_dir: Path) -> None:
    if best.empty:
        return
    plot_dir = out_dir / "plots"
    plot_dir.mkdir(parents=True, exist_ok=True)
    for old in plot_dir.glob("exp2_*_gain_vs_best_esn_ci.png"):
        old.unlink()
    for dataset_key, group in best.groupby("dataset_key"):
        group = group.sort_values("train_size")
        y = 100.0 * group["relative_gain"].to_numpy()
        lo = 100.0 * group["relative_ci95_low"].to_numpy()
        hi = 100.0 * group["relative_ci95_high"].to_numpy()
        yerr = np.vstack([y - lo, hi - y])
        fig, ax = plt.subplots(figsize=(7.2, 3.8))
        ax.axhline(0, color="#222222", linewidth=0.8)
        ax.errorbar(group["train_size"], y, yerr=yerr, marker="o", capsize=3, color="#b6423c")
        ax.set_title(f"Experiment 2: {dataset_key} QRC vs best ESN", loc="left", fontweight="bold")
        ax.set_xlabel("training samples")
        ax.set_ylabel("Full-symmetry QRC gain vs best ESN (%)")
        ax.grid(alpha=0.25)
        fig.tight_layout()
        fig.savefig(plot_dir / f"exp2_{dataset_key.lower()}_gain_vs_best_esn_ci.png", dpi=180)
        plt.close(fig)


def write_report(out_dir: Path, best: pd.DataFrame, summary: pd.DataFrame, args: argparse.Namespace) -> None:
    lines = [
        "# Experiment 2: full-symmetry QRC versus ESNs\n\n",
        "This experiment compares the full-symmetry QRC with ESN controls on the selected dataset/K settings. ",
        "All comparisons are paired by seed and train split. Positive gain means full-symmetry QRC has lower NRMSE than the ESN baseline.\n\n",
        "## Protocol\n\n",
        f"- Datasets: {', '.join(args.datasets)}\n",
        f"- Seeds: {args.n_seeds}\n",
        f"- Train sizes: {', '.join(map(str, args.train_sizes))}\n",
        f"- ESN profiles: {', '.join(args.profiles)}\n",
        f"- Additional all-untied QRC rows: {'yes' if args.include_untied_qrc else 'no'}\n",
        "- Noise condition: exact\n",
        "- Statistics: paired bootstrap 95% CI, standard error, Wilcoxon signed-rank p-value, Benjamini-Hochberg q-value, win-rate, paired Cohen dz.\n\n",
        "The paired ESN tables compare full-symmetry QRC against ESNs only. Optional all-untied QRC rows are kept in `exp2_trials.csv` as an unsymmetrized QRC control for plots.\n\n",
        "## Dataset summary\n\n",
    ]
    lines.append(summary.to_markdown(index=False) if len(summary) else "No completed rows.")
    lines.extend(
        [
            "\n\n## Best-ESN paired table\n\n",
            best.to_markdown(index=False) if len(best) else "No paired rows.",
            "\n\n## Files\n\n",
            "- `exp2_trials.csv`\n",
            "- `exp2_paired_vs_esn.csv`\n",
            "- `exp2_best_esn.csv`\n",
            "- `exp2_dataset_summary.csv`\n",
            "- `plots/`\n",
            "- `metadata.json`\n",
        ]
    )
    (out_dir / "README.md").write_text("".join(lines))


def build_outputs(out_dir: Path, args: argparse.Namespace) -> None:
    trials = pd.read_csv(out_dir / "exp2_trials.csv")
    paired = paired_vs_esn(trials)
    best = best_esn_summary(paired)
    summary = dataset_summary(best)
    paired.to_csv(out_dir / "exp2_paired_vs_esn.csv", index=False)
    best.to_csv(out_dir / "exp2_best_esn.csv", index=False)
    summary.to_csv(out_dir / "exp2_dataset_summary.csv", index=False)
    plot_best_esn(best, out_dir)
    write_report(out_dir, best, summary, args)


def run(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    trials_path = out_dir / "exp2_trials.csv"
    trials = pd.read_csv(trials_path) if trials_path.exists() else pd.DataFrame()
    if not trials.empty:
        trials = trials[trials["dataset_key"].isin(args.datasets)].copy()
        trials.to_csv(trials_path, index=False)
    train_sizes = [int(v) for v in args.train_sizes]
    for dataset_key in args.datasets:
        for seed in range(int(args.n_seeds)):
            skip = existing_keys(trials)
            qrc_models = [QRC_MODEL]
            if bool(args.include_untied_qrc):
                qrc_models.append(UNTIED_QRC_MODEL)
            need = [
                (dataset_key, seed, tr, model)
                for tr in train_sizes
                for model in qrc_models + [f"esn_{p}" for p in args.profiles]
                if (dataset_key, seed, tr, model) not in skip
            ]
            if not need:
                continue
            print(f"[exp2] {dataset_key} seed {seed + 1}/{args.n_seeds}", flush=True)
            rows = compute_dataset_seed_rows(
                dataset_key,
                seed,
                train_sizes,
                int(args.n_val),
                int(args.n_test),
                int(args.batch_size),
                args.profiles,
                str(args.grid),
                int(args.washout),
                int(args.seed_offset),
                bool(args.include_untied_qrc),
                skip,
            )
            if rows:
                trials = pd.concat([trials, pd.DataFrame(rows)], ignore_index=True)
                trials = trials.sort_values(["dataset_key", "seed", "train_size", "model"])
                trials.to_csv(trials_path, index=False)
    metadata = vars(args).copy()
    metadata["elapsed_sec"] = time.time() - t0
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    build_outputs(out_dir, args)
    print(f"[exp2] wrote {out_dir}", flush=True)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Cross-dataset low-data full-symmetry QRC vs ESN.")
    parser.add_argument("--out_dir", default=str(root / "exp2_low_data_qrc_vs_esn"))
    parser.add_argument("--datasets", nargs="+", default=DEFAULT_DATASETS, choices=sorted(cross.DATASETS.keys()))
    parser.add_argument("--n_seeds", type=int, default=20)
    parser.add_argument("--train_sizes", type=int, nargs="+", default=list(range(10, 101, 10)))
    parser.add_argument("--n_val", type=int, default=220)
    parser.add_argument("--n_test", type=int, default=420)
    parser.add_argument("--batch_size", type=int, default=180)
    parser.add_argument("--profiles", nargs="+", default=ESN_PROFILES, choices=ESN_PROFILES)
    parser.add_argument("--grid", choices=["quick", "full"], default="quick")
    parser.add_argument("--washout", type=int, default=0)
    parser.add_argument("--seed_offset", type=int, default=20260508)
    parser.add_argument("--include_untied_qrc", action="store_true")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    run(parse_args(argv))


if __name__ == "__main__":
    main()
