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


def validate_reproducibility_files() -> None:
    required = [
        "REPRODUCE.md",
        "ARTIFACT_MANIFEST.csv",
        "ARTIFACT_CHECKSUMS.sha256",
        "write_artifact_checksums.py",
        "../../requirements.txt",
        "../../environment.yml",
        "../../reproduce_all.py",
    ]
    for rel in required:
        require_file(rel)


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


def validate_exp1_minimal_orbit() -> None:
    paper_grid = set(cross.PAPER_DIGITAL_DATASETS)
    root = "exp1_minimal_orbit_full_61"
    trials = read_csv(f"{root}/exp1_trials.csv")
    require(len(trials) == len(paper_grid) * 20 * 16, f"Fixed-61 Exp. 1 row count mismatch: {len(trials)}")
    require(set(trials["dataset_key"].unique()) == paper_grid, "Fixed-61 Exp. 1 dataset set mismatch")
    require(trials["seed"].nunique() == 20, "Fixed-61 Exp. 1 seed count mismatch")
    require(set(trials["train_size"].unique()) == {100}, "Fixed-61 Exp. 1 train sizes mismatch")
    require(trials["config_id"].astype(str).str.zfill(4).nunique() == 16, "Fixed-61 Exp. 1 EHOR config count mismatch")
    require(set(trials["feature_dim"].unique()) == {61}, "Fixed-61 Exp. 1 feature dimension is not fixed at 61")
    require(set(trials["measurement_assignment"].unique()) == {"orbit", "scrambled"}, "Fixed-61 Exp. 1 measurement assignments mismatch")

    table = read_csv(f"{root}/exp1_factorial_table.csv")
    paired = read_csv(f"{root}/exp1_paired_statistics.csv")
    by_train = read_csv(f"{root}/exp1_by_train_statistics.csv")
    summary = read_csv(f"{root}/minimal_orbit_ehor_summary.csv")
    require(len(table) == len(paper_grid) * 16, f"Fixed-61 Exp. 1 table row count mismatch: {len(table)}")
    require(len(paired) == len(paper_grid) * 15, f"Fixed-61 Exp. 1 paired row count mismatch: {len(paired)}")
    require(len(by_train) == len(paper_grid) * 15, f"Fixed-61 Exp. 1 by-train row count mismatch: {len(by_train)}")
    require(len(summary) == 16, f"Fixed-61 Exp. 1 summary row count mismatch: {len(summary)}")
    require_columns(paired, STAT_COLUMNS, "Fixed-61 Exp. 1 paired tests")
    require_columns(by_train, STAT_COLUMNS, "Fixed-61 Exp. 1 by-train tests")
    require(set(table["feature_dim"].unique()) == {61}, "Fixed-61 Exp. 1 table is not fixed at 61 features")

    full = summary[summary["EHOR"].astype(str).str.zfill(4) == "1111"]
    require(len(full) == 1, "Fixed-61 Exp. 1 missing full 1111 summary row")
    require(str(full["Pos."].iloc[0]) == f"{len(paper_grid)}/{len(paper_grid)}", "Fixed-61 Exp. 1 full row is not positive in all settings")
    require(float(full["Rank"].iloc[0]) == float(summary["Rank"].astype(float).min()), "Fixed-61 Exp. 1 full row is not best-ranked on average")
    require_file(f"{root}/generated_minimal_orbit_ehor_summary.tex")
    require_file("../../paper/qai2026/txt/generated_exp1_ehor_summary.tex")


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


def _validate_exp4_hardware_run(
    hw_rel: str,
    *,
    expected_dataset: str,
    expected_k: int,
    expected_observables: int,
    expected_groups: int,
    expected_circuits: int,
    require_timeseries_plot: bool,
) -> None:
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
    require(plan["K"] == expected_k, f"{hw_rel} K mismatch")
    require(plan["dataset"] == expected_dataset, f"{hw_rel} dataset mismatch")
    require(plan["feature_dim"] == 61, f"{hw_rel} feature dimension mismatch")
    require(plan["observable_count_total"] == expected_observables, f"{hw_rel} observable count mismatch")
    require(plan["measurement_group_count"] == expected_groups, f"{hw_rel} measurement group count mismatch")
    require(plan["train_size"] == 12 and plan["n_val"] == 6 and plan["n_test"] == 12, f"{hw_rel} split mismatch")
    require(plan["total_samples"] == 30, f"{hw_rel} sample count mismatch")
    require(plan["circuit_count"] == expected_circuits, f"{hw_rel} circuit count mismatch")
    require(plan["shots"] == 256, f"{hw_rel} shot count mismatch")

    circuit_manifest = pd.read_csv(hw / "circuit_manifest.csv")
    require(len(circuit_manifest) == expected_circuits, f"{hw_rel} circuit manifest count mismatch")
    require(circuit_manifest["sample_index"].nunique() == 30, f"{hw_rel} sample count mismatch")
    require(circuit_manifest["group_id"].nunique() == expected_groups, f"{hw_rel} group count mismatch")

    if (hw / "job_manifest.csv").exists():
        jobs = pd.read_csv(hw / "job_manifest.csv")
        require(len(jobs) == 2, f"{hw_rel} job count mismatch")
        require(jobs["n_circuits"].sum() == expected_circuits, f"{hw_rel} submitted circuit total mismatch")
        require(set(jobs["shots"].unique()) == {256}, f"{hw_rel} job shots mismatch")
        if "status_final" in jobs.columns:
            require(set(jobs["status_final"].astype(str).unique()) == {"DONE"}, f"{hw_rel} jobs are not all DONE")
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
        ]:
            require_file(f"{hw_rel}/{name}")
        if require_timeseries_plot:
            require_file(f"{hw_rel}/plots/hardware_timeseries_site2.pdf")
            require_file(f"{hw_rel}/plots/hardware_timeseries_site2.png")
        trials = pd.read_csv(hw / "hardware_trials.csv")
        require(set(trials["model"].unique()) == {
            "hardware_aligned_observable_assignment_qrc",
            "hardware_cyclic_shifted_observable_assignment_qrc",
            "hardware_scrambled_observable_assignment_qrc",
        }, f"{hw_rel} model set mismatch")
        require(len(trials) == 7, f"{hw_rel} trial count mismatch")
        require(len(trials[trials["model"] == "hardware_scrambled_observable_assignment_qrc"]) == 5, f"{hw_rel} scramble count mismatch")
        paired = pd.read_csv(hw / "aligned_vs_scrambled.csv")
        require(len(paired) == 1, f"{hw_rel} paired summary row count mismatch")
        require(float(paired["relative_gain"].iloc[0]) > 0.0, f"{hw_rel} aligned-vs-scrambled gain is not positive")


def validate_exp4_hardware_optional() -> None:
    _validate_exp4_hardware_run(
        "exp4_measurement_visible_symmetry/hardware_ibm_advection_k6_train12_val6_test12_256",
        expected_dataset="Advection_K6",
        expected_k=6,
        expected_observables=360,
        expected_groups=13,
        expected_circuits=390,
        require_timeseries_plot=True,
    )
    _validate_exp4_hardware_run(
        "exp4_measurement_visible_symmetry/hardware_ibm_advection_k8_train12_val6_test12_256",
        expected_dataset="Advection_K8",
        expected_k=8,
        expected_observables=480,
        expected_groups=11,
        expected_circuits=330,
        require_timeseries_plot=False,
    )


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


def validate_realistic_k_followup() -> None:
    digital = set(cross.DIGITAL_REALISTIC_DATASETS)
    spin = set(cross.SPIN_REALISTIC_DATASETS)
    require(digital.issubset(spin), "Realistic-K spin sweep must contain the digital dataset/K set")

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


def validate_exp6_measurement_budget_control() -> None:
    metadata_path = ROOT / "exp6_measurement_budget_control" / "metadata.json"
    require(metadata_path.exists(), "missing file: exp6_measurement_budget_control/metadata.json")
    with metadata_path.open("r", encoding="utf-8") as fh:
        metadata = json.load(fh)
    digital = set(metadata["datasets"])
    reps = set(metadata["budget_datasets"])
    require(digital.issubset(set(cross.PAPER_DIGITAL_DATASETS)), "Exp. 6 dataset set is not a subset of the digital grid")

    trials = read_csv("exp6_measurement_budget_control/exp6_trials.csv")
    require(len(trials) == len(digital) * 20 * 3 * 7, f"Exp. 6 trial row count mismatch: {len(trials)}")
    require(set(trials["dataset_key"].unique()) == digital, "Exp. 6 dataset set mismatch")
    require(trials["seed"].nunique() == 20, "Exp. 6 seed count mismatch")
    require(set(trials["train_size"].unique()) == {100, 200, 400}, "Exp. 6 train sizes mismatch")
    require(set(trials["noise_condition"].unique()) == {"exact"}, "Exp. 6 noise condition mismatch")
    require(set(trials["model"].unique()) == {"O-aligned-61", "O-scrambled-61", "O-random-61"}, "Exp. 6 model set mismatch")
    require(set(trials["feature_dim"].unique()) == {61}, "Exp. 6 feature dimension mismatch")
    require(set(trials["readout_params"].unique()) == {61}, "Exp. 6 readout parameter mismatch")
    require(set(trials["E"].unique()) == {1} and set(trials["H"].unique()) == {1} and set(trials["R"].unique()) == {1}, "Exp. 6 is not fixed at E=H=R=1")
    scrambled = trials[trials["model"] == "O-scrambled-61"]
    require(set(scrambled["scramble_id"].unique()) == {0, 1, 2, 3, 4}, "Exp. 6 scramble ids mismatch")

    mean_trials = read_csv("exp6_measurement_budget_control/exp6_scrambled_mean_trials.csv")
    require(len(mean_trials) == len(digital) * 20 * 3 * 3, f"Exp. 6 mean-trial row count mismatch: {len(mean_trials)}")
    require(set(mean_trials["model"].unique()) == {"O-aligned-61", "O-scrambled-61-mean", "O-random-61"}, "Exp. 6 mean-trial model set mismatch")

    paired_scrambled = read_csv("exp6_measurement_budget_control/exp6_paired_aligned_vs_scrambled.csv")
    paired_random = read_csv("exp6_measurement_budget_control/exp6_paired_aligned_vs_random.csv")
    require(len(paired_scrambled) == len(digital) * 3, f"Exp. 6 scrambled paired row count mismatch: {len(paired_scrambled)}")
    require(len(paired_random) == len(digital) * 3, f"Exp. 6 random paired row count mismatch: {len(paired_random)}")
    require_columns(paired_scrambled, STAT_COLUMNS, "Exp. 6 aligned-vs-scrambled tests")
    require_columns(paired_random, STAT_COLUMNS, "Exp. 6 aligned-vs-random tests")

    budget_trials = read_csv("exp6_measurement_budget_control/exp6_budget_trials.csv")
    require(len(budget_trials) == len(reps) * 20 * 3 * 5 * 2, f"Exp. 6 budget trial row count mismatch: {len(budget_trials)}")
    require(set(budget_trials["dataset_key"].unique()) == reps, "Exp. 6 budget dataset set mismatch")
    require(set(budget_trials["feature_budget_m"].unique()) == {4, 8, 16, 32, 61}, "Exp. 6 budget set mismatch")
    require(set(budget_trials["model"].unique()) == {"aligned-m", "random-m"}, "Exp. 6 budget model set mismatch")
    budget_curve = read_csv("exp6_measurement_budget_control/exp6_budget_curve.csv")
    require(len(budget_curve) == len(reps) * 5, f"Exp. 6 budget curve row count mismatch: {len(budget_curve)}")
    require_columns(budget_curve, STAT_COLUMNS, "Exp. 6 budget paired tests")

    train400 = read_csv("exp6_measurement_budget_control/exp6_train400_summary.csv")
    require(len(train400) == len(digital), f"Exp. 6 train-400 summary row count mismatch: {len(train400)}")
    require(set(train400["dataset_key"].unique()) == digital, "Exp. 6 train-400 dataset set mismatch")
    require({"aligned_gain_vs_scrambled", "aligned_gain_vs_random"}.issubset(train400.columns), "Exp. 6 train-400 summary missing gain columns")

    equiv = read_csv("exp6_measurement_budget_control/exp6_equivariance_errors.csv")
    require(len(equiv) == len(digital) * 20 * 7 + len(reps) * 20 * 5 * 2, f"Exp. 6 equivariance row count mismatch: {len(equiv)}")
    require(bool((equiv["equivariance_error"] >= 0.0).all()), "Exp. 6 equivariance error has negative values")
    require_file("exp6_measurement_budget_control/scramble_plans.json")
    require_file("exp6_measurement_budget_control/random_observable_specs.json")
    require_file("exp6_measurement_budget_control/metadata.json")
    require_file("exp6_measurement_budget_control/README.md")
    require_file("../../paper/qai2026/txt/generated_exp1_ehor_summary.tex")
    require_file("../../paper/qai2026/txt/generated_exp6_o_budget.tex")


def validate_publication_figures() -> None:
    names = [
        "fig-exp1-realistic-k-composite",
        "fig-timeseries",
        "fig-exp6-measurement-budget-control",
    ]
    for name in names:
        require_file(f"publication_figures/{name}.pdf")
        require_file(f"publication_figures/{name}.png")
        require_file(f"publication_figures/{name}.pgf")
    require_file("publication_figures/fig_timeseries_trace_data.csv")
    require_file("publication_figures/fig_timeseries_summary.csv")


def main() -> None:
    validate_manifest()
    validate_reproducibility_files()
    validate_exp1()
    validate_exp1_minimal_orbit()
    validate_exp4()
    validate_exp5()
    validate_realistic_k_followup()
    validate_exp6_measurement_budget_control()
    validate_publication_figures()
    print("package validation passed")


if __name__ == "__main__":
    main()
