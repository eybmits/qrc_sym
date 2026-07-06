from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd

import datasets as cross
import ehor_factorial_features as ehor
import qrc_experiment_utils as rev
import statistics_utils as stats


DEFAULT_DATASETS = ["Lorenz96_K8", "Advection_K8", "KuramotoSivashinsky_K8"]
FEATURE_DIM = 61
TRIALS_FILE = "exp1_trials.csv"


def config_id(e: int, h: int, o: int, r: int) -> str:
    return f"{int(e)}{int(h)}{int(o)}{int(r)}"


def active_label(e: int, h: int, o: int, r: int) -> str:
    active = [name for flag, name in [(e, "E"), (h, "H"), (o, "O"), (r, "R")] if int(flag)]
    return "+".join(active) if active else "none"


def pct(value: float) -> str:
    return f"{100.0 * float(value):+.1f}%"


def tex_pct(value: float) -> str:
    return f"{100.0 * float(value):+.1f}\\%"


def tex_escape(value: object) -> str:
    text = str(value)
    return (
        text.replace("\\", r"\textbackslash{}")
        .replace("&", r"\&")
        .replace("%", r"\%")
        .replace("_", r"\_")
        .replace("#", r"\#")
    )


def is_cyclic_shift(perm: np.ndarray) -> bool:
    delta = (perm - np.arange(len(perm))) % len(perm)
    return bool(np.all(delta == delta[0]))


def sample_noncyclic_derangement(rng: np.random.Generator, k: int) -> np.ndarray:
    for _ in range(10_000):
        perm = rng.permutation(k)
        if np.all(perm != np.arange(k)) and not is_cyclic_shift(perm):
            return perm.astype(int)
    raise RuntimeError(f"could not sample non-cyclic derangement for K={k}")


def make_scramble_plan(k: int, feature_dim: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(int(seed))
    plan = np.empty((feature_dim, k), dtype=int)
    plan[0] = np.arange(k, dtype=int)
    for d in range(1, feature_dim):
        plan[d] = sample_noncyclic_derangement(rng, k)
    return plan


def apply_scramble(features: np.ndarray, plan: np.ndarray) -> np.ndarray:
    out = features.copy()
    for d in range(1, features.shape[-1]):
        out[:, :, d] = features[:, plan[d], d]
    return out


def dataset_sort_key(dataset_key: str) -> int:
    try:
        return list(cross.PAPER_DIGITAL_DATASETS).index(dataset_key)
    except ValueError:
        return len(cross.PAPER_DIGITAL_DATASETS)


def config_sort_key(cfg: str) -> int:
    return int(str(cfg).zfill(4), 2)


def existing_trial_keys(trials: pd.DataFrame) -> set[tuple[str, int, int, str]]:
    if trials.empty:
        return set()
    cfg_col = "config_id" if "config_id" in trials.columns else "EHOR"
    return {
        (str(row.dataset_key), int(row.seed), int(row.train_size), str(getattr(row, cfg_col)).zfill(4))
        for row in trials[["dataset_key", "seed", "train_size", cfg_col]].itertuples(index=False)
    }


def write_checkpoint(path: Path, rows: List[Dict[str, object]]) -> None:
    if not rows:
        return
    new = pd.DataFrame(rows)
    existing = pd.read_csv(path) if path.exists() else pd.DataFrame()
    out = pd.concat([existing, new], ignore_index=True) if not existing.empty else new
    out["EHOR"] = out["EHOR"].astype(str).str.zfill(4)
    out["config_id"] = out["EHOR"]
    out = out.drop_duplicates(["dataset_key", "seed", "train_size", "config_id"], keep="last")
    out["dataset_order"] = out["dataset_key"].map(dataset_sort_key)
    out = out.sort_values(["dataset_order", "seed", "train_size", "config_id"]).drop(columns="dataset_order")
    out.to_csv(path, index=False)


def compute_trials(
    args: argparse.Namespace,
    skip_keys: set[tuple[str, int, int, str]] | None = None,
    checkpoint_path: Path | None = None,
) -> Tuple[pd.DataFrame, Dict[str, object]]:
    t0 = time.time()
    datasets = [str(v) for v in args.datasets]
    train_sizes = [int(v) for v in args.train_sizes]
    need = max(train_sizes) + int(args.n_val) + int(args.n_test)
    rows: List[Dict[str, object]] = []
    skip_keys = set() if skip_keys is None else set(skip_keys)
    plans: Dict[str, object] = {}
    metadata: Dict[str, object] = {
        "description": "Fixed-budget E/H/O/R audit with an orbit-complete 61-channel observable family. O toggles a non-cyclic scrambled assignment off versus the observable-orbit assignment on.",
        "datasets": datasets,
        "n_seeds": int(args.n_seeds),
        "train_sizes": train_sizes,
        "n_val": int(args.n_val),
        "n_test": int(args.n_test),
        "feature_dim": FEATURE_DIM,
        "feature_count_includes_bias": True,
        "observable_channels": "orbit-complete 61-channel family (bias + cyclic-shift orbits of local Pauli observables)",
        "o0_measurement": "non-cyclic scrambled assignment of the same 61 channels",
        "o1_measurement": "observable-orbit (cyclic-shift-complete) assignment",
        "scramble_seed": int(args.scramble_seed),
    }

    for dataset_key in datasets:
        display_name, k, maker = cross.DATASETS[dataset_key]
        print(f"[minimal-orbit] {dataset_key} K={k}", flush=True)
        X_raw, Y_raw, data_meta = maker(need)
        X, Y, norm = cross.normalize_xy(X_raw[:need], Y_raw[:need], max(train_sizes))
        cfg_args = rev.make_base_args(k, train_sizes, int(args.n_val), int(args.n_test), int(args.batch_size))
        val = np.arange(max(train_sizes), max(train_sizes) + cfg_args.n_val)
        test = np.arange(max(train_sizes) + cfg_args.n_val, max(train_sizes) + cfg_args.n_val + cfg_args.n_test)
        alphas = np.logspace(cfg_args.alpha_min_exp, cfg_args.alpha_max_exp, cfg_args.n_alphas)
        metadata[dataset_key] = {"display_name": display_name, "K": int(k), **data_meta, **norm}

        for seed in range(int(args.n_seeds)):
            needed = [
                (e, h, o, r, label)
                for e, h, o, r, label in ehor.FACTORIAL_ORDER
                if any((dataset_key, seed, int(train_size), config_id(e, h, o, r)) not in skip_keys for train_size in train_sizes)
            ]
            if not needed:
                continue
            print(f"[minimal-orbit] {dataset_key} seed {seed + 1}/{args.n_seeds}", flush=True)
            seed_rows_start = len(rows)
            feature_cache: Dict[Tuple[int, int], Tuple[np.ndarray, np.ndarray, int]] = {}
            for e, h in sorted({(e, h) for e, h, _o, _r, _label in needed}):
                qfm = ehor.DecoupledEHQFM(
                    k,
                    cfg_args.patch_offsets,
                    depth=cfg_args.ham_depth,
                    seed=seed + 10_000 * e + 1_000 * h,
                    encoding_tied=bool(e),
                    hamiltonian_tied=bool(h),
                    observable_orbits=True,
                )
                aligned = qfm.transform_site(X, batch_size=cfg_args.batch_size)
                if aligned.shape[-1] != FEATURE_DIM:
                    raise AssertionError(f"expected {FEATURE_DIM} features/site, got {aligned.shape[-1]}")
                plan_seed = int(args.scramble_seed) + 100_000 * seed + 10_000 * int(e) + 1_000 * int(h) + int(k)
                plan = make_scramble_plan(k, FEATURE_DIM, plan_seed)
                plans[f"{dataset_key}:seed{seed}:E{e}H{h}"] = plan.tolist()
                scrambled = apply_scramble(aligned, plan)
                feature_cache[(e, h)] = (aligned, scrambled, ehor.fixed_random_param_count(qfm))

            for e, h, o, r, label in needed:
                aligned, scrambled, fixed_params = feature_cache[(e, h)]
                features = aligned if o else scrambled
                readout_mode = "shared" if r else "untied"
                readout_params = FEATURE_DIM if r else FEATURE_DIM * k
                for train_size in train_sizes:
                    cfg = config_id(e, h, o, r)
                    if (dataset_key, seed, int(train_size), cfg) in skip_keys:
                        continue
                    tr = np.arange(int(train_size))
                    if r:
                        pred, alpha = rev.fit_shared_prediction(features, X, Y, tr, val, test, alphas)
                    else:
                        pred, alpha = rev.fit_untied_prediction(features, X, Y, tr, val, test, alphas)
                    rows.append(
                        {
                            "dataset_key": dataset_key,
                            "dataset": display_name,
                            "K": int(k),
                            "seed": int(seed),
                            "train_size": int(train_size),
                            "noise_condition": "exact",
                            "E": int(e),
                            "H": int(h),
                            "O": int(o),
                            "R": int(r),
                            "EHOR": cfg,
                            "config_id": cfg,
                            "configuration": label,
                            "measurement_assignment": "orbit" if o else "scrambled",
                            "readout_mode": readout_mode,
                            "nrmse": float(rev.base.nrmse(pred, Y[test])),
                            "alpha": float(alpha),
                            "feature_dim": FEATURE_DIM,
                            "readout_params": int(readout_params),
                            "fixed_random_params": int(fixed_params),
                        }
                    )
            if checkpoint_path is not None:
                write_checkpoint(checkpoint_path, rows[seed_rows_start:])
                skip_keys.update(
                    (str(row["dataset_key"]), int(row["seed"]), int(row["train_size"]), str(row["config_id"]).zfill(4))
                    for row in rows[seed_rows_start:]
                )

    metadata["elapsed_sec"] = time.time() - t0
    metadata["scramble_plans"] = plans
    return pd.DataFrame(rows), metadata


def build_dataset_table(trials: pd.DataFrame) -> pd.DataFrame:
    trials = trials.copy()
    trials["EHOR"] = trials["EHOR"].astype(str).str.zfill(4)
    trials["config_id"] = trials["EHOR"]
    key_cols = ["dataset_key", "dataset", "K", "E", "H", "O", "R", "EHOR", "configuration"]
    agg = (
        trials.groupby(key_cols)
        .agg(
            mean_nrmse=("nrmse", "mean"),
            std_nrmse=("nrmse", "std"),
            seeds=("seed", "nunique"),
            train_sizes=("train_size", "nunique"),
            feature_dim=("feature_dim", "mean"),
            readout_params=("readout_params", "mean"),
        )
        .reset_index()
    )
    rows = []
    order_map = {config_id(e, h, o, r): idx for idx, (e, h, o, r, _label) in enumerate(ehor.FACTORIAL_ORDER, start=1)}
    for dataset_key, group in agg.groupby("dataset_key"):
        baseline = float(group[group["EHOR"] == "0000"]["mean_nrmse"].iloc[0])
        ranks = group["mean_nrmse"].rank(method="average", ascending=True)
        rank_map = dict(zip(group["EHOR"], ranks))
        for _, row in group.iterrows():
            gain = (baseline - float(row["mean_nrmse"])) / max(abs(baseline), 1e-12)
            cfg = str(row["EHOR"]).zfill(4)
            rows.append(
                {
                    **row.to_dict(),
                    "#": order_map[cfg],
                    "gain_vs_baseline": np.nan if cfg == "0000" else float(gain),
                    "gain_vs_baseline_pct": "baseline" if cfg == "0000" else f"{100.0 * gain:+.2f}%",
                    "win_rate_vs_baseline": np.nan,
                    "rank": float(rank_map[cfg]),
                }
            )
    out = pd.DataFrame(rows)
    out["readout_params"] = out["readout_params"].round().astype(int)
    out["feature_dim"] = out["feature_dim"].round().astype(int)
    out["dataset_order"] = out["dataset_key"].map(dataset_sort_key)
    return out.sort_values(["dataset_order", "#"]).drop(columns="dataset_order")


def build_paired_statistics(trials: pd.DataFrame, by_train: bool = False) -> pd.DataFrame:
    trials = trials.copy()
    trials["config_id"] = trials["config_id"].astype(str).str.zfill(4)
    key_cols = ["dataset_key", "dataset", "K", "seed", "train_size", "noise_condition"]
    group_cols = ["dataset_key", "dataset", "K", "config_id", "configuration"]
    if by_train:
        group_cols.append("train_size")
    baseline = trials[trials["config_id"] == "0000"][key_cols + ["nrmse"]].rename(columns={"nrmse": "baseline_nrmse"})
    rows = []
    for keys, group in trials.groupby(group_cols):
        key_tuple = keys if isinstance(keys, tuple) else (keys,)
        key_dict = dict(zip(group_cols, key_tuple))
        if str(key_dict["config_id"]).zfill(4) == "0000":
            continue
        model = group[key_cols + ["nrmse"]].rename(columns={"nrmse": "model_nrmse"})
        merged = baseline.merge(model, on=key_cols)
        if by_train:
            merged = merged[merged["train_size"] == int(key_dict["train_size"])]
        if merged.empty:
            raise RuntimeError(f"missing paired rows for {key_dict}")
        s = stats.paired_stats(
            merged["baseline_nrmse"].to_numpy(),
            merged["model_nrmse"].to_numpy(),
            seed=20260624 + config_sort_key(str(key_dict["config_id"])) + 1000 * int(key_dict["K"]),
        )
        rows.append({**key_dict, **s})
    out = pd.DataFrame(rows)
    if not len(out):
        return out
    out = stats.add_q_values(out)
    out = stats.add_robust_flag(out)
    out["gain_pct"] = out["relative_gain"].map(stats.format_pct)
    out["ci95_pct"] = out.apply(
        lambda r: f"[{stats.format_pct(r.relative_ci95_low)}, {stats.format_pct(r.relative_ci95_high)}]",
        axis=1,
    )
    out["config_order"] = out["config_id"].map(config_sort_key)
    sort_cols = ["dataset_key", "config_order"] + (["train_size"] if by_train else [])
    return out.sort_values(sort_cols).drop(columns="config_order")


def build_summary_table(dataset_table: pd.DataFrame) -> pd.DataFrame:
    rows = []
    n_settings = int(dataset_table["dataset_key"].nunique())
    order = [(e, h, o, r) for e, h, o, r, _label in ehor.FACTORIAL_ORDER]
    for e, h, o, r in order:
        code = config_id(e, h, o, r)
        sub = dataset_table[dataset_table["EHOR"] == code]
        gains = sub["gain_vs_baseline"].astype(float)
        if code == "0000":
            mean_gain = np.nan
            mean_gain_text = "baseline"
            pos = "--"
        else:
            mean_gain = float(gains.mean())
            mean_gain_text = pct(mean_gain)
            pos = f"{int((gains > 0.0).sum())}/{n_settings}"
        rows.append(
            {
                "EHOR": code,
                "Active": active_label(e, h, o, r),
                "Measurement": "orbit" if o else "scrambled",
                "Feat./site": FEATURE_DIM,
                "Readout": "shared" if r else "site-wise",
                "Mean gain": mean_gain_text,
                "mean_gain": mean_gain,
                "Pos.": pos,
                "Rank": float(sub["rank"].mean()),
            }
        )
    return pd.DataFrame(rows)


def write_latex_table(
    summary: pd.DataFrame,
    out_path: Path,
    n_settings: int,
    n_seeds: int,
    train_sizes: Sequence[int],
) -> None:
    train_label = "/".join(str(int(v)) for v in train_sizes)
    lines = [
        "% Generated by experiments/paper_experiments/run_exp1_minimal_orbit_audit.py\n",
        "\\begin{table}[!t]\n",
        "\\centering\n",
        "\\caption{Fixed-budget minimal E/H/O/R audit "
        f"({n_settings} settings, train {train_label}, {n_seeds} paired seeds).}}\n",
        "\\label{tab:ehor-full-main}\n",
        "\\scriptsize\n",
        "\\setlength{\\tabcolsep}{2.0pt}\n",
        "\\begin{tabular}{lllccrcr}\n",
        "\\toprule\n",
        "EHOR & Active & Meas. & Feat./site & Readout & Mean gain & Pos. & Rank \\\\\n",
        "\\midrule\n",
    ]
    for _, row in summary.iterrows():
        mean_gain = "baseline" if row["EHOR"] == "0000" else tex_pct(float(row["mean_gain"]))
        lines.append(
            f"{row['EHOR']} & {tex_escape(row['Active'])} & {tex_escape(row['Measurement'])} & "
            f"{int(row['Feat./site'])} & {tex_escape(row['Readout'])} & {mean_gain} & "
            f"{tex_escape(row['Pos.'])} & {float(row['Rank']):.1f} \\\\\n"
        )
    lines.extend(
        [
            "\\bottomrule\n",
            "\\end{tabular}\n",
            "\\end{table}\n",
        ]
    )
    out_path.write_text("".join(lines))


def write_readme(out_dir: Path, metadata: Dict[str, object], summary: pd.DataFrame, dataset_table: pd.DataFrame) -> None:
    lines = [
        "# Minimal orbit EHOR audit\n\n",
        "This pilot keeps the measurement budget fixed at four features/site: bias plus local Z/X/Y channels. ",
        "The O switch is a clean measurement-assignment toggle: O=1 is orbit-consistent and O=0 is a non-cyclic scrambled assignment of the same channels.\n\n",
        "## Summary table\n\n",
        summary[["EHOR", "Active", "Measurement", "Feat./site", "Readout", "Mean gain", "Pos.", "Rank"]]
        .round(4)
        .to_markdown(index=False),
        "\n\n## Dataset-level table\n\n",
        dataset_table.round(6).to_markdown(index=False),
        "\n\n## Metadata\n\n",
        f"- datasets: {metadata['datasets']}\n",
        f"- seeds: {metadata['n_seeds']}\n",
        f"- train sizes: {metadata['train_sizes']}\n",
        f"- elapsed seconds: {metadata['elapsed_sec']:.1f}\n",
    ]
    (out_dir / "README.md").write_text("".join(lines))


def run(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    trials_path = out_dir / TRIALS_FILE
    existing = pd.read_csv(trials_path) if bool(args.resume) and trials_path.exists() else pd.DataFrame()
    if not existing.empty:
        existing["EHOR"] = existing["config_id"].astype(str).str.zfill(4) if "config_id" in existing.columns else existing["EHOR"].astype(str).str.zfill(4)
        existing["config_id"] = existing["EHOR"]
        existing = existing[
            existing["dataset_key"].isin([str(v) for v in args.datasets])
            & existing["seed"].between(0, int(args.n_seeds) - 1)
            & existing["train_size"].isin([int(v) for v in args.train_sizes])
        ].copy()
    _new_trials, metadata = compute_trials(args, existing_trial_keys(existing), checkpoint_path=trials_path)
    trials = pd.read_csv(trials_path) if trials_path.exists() else _new_trials
    if trials.empty:
        raise RuntimeError("No trials generated")
    trials["EHOR"] = trials["EHOR"].astype(str).str.zfill(4)
    trials["config_id"] = trials["EHOR"]
    trials["dataset_order"] = trials["dataset_key"].map(dataset_sort_key)
    trials = trials.sort_values(["dataset_order", "seed", "train_size", "config_id"]).drop(columns="dataset_order")
    dataset_table = build_dataset_table(trials)
    paired_stats = build_paired_statistics(trials, by_train=False)
    paired_by_train = build_paired_statistics(trials, by_train=True)
    summary = build_summary_table(dataset_table)
    trials.to_csv(out_dir / "exp1_trials.csv", index=False)
    dataset_table.to_csv(out_dir / "exp1_factorial_table.csv", index=False)
    paired_stats.to_csv(out_dir / "exp1_paired_statistics.csv", index=False)
    paired_by_train.to_csv(out_dir / "exp1_by_train_statistics.csv", index=False)
    trials.to_csv(out_dir / "minimal_orbit_trials.csv", index=False)
    dataset_table.to_csv(out_dir / "minimal_orbit_dataset_table.csv", index=False)
    summary.to_csv(out_dir / "minimal_orbit_ehor_summary.csv", index=False)
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    write_latex_table(
        summary,
        out_dir / "generated_minimal_orbit_ehor_summary.tex",
        n_settings=int(dataset_table["dataset_key"].nunique()),
        n_seeds=int(args.n_seeds),
        train_sizes=[int(v) for v in args.train_sizes],
    )
    write_readme(out_dir, metadata, summary, dataset_table)
    print(f"[minimal-orbit] wrote {out_dir}", flush=True)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Minimal four-channel orbit/scramble EHOR audit.")
    parser.add_argument("--out_dir", default=str(root / "exp1_minimal_orbit_audit"))
    parser.add_argument("--datasets", nargs="+", choices=sorted(cross.DATASETS.keys()), default=DEFAULT_DATASETS)
    parser.add_argument("--n_seeds", type=int, default=3)
    parser.add_argument("--train_sizes", type=int, nargs="+", default=[100])
    parser.add_argument("--n_val", type=int, default=80)
    parser.add_argument("--n_test", type=int, default=160)
    parser.add_argument("--batch_size", type=int, default=180)
    parser.add_argument("--scramble_seed", type=int, default=20260624)
    parser.add_argument("--resume", action="store_true", default=True)
    parser.add_argument("--no_resume", dest="resume", action="store_false")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    run(parse_args(argv))


if __name__ == "__main__":
    main()
