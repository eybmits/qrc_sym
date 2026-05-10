from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Dict, List, Sequence

import numpy as np
import pandas as pd

import cross_dataset_20seed_experiments as cross
import reviewer_strengthening_experiments as rev


MODEL_ORDER = [
    "local_untied_qrc",
    "readout_shared_sym_qrc",
    "ham_cyclic_onebody_qrc",
    "ham_cyclic_pairs_qrc",
    "ham_cyclic_rich_context_qrc",
    "global_random_rich_shared_qrc",
]

LADDER_MODELS = [
    "ham_cyclic_onebody_qrc",
    "ham_cyclic_pairs_qrc",
    "ham_cyclic_rich_context_qrc",
    "global_random_rich_shared_qrc",
]

DATASET_ORDER = [
    "Lorenz96_K6",
    "Lorenz96_K8",
    "Lorenz96_K10",
    "Lorenz96_K12",
    "CoupledMapLattice_K6",
    "Advection_K6",
    "Burgers_K6",
    "KuramotoSivashinsky_K8",
    "MackeyGlass_wrongCyclic_K8",
]


def format_pct(value: float) -> str:
    return f"{100.0 * value:+.2f}%"


def model_sort_key(model: str) -> int:
    return MODEL_ORDER.index(model) if model in MODEL_ORDER else len(MODEL_ORDER)


def existing_trials_path() -> Path:
    return (
        Path(__file__).resolve().parent
        / "results_cross_dataset_20seeds"
        / "cross_dataset_20seed_trials.csv"
    )


def filter_existing_trials(
    path: Path,
    dataset_keys: Sequence[str],
    n_seeds: int,
    train_sizes: Sequence[int],
    noise_conditions: Sequence[str],
) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path)
    df = df[
        df["dataset_key"].isin(dataset_keys)
        & df["model"].isin(MODEL_ORDER)
        & df["seed"].between(0, n_seeds - 1)
        & df["train_size"].isin(train_sizes)
        & df["noise_condition"].isin(noise_conditions)
    ].copy()
    return df


def append_prediction_rows(
    rows: List[Dict[str, object]],
    dataset_key: str,
    display_name: str,
    K: int,
    seed: int,
    train_size: int,
    condition: str,
    model_inputs: Sequence[tuple[str, np.ndarray, str, int, int, Dict[str, float]]],
    X: np.ndarray,
    Y: np.ndarray,
    tr: np.ndarray,
    val: np.ndarray,
    test: np.ndarray,
    alphas: np.ndarray,
) -> None:
    for model, F, mode, fixed_params, readout_params, resource in model_inputs:
        if mode == "untied":
            pred, alpha = rev.fit_untied_prediction(F, X, Y, tr, val, test, alphas)
        else:
            pred, alpha = rev.fit_shared_prediction(F, X, Y, tr, val, test, alphas)
        rows.append(
            {
                "dataset_key": dataset_key,
                "dataset": display_name,
                "K": K,
                "seed": seed,
                "train_size": train_size,
                "noise_condition": condition,
                "model": model,
                "nrmse": rev.base.nrmse(pred, Y[test]),
                "alpha": alpha,
                "feature_dim": F.shape[-1],
                "readout_params": readout_params,
                "fixed_random_params": fixed_params,
                "measurement_groups": resource["measurement_groups"] if model.startswith("ham_") else 0,
                "depth_native_rzz": resource["depth_native_rzz"] if model.startswith("ham_") else 0,
                "depth_cnot_decomposed": resource["depth_cnot_decomposed"] if model.startswith("ham_") else 0,
            }
        )


def compute_missing_trials(args: argparse.Namespace, existing: pd.DataFrame) -> pd.DataFrame:
    dataset_keys = args.datasets or list(cross.DATASETS.keys())
    train_sizes = [int(v) for v in args.train_sizes]
    noise_conditions = [str(v) for v in args.noise_conditions]
    n_val = int(args.n_val)
    n_test = int(args.n_test)
    n_seeds = int(args.n_seeds)
    need = max(train_sizes) + n_val + n_test
    rows: List[Dict[str, object]] = []

    existing_keys = set()
    if len(existing):
        for row in existing[["dataset_key", "seed", "train_size", "noise_condition", "model"]].itertuples(index=False):
            existing_keys.add((row.dataset_key, int(row.seed), int(row.train_size), row.noise_condition, row.model))

    for dataset_key in dataset_keys:
        display_name, K, maker = cross.DATASETS[dataset_key]
        print(f"[ho] {dataset_key} K={K}", flush=True)
        X_raw, Y_raw, _ = maker(need)
        X, Y, _ = cross.normalize_xy(X_raw[:need], Y_raw[:need], max(train_sizes))
        cfg_args = rev.make_base_args(K, train_sizes, n_val, n_test, int(args.batch_size))
        val = np.arange(max(train_sizes), max(train_sizes) + n_val)
        test = np.arange(max(train_sizes) + n_val, max(train_sizes) + n_val + n_test)
        alphas = np.logspace(cfg_args.alpha_min_exp, cfg_args.alpha_max_exp, cfg_args.n_alphas)
        patches = rev.base.make_local_patches(X, cfg_args.patch_offsets)

        resources = {
            "local": rev.resource_estimate(K, "rich_context"),
            "onebody": rev.resource_estimate(K, "onebody"),
            "pairs": rev.resource_estimate(K, "pairs"),
            "rich_context": rev.resource_estimate(K, "rich_context"),
        }

        for seed in range(n_seeds):
            needed_models = {
                model
                for model in MODEL_ORDER
                if any(
                    (dataset_key, seed, train_size, condition, model) not in existing_keys
                    for train_size in train_sizes
                    for condition in noise_conditions
                )
            }
            if not needed_models:
                continue
            print(f"[ho] {dataset_key} seed {seed + 1}/{n_seeds}", flush=True)

            exact_maps: Dict[str, tuple[np.ndarray, List[str], int, Dict[str, float]]] = {}
            if {"local_untied_qrc", "readout_shared_sym_qrc"} & needed_models:
                local_qfm = rev.base.LocalPatchQFM(patches.shape[-1], cfg_args.local_qubits, cfg_args.local_depth, seed=seed)
                F_local = local_qfm.transform(patches.reshape(-1, patches.shape[-1])).reshape(len(X), K, -1)
                exact_maps["local"] = (
                    F_local,
                    rev.local_group_labels(local_qfm),
                    rev.fixed_random_param_count(local_qfm),
                    resources["local"],
                )

            qfm_specs = [
                ("ham_cyclic_onebody_qrc", "onebody", "cyclic", seed + 1000),
                ("ham_cyclic_pairs_qrc", "pairs", "cyclic", seed + 2000),
                ("ham_cyclic_rich_context_qrc", "rich_context", "cyclic", seed + 3000),
                ("global_random_rich_shared_qrc", "rich_context", "random", seed + 4000),
            ]
            for model, obs_set, mode, q_seed in qfm_specs:
                if model not in needed_models:
                    continue
                qfm = rev.base.CyclicHamiltonianQFM(K, cfg_args.patch_offsets, cfg_args.ham_depth, seed=q_seed, mode=mode, obs_set=obs_set)
                exact_maps[model] = (
                    qfm.transform_site(X, batch_size=cfg_args.batch_size),
                    rev.feature_group_labels(qfm),
                    rev.fixed_random_param_count(qfm),
                    resources[obs_set],
                )

            for condition in noise_conditions:
                rng = np.random.default_rng(cfg_args.noise_seed_base + 100_000 * seed + 1_000 * K + rev.CONDITION_SEED_OFFSETS[condition])
                noisy_maps: Dict[str, tuple[np.ndarray, int, Dict[str, float]]] = {}
                for key, (F_exact, labels, fixed_params, resource) in exact_maps.items():
                    noisy_maps[key] = (rev.apply_noise(F_exact, labels, condition, rng, resource), fixed_params, resource)

                for train_size in train_sizes:
                    tr = np.arange(train_size)
                    model_inputs = []
                    if (
                        "local" in noisy_maps
                        and (dataset_key, seed, train_size, condition, "local_untied_qrc") not in existing_keys
                    ):
                        F, fixed, resource = noisy_maps["local"]
                        model_inputs.append(("local_untied_qrc", F, "untied", fixed, F.shape[-1] * K, resource))
                    if (
                        "local" in noisy_maps
                        and (dataset_key, seed, train_size, condition, "readout_shared_sym_qrc") not in existing_keys
                    ):
                        F, fixed, resource = noisy_maps["local"]
                        model_inputs.append(("readout_shared_sym_qrc", F, "shared", fixed, F.shape[-1], resource))
                    for model in LADDER_MODELS:
                        if model not in noisy_maps:
                            continue
                        if (dataset_key, seed, train_size, condition, model) in existing_keys:
                            continue
                        F, fixed, resource = noisy_maps[model]
                        model_inputs.append((model, F, "shared", fixed, F.shape[-1], resource))
                    append_prediction_rows(
                        rows,
                        dataset_key,
                        display_name,
                        K,
                        seed,
                        train_size,
                        condition,
                        model_inputs,
                        X,
                        Y,
                        tr,
                        val,
                        test,
                        alphas,
                    )

    return pd.DataFrame(rows)


def aggregate_model_gains(paired: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (dataset_key, dataset, K, model), group in paired.groupby(["dataset_key", "dataset", "K", "model"]):
        rows.append(
            {
                "dataset_key": dataset_key,
                "dataset": dataset,
                "K": int(K),
                "model": model,
                "settings": int(len(group)),
                "seeds": int(group["n_pairs"].max()),
                "mean_gain": float(group["mean_relative_gain"].mean()),
                "min_gain": float(group["mean_relative_gain"].min()),
                "max_gain": float(group["mean_relative_gain"].max()),
                "positive_settings": int(np.sum(group["mean_relative_gain"].to_numpy() > 0)),
                "ci_positive_settings": int(np.sum(group["ci95_low"].to_numpy() > 0)),
                "mean_win_rate": float(group["win_rate"].mean()),
            }
        )
    out = pd.DataFrame(rows)
    if not len(out):
        return out
    out["dataset_order"] = out["dataset_key"].map({k: i for i, k in enumerate(DATASET_ORDER)}).fillna(len(DATASET_ORDER))
    out["model_order"] = out["model"].map(model_sort_key)
    return out.sort_values(["dataset_order", "model_order"]).drop(columns=["dataset_order", "model_order"])


def make_ladder_summary(paired_shared: pd.DataFrame, paired_local: pd.DataFrame) -> pd.DataFrame:
    shared_agg = aggregate_model_gains(paired_shared)
    local_agg = aggregate_model_gains(paired_local)
    rows = []
    for dataset_key in DATASET_ORDER:
        shared_ds = shared_agg[shared_agg["dataset_key"] == dataset_key]
        local_ds = local_agg[local_agg["dataset_key"] == dataset_key]
        if shared_ds.empty:
            continue
        first = shared_ds.iloc[0]
        row: Dict[str, object] = {
            "dataset_key": dataset_key,
            "dataset": first["dataset"],
            "K": int(first["K"]),
            "seeds": int(first["seeds"]),
            "settings": int(first["settings"]),
        }
        for model, prefix in [
            ("readout_shared_sym_qrc", "readout_vs_local"),
            ("ham_cyclic_rich_context_qrc", "hamrich_vs_local"),
        ]:
            match = local_ds[local_ds["model"] == model]
            if len(match):
                row[f"{prefix}_mean"] = float(match.iloc[0]["mean_gain"])
                row[f"{prefix}_positive"] = int(match.iloc[0]["positive_settings"])
        for model, prefix in [
            ("ham_cyclic_onebody_qrc", "onebody_vs_shared"),
            ("ham_cyclic_pairs_qrc", "pairs_vs_shared"),
            ("ham_cyclic_rich_context_qrc", "hamrich_vs_shared"),
            ("global_random_rich_shared_qrc", "random_rich_vs_shared"),
        ]:
            match = shared_ds[shared_ds["model"] == model]
            if len(match):
                row[f"{prefix}_mean"] = float(match.iloc[0]["mean_gain"])
                row[f"{prefix}_positive"] = int(match.iloc[0]["positive_settings"])
                row[f"{prefix}_ci_positive"] = int(match.iloc[0]["ci_positive_settings"])
        rows.append(row)
    return pd.DataFrame(rows)


def make_ladder_wide(paired_shared: pd.DataFrame, paired_local: pd.DataFrame) -> pd.DataFrame:
    group_cols = ["dataset_key", "dataset", "K", "noise_condition", "train_size"]
    rows = []
    keys = paired_shared[group_cols].drop_duplicates()
    for _, key_row in keys.iterrows():
        mask_shared = np.ones(len(paired_shared), dtype=bool)
        mask_local = np.ones(len(paired_local), dtype=bool)
        row = {col: key_row[col] for col in group_cols}
        for col in group_cols:
            mask_shared &= paired_shared[col].to_numpy() == key_row[col]
            mask_local &= paired_local[col].to_numpy() == key_row[col]
        shared_group = paired_shared[mask_shared]
        local_group = paired_local[mask_local]
        row["seeds"] = int(shared_group["n_pairs"].max())
        for model, prefix in [
            ("readout_shared_sym_qrc", "readout_vs_local"),
            ("ham_cyclic_rich_context_qrc", "hamrich_vs_local"),
        ]:
            match = local_group[local_group["model"] == model]
            if len(match):
                row[prefix] = float(match.iloc[0]["mean_relative_gain"])
                row[f"{prefix}_ci95_low"] = float(match.iloc[0]["ci95_low"])
                row[f"{prefix}_ci95_high"] = float(match.iloc[0]["ci95_high"])
        for model, prefix in [
            ("ham_cyclic_onebody_qrc", "onebody_vs_shared"),
            ("ham_cyclic_pairs_qrc", "pairs_vs_shared"),
            ("ham_cyclic_rich_context_qrc", "hamrich_vs_shared"),
            ("global_random_rich_shared_qrc", "random_rich_vs_shared"),
        ]:
            match = shared_group[shared_group["model"] == model]
            if len(match):
                row[prefix] = float(match.iloc[0]["mean_relative_gain"])
                row[f"{prefix}_ci95_low"] = float(match.iloc[0]["ci95_low"])
                row[f"{prefix}_ci95_high"] = float(match.iloc[0]["ci95_high"])
        rows.append(row)
    out = pd.DataFrame(rows)
    if not len(out):
        return out
    out["dataset_order"] = out["dataset_key"].map({k: i for i, k in enumerate(DATASET_ORDER)}).fillna(len(DATASET_ORDER))
    return out.sort_values(["dataset_order", "train_size", "noise_condition"]).drop(columns="dataset_order")


def format_count(row: pd.Series, prefix: str) -> str:
    if f"{prefix}_mean" not in row or pd.isna(row[f"{prefix}_mean"]):
        return "n/a"
    return f"{format_pct(float(row[f'{prefix}_mean']))} ({int(row[f'{prefix}_positive'])}/{int(row['settings'])})"


def verdict(row: pd.Series) -> str:
    settings = int(row["settings"])
    rich = float(row.get("hamrich_vs_shared_mean", np.nan))
    pairs = float(row.get("pairs_vs_shared_mean", np.nan))
    one = float(row.get("onebody_vs_shared_mean", np.nan))
    local = float(row.get("hamrich_vs_local_mean", np.nan))
    random = float(row.get("random_rich_vs_shared_mean", np.nan))
    if "MackeyGlass" in row["dataset_key"]:
        return "wrong-symmetry control; judge against local baseline"
    if rich <= 0 and local > 0:
        return "readout/data-pooling effect; no extra HamRich gain"
    if rich > 0 and int(row.get("hamrich_vs_shared_positive", 0)) == settings and pairs > one:
        if random < rich:
            return "H/O ladder supports equivariant Hamiltonian-observable stack"
        return "H/O ladder positive, but random-rich control is competitive"
    if rich > 0:
        return "positive HamRich transfer, mechanism mixed"
    return "limitation"


def write_report(out_dir: Path, ladder: pd.DataFrame, detail: pd.DataFrame) -> None:
    lines = [
        "# Cross-task Hamiltonian/Observable ablation\n\n",
        "This table separates readout-level symmetry from the Hamiltonian/Observable ladder. ",
        "`HamRich vs Shared` is the cross-task proxy for the extra Hamiltonian+observable contribution beyond readout sharing. ",
        "The full factorial HxO interaction is established on Lorenz-96 K=6; this cross-task table tests how the ladder transfers.\n\n",
        "## Aggregate ladder\n\n",
        "| Dataset | K | Seeds | Shared vs Local | Ham one-body vs Shared | Ham pairs vs Shared | HamRich vs Shared | Random-rich vs Shared | HamRich vs Local | Verdict |\n",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|\n",
    ]
    for _, row in ladder.iterrows():
        lines.append(
            f"| {row['dataset']} | {int(row['K'])} | {int(row['seeds'])} | "
            f"{format_count(row, 'readout_vs_local')} | "
            f"{format_count(row, 'onebody_vs_shared')} | "
            f"{format_count(row, 'pairs_vs_shared')} | "
            f"{format_count(row, 'hamrich_vs_shared')} | "
            f"{format_count(row, 'random_rich_vs_shared')} | "
            f"{format_count(row, 'hamrich_vs_local')} | "
            f"{verdict(row)} |\n"
        )

    lines.extend(
        [
            "\n## Per-train/noise detail\n\n",
            "The CSV `cross_task_ho_ladder_detail.csv` contains one row per dataset, model, train size, and noise condition. ",
            "Positive gains mean the listed model improves over `readout_shared_sym_qrc`.\n\n",
        ]
    )

    if len(detail):
        preview = detail.head(30).copy()
        for col in ["mean_relative_gain", "ci95_low", "ci95_high", "win_rate"]:
            if col in preview:
                preview[col] = preview[col].map(lambda x: round(float(x), 5))
        lines.append(preview.to_markdown(index=False))
        lines.append("\n\n")

    lines.extend(
        [
            "## Files\n\n",
            "- `cross_task_ho_trials.csv`: model-level trials before aggregation.\n",
            "- `cross_task_ho_summary.csv`: model-level NRMSE summary.\n",
            "- `cross_task_ho_paired_vs_shared.csv`: paired gains against the readout-shared baseline.\n",
            "- `cross_task_ho_paired_vs_local.csv`: paired gains against the local-untied baseline.\n",
            "- `cross_task_ho_ladder_summary.csv`: aggregate mechanism table.\n",
            "- `cross_task_ho_ladder_detail.csv`: per-setting mechanism table.\n",
            "- `cross_task_ho_ladder_wide.csv`: per-setting mechanism table with one row per dataset/train/noise setting.\n",
        ]
    )
    (out_dir / "README_cross_task_ho_ablation.md").write_text("".join(lines))


def run(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    dataset_keys = args.datasets or list(cross.DATASETS.keys())
    train_sizes = [int(v) for v in args.train_sizes]
    noise_conditions = [str(v) for v in args.noise_conditions]

    base_trials = pd.DataFrame()
    if args.reuse_base_trials:
        base_trials = filter_existing_trials(
            Path(args.base_trials),
            dataset_keys,
            int(args.n_seeds),
            train_sizes,
            noise_conditions,
        )
        print(f"[ho] reused {len(base_trials)} existing rows from {args.base_trials}", flush=True)

    new_trials = compute_missing_trials(args, base_trials)
    trials = pd.concat([base_trials, new_trials], ignore_index=True)
    if trials.empty:
        raise RuntimeError("No trial rows were generated")

    trials["model_order"] = trials["model"].map(model_sort_key)
    trials = trials.sort_values(["dataset_key", "seed", "noise_condition", "train_size", "model_order"]).drop(columns="model_order")
    trials.to_csv(out_dir / "cross_task_ho_trials.csv", index=False)

    summary = rev.aggregate_trials(trials, ["dataset_key", "dataset", "K", "noise_condition", "train_size"])
    summary.to_csv(out_dir / "cross_task_ho_summary.csv", index=False)

    group_cols = ["dataset_key", "dataset", "K", "noise_condition", "train_size"]
    paired_shared = rev.paired_table(trials, "readout_shared_sym_qrc", group_cols)
    paired_local = rev.paired_table(trials, "local_untied_qrc", group_cols)
    paired_shared.to_csv(out_dir / "cross_task_ho_paired_vs_shared.csv", index=False)
    paired_local.to_csv(out_dir / "cross_task_ho_paired_vs_local.csv", index=False)

    detail = paired_shared[paired_shared["model"].isin(LADDER_MODELS)].copy()
    detail["dataset_order"] = detail["dataset_key"].map({k: i for i, k in enumerate(DATASET_ORDER)}).fillna(len(DATASET_ORDER))
    detail["model_order"] = detail["model"].map(model_sort_key)
    detail = detail.sort_values(["dataset_order", "train_size", "noise_condition", "model_order"]).drop(columns=["dataset_order", "model_order"])
    detail.to_csv(out_dir / "cross_task_ho_ladder_detail.csv", index=False)

    ladder = make_ladder_summary(paired_shared, paired_local)
    ladder.to_csv(out_dir / "cross_task_ho_ladder_summary.csv", index=False)
    wide = make_ladder_wide(paired_shared, paired_local)
    wide.to_csv(out_dir / "cross_task_ho_ladder_wide.csv", index=False)

    metadata = {
        "n_seeds": int(args.n_seeds),
        "train_sizes": train_sizes,
        "noise_conditions": noise_conditions,
        "n_val": int(args.n_val),
        "n_test": int(args.n_test),
        "datasets": dataset_keys,
        "reuse_base_trials": bool(args.reuse_base_trials),
        "base_trials": str(args.base_trials),
        "elapsed_sec": time.time() - t0,
    }
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    write_report(out_dir, ladder, detail)
    print(f"[ho] wrote results to {out_dir}", flush=True)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--out_dir",
        default=str(Path(__file__).resolve().parent / "results_cross_task_ho_ablation_20seeds"),
    )
    parser.add_argument("--datasets", nargs="+", choices=sorted(cross.DATASETS.keys()))
    parser.add_argument("--n_seeds", type=int, default=20)
    parser.add_argument("--train_sizes", type=int, nargs="+", default=[100, 200, 400])
    parser.add_argument("--n_val", type=int, default=220)
    parser.add_argument("--n_test", type=int, default=420)
    parser.add_argument("--batch_size", type=int, default=180)
    parser.add_argument("--noise_conditions", nargs="+", choices=rev.NOISE_CONDITIONS, default=rev.NOISE_CONDITIONS)
    parser.add_argument("--base_trials", default=str(existing_trials_path()))
    parser.add_argument("--reuse_base_trials", dest="reuse_base_trials", action="store_true", default=True)
    parser.add_argument("--no_reuse_base_trials", dest="reuse_base_trials", action="store_false")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    run(parse_args(argv))


if __name__ == "__main__":
    main()
