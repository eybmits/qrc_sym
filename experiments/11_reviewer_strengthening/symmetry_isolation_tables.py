from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd

import reviewer_strengthening_experiments as rev


GROUP_COLS = ["dataset_key", "dataset", "K", "noise_condition", "train_size"]
NOISE_ORDER = ["exact", "gaussian64", "gate_nominal"]
DATASET_ORDER = [
    "Lorenz96_K6",
    "Lorenz96_K8",
    "CoupledMapLattice_K6",
    "Advection_K6",
    "Burgers_K6",
    "KuramotoSivashinsky_K8",
    "MackeyGlass_wrongCyclic_K8",
]


def format_pct(value: float) -> str:
    return f"{100.0 * value:+.2f}%"


def sort_key(df: pd.DataFrame) -> pd.Series:
    order = {name: i for i, name in enumerate(DATASET_ORDER)}
    return df["dataset_key"].map(order).fillna(len(order)).astype(int)


def extract_comparison(
    table: pd.DataFrame,
    model: str,
    prefix: str,
) -> pd.DataFrame:
    cols = GROUP_COLS + [
        "mean_relative_gain",
        "ci95_low",
        "ci95_high",
        "win_rate",
        "n_pairs",
        "p_wilcoxon",
        "p_holm",
    ]
    out = table[table["model"] == model][cols].copy()
    return out.rename(
        columns={
            "mean_relative_gain": f"{prefix}_gain",
            "ci95_low": f"{prefix}_ci95_low",
            "ci95_high": f"{prefix}_ci95_high",
            "win_rate": f"{prefix}_win_rate",
            "n_pairs": f"{prefix}_n_pairs",
            "p_wilcoxon": f"{prefix}_p_wilcoxon",
            "p_holm": f"{prefix}_p_holm",
        }
    )


def make_long_table(trials: pd.DataFrame, boot: int) -> pd.DataFrame:
    local_pairs = rev.paired_table(trials, baseline="local_untied_qrc", group_cols=GROUP_COLS, boot=boot)
    shared_pairs = rev.paired_table(trials, baseline="readout_shared_sym_qrc", group_cols=GROUP_COLS, boot=boot)

    readout_vs_local = extract_comparison(local_pairs, "readout_shared_sym_qrc", "readout_vs_local")
    ham_vs_local = extract_comparison(local_pairs, "ham_cyclic_rich_context_qrc", "ham_vs_local")
    ham_vs_readout = extract_comparison(shared_pairs, "ham_cyclic_rich_context_qrc", "ham_vs_readout")

    merged = readout_vs_local.merge(ham_vs_readout, on=GROUP_COLS, how="inner").merge(
        ham_vs_local, on=GROUP_COLS, how="inner"
    )
    merged["_order"] = sort_key(merged)
    merged = merged.sort_values(["_order", "train_size", "noise_condition"]).drop(columns="_order")
    return merged


def make_wide_table(long_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for keys, group in long_df.groupby(["dataset_key", "dataset", "K", "train_size"], sort=False):
        row = dict(zip(["dataset_key", "dataset", "K", "train_size"], keys))
        row["seeds"] = int(group["ham_vs_local_n_pairs"].min())
        by_noise = group.set_index("noise_condition")
        for prefix in ["readout_vs_local", "ham_vs_readout", "ham_vs_local"]:
            for noise in NOISE_ORDER:
                row[f"{prefix}_gain_{noise}"] = float(by_noise.loc[noise, f"{prefix}_gain"])
        rows.append(row)
    out = pd.DataFrame(rows)
    out["_order"] = sort_key(out)
    return out.sort_values(["_order", "train_size"]).drop(columns="_order")


def interpretation(row: pd.Series) -> str:
    settings = int(row["settings"])
    if "MackeyGlass" in row["dataset_key"]:
        return "wrong-symmetry control: local_untied wins; apparent HamRich gain is only vs bad shared baseline"
    if row["ham_vs_readout_positive"] == settings and row["ham_vs_local_positive"] == settings:
        return "clean symmetry-stack support"
    if row["ham_vs_local_positive"] == settings and row["ham_vs_readout_mean"] <= 0:
        return "readout symmetry helps, HamRich does not add over shared"
    if row["ham_vs_local_positive"] == settings:
        return "symmetry helps vs non-shared, but mechanism mixed"
    return "not support / limitation"


def make_summary(long_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for keys, group in long_df.groupby(["dataset_key", "dataset", "K"], sort=False):
        row = dict(zip(["dataset_key", "dataset", "K"], keys))
        for prefix in ["readout_vs_local", "ham_vs_readout", "ham_vs_local"]:
            gains = group[f"{prefix}_gain"].to_numpy()
            row[f"{prefix}_mean"] = float(np.mean(gains))
            row[f"{prefix}_min"] = float(np.min(gains))
            row[f"{prefix}_positive"] = int(np.sum(gains > 0))
        row["settings"] = int(len(group))
        row["seeds"] = int(group["ham_vs_local_n_pairs"].min())
        rows.append(row)
    out = pd.DataFrame(rows)
    out["interpretation"] = out.apply(interpretation, axis=1)
    out["_order"] = sort_key(out)
    return out.sort_values("_order").drop(columns="_order")


def write_markdown(out_dir: Path, summary: pd.DataFrame, wide: pd.DataFrame) -> None:
    lines = [
        "# Symmetry isolation table\n\n",
        "All rows use 20 paired seeds, train sizes `100,200,400`, and noise conditions ",
        "`exact`, `gaussian64`, and `gate_nominal`. The table separates three effects:\n\n",
        "- `readout_vs_local`: readout-only sharing/data pooling against non-shared local readouts.\n",
        "- `ham_vs_readout`: Hamiltonian-level rich observable model against readout-only sharing.\n",
        "- `ham_vs_local`: full HamRich stack against the non-shared local baseline.\n\n",
        "## Aggregate diagnosis\n\n",
        "| Dataset | K | Seeds | readout vs local | HamRich vs readout | HamRich vs local | Interpretation |\n",
        "|---|---:|---:|---:|---:|---:|---|\n",
    ]
    for _, row in summary.iterrows():
        lines.append(
            f"| {row['dataset']} | {int(row['K'])} | {int(row['seeds'])} | "
            f"{format_pct(row['readout_vs_local_mean'])} ({int(row['readout_vs_local_positive'])}/{int(row['settings'])}) | "
            f"{format_pct(row['ham_vs_readout_mean'])} ({int(row['ham_vs_readout_positive'])}/{int(row['settings'])}) | "
            f"{format_pct(row['ham_vs_local_mean'])} ({int(row['ham_vs_local_positive'])}/{int(row['settings'])}) | "
            f"{row['interpretation']} |\n"
        )

    lines.extend(
        [
            "\n## Training-split detail\n\n",
            "| Dataset | K | Train | Seeds | readout vs local exact/gauss/gate | HamRich vs readout exact/gauss/gate | HamRich vs local exact/gauss/gate |\n",
            "|---|---:|---:|---:|---:|---:|---:|\n",
        ]
    )
    for _, row in wide.iterrows():
        readout = " / ".join(format_pct(row[f"readout_vs_local_gain_{noise}"]) for noise in NOISE_ORDER)
        ham_readout = " / ".join(format_pct(row[f"ham_vs_readout_gain_{noise}"]) for noise in NOISE_ORDER)
        ham_local = " / ".join(format_pct(row[f"ham_vs_local_gain_{noise}"]) for noise in NOISE_ORDER)
        lines.append(
            f"| {row['dataset']} | {int(row['K'])} | {int(row['train_size'])} | {int(row['seeds'])} | "
            f"{readout} | {ham_readout} | {ham_local} |\n"
        )

    (out_dir / "README_symmetry_isolation.md").write_text("".join(lines))


def write_tables(out_dir: Path, boot: int) -> None:
    trials_path = out_dir / "cross_dataset_20seed_trials.csv"
    if not trials_path.exists():
        raise FileNotFoundError(f"Missing required trials CSV: {trials_path}")
    trials = pd.read_csv(trials_path)

    long_df = make_long_table(trials, boot=boot)
    wide = make_wide_table(long_df)
    summary = make_summary(long_df)

    long_df.to_csv(out_dir / "cross_dataset_20seed_symmetry_isolation_long.csv", index=False)
    wide.to_csv(out_dir / "cross_dataset_20seed_symmetry_isolation_table.csv", index=False)
    summary.to_csv(out_dir / "cross_dataset_20seed_symmetry_isolation_summary.csv", index=False)
    write_markdown(out_dir, summary, wide)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--out_dir",
        default=str(Path(__file__).resolve().parent / "results_cross_dataset_20seeds"),
        help="Directory containing cross_dataset_20seed_trials.csv.",
    )
    parser.add_argument("--boot", type=int, default=1000, help="Bootstrap resamples for confidence intervals.")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    out_dir = Path(args.out_dir)
    write_tables(out_dir, boot=args.boot)
    print(f"Wrote symmetry isolation tables to {out_dir}")


if __name__ == "__main__":
    main()
