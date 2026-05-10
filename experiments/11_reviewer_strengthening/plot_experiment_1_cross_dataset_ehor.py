from __future__ import annotations

import argparse
import math
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import lorenz_k6_factorial_ehor_experiments as k6fac


DEFAULT_OUT_DIR = Path(__file__).resolve().parent / "experiment_1_cross_dataset_ehor_factorial"
DEFAULT_TRIALS = DEFAULT_OUT_DIR / "experiment_1_cross_dataset_ehor_factorial_trials.csv"


def config_id(E: int, H: int, O: int, R: int) -> str:
    return f"{int(E)}{int(H)}{int(O)}{int(R)}"


def slugify(value: str) -> str:
    value = value.lower().replace("–", "-").replace(" ", "_")
    value = re.sub(r"[^a-z0-9_]+", "_", value)
    return re.sub(r"_+", "_", value).strip("_")


def complete_dataset_keys(trials: pd.DataFrame, train_sizes: list[int], min_seeds: int) -> list[str]:
    configs = [config_id(E, H, O, R) for E, H, O, R, _ in k6fac.FACTORIAL_ORDER]
    keys: list[str] = []
    for dataset_key, group in trials.groupby("dataset_key", sort=False):
        counts = group.groupby(["config_id", "train_size"])["seed"].nunique()
        ok = True
        for cfg in configs:
            for train_size in train_sizes:
                if int(counts.get((cfg, train_size), 0)) < min_seeds:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            keys.append(str(dataset_key))
    return keys


def summarize_dataset(trials: pd.DataFrame) -> pd.DataFrame:
    key_cols = ["dataset_key", "dataset", "K", "seed", "train_size", "noise_condition"]
    baseline = trials[trials["config_id"] == "0000"][key_cols + ["nrmse"]].rename(
        columns={"nrmse": "baseline_nrmse"}
    )
    rows = []
    for idx, (E, H, O, R, label) in enumerate(k6fac.FACTORIAL_ORDER, start=1):
        cfg = config_id(E, H, O, R)
        group = trials[trials["config_id"] == cfg].copy()
        merged = baseline.merge(
            group[key_cols + ["nrmse"]].rename(columns={"nrmse": "model_nrmse"}), on=key_cols
        )
        rel = (merged["baseline_nrmse"] - merged["model_nrmse"]) / np.maximum(
            merged["baseline_nrmse"].abs(), 1e-12
        )
        rows.append(
            {
                "#": idx,
                "EHOR": cfg,
                "E": int(E),
                "H": int(H),
                "O": int(O),
                "R": int(R),
                "configuration": label,
                "mean_nrmse": float(group["nrmse"].mean()),
                "gain_vs_baseline": np.nan if cfg == "0000" else float(rel.mean()),
                "win_rate": np.nan if cfg == "0000" else float(np.mean(rel > 0)),
                "feature_dim": int(round(float(group["feature_dim"].mean()))),
                "readout_params": int(round(float(group["readout_params"].mean()))),
                "fixed_random_params": int(round(float(group["fixed_random_params"].mean()))),
                "seeds": int(group["seed"].nunique()),
                "train_sizes": ",".join(str(int(v)) for v in sorted(group["train_size"].unique())),
            }
        )
    return pd.DataFrame(rows)


def plot_table(summary: pd.DataFrame, title: str, out_path: Path) -> None:
    table = summary.copy()
    table["Mean NRMSE"] = table["mean_nrmse"].map(lambda v: f"{v:.4f}")
    table["Gain vs local"] = table["gain_vs_baseline"].map(
        lambda v: "baseline" if pd.isna(v) else f"{100.0 * v:+.2f}%"
    )
    table["Win"] = table["win_rate"].map(lambda v: "-" if pd.isna(v) else f"{100.0 * v:.0f}%")
    table["Features"] = table["feature_dim"].astype(int).astype(str)
    table["Readout"] = table["readout_params"].astype(int).astype(str)
    display = table[["#", "EHOR", "configuration", "Mean NRMSE", "Gain vs local", "Win", "Features", "Readout"]]

    height = max(5.5, 0.43 * len(display) + 1.7)
    fig, ax = plt.subplots(figsize=(13.5, height))
    ax.axis("off")
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold", pad=10)
    tbl = ax.table(
        cellText=display.values,
        colLabels=display.columns,
        cellLoc="left",
        colLoc="left",
        loc="upper left",
        bbox=[0, 0, 1, 0.94],
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8.2)
    for (row, col), cell in tbl.get_celld().items():
        cell.set_linewidth(0.25)
        if row == 0:
            cell.set_facecolor("#f0f2f4")
            cell.set_text_props(weight="bold")
        elif row % 2 == 0:
            cell.set_facecolor("#fbfbfb")
        if row > 0 and display.iloc[row - 1]["EHOR"] == "1111":
            cell.set_facecolor("#e6f4ea")
    fig.tight_layout()
    fig.savefig(out_path, dpi=220)
    plt.close(fig)


def plot_gain_bar(summary: pd.DataFrame, title: str, out_path: Path) -> None:
    data = summary.copy()
    data["gain_pct"] = data["gain_vs_baseline"].fillna(0.0) * 100.0
    colors = []
    for cfg, gain in zip(data["EHOR"], data["gain_pct"]):
        if cfg == "1111":
            colors.append("#1b7f3a")
        elif cfg == "0000":
            colors.append("#9aa0a6")
        elif gain >= 0:
            colors.append("#3569a8")
        else:
            colors.append("#b54434")
    fig, ax = plt.subplots(figsize=(13.5, 4.8))
    ax.bar(data["EHOR"], data["gain_pct"], color=colors, width=0.72)
    ax.axhline(0, color="#333333", linewidth=0.8)
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold")
    ax.set_ylabel("Paired gain vs local baseline (%)")
    ax.set_xlabel("EHOR configuration")
    ax.grid(axis="y", alpha=0.22, linewidth=0.7)
    ax.tick_params(axis="x", rotation=45)
    for i, value in enumerate(data["gain_pct"]):
        if abs(value) >= 1.0 or data.iloc[i]["EHOR"] == "1111":
            ax.text(i, value + (0.25 if value >= 0 else -0.35), f"{value:+.1f}", ha="center", va="bottom" if value >= 0 else "top", fontsize=7)
    fig.tight_layout()
    fig.savefig(out_path, dpi=220)
    plt.close(fig)


def plot_combined(summaries: dict[str, pd.DataFrame], titles: dict[str, str], out_path: Path) -> None:
    n = len(summaries)
    if n == 0:
        return
    cols = 2 if n > 1 else 1
    rows = math.ceil(n / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(14, 3.7 * rows), squeeze=False)
    for ax in axes.ravel():
        ax.axis("off")
    for ax, (dataset_key, summary) in zip(axes.ravel(), summaries.items()):
        data = summary.copy()
        data["gain_pct"] = data["gain_vs_baseline"].fillna(0.0) * 100.0
        colors = ["#1b7f3a" if cfg == "1111" else "#9aa0a6" if cfg == "0000" else "#3569a8" if gain >= 0 else "#b54434" for cfg, gain in zip(data["EHOR"], data["gain_pct"])]
        ax.axis("on")
        ax.bar(data["EHOR"], data["gain_pct"], color=colors, width=0.72)
        ax.axhline(0, color="#333333", linewidth=0.8)
        ax.set_title(titles[dataset_key], loc="left", fontsize=11, fontweight="bold")
        ax.set_ylabel("Gain vs local (%)")
        ax.grid(axis="y", alpha=0.22, linewidth=0.7)
        ax.tick_params(axis="x", rotation=60, labelsize=7)
    fig.suptitle("Experiment 1: full E/H/O/R symmetry-placement factorial", x=0.01, ha="left", fontsize=15, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    fig.savefig(out_path, dpi=220)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Plot Experiment 1 cross-dataset E/H/O/R factorial results.")
    parser.add_argument("--trials", type=Path, default=DEFAULT_TRIALS)
    parser.add_argument("--plot_dir", type=Path, default=DEFAULT_OUT_DIR / "plots_completed")
    parser.add_argument("--train_sizes", type=int, nargs="+", default=[100, 200, 400])
    parser.add_argument("--min_seeds", type=int, default=20)
    args = parser.parse_args()

    trials = pd.read_csv(args.trials)
    trials["config_id"] = trials["config_id"].astype(str).str.zfill(4)
    trials = trials[trials["noise_condition"] == "exact"].copy()
    completed = complete_dataset_keys(trials, args.train_sizes, args.min_seeds)
    args.plot_dir.mkdir(parents=True, exist_ok=True)

    summaries: dict[str, pd.DataFrame] = {}
    titles: dict[str, str] = {}
    summary_rows = []
    for dataset_key in completed:
        group = trials[trials["dataset_key"] == dataset_key].copy()
        dataset = str(group["dataset"].iloc[0])
        K = int(group["K"].iloc[0])
        title = f"{dataset} K={K} ({args.min_seeds} seeds; train={','.join(map(str, args.train_sizes))})"
        summary = summarize_dataset(group)
        summaries[dataset_key] = summary
        titles[dataset_key] = title
        base_name = f"experiment_1_{slugify(dataset_key)}_ehor"
        plot_table(summary, title, args.plot_dir / f"{base_name}_table.png")
        plot_gain_bar(summary, title, args.plot_dir / f"{base_name}_gain_barplot.png")
        full = summary[summary["EHOR"] == "1111"].iloc[0]
        summary_rows.append(
            {
                "dataset_key": dataset_key,
                "dataset": dataset,
                "K": K,
                "seeds": int(full["seeds"]),
                "train_sizes": full["train_sizes"],
                "full_symmetry_mean_nrmse": float(full["mean_nrmse"]),
                "full_symmetry_gain_vs_local": float(full["gain_vs_baseline"]),
                "full_symmetry_gain_vs_local_pct": f"{100.0 * float(full['gain_vs_baseline']):+.2f}%",
            }
        )

    pd.DataFrame(summary_rows).to_csv(args.plot_dir / "experiment_1_completed_plot_summary.csv", index=False)
    plot_combined(summaries, titles, args.plot_dir / "experiment_1_completed_ehor_gain_barplots.png")
    print(f"completed_datasets={len(completed)}")
    for key in completed:
        print(key)
    print(f"plot_dir={args.plot_dir}")


if __name__ == "__main__":
    main()
