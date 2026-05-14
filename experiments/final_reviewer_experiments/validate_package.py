from __future__ import annotations

from pathlib import Path

import pandas as pd

import datasets as cross


ROOT = Path(__file__).resolve().parent
EXPECTED_DATASETS = set(cross.MAIN_DATASETS)
N_DATASETS = len(EXPECTED_DATASETS)

STAT_COLUMNS = {
    "n_pairs",
    "baseline_mean_nrmse",
    "model_mean_nrmse",
    "baseline_std_nrmse",
    "model_std_nrmse",
    "abs_gain",
    "abs_gain_se",
    "abs_ci95_low",
    "abs_ci95_high",
    "relative_gain",
    "relative_gain_se",
    "relative_ci95_low",
    "relative_ci95_high",
    "win_rate",
    "p_wilcoxon",
    "q_value",
    "cohen_dz",
    "robust_positive",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def read_csv(rel: str) -> pd.DataFrame:
    path = ROOT / rel
    require(path.exists(), f"missing CSV: {rel}")
    return pd.read_csv(path)


def require_columns(df: pd.DataFrame, columns: set[str], name: str) -> None:
    missing = sorted(columns - set(df.columns))
    require(not missing, f"{name} missing columns: {missing}")


def require_file(rel: str) -> None:
    path = ROOT / rel
    require(path.exists(), f"missing file: {rel}")
    require(path.stat().st_size > 0, f"empty file: {rel}")


def validate_manifest() -> None:
    manifest = read_csv("ARTIFACT_MANIFEST.csv")
    require(len(manifest) == 24, f"manifest row count mismatch: {len(manifest)}")
    require_columns(manifest, {"experiment", "path", "purpose", "exists", "row_count", "file_count"}, "manifest")
    for row in manifest.itertuples(index=False):
        path = ROOT / str(row.path)
        require(path.exists(), f"manifest path does not exist: {row.path}")


def validate_exp1() -> None:
    trials = read_csv("exp1_symmetry_placement_factorial/exp1_trials.csv")
    require(len(trials) == N_DATASETS * 20 * 3 * 16, f"Exp. 1 row count mismatch: {len(trials)}")
    require(set(trials["dataset_key"].unique()) == EXPECTED_DATASETS, "Exp. 1 dataset set mismatch")
    require(trials["seed"].nunique() == 20, "Exp. 1 seed count mismatch")
    require(set(trials["train_size"].unique()) == {100, 200, 400}, "Exp. 1 train sizes mismatch")
    require(trials["config_id"].astype(str).str.zfill(4).nunique() == 16, "Exp. 1 EHOR config count mismatch")

    stats = read_csv(
        "exp1_symmetry_placement_factorial/exp1_paired_statistics.csv"
    )
    by_train = read_csv(
        "exp1_symmetry_placement_factorial/exp1_by_train_statistics.csv"
    )
    full = read_csv(
        "exp1_symmetry_placement_factorial/exp1_full_symmetry_statistics.csv"
    )
    require(len(stats) == N_DATASETS * 15, f"Exp. 1 statistical row count mismatch: {len(stats)}")
    require(len(by_train) == N_DATASETS * 3 * 15, f"Exp. 1 by-train statistical row count mismatch: {len(by_train)}")
    require(len(full) == N_DATASETS, f"Exp. 1 full-symmetry summary row count mismatch: {len(full)}")
    require_columns(stats, STAT_COLUMNS, "Exp. 1 statistical tests")
    require_columns(by_train, STAT_COLUMNS, "Exp. 1 by-train statistical tests")
    require({"relative_gain", "q_value", "win_rate", "robust_positive"}.issubset(full.columns), "Exp. 1 full stats missing columns")
    require_file("exp1_symmetry_placement_factorial/plots/exp1_full_symmetry_gain_ci.png")


def validate_exp2() -> None:
    trials = read_csv("exp2_low_data_qrc_vs_esn/exp2_trials.csv")
    require(len(trials) == N_DATASETS * 20 * 10 * 7, f"Exp. 2 row count mismatch: {len(trials)}")
    require(set(trials["dataset_key"].unique()) == EXPECTED_DATASETS, "Exp. 2 dataset set mismatch")
    require(trials["seed"].nunique() == 20, "Exp. 2 seed count mismatch")
    require(set(trials["train_size"].unique()) == set(range(10, 101, 10)), "Exp. 2 train sizes mismatch")
    expected_models = {
        "full_symmetry_1111_qrc",
        "esn_feature_matched",
        "esn_strong_200",
        "esn_strong_500",
        "esn_strong_1000",
        "esn_strong_2000",
        "esn_strong_5000",
    }
    require(set(trials["model"].unique()) == expected_models, "Exp. 2 model set mismatch")

    paired = read_csv("exp2_low_data_qrc_vs_esn/exp2_paired_vs_esn.csv")
    best = read_csv("exp2_low_data_qrc_vs_esn/exp2_best_esn.csv")
    summary = read_csv("exp2_low_data_qrc_vs_esn/exp2_dataset_summary.csv")
    require(len(paired) == N_DATASETS * 10 * 6, f"Exp. 2 paired row count mismatch: {len(paired)}")
    require(len(best) == N_DATASETS * 10, f"Exp. 2 best-ESN row count mismatch: {len(best)}")
    require(len(summary) == N_DATASETS, f"Exp. 2 dataset summary row count mismatch: {len(summary)}")
    require_columns(paired, STAT_COLUMNS, "Exp. 2 paired tests")
    require_columns(best, STAT_COLUMNS | {"best_esn"}, "Exp. 2 best-ESN table")
    plot_dir = ROOT / "exp2_low_data_qrc_vs_esn" / "plots"
    require(plot_dir.exists(), "Exp. 2 plot directory missing")
    require(len(list(plot_dir.glob("*.png"))) == N_DATASETS, "Exp. 2 plot count mismatch")


def validate_exp3() -> None:
    trials = read_csv(
        "exp3_quantum_feature_map_vs_cyclic_rf/exp3_trials.csv"
    )
    require(len(trials) == N_DATASETS * 20 * 30 * 9 * 3, f"Exp. 3 row count mismatch: {len(trials)}")
    require(set(trials["dataset_key"].unique()) == EXPECTED_DATASETS, "Exp. 3 dataset set mismatch")
    require(trials["seed"].nunique() == 20, "Exp. 3 seed count mismatch")
    require(set(trials["horizon"].unique()) == set(range(1, 31)), "Exp. 3 horizon set mismatch")
    require(set(trials["train_size"].unique()) == {10, 20, 50, 100, 200, 400, 800, 1000, 1200}, "Exp. 3 train sizes mismatch")
    expected_models = {
        "ham_cyclic_rich_context_qrc_single",
        "ham_cyclic_rich_context_qrc_best_grid",
        "classical_equiv_rf_best_61",
    }
    require(set(trials["model"].unique()) == expected_models, "Exp. 3 model set mismatch")

    paired = read_csv(
        "exp3_quantum_feature_map_vs_cyclic_rf/exp3_paired_vs_rf.csv"
    )
    robust = read_csv(
        "exp3_quantum_feature_map_vs_cyclic_rf/exp3_robust_positive_cells.csv"
    )
    summary = read_csv(
        "exp3_quantum_feature_map_vs_cyclic_rf/exp3_dataset_summary.csv"
    )
    require(len(paired) == N_DATASETS * 30 * 9, f"Exp. 3 paired row count mismatch: {len(paired)}")
    require(len(robust) <= len(paired), f"Exp. 3 robust-positive row count impossible: {len(robust)}")
    require(len(summary) == N_DATASETS, f"Exp. 3 dataset summary row count mismatch: {len(summary)}")
    require_columns(paired, STAT_COLUMNS, "Exp. 3 paired tests")
    require_columns(robust, STAT_COLUMNS, "Exp. 3 robust-positive table")
    plot_dir = ROOT / "exp3_quantum_feature_map_vs_cyclic_rf" / "plots"
    require(plot_dir.exists(), "Exp. 3 plot directory missing")
    require(len(list(plot_dir.glob("*.png"))) == N_DATASETS, "Exp. 3 plot count mismatch")


def validate_publication_figures() -> None:
    names = [
        "fig-exp1",
        "fig-exp2",
        "fig-exp3",
        "fig-timeseries-column",
        "fig-timeseries-column-0-20",
    ]
    for name in names:
        require_file(f"publication_figures/{name}.pdf")
        require_file(f"publication_figures/{name}.png")
        require_file(f"publication_figures/{name}.pgf")
    for idx in range(5):
        require_file(f"publication_figures/fig-exp3-img{idx}.png")


def main() -> None:
    validate_manifest()
    validate_exp1()
    validate_exp2()
    validate_exp3()
    validate_publication_figures()
    print("final reviewer package validation passed")


if __name__ == "__main__":
    main()
