from __future__ import annotations

import shutil
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


MODEL_LABELS = {
    "ham_cyclic_rich_context_qrc": "HamRich Sym-QRC",
    "readout_shared_sym_qrc": "shared-readout QRC",
    "local_untied_qrc": "normal QRC",
    "esn_feature_matched": "ESN-54 feature-matched",
    "esn_strong_200": "ESN-200",
    "esn_strong_500": "ESN-500",
    "esn_strong_1000": "ESN-1000",
    "esn_strong_2000": "ESN-2000",
    "esn_strong_5000": "ESN-5000",
}


def summarize_model_trials(trials: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (model, train_size), group in trials.groupby(["model", "train_size"]):
        rows.append(
            {
                "model": model,
                "label": MODEL_LABELS.get(model, model),
                "train_size": int(train_size),
                "mean_nrmse": float(group["nrmse"].mean()),
                "std_nrmse": float(group["nrmse"].std(ddof=1)),
                "seeds": int(group["seed"].nunique()),
                "mean_feature_dim": float(group["feature_dim"].mean()),
                "mean_readout_params": float(group["readout_params"].mean()),
                "mean_fixed_random_params": float(group.get("fixed_random_params", pd.Series([np.nan])).mean()),
            }
        )
    return pd.DataFrame(rows).sort_values(["train_size", "mean_nrmse"])


def build_key_table(summary: pd.DataFrame) -> pd.DataFrame:
    esn_models = [
        "esn_feature_matched",
        "esn_strong_200",
        "esn_strong_500",
        "esn_strong_1000",
        "esn_strong_2000",
        "esn_strong_5000",
    ]
    rows = []
    for train_size, group in summary.groupby("train_size"):
        values = group.set_index("model")["mean_nrmse"]
        row = {
            "train_size": int(train_size),
            "hamrich_nrmse": float(values["ham_cyclic_rich_context_qrc"]),
        }
        for model in esn_models:
            row[f"{model}_nrmse"] = float(values[model]) if model in values else np.nan
        esn_values = values.reindex(esn_models).dropna()
        best_model = str(esn_values.idxmin())
        best_nrmse = float(esn_values.loc[best_model])
        hamrich = row["hamrich_nrmse"]
        row.update(
            {
                "best_esn_label": MODEL_LABELS[best_model],
                "best_esn_nrmse": best_nrmse,
                "hamrich_gain_vs_best_esn": (best_nrmse - hamrich) / max(abs(best_nrmse), 1e-12),
                "hamrich_better_than_best_esn": bool(hamrich < best_nrmse),
            }
        )
        rows.append(row)
    return pd.DataFrame(rows).sort_values("train_size")


def plot_nrmse(summary: pd.DataFrame, out_path: Path) -> None:
    selected = [
        "ham_cyclic_rich_context_qrc",
        "esn_feature_matched",
        "esn_strong_1000",
        "esn_strong_2000",
        "esn_strong_5000",
        "local_untied_qrc",
    ]
    colors = {
        "ham_cyclic_rich_context_qrc": "#b6423c",
        "esn_feature_matched": "#2f6f9f",
        "esn_strong_1000": "#61768a",
        "esn_strong_2000": "#4d7c59",
        "esn_strong_5000": "#6f4d8f",
        "local_untied_qrc": "#8b949e",
    }
    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.linewidth": 0.8,
            "figure.dpi": 170,
        }
    )
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for model in selected:
        sub = summary[summary["model"] == model].sort_values("train_size")
        if sub.empty:
            continue
        ax.plot(
            sub["train_size"],
            sub["mean_nrmse"],
            marker="o",
            lw=1.7,
            ms=4.0,
            color=colors[model],
            label=MODEL_LABELS[model],
        )
    ax.set_xlabel("training samples")
    ax.set_ylabel("test NRMSE")
    ax.set_title("Lorenz-96 K=6 low-data stress test against ESNs up to 5000 states", fontweight="bold")
    ax.grid(True, color="#d9d9d9", lw=0.45, alpha=0.8)
    ax.legend(frameon=False, ncol=2)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def plot_gains(key: pd.DataFrame, out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(7.2, 3.7))
    gains = 100.0 * key["hamrich_gain_vs_best_esn"]
    colors = np.where(gains >= 0.0, "#b6423c", "#61768a")
    ax.axhline(0.0, color="#111111", lw=0.8)
    ax.bar(key["train_size"].astype(str), gains, color=colors, width=0.68)
    for idx, value in enumerate(gains):
        va = "bottom" if value >= 0.0 else "top"
        y = value + (1.2 if value >= 0.0 else -1.2)
        ax.text(idx, y, f"{value:+.1f}%", ha="center", va=va, fontsize=8)
    ax.set_xlabel("training samples")
    ax.set_ylabel("HamRich gain vs best ESN")
    ax.set_title("Positive means Sym-QRC beats the best ESN among 54/200/500/1000/2000/5000", fontweight="bold")
    ax.grid(True, axis="y", color="#d9d9d9", lw=0.45, alpha=0.8)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def write_report(out_dir: Path, key: pd.DataFrame) -> None:
    wins = key[key["hamrich_better_than_best_esn"]]["train_size"].astype(int).tolist()
    losses = key[~key["hamrich_better_than_best_esn"]]["train_size"].astype(int).tolist()
    lines = [
        "# ESN-5000 low-data stress test\n\n",
        "This table combines the previous feature-matched/ESN-200/ESN-500/ESN-1000 sweep with the new ESN-2000 and ESN-5000 stress sweep. ",
        "All rows use Lorenz-96 K=6, exact features, 20 seeds, and the train sizes 10-100.\n\n",
        f"HamRich is better than the best ESN up to 5000 states for train sizes: {wins}. ",
        f"The best ESN is better for train sizes: {losses}.\n\n",
        "## Key Table\n\n",
        key.to_markdown(index=False, floatfmt=".6f"),
        "\n\n## Files\n\n",
        "- `lowdata_train10_100_esn5000_key_table.csv`\n",
        "- `lowdata_train10_100_esn5000_ablation_summary.csv`\n",
        "- `lowdata_train10_100_esn5000_combined_trials.csv`\n",
        "- `lowdata_train10_100_esn5000_nrmse.png`\n",
        "- `lowdata_train10_100_esn5000_gains.png`\n",
    ]
    (out_dir / "README_esn5000_stress_test.md").write_text("".join(lines))


def main() -> None:
    root = Path(__file__).resolve().parent
    base_dir = root / "results_lowdata_train10_100"
    stress_dir = root / "results_lowdata_esn5000_stress"
    paper_gfx = root.parents[1] / "paper" / "v3_final" / "symqrc_paper_v3" / "gfx" / "results"

    old_trials = pd.read_csv(base_dir / "lorenz96_esn_vs_qrc_trials.csv")
    stress_trials = pd.read_csv(stress_dir / "lorenz96_esn_trials.csv")
    qrc_models = {"ham_cyclic_rich_context_qrc", "readout_shared_sym_qrc", "local_untied_qrc"}
    esn2000_5000 = stress_trials[stress_trials["model"].isin(["esn_strong_2000", "esn_strong_5000"])]
    combined = pd.concat(
        [
            old_trials[~old_trials["model"].isin(["esn_strong_2000", "esn_strong_5000"])],
            esn2000_5000,
        ],
        ignore_index=True,
        sort=False,
    )
    combined = combined[
        combined["model"].isin(qrc_models | {
            "esn_feature_matched",
            "esn_strong_200",
            "esn_strong_500",
            "esn_strong_1000",
            "esn_strong_2000",
            "esn_strong_5000",
        })
    ].copy()

    summary = summarize_model_trials(combined)
    key = build_key_table(summary)

    combined.to_csv(base_dir / "lowdata_train10_100_esn5000_combined_trials.csv", index=False)
    summary.to_csv(base_dir / "lowdata_train10_100_esn5000_ablation_summary.csv", index=False)
    key.to_csv(base_dir / "lowdata_train10_100_esn5000_key_table.csv", index=False)
    stress_trials.to_csv(base_dir / "lorenz96_esn_trials_esn2000_5000.csv", index=False)

    nrmse_path = base_dir / "lowdata_train10_100_esn5000_nrmse.png"
    gains_path = base_dir / "lowdata_train10_100_esn5000_gains.png"
    plot_nrmse(summary, nrmse_path)
    plot_gains(key, gains_path)
    write_report(base_dir, key)

    paper_gfx.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(nrmse_path, paper_gfx / nrmse_path.name)
    shutil.copyfile(gains_path, paper_gfx / gains_path.name)

    print(key.to_string(index=False))
    print(f"wrote {base_dir / 'lowdata_train10_100_esn5000_key_table.csv'}")


if __name__ == "__main__":
    main()
