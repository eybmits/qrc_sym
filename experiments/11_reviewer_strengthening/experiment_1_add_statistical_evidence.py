from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import statistical_evidence as stats


DEFAULT_DIR = Path(__file__).resolve().parent / "experiment_1_cross_dataset_ehor_factorial"


def _config_sort_key(cfg: str) -> int:
    return int(str(cfg).zfill(4), 2)


def paired_table(trials: pd.DataFrame, by_train: bool) -> pd.DataFrame:
    trials = trials.copy()
    trials["config_id"] = trials["config_id"].astype(str).str.zfill(4)
    key_cols = ["dataset_key", "dataset", "K", "seed", "train_size", "noise_condition"]
    group_cols = ["dataset_key", "dataset", "K", "config_id", "configuration"]
    if by_train:
        group_cols.append("train_size")
    baseline = trials[trials["config_id"] == "0000"][key_cols + ["nrmse"]].rename(
        columns={"nrmse": "baseline_nrmse"}
    )
    rows = []
    for keys, group in trials.groupby(group_cols):
        key_dict = dict(zip(group_cols, keys if isinstance(keys, tuple) else (keys,)))
        if key_dict["config_id"] == "0000":
            continue
        model = group[key_cols + ["nrmse"]].rename(columns={"nrmse": "model_nrmse"})
        merged = baseline.merge(model, on=key_cols)
        if by_train:
            merged = merged[merged["train_size"] == int(key_dict["train_size"])]
        s = stats.paired_stats(
            merged["baseline_nrmse"].to_numpy(),
            merged["model_nrmse"].to_numpy(),
            seed=20260511 + _config_sort_key(str(key_dict["config_id"])) + 1000 * int(key_dict["K"]),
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
    out["config_order"] = out["config_id"].map(_config_sort_key)
    sort_cols = ["dataset_key", "config_order"] + (["train_size"] if by_train else [])
    return out.sort_values(sort_cols).drop(columns="config_order")


def compact_summary(stat_table: pd.DataFrame) -> pd.DataFrame:
    full = stat_table[stat_table["config_id"] == "1111"].copy()
    if full.empty:
        return full
    keep = [
        "dataset_key",
        "dataset",
        "K",
        "n_pairs",
        "model_mean_nrmse",
        "relative_gain",
        "relative_gain_se",
        "relative_ci95_low",
        "relative_ci95_high",
        "win_rate",
        "p_wilcoxon",
        "q_value",
        "cohen_dz",
        "robust_positive",
        "gain_pct",
        "ci95_pct",
    ]
    return full[keep].rename(columns={"model_mean_nrmse": "full_symmetry_nrmse"})


def plot_full_symmetry(summary: pd.DataFrame, out_path: Path) -> None:
    if summary.empty:
        return
    labels = [f"{r.dataset_key}" for r in summary.itertuples()]
    y = 100.0 * summary["relative_gain"].to_numpy()
    lo = 100.0 * summary["relative_ci95_low"].to_numpy()
    hi = 100.0 * summary["relative_ci95_high"].to_numpy()
    yerr = np.vstack([y - lo, hi - y])
    colors = np.where(summary["robust_positive"].to_numpy(), "#1b7f3a", "#3569a8")
    fig, ax = plt.subplots(figsize=(9.2, 4.4))
    ax.axhline(0, color="#222222", linewidth=0.8)
    ax.bar(range(len(labels)), y, color=colors, width=0.7)
    ax.errorbar(range(len(labels)), y, yerr=yerr, fmt="none", ecolor="#111111", elinewidth=0.9, capsize=3)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=35, ha="right")
    ax.set_ylabel("Full-symmetry gain vs 0000 baseline (%)")
    ax.set_title("Experiment 1: paired gain with bootstrap 95% CI", loc="left", fontweight="bold")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(out_path, dpi=180)
    plt.close(fig)


def run(out_dir: Path) -> None:
    trials = pd.read_csv(out_dir / "experiment_1_cross_dataset_ehor_factorial_trials.csv")
    stat = paired_table(trials, by_train=False)
    by_train = paired_table(trials, by_train=True)
    summary = compact_summary(stat)
    stat.to_csv(out_dir / "experiment_1_cross_dataset_ehor_factorial_statistical_tests.csv", index=False)
    by_train.to_csv(out_dir / "experiment_1_cross_dataset_ehor_factorial_by_train_statistical_tests.csv", index=False)
    summary.to_csv(out_dir / "experiment_1_cross_dataset_ehor_factorial_full_symmetry_stats.csv", index=False)
    plot_dir = out_dir / "plots_completed"
    plot_dir.mkdir(parents=True, exist_ok=True)
    plot_full_symmetry(summary, plot_dir / "experiment_1_full_symmetry_gain_ci.png")
    print(summary.to_string(index=False))


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Add paired statistical evidence tables to Experiment 1.")
    parser.add_argument("--out_dir", type=Path, default=DEFAULT_DIR)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    run(parse_args(argv).out_dir)


if __name__ == "__main__":
    main()
