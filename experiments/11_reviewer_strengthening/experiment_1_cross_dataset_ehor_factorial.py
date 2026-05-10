from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd

import cross_dataset_20seed_experiments as cross
import lorenz_k6_factorial_ehor_experiments as k6fac
import reviewer_strengthening_experiments as rev


DEFAULT_DATASETS = [
    "Lorenz96_K6",
    "Lorenz96_K8",
    "Lorenz96_K10",
    "Lorenz96_K12",
    "CoupledMapLattice_K6",
    "Advection_K6",
    "KuramotoSivashinsky_K8",
]

TRIALS_FILE = "experiment_1_cross_dataset_ehor_factorial_trials.csv"


def config_id(E: int, H: int, O: int, R: int) -> str:
    return f"{int(E)}{int(H)}{int(O)}{int(R)}"


def dataset_sort_key(dataset_key: str) -> int:
    try:
        return DEFAULT_DATASETS.index(dataset_key)
    except ValueError:
        return len(DEFAULT_DATASETS)


def existing_trial_keys(trials: pd.DataFrame) -> set[tuple[str, int, int, str, str]]:
    if trials.empty:
        return set()
    return {
        (
            str(row.dataset_key),
            int(row.seed),
            int(row.train_size),
            str(row.noise_condition),
            str(row.config_id).zfill(4),
        )
        for row in trials[["dataset_key", "seed", "train_size", "noise_condition", "config_id"]].itertuples(index=False)
    }


def load_seed_rows_from_k6(
    path: Path,
    train_sizes: Sequence[int],
    n_seeds: int,
) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path)
    return df[
        (df["dataset_key"] == "Lorenz96_K6")
        & (df["seed"].between(0, int(n_seeds) - 1))
        & (df["train_size"].isin([int(v) for v in train_sizes]))
        & (df["noise_condition"] == "exact")
    ].copy()


def compute_dataset_rows(
    dataset_key: str,
    n_seeds: int,
    train_sizes: Sequence[int],
    n_val: int,
    n_test: int,
    batch_size: int,
    skip_keys: set[tuple[str, int, int, str, str]],
) -> List[Dict[str, object]]:
    display_name, K, maker = cross.DATASETS[dataset_key]
    need = max(train_sizes) + int(n_val) + int(n_test)
    X_raw, Y_raw, _ = maker(need)
    X, Y, _ = cross.normalize_xy(X_raw[:need], Y_raw[:need], max(train_sizes))
    cfg_args = rev.make_base_args(K, train_sizes, int(n_val), int(n_test), int(batch_size))
    val = np.arange(max(train_sizes), max(train_sizes) + cfg_args.n_val)
    test = np.arange(max(train_sizes) + cfg_args.n_val, max(train_sizes) + cfg_args.n_val + cfg_args.n_test)
    alphas = np.logspace(cfg_args.alpha_min_exp, cfg_args.alpha_max_exp, cfg_args.n_alphas)
    rows: List[Dict[str, object]] = []

    for seed in range(int(n_seeds)):
        needed = [
            (E, H, O, R, label)
            for E, H, O, R, label in k6fac.FACTORIAL_ORDER
            if any(
                (dataset_key, seed, int(train_size), "exact", config_id(E, H, O, R)) not in skip_keys
                for train_size in train_sizes
            )
        ]
        if not needed:
            continue
        print(f"[cross-factorial] {dataset_key} seed {seed + 1}/{n_seeds}", flush=True)

        feature_cache: Dict[Tuple[int, int, int], Tuple[np.ndarray, int, int]] = {}
        for E, H, O in sorted({(E, H, O) for E, H, O, _, _ in needed}):
            qfm = k6fac.DecoupledEHQFM(
                K,
                cfg_args.patch_offsets,
                depth=cfg_args.ham_depth,
                seed=seed + 10_000 * E + 1_000 * H + 100 * O,
                encoding_tied=bool(E),
                hamiltonian_tied=bool(H),
                observable_orbits=bool(O),
            )
            F = qfm.transform_site(X, batch_size=cfg_args.batch_size)
            feature_cache[(E, H, O)] = (F, int(F.shape[-1]), k6fac.fixed_random_param_count(qfm))

        for E, H, O, R, label in needed:
            F, feature_dim, fixed_params = feature_cache[(E, H, O)]
            readout_mode = "shared" if R else "untied"
            readout_params = feature_dim if R else feature_dim * K
            for train_size in train_sizes:
                key = (dataset_key, seed, int(train_size), "exact", config_id(E, H, O, R))
                if key in skip_keys:
                    continue
                tr = np.arange(int(train_size))
                if R:
                    pred, alpha = rev.fit_shared_prediction(F, X, Y, tr, val, test, alphas)
                else:
                    pred, alpha = rev.fit_untied_prediction(F, X, Y, tr, val, test, alphas)
                rows.append(
                    {
                        "dataset_key": dataset_key,
                        "dataset": display_name,
                        "K": int(K),
                        "seed": int(seed),
                        "train_size": int(train_size),
                        "noise_condition": "exact",
                        "E": int(E),
                        "H": int(H),
                        "O": int(O),
                        "R": int(R),
                        "config_id": config_id(E, H, O, R),
                        "configuration": label,
                        "readout_mode": readout_mode,
                        "nrmse": float(rev.base.nrmse(pred, Y[test])),
                        "alpha": float(alpha),
                        "feature_dim": int(feature_dim),
                        "readout_params": int(readout_params),
                        "fixed_random_params": int(fixed_params),
                    }
                )
    return rows


def paired_gain_table(trials: pd.DataFrame) -> pd.DataFrame:
    key_cols = ["dataset_key", "dataset", "K", "seed", "train_size", "noise_condition"]
    base = trials[trials["config_id"].astype(str).str.zfill(4) == "0000"][key_cols + ["nrmse"]].rename(
        columns={"nrmse": "baseline_nrmse"}
    )
    rows = []
    for (dataset_key, dataset, K, cfg), group in trials.groupby(["dataset_key", "dataset", "K", "config_id"]):
        model = group[key_cols + ["nrmse"]].rename(columns={"nrmse": "model_nrmse"})
        merged = base.merge(model, on=key_cols)
        rel = (merged["baseline_nrmse"] - merged["model_nrmse"]) / np.maximum(
            merged["baseline_nrmse"].abs(), 1e-12
        )
        rows.append(
            {
                "dataset_key": dataset_key,
                "dataset": dataset,
                "K": int(K),
                "config_id": str(cfg).zfill(4),
                "mean_baseline_nrmse": float(merged["baseline_nrmse"].mean()),
                "mean_model_nrmse": float(merged["model_nrmse"].mean()),
                "gain_vs_baseline": float(rel.mean()),
                "win_rate_vs_baseline": float(np.mean(rel > 0)),
                "paired_rows": int(len(merged)),
                "seeds": int(merged["seed"].nunique()),
                "train_sizes": int(merged["train_size"].nunique()),
            }
        )
    return pd.DataFrame(rows)


def build_tables(trials: pd.DataFrame, out_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    trials = trials.copy()
    trials["config_id"] = trials["config_id"].astype(str).str.zfill(4)
    paired = paired_gain_table(trials)
    paired.to_csv(out_dir / "experiment_1_cross_dataset_ehor_factorial_paired_vs_baseline.csv", index=False)

    agg = (
        trials.groupby(["dataset_key", "dataset", "K", "config_id"])
        .agg(
            mean_nrmse=("nrmse", "mean"),
            std_nrmse=("nrmse", "std"),
            seeds=("seed", "nunique"),
            train_sizes=("train_size", "nunique"),
            feature_dim=("feature_dim", "mean"),
            readout_params=("readout_params", "mean"),
            fixed_random_params=("fixed_random_params", "mean"),
        )
        .reset_index()
    )
    rows = []
    for dataset_key in sorted(agg["dataset_key"].unique(), key=dataset_sort_key):
        for idx, (E, H, O, R, label) in enumerate(k6fac.FACTORIAL_ORDER, start=1):
            cfg = config_id(E, H, O, R)
            a = agg[(agg["dataset_key"] == dataset_key) & (agg["config_id"] == cfg)].iloc[0]
            p = paired[(paired["dataset_key"] == dataset_key) & (paired["config_id"] == cfg)].iloc[0]
            gain = float(p["gain_vs_baseline"])
            rows.append(
                {
                    "dataset_key": dataset_key,
                    "dataset": a["dataset"],
                    "K": int(a["K"]),
                    "#": idx,
                    "E": E,
                    "H": H,
                    "O": O,
                    "R": R,
                    "EHOR": cfg,
                    "configuration": label,
                    "mean_nrmse": float(a["mean_nrmse"]),
                    "std_nrmse": float(a["std_nrmse"]),
                    "gain_vs_baseline": np.nan if cfg == "0000" else gain,
                    "gain_vs_baseline_pct": "baseline" if cfg == "0000" else f"{100.0 * gain:+.2f}%",
                    "win_rate_vs_baseline": np.nan if cfg == "0000" else float(p["win_rate_vs_baseline"]),
                    "feature_dim": int(round(float(a["feature_dim"]))),
                    "readout_params": int(round(float(a["readout_params"]))),
                    "fixed_random_params": int(round(float(a["fixed_random_params"]))),
                    "seeds": int(a["seeds"]),
                    "train_sizes": int(a["train_sizes"]),
                }
            )
    main = pd.DataFrame(rows)
    main.to_csv(out_dir / "experiment_1_cross_dataset_ehor_factorial_main_table.csv", index=False)

    by_rows = []
    for (dataset_key, dataset, K, train_size), group in trials.groupby(["dataset_key", "dataset", "K", "train_size"]):
        paired_group = paired_gain_table(group)
        agg_group = (
            group.groupby("config_id")
            .agg(mean_nrmse=("nrmse", "mean"), seeds=("seed", "nunique"))
            .reset_index()
        )
        for idx, (E, H, O, R, label) in enumerate(k6fac.FACTORIAL_ORDER, start=1):
            cfg = config_id(E, H, O, R)
            a = agg_group[agg_group["config_id"] == cfg].iloc[0]
            p = paired_group[paired_group["config_id"] == cfg].iloc[0]
            gain = float(p["gain_vs_baseline"])
            by_rows.append(
                {
                    "dataset_key": dataset_key,
                    "dataset": dataset,
                    "K": int(K),
                    "train_size": int(train_size),
                    "#": idx,
                    "E": E,
                    "H": H,
                    "O": O,
                    "R": R,
                    "EHOR": cfg,
                    "configuration": label,
                    "mean_nrmse": float(a["mean_nrmse"]),
                    "gain_vs_baseline": np.nan if cfg == "0000" else gain,
                    "gain_vs_baseline_pct": "baseline" if cfg == "0000" else f"{100.0 * gain:+.2f}%",
                    "win_rate_vs_baseline": np.nan if cfg == "0000" else float(p["win_rate_vs_baseline"]),
                    "seeds": int(a["seeds"]),
                }
            )
    by_train = pd.DataFrame(by_rows)
    by_train["dataset_order"] = by_train["dataset_key"].map(dataset_sort_key)
    by_train = by_train.sort_values(["dataset_order", "train_size", "#"]).drop(columns="dataset_order")
    by_train.to_csv(out_dir / "experiment_1_cross_dataset_ehor_factorial_by_train.csv", index=False)

    # Compact paper table: one row per dataset, with the most important 16-cell readouts.
    compact_rows = []
    for dataset_key, group in main.groupby("dataset_key", sort=False):
        def cfg_gain(cfg: str) -> float:
            value = group[group["EHOR"] == cfg]["gain_vs_baseline"].iloc[0]
            return float(value) if not pd.isna(value) else np.nan

        best = group[group["EHOR"] != "0000"].sort_values("mean_nrmse").iloc[0]
        full = group[group["EHOR"] == "1111"].iloc[0]
        obs = group[group["EHOR"] == "0010"].iloc[0]
        ho = group[group["EHOR"] == "0110"].iloc[0]
        compact_rows.append(
            {
                "dataset_key": dataset_key,
                "dataset": full["dataset"],
                "K": int(full["K"]),
                "seeds": int(full["seeds"]),
                "train_splits": "100/200/400",
                "baseline_nrmse": float(group[group["EHOR"] == "0000"]["mean_nrmse"].iloc[0]),
                "observable_only_gain": cfg_gain("0010"),
                "H_plus_O_gain": cfg_gain("0110"),
                "full_symmetry_nrmse": float(full["mean_nrmse"]),
                "full_symmetry_gain": cfg_gain("1111"),
                "best_EHOR": best["EHOR"],
                "best_configuration": best["configuration"],
                "best_nrmse": float(best["mean_nrmse"]),
                "best_gain": cfg_gain(str(best["EHOR"])),
            }
        )
    compact = pd.DataFrame(compact_rows)
    compact.to_csv(out_dir / "experiment_1_cross_dataset_ehor_factorial_compact_summary.csv", index=False)
    return main, by_train, compact


def formatted_copy(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in out.columns:
        if "nrmse" in col.lower():
            out[col] = out[col].map(lambda x: f"{float(x):.4f}" if not pd.isna(x) else "")
        elif col.endswith("_gain") or col == "gain_vs_baseline":
            out[col] = out[col].map(lambda x: f"{100.0 * float(x):+.2f}%" if not pd.isna(x) else "baseline")
        elif col == "win_rate_vs_baseline":
            out[col] = out[col].map(lambda x: "-" if pd.isna(x) else f"{100.0 * float(x):.0f}%")
    return out


def write_report(out_dir: Path, main: pd.DataFrame, by_train: pd.DataFrame, compact: pd.DataFrame, metadata: dict) -> None:
    main_fmt = formatted_copy(main)
    compact_fmt = formatted_copy(compact)
    by_train_fmt = formatted_copy(by_train)
    main_fmt.to_csv(out_dir / "experiment_1_cross_dataset_ehor_factorial_main_table_formatted.csv", index=False)
    compact_fmt.to_csv(out_dir / "experiment_1_cross_dataset_ehor_factorial_compact_summary_formatted.csv", index=False)
    by_train_fmt.to_csv(out_dir / "experiment_1_cross_dataset_ehor_factorial_by_train_formatted.csv", index=False)

    lines = [
        "# Experiment 1C: Cross-dataset full E/H/O/R factorial\n\n",
        "This is the full 16-cell symmetry-placement ablation across the Experiment-1 datasets. ",
        "Each dataset uses the same four binary factors: `E` shared/cyclic encoding weights, ",
        "`H` cyclic Hamiltonian couplings, `O` rich Pauli-observable orbits, and `R` shared cyclic readout. ",
        "The `0000` baseline is fully untied.\n\n",
        "## Protocol\n\n",
        f"- Datasets: {', '.join(metadata['datasets'])}.\n",
        f"- Seeds: {metadata['n_seeds']} paired seeds.\n",
        f"- Train sizes: {', '.join(map(str, metadata['train_sizes']))}.\n",
        "- Noise condition: exact.\n",
        "- Positive gains mean lower NRMSE than the `0000` all-untied baseline for the same dataset.\n\n",
        "## Compact Summary\n\n",
        compact_fmt[
            [
                "dataset",
                "K",
                "seeds",
                "observable_only_gain",
                "H_plus_O_gain",
                "full_symmetry_gain",
                "best_EHOR",
                "best_configuration",
                "best_gain",
            ]
        ].to_markdown(index=False),
        "\n\n## Full 16-Cell Table\n\n",
        main_fmt[
            [
                "dataset",
                "K",
                "#",
                "EHOR",
                "configuration",
                "mean_nrmse",
                "gain_vs_baseline_pct",
                "win_rate_vs_baseline",
                "feature_dim",
                "readout_params",
            ]
        ].to_markdown(index=False),
        "\n\n## Files\n\n",
        "- `experiment_1_cross_dataset_ehor_factorial_trials.csv`\n",
        "- `experiment_1_cross_dataset_ehor_factorial_main_table.csv`\n",
        "- `experiment_1_cross_dataset_ehor_factorial_main_table_formatted.csv`\n",
        "- `experiment_1_cross_dataset_ehor_factorial_by_train.csv`\n",
        "- `experiment_1_cross_dataset_ehor_factorial_by_train_formatted.csv`\n",
        "- `experiment_1_cross_dataset_ehor_factorial_compact_summary.csv`\n",
        "- `experiment_1_cross_dataset_ehor_factorial_compact_summary_formatted.csv`\n",
        "- `experiment_1_cross_dataset_ehor_factorial_paired_vs_baseline.csv`\n",
        "- `metadata.json`\n",
    ]
    (out_dir / "README.md").write_text("".join(lines))


def run(args: argparse.Namespace) -> None:
    t0 = time.time()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    train_sizes = [int(v) for v in args.train_sizes]
    datasets = [str(v) for v in args.datasets]
    trials_path = out_dir / TRIALS_FILE

    all_trials = pd.read_csv(trials_path) if trials_path.exists() else pd.DataFrame()
    if args.reuse_lorenz_k6 and "Lorenz96_K6" in datasets and all_trials.empty:
        k6_rows = load_seed_rows_from_k6(Path(args.lorenz_k6_trials), train_sizes, int(args.n_seeds))
        if len(k6_rows):
            print(f"[cross-factorial] reused {len(k6_rows)} Lorenz96_K6 rows from {args.lorenz_k6_trials}", flush=True)
            all_trials = k6_rows
            all_trials.to_csv(trials_path, index=False)

    for dataset_key in datasets:
        if dataset_key not in cross.DATASETS:
            raise KeyError(f"Unknown dataset key: {dataset_key}")
        if dataset_key == "Lorenz96_K6" and args.reuse_lorenz_k6:
            have = all_trials[
                (all_trials.get("dataset_key", pd.Series(dtype=str)) == "Lorenz96_K6")
                & (all_trials.get("seed", pd.Series(dtype=int)).between(0, int(args.n_seeds) - 1))
            ]
            if len(have) >= int(args.n_seeds) * len(train_sizes) * len(k6fac.FACTORIAL_ORDER):
                print("[cross-factorial] Lorenz96_K6 complete from reused rows", flush=True)
                continue
        print(f"[cross-factorial] dataset {dataset_key}", flush=True)
        skip = existing_trial_keys(all_trials)
        rows = compute_dataset_rows(
            dataset_key=dataset_key,
            n_seeds=int(args.n_seeds),
            train_sizes=train_sizes,
            n_val=int(args.n_val),
            n_test=int(args.n_test),
            batch_size=int(args.batch_size),
            skip_keys=skip,
        )
        if rows:
            all_trials = pd.concat([all_trials, pd.DataFrame(rows)], ignore_index=True)
            all_trials["config_id"] = all_trials["config_id"].astype(str).str.zfill(4)
            all_trials["dataset_order"] = all_trials["dataset_key"].map(dataset_sort_key)
            all_trials = all_trials.sort_values(
                ["dataset_order", "seed", "train_size", "config_id"]
            ).drop(columns="dataset_order")
            all_trials.to_csv(trials_path, index=False)

    if all_trials.empty:
        raise RuntimeError("No trials generated")

    main, by_train, compact = build_tables(all_trials, out_dir)
    metadata = {
        "datasets": datasets,
        "n_seeds": int(args.n_seeds),
        "train_sizes": train_sizes,
        "n_val": int(args.n_val),
        "n_test": int(args.n_test),
        "batch_size": int(args.batch_size),
        "reuse_lorenz_k6": bool(args.reuse_lorenz_k6),
        "lorenz_k6_trials": str(args.lorenz_k6_trials),
        "elapsed_sec": time.time() - t0,
    }
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    write_report(out_dir, main, by_train, compact, metadata)
    print(f"[cross-factorial] wrote results to {out_dir}", flush=True)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    root = Path(__file__).resolve().parent
    parser.add_argument(
        "--out_dir",
        default=str(root / "experiment_1_cross_dataset_ehor_factorial"),
    )
    parser.add_argument("--datasets", nargs="+", choices=sorted(cross.DATASETS.keys()), default=DEFAULT_DATASETS)
    parser.add_argument("--n_seeds", type=int, default=20)
    parser.add_argument("--train_sizes", type=int, nargs="+", default=[100, 200, 400])
    parser.add_argument("--n_val", type=int, default=220)
    parser.add_argument("--n_test", type=int, default=420)
    parser.add_argument("--batch_size", type=int, default=180)
    parser.add_argument(
        "--lorenz_k6_trials",
        default=str(root / "experiment_1_cross_dataset_ehor_factorial" / TRIALS_FILE),
    )
    parser.add_argument("--reuse_lorenz_k6", action="store_true", default=True)
    parser.add_argument("--no_reuse_lorenz_k6", dest="reuse_lorenz_k6", action="store_false")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    run(parse_args(argv))


if __name__ == "__main__":
    main()
