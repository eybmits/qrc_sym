from __future__ import annotations

from pathlib import Path
import json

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
    require(len(manifest) >= 32, f"manifest row count mismatch: {len(manifest)}")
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


def validate_exp2_matched_realistic() -> None:
    trials = read_csv("exp2_qrc_vs_matched_esn_ks_k8_longtrain/exp2_trials.csv")
    expected_trains = {10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 150, 200, 300, 400, 600, 800, 1000, 1200}
    expected_models = {"full_symmetry_1111_qrc", "esn_feature_matched"}
    require(len(trials) == 40 * len(expected_trains) * len(expected_models), f"Matched Exp. 2 row count mismatch: {len(trials)}")
    require(set(trials["dataset_key"].unique()) == {"KuramotoSivashinsky_K8"}, "Matched Exp. 2 dataset set mismatch")
    require(trials["seed"].nunique() == 40, "Matched Exp. 2 seed count mismatch")
    require(set(trials["train_size"].unique()) == expected_trains, "Matched Exp. 2 train sizes mismatch")
    require(set(trials["model"].unique()) == expected_models, "Matched Exp. 2 model set mismatch")

    paired = read_csv("exp2_qrc_vs_matched_esn_ks_k8_longtrain/exp2_paired_vs_esn.csv")
    best = read_csv("exp2_qrc_vs_matched_esn_ks_k8_longtrain/exp2_best_esn.csv")
    summary = read_csv("exp2_qrc_vs_matched_esn_ks_k8_longtrain/exp2_dataset_summary.csv")
    require(len(paired) == len(expected_trains), f"Matched Exp. 2 paired row count mismatch: {len(paired)}")
    require(len(best) == len(expected_trains), f"Matched Exp. 2 best row count mismatch: {len(best)}")
    require(len(summary) == 1, f"Matched Exp. 2 summary row count mismatch: {len(summary)}")
    require_columns(paired, STAT_COLUMNS, "Matched Exp. 2 paired tests")
    require_columns(best, STAT_COLUMNS | {"best_esn"}, "Matched Exp. 2 best table")
    require(bool((best["relative_ci95_low"] > 0).all()), "Matched Exp. 2 has a non-positive confidence interval")
    require(int(best["robust_positive"].sum()) == 17, "Matched Exp. 2 robust-positive count changed")
    non_robust = best.loc[~best["robust_positive"], "train_size"].tolist()
    require(non_robust == [600], f"Matched Exp. 2 non-robust train sizes changed: {non_robust}")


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


def validate_exp4() -> None:
    trials = read_csv("exp4_measurement_visible_symmetry/exp4_trials.csv")
    require(len(trials) == 20 * 3 * 3 * 6, f"Exp. 4 row count mismatch: {len(trials)}")
    require(set(trials["dataset_key"].unique()) == {"Advection_K6"}, "Exp. 4 dataset mismatch")
    require(trials["seed"].nunique() == 20, "Exp. 4 seed count mismatch")
    require(set(trials["train_size"].unique()) == {100, 200, 400}, "Exp. 4 train sizes mismatch")
    require(set(trials["noise_condition"].unique()) == {"exact", "shot1024", "shot4096"}, "Exp. 4 noise set mismatch")
    require(set(trials["model"].unique()) == {"aligned_observable_assignment_qrc", "scrambled_observable_assignment_qrc"}, "Exp. 4 model set mismatch")
    scrambled = trials[trials["model"] == "scrambled_observable_assignment_qrc"]
    require(set(scrambled["scramble_id"].unique()) == {0, 1, 2, 3, 4}, "Exp. 4 scramble ids mismatch")
    require(set(trials["feature_dim"].unique()) == {61}, "Exp. 4 feature dimension mismatch")
    require(set(trials["readout_params"].unique()) == {61}, "Exp. 4 readout parameter mismatch")

    mean_trials = read_csv("exp4_measurement_visible_symmetry/exp4_scrambled_mean_trials.csv")
    require(len(mean_trials) == 20 * 3 * 3 * 2, f"Exp. 4 mean-trials row count mismatch: {len(mean_trials)}")
    require(set(mean_trials["model"].unique()) == {"aligned_observable_assignment_qrc", "scrambled_mean_observable_assignment_qrc"}, "Exp. 4 mean-trials model mismatch")

    overall = read_csv("exp4_measurement_visible_symmetry/exp4_paired_aligned_vs_scrambled_mean.csv")
    by_train = read_csv("exp4_measurement_visible_symmetry/exp4_by_train_statistics.csv")
    per_scramble = read_csv("exp4_measurement_visible_symmetry/exp4_per_scramble_statistics.csv")
    require(len(overall) == 3, f"Exp. 4 overall stats row count mismatch: {len(overall)}")
    require(len(by_train) == 9, f"Exp. 4 by-train stats row count mismatch: {len(by_train)}")
    require(len(per_scramble) == 15, f"Exp. 4 per-scramble stats row count mismatch: {len(per_scramble)}")
    require_columns(overall, STAT_COLUMNS, "Exp. 4 overall paired tests")
    require_columns(by_train, STAT_COLUMNS, "Exp. 4 by-train paired tests")
    require_columns(per_scramble, STAT_COLUMNS, "Exp. 4 per-scramble paired tests")
    require_file("exp4_measurement_visible_symmetry/scramble_plans.json")
    require_file("exp4_measurement_visible_symmetry/plots/exp4_aligned_vs_scrambled_by_train.pdf")
    require_file("exp4_measurement_visible_symmetry/plots/exp4_aligned_vs_scrambled_by_train.png")
    validate_exp4_hardware_optional()


def validate_exp4_hardware_optional() -> None:
    hw_rel = "exp4_measurement_visible_symmetry/hardware_ibm_advection_k6_train12_val6_test12_256"
    hw = ROOT / hw_rel
    if not hw.exists():
        return
    required_prepare = [
        "README.md",
        "measurement_plan.json",
        "observable_feature_map.csv",
        "circuit_manifest.csv",
        "hardware_preflight.json",
        "hardware_scramble_plans.json",
        "input_data.npz",
        "dataset_metadata.json",
        "package_versions.json",
    ]
    for name in required_prepare:
        require_file(f"{hw_rel}/{name}")

    plan = json.loads((hw / "measurement_plan.json").read_text())
    require(plan["K"] == 6, "Exp. 4 hardware K mismatch")
    require(plan["dataset"] == "Advection_K6", "Exp. 4 hardware dataset mismatch")
    require(plan["feature_dim"] == 61, "Exp. 4 hardware feature dimension mismatch")
    require(plan["observable_count_total"] == 360, "Exp. 4 hardware observable count mismatch")
    require(plan["measurement_group_count"] == 13, "Exp. 4 hardware measurement group count mismatch")
    require(plan["train_size"] == 12 and plan["n_val"] == 6 and plan["n_test"] == 12, "Exp. 4 hardware split mismatch")
    require(plan["total_samples"] == 30, "Exp. 4 hardware sample count mismatch")
    require(plan["circuit_count"] == 390, "Exp. 4 hardware circuit count mismatch")
    require(plan["shots"] == 256, "Exp. 4 hardware shot count mismatch")

    circuit_manifest = pd.read_csv(hw / "circuit_manifest.csv")
    require(len(circuit_manifest) == 390, "Exp. 4 hardware circuit manifest count mismatch")
    require(circuit_manifest["sample_index"].nunique() == 30, "Exp. 4 hardware sample count mismatch")
    require(circuit_manifest["group_id"].nunique() == 13, "Exp. 4 hardware group count mismatch")

    if (hw / "job_manifest.csv").exists():
        jobs = pd.read_csv(hw / "job_manifest.csv")
        require(len(jobs) == 2, "Exp. 4 hardware job count mismatch")
        require(jobs["n_circuits"].sum() == 390, "Exp. 4 hardware submitted circuit total mismatch")
        require(set(jobs["shots"].unique()) == {256}, "Exp. 4 hardware job shots mismatch")
        if "status_final" in jobs.columns:
            require(set(jobs["status_final"].astype(str).unique()) == {"DONE"}, "Exp. 4 hardware jobs are not all DONE")
        require_file(f"{hw_rel}/backend_metadata.json")
        require_file(f"{hw_rel}/backend_calibration_snapshot.json")
        require_file(f"{hw_rel}/transpilation_metadata.json")

    if (hw / "counts.jsonl.gz").exists():
        for name in [
            "raw_expectations.npz",
            "feature_tensors.npz",
            "hardware_trials.csv",
            "aligned_vs_scrambled.csv",
            "aligned_vs_cyclic_shifted.csv",
            "per_scramble.csv",
            "hardware_result_summary.csv",
            "hardware_provenance_summary.csv",
            "plots/hardware_aligned_vs_scrambled.pdf",
            "plots/hardware_aligned_vs_scrambled.png",
            "plots/hardware_timeseries_site2.pdf",
            "plots/hardware_timeseries_site2.png",
        ]:
            require_file(f"{hw_rel}/{name}")
        trials = pd.read_csv(hw / "hardware_trials.csv")
        require(set(trials["model"].unique()) == {
            "hardware_aligned_observable_assignment_qrc",
            "hardware_cyclic_shifted_observable_assignment_qrc",
            "hardware_scrambled_observable_assignment_qrc",
        }, "Exp. 4 hardware model set mismatch")
        require(len(trials[trials["model"] == "hardware_scrambled_observable_assignment_qrc"]) == 5, "Exp. 4 hardware scramble count mismatch")
        paired = pd.read_csv(hw / "aligned_vs_scrambled.csv")
        require(len(paired) == 1, "Exp. 4 hardware paired summary row count mismatch")
        require(float(paired["relative_gain"].iloc[0]) > 0.0, "Exp. 4 hardware aligned-vs-scrambled gain is not positive")


def validate_exp5() -> None:
    expected = EXPECTED_DATASETS
    trials = read_csv("exp5_dissipative_spin_ring_validation/exp5_trials.csv")
    require(len(trials) == N_DATASETS * 20 * 3 * 3 * 4 * 8, f"Exp. 5 row count mismatch: {len(trials)}")
    require(set(trials["dataset_key"].unique()) == expected, "Exp. 5 dataset set mismatch")
    require(trials["seed"].nunique() == 20, "Exp. 5 seed count mismatch")
    require(set(trials["gamma"].round(2).unique()) == {0.0, 0.03, 0.08}, "Exp. 5 gamma set mismatch")
    require(set(trials["noise_condition"].unique()) == {"exact", "shot1024", "shot4096"}, "Exp. 5 noise set mismatch")
    require(set(trials["train_size"].unique()) == {50, 100, 200, 400}, "Exp. 5 train sizes mismatch")
    require(set(trials["variant"].unique()) == {
        "aligned",
        "cyclic_shift",
        "scrambled_0",
        "scrambled_1",
        "scrambled_2",
        "scrambled_3",
        "scrambled_4",
        "scrambled_mean",
    }, "Exp. 5 variant set mismatch")
    require(set(trials["feature_dim"].unique()) == {9}, "Exp. 5 feature dimension mismatch")
    require(set(trials["model_kind"].unique()) == {"reset_meanfield_dissipative_spin_ring_qrc"}, "Exp. 5 model kind mismatch")

    paired = read_csv("exp5_dissipative_spin_ring_validation/exp5_aligned_vs_scrambled_summary.csv")
    summary = read_csv("exp5_dissipative_spin_ring_validation/exp5_dataset_summary.csv")
    by_train = read_csv("exp5_dissipative_spin_ring_validation/exp5_by_train_summary.csv")
    train400 = read_csv("exp5_dissipative_spin_ring_validation/exp5_train400_summary.csv")
    best_train = read_csv("exp5_dissipative_spin_ring_validation/exp5_best_train_summary.csv")
    require(len(paired) == N_DATASETS * 3 * 3 * 4, f"Exp. 5 paired row count mismatch: {len(paired)}")
    require(len(summary) == N_DATASETS, f"Exp. 5 dataset summary row count mismatch: {len(summary)}")
    require(len(by_train) == N_DATASETS * 4, f"Exp. 5 by-train row count mismatch: {len(by_train)}")
    require(len(train400) == N_DATASETS, f"Exp. 5 train-400 row count mismatch: {len(train400)}")
    require(len(best_train) == N_DATASETS, f"Exp. 5 best-train row count mismatch: {len(best_train)}")
    require_columns(paired, STAT_COLUMNS, "Exp. 5 paired tests")
    require_columns(summary, STAT_COLUMNS | {"positive_cells", "robust_positive_cells", "total_cells"}, "Exp. 5 dataset summary")
    require_columns(by_train, STAT_COLUMNS | {"positive_cells", "robust_positive_cells", "total_cells"}, "Exp. 5 by-train summary")
    require_columns(train400, STAT_COLUMNS | {"positive_cells", "robust_positive_cells", "total_cells", "reporting_protocol"}, "Exp. 5 train-400 summary")
    require_columns(best_train, STAT_COLUMNS | {"positive_cells", "robust_positive_cells", "total_cells", "selection_rule"}, "Exp. 5 best-train summary")
    require(set(summary["dataset_key"].unique()) == expected, "Exp. 5 summary dataset set mismatch")
    require(set(train400["dataset_key"].unique()) == expected, "Exp. 5 train-400 dataset set mismatch")
    require(set(best_train["dataset_key"].unique()) == expected, "Exp. 5 best-train dataset set mismatch")
    require(set(train400["train_size"].unique()) == {400}, "Exp. 5 paper summary is not fixed at train=400")
    require(bool(train400["robust_positive"].all()), "Exp. 5 train-400 paper summary has non-robust settings")
    require(bool((train400["robust_positive_cells"] == 9).all()), "Exp. 5 train-400 summary is not robust in all gamma/noise cells")
    require(bool(best_train["robust_positive"].all()), "Exp. 5 best-train audit has non-robust settings")
    require_file("exp5_dissipative_spin_ring_validation/README.md")
    require_file("exp5_dissipative_spin_ring_validation/manifest.json")
    require_file("publication_figures/fig-exp5-dissipative-spin-ring-validation.pdf")
    require_file("publication_figures/fig-exp5-dissipative-spin-ring-validation.png")


def validate_realistic_k_followup() -> None:
    digital = set(cross.DIGITAL_REALISTIC_DATASETS)
    spin = set(cross.SPIN_REALISTIC_DATASETS)
    require(digital.issubset(spin), "Realistic-K spin sweep must contain the paper-facing digital dataset/K set")

    exp1_trials = read_csv("exp1_symmetry_placement_realistic_k/exp1_trials.csv")
    require(len(exp1_trials) == len(digital) * 20 * 3 * 16, f"Realistic-K Exp. 1 row count mismatch: {len(exp1_trials)}")
    require(set(exp1_trials["dataset_key"].unique()) == digital, "Realistic-K Exp. 1 dataset set mismatch")
    require(exp1_trials["seed"].nunique() == 20, "Realistic-K Exp. 1 seed count mismatch")
    require(set(exp1_trials["train_size"].unique()) == {100, 200, 400}, "Realistic-K Exp. 1 train sizes mismatch")
    require(exp1_trials["config_id"].astype(str).str.zfill(4).nunique() == 16, "Realistic-K Exp. 1 EHOR config count mismatch")
    exp1_full = read_csv("exp1_symmetry_placement_realistic_k/exp1_full_symmetry_statistics.csv")
    exp1_by_train = read_csv("exp1_symmetry_placement_realistic_k/exp1_by_train_statistics.csv")
    require(len(exp1_full) == len(digital), f"Realistic-K Exp. 1 full-summary row count mismatch: {len(exp1_full)}")
    require(bool(exp1_full["robust_positive"].all()), "Realistic-K Exp. 1 aggregate has non-robust settings")
    train400 = exp1_by_train[
        (exp1_by_train["config_id"].astype(str).str.zfill(4) == "1111")
        & (exp1_by_train["train_size"] == 400)
    ]
    require(len(train400) == len(digital), f"Realistic-K Exp. 1 train-400 row count mismatch: {len(train400)}")
    require(bool(train400["robust_positive"].all()), "Realistic-K Exp. 1 train-400 has non-robust settings")

    exp5_trials = read_csv("exp5_dissipative_spin_ring_realistic_k/exp5_trials.csv")
    require(len(exp5_trials) == len(spin) * 20 * 3 * 3 * 4 * 8, f"Realistic-K Exp. 5 row count mismatch: {len(exp5_trials)}")
    require(set(exp5_trials["dataset_key"].unique()) == spin, "Realistic-K Exp. 5 dataset set mismatch")
    require(exp5_trials["seed"].nunique() == 20, "Realistic-K Exp. 5 seed count mismatch")
    require(set(exp5_trials["train_size"].unique()) == {50, 100, 200, 400}, "Realistic-K Exp. 5 train sizes mismatch")
    require(set(exp5_trials["gamma"].unique()) == {0.0, 0.03, 0.08}, "Realistic-K Exp. 5 gamma set mismatch")
    require(set(exp5_trials["noise_condition"].unique()) == {"exact", "shot1024", "shot4096"}, "Realistic-K Exp. 5 noise set mismatch")
    exp5_train400 = read_csv("exp5_dissipative_spin_ring_realistic_k/exp5_train400_summary.csv")
    require(len(exp5_train400) == len(spin), f"Realistic-K Exp. 5 train-400 row count mismatch: {len(exp5_train400)}")
    require(set(exp5_train400["dataset_key"].unique()) == spin, "Realistic-K Exp. 5 train-400 dataset set mismatch")
    require(set(exp5_train400["train_size"].unique()) == {400}, "Realistic-K Exp. 5 paper summary is not fixed at train=400")
    require(bool(exp5_train400["robust_positive"].all()), "Realistic-K Exp. 5 train-400 has non-robust settings")
    require(bool((exp5_train400["robust_positive_cells"] == 9).all()), "Realistic-K Exp. 5 train-400 is not robust in all gamma/noise cells")
    matched_train400 = exp5_train400[exp5_train400["dataset_key"].isin(digital)]
    require(len(matched_train400) == len(digital), f"Realistic-K Exp. 5 matched train-400 row count mismatch: {len(matched_train400)}")
    require(bool(matched_train400["robust_positive"].all()), "Realistic-K Exp. 5 matched train-400 rows have non-robust settings")


def validate_publication_figures() -> None:
    names = [
        "fig-exp1",
        "fig-exp1-realistic-k",
        "fig-exp1-realistic-k-composite",
        "fig-exp1-k6-extra-juicy",
        "fig-exp2",
        "fig-exp2-overview-detail",
        "fig-exp2-realistic-k-matched-esn",
        "fig-exp2b",
        "fig-exp3",
        "fig-exp3-lorenz96-k10-composite",
        "fig-exp5-dissipative-spin-ring-realistic-k",
        "fig-timeseries",
        "fig-timeseries-column",
        "fig-timeseries-column-0-20",
        "fig-timeseries-style02-juicy",
        "fig-timeseries-style03-minimal-accent",
    ]
    for name in names:
        require_file(f"publication_figures/{name}.pdf")
        require_file(f"publication_figures/{name}.png")
        require_file(f"publication_figures/{name}.pgf")
    for idx in range(5):
        require_file(f"publication_figures/fig-exp3-img{idx}.png")
    for name in [
        "fig-exp4-timeseries-sim",
        "fig-exp4-hardware-timeseries",
    ]:
        require_file(f"publication_figures/{name}.pdf")
        require_file(f"publication_figures/{name}.png")


def main() -> None:
    validate_manifest()
    validate_exp1()
    validate_exp2()
    validate_exp2_matched_realistic()
    validate_exp3()
    validate_exp4()
    validate_exp5()
    validate_realistic_k_followup()
    validate_publication_figures()
    print("final reviewer package validation passed")


if __name__ == "__main__":
    main()
