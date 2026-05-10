from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon


ESN_ORDER = [
    "esn_feature_matched",
    "esn_strong_200",
    "esn_strong_500",
    "esn_strong_1000",
    "esn_strong_2000",
    "esn_strong_5000",
]

ESN_LABELS = {
    "esn_feature_matched": "ESN feature-matched",
    "esn_strong_200": "ESN-200",
    "esn_strong_500": "ESN-500",
    "esn_strong_1000": "ESN-1000",
    "esn_strong_2000": "ESN-2000",
    "esn_strong_5000": "ESN-5000",
}

SHORT = {
    "esn_feature_matched": "feature_matched",
    "esn_strong_200": "strong_200",
    "esn_strong_500": "strong_500",
    "esn_strong_1000": "strong_1000",
    "esn_strong_2000": "strong_2000",
    "esn_strong_5000": "strong_5000",
}


def pct(value: float) -> str:
    return f"{100.0 * float(value):+.2f}%"


def load_paired(out_dir: Path) -> pd.DataFrame:
    path = out_dir / "experiment_2_lowdata_fullsym_vs_esn_paired_trials.csv"
    if not path.exists():
        raise FileNotFoundError(f"Missing paired trials: {path}")
    paired = pd.read_csv(path)
    required = {"train_size", "seed", "model_esn", "qrc_nrmse", "esn_nrmse"}
    missing = required - set(paired.columns)
    if missing:
        raise ValueError(f"{path} is missing columns: {sorted(missing)}")
    return paired


def build_long(paired: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (train_size, model), group in paired.groupby(["train_size", "model_esn"]):
        qrc = group[["seed", "qrc_nrmse"]].drop_duplicates()
        esn = group[["seed", "esn_nrmse"]].drop_duplicates()
        gain = (esn["esn_nrmse"].to_numpy() - qrc["qrc_nrmse"].to_numpy()) / np.maximum(
            np.abs(esn["esn_nrmse"].to_numpy()), 1e-12
        )
        try:
            p_wilcoxon = float(wilcoxon(qrc["qrc_nrmse"].to_numpy(), esn["esn_nrmse"].to_numpy()).pvalue)
        except ValueError:
            p_wilcoxon = np.nan
        esn_feature_dim = {
            "esn_feature_matched": 61,
            "esn_strong_200": 207,
            "esn_strong_500": 507,
            "esn_strong_1000": 1007,
            "esn_strong_2000": 2007,
            "esn_strong_5000": 5007,
        }.get(model, np.nan)
        rows.append(
            {
                "dataset": "Lorenz-96",
                "K": 6,
                "horizon": 1,
                "train_size": int(train_size),
                "seeds": int(group["seed"].nunique()),
                "model_qrc": "full_symmetry_1111",
                "model_esn": model,
                "esn_label": ESN_LABELS.get(model, model),
                "qrc_mean_nrmse": float(qrc["qrc_nrmse"].mean()),
                "qrc_std_nrmse": float(qrc["qrc_nrmse"].std(ddof=1)),
                "esn_mean_nrmse": float(esn["esn_nrmse"].mean()),
                "esn_std_nrmse": float(esn["esn_nrmse"].std(ddof=1)),
                "gain_qrc_vs_esn": float(np.mean(gain)),
                "gain_qrc_vs_esn_pct": pct(float(np.mean(gain))),
                "qrc_win_rate": float(np.mean(gain > 0.0)),
                "p_wilcoxon": p_wilcoxon,
                "qrc_feature_dim": 61,
                "qrc_readout_params": 61,
                "esn_feature_dim": esn_feature_dim,
                "esn_readout_params": int(esn_feature_dim * 6) if not pd.isna(esn_feature_dim) else np.nan,
            }
        )
    return pd.DataFrame(rows).sort_values(["train_size", "model_esn"])


def build_tables(long: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    rows_all = []
    rows_key = []
    rows_wide = []
    for train_size, group in long.groupby("train_size"):
        values = group.set_index("model_esn")
        qrc_nrmse = float(group["qrc_mean_nrmse"].iloc[0])
        esn_nrmse = values["esn_mean_nrmse"]
        best_model = str(esn_nrmse.idxmin())
        best_nrmse = float(esn_nrmse.loc[best_model])
        gain_best = float(values.loc[best_model, "gain_qrc_vs_esn"])
        seeds = int(group["seeds"].iloc[0])

        row_all = {
            "train_size": int(train_size),
            "seeds": seeds,
            "full_symmetry_1111_nrmse": qrc_nrmse,
            "esn_feature_matched_nrmse": float(esn_nrmse.get("esn_feature_matched", np.nan)),
            "esn_200_nrmse": float(esn_nrmse.get("esn_strong_200", np.nan)),
            "esn_500_nrmse": float(esn_nrmse.get("esn_strong_500", np.nan)),
            "esn_1000_nrmse": float(esn_nrmse.get("esn_strong_1000", np.nan)),
            "esn_2000_nrmse": float(esn_nrmse.get("esn_strong_2000", np.nan)),
            "esn_5000_nrmse": float(esn_nrmse.get("esn_strong_5000", np.nan)),
            "best_esn": best_model,
            "best_esn_nrmse": best_nrmse,
            "gain_full_symmetry_vs_best_esn": gain_best,
            "gain_full_symmetry_vs_best_esn_pct": pct(gain_best),
        }
        rows_all.append(row_all)

        feature = float(esn_nrmse.get("esn_feature_matched", np.nan))
        esn5000 = float(esn_nrmse.get("esn_strong_5000", np.nan))
        rows_key.append(
            {
                "train_size": int(train_size),
                "seeds": seeds,
                "full_symmetry_1111_nrmse": qrc_nrmse,
                "feature_matched_esn_nrmse": feature,
                "gain_vs_feature_matched_esn_pct": pct(float(values.loc["esn_feature_matched", "gain_qrc_vs_esn"])),
                "esn5000_nrmse": esn5000,
                "gain_vs_esn5000_pct": pct(float(values.loc["esn_strong_5000", "gain_qrc_vs_esn"])),
                "best_esn": best_model,
                "best_esn_nrmse": best_nrmse,
                "gain_vs_best_esn_pct": pct(gain_best),
            }
        )

        row_wide = {
            "train_size": int(train_size),
            "seeds": seeds,
            "full_symmetry_1111_nrmse": qrc_nrmse,
        }
        for model in ESN_ORDER:
            sub = values.loc[model]
            short = SHORT[model]
            row_wide[f"{short}_nrmse"] = float(sub["esn_mean_nrmse"])
            row_wide[f"gain_vs_{short}"] = float(sub["gain_qrc_vs_esn"])
            row_wide[f"gain_vs_{short}_pct"] = str(sub["gain_qrc_vs_esn_pct"])
            row_wide[f"win_vs_{short}"] = float(sub["qrc_win_rate"])
        rows_wide.append(row_wide)
    return (
        pd.DataFrame(rows_all).sort_values("train_size"),
        pd.DataFrame(rows_key).sort_values("train_size"),
        pd.DataFrame(rows_wide).sort_values("train_size"),
    )


def plot_nrmse(all_table: pd.DataFrame, out_path: Path) -> None:
    series = [
        ("full_symmetry_1111_nrmse", "Full-symmetry QRC", "#b6423c"),
        ("esn_feature_matched_nrmse", "ESN feature-matched", "#2f6f9f"),
        ("esn_1000_nrmse", "ESN-1000", "#61768a"),
        ("esn_2000_nrmse", "ESN-2000", "#4d7c59"),
        ("esn_5000_nrmse", "ESN-5000", "#6f4d8f"),
    ]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for col, label, color in series:
        ax.plot(all_table["train_size"], all_table[col], marker="o", lw=1.7, ms=4.0, color=color, label=label)
    ax.set_xlabel("training samples")
    ax.set_ylabel("test NRMSE")
    ax.set_title("Experiment 2: Lorenz-96 K=6 low-data QRC vs ESN", fontweight="bold")
    ax.grid(True, color="#d9d9d9", lw=0.45, alpha=0.8)
    ax.legend(frameon=False, ncol=2)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight", dpi=170)
    plt.close(fig)


def plot_gain(all_table: pd.DataFrame, out_path: Path) -> None:
    gains = 100.0 * all_table["gain_full_symmetry_vs_best_esn"].to_numpy()
    colors = np.where(gains >= 0.0, "#b6423c", "#61768a")
    fig, ax = plt.subplots(figsize=(7.2, 3.7))
    ax.axhline(0.0, color="#111111", lw=0.8)
    ax.bar(all_table["train_size"].astype(str), gains, color=colors, width=0.68)
    for idx, value in enumerate(gains):
        ax.text(
            idx,
            value + (1.2 if value >= 0.0 else -1.2),
            f"{value:+.1f}%",
            ha="center",
            va="bottom" if value >= 0.0 else "top",
            fontsize=8,
        )
    ax.set_xlabel("training samples")
    ax.set_ylabel("QRC gain vs best ESN")
    ax.set_title("Positive means full-symmetry QRC beats the best ESN in the tested grid", fontweight="bold")
    ax.grid(True, axis="y", color="#d9d9d9", lw=0.45, alpha=0.8)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight", dpi=170)
    plt.close(fig)


def run(out_dir: Path) -> None:
    paired = load_paired(out_dir)
    long = build_long(paired)
    all_table, key_table, wide = build_tables(long)
    long.to_csv(out_dir / "experiment_2_lowdata_fullsym_vs_esn_long.csv", index=False)
    all_table.to_csv(out_dir / "experiment_2_lowdata_fullsym_vs_all_esn_table.csv", index=False)
    key_table.to_csv(out_dir / "experiment_2_lowdata_fullsym_vs_esn_key_table.csv", index=False)
    wide.to_csv(out_dir / "experiment_2_lowdata_fullsym_vs_esn_wide.csv", index=False)
    plot_nrmse(all_table, out_dir / "experiment_2_lowdata_fullsym_vs_esn_nrmse.png")
    plot_gain(all_table, out_dir / "experiment_2_lowdata_fullsym_vs_best_esn_gain.png")
    print(key_table.to_string(index=False))
    print(f"wrote {out_dir}")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Regenerate Experiment 2 summary tables from saved paired trials.")
    parser.add_argument(
        "--out_dir",
        type=Path,
        default=root / "experiment_2_lorenz96_k6_lowdata_fullsym_vs_esn",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    run(args.out_dir)


if __name__ == "__main__":
    main()
