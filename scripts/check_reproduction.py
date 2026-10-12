#!/usr/bin/env python3
"""Recompute saved results and one full paper-seed simulation without writing artifacts.

The default checks need only requirements.txt, no LaTeX, data download, or QPU.
Use --cached-only to omit the simulated seed. Numerical tolerances allow small
BLAS/platform rounding differences; they are not statistical acceptance bands.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = ROOT / "experiments" / "paper_experiments"
sys.path.insert(0, str(EXPERIMENTS))

import run_exp1_minimal_orbit_audit as audit
import run_exp4_ibm_k8_10seed_hardware as hardware
import statistics_utils as stats
from make_paper_tables import make_ehor_table
from weatherbench_statistics import seed_cluster_bootstrap


def check_cached_results() -> None:
    exp1 = EXPERIMENTS / "exp1_minimal_orbit_full_61"
    trials = pd.read_csv(exp1 / "exp1_trials.csv", dtype={"EHOR": str, "config_id": str})
    actual = audit.build_summary_table(audit.build_dataset_table(trials))
    expected = pd.read_csv(exp1 / "minimal_orbit_ehor_summary.csv", dtype={"EHOR": str})
    pd.testing.assert_frame_equal(actual, expected, check_dtype=False, rtol=1e-10, atol=1e-12)
    print("PASS: all 16 factorial summary rows recomputed from 14,400 saved trials", flush=True)

    table = (ROOT / "paper" / "qai2026" / "txt" / "generated_exp1_ehor_summary.tex").read_text()
    if make_ehor_table() != table:
        raise AssertionError("generated paper table differs from its checked source")
    print("PASS: paper table regenerated exactly", flush=True)

    paired, _, _ = hardware.load_seed_rows(range(10))
    baseline = paired["baseline_mean_nrmse"].to_numpy(dtype=float)
    model = paired["model_mean_nrmse"].to_numpy(dtype=float)
    recomputed = stats.paired_stats(baseline, model, seed=20260625, n_boot=10_000)
    recorded = pd.read_csv(hardware.AGG_DIR / "hardware_10seed_summary.csv").iloc[0]
    for field, value in recomputed.items():
        np.testing.assert_allclose(value, float(recorded[field]), rtol=1e-10, atol=1e-12,
                                   err_msg=f"hardware aggregate: {field}")
    print("PASS: IBM gain and bootstrap statistics recomputed from 10 saved seed pairs", flush=True)

    weather = EXPERIMENTS / "exp7_weatherbench_realdata_stress" / "dataefficiency"
    frame = pd.read_csv(weather / "datasweep_paired.csv", dtype={"config": str})
    frame = frame[frame["config"] == "1111"]
    recorded = json.loads((weather / "datasweep_seed_cluster_summary.json").read_text())
    for key, subset in (
        ("full_sweep", frame),
        ("conservative_subset", frame[frame["train_size"].isin([20, 40, 80])]),
    ):
        mean, low, high, per_seed = seed_cluster_bootstrap(
            subset, np.random.default_rng(20260710), n_boot=10_000
        )
        reference = recorded[key]
        for field, value in (("mean_gain_fraction", mean), ("ci95_low_fraction", low),
                             ("ci95_high_fraction", high)):
            np.testing.assert_allclose(value, reference[field], rtol=1e-10, atol=1e-12,
                                       err_msg=f"WeatherBench {key}: {field}")
        if len(per_seed) != reference["seed_clusters"]:
            raise AssertionError(f"WeatherBench {key}: changed cluster count")
    print("PASS: both WeatherBench estimates and seed-cluster intervals recomputed", flush=True)


def check_paper_seed() -> None:
    # Exact paper split/seed; small enough for CI, unlike the complete 100-seed grid.
    args = audit.parse_args([
        "--datasets", "Advection_K8", "--n_seeds", "1", "--train_sizes", "100",
        "--n_val", "80", "--n_test", "160", "--batch_size", "180", "--no_resume",
    ])
    actual, _ = audit.compute_trials(args)
    recorded = pd.read_csv(
        EXPERIMENTS / "exp1_minimal_orbit_full_61" / "exp1_trials.csv",
        dtype={"config_id": str},
    )
    expected = recorded[(recorded["dataset_key"] == "Advection_K8") & (recorded["seed"] == 0)]
    actual = actual.set_index("config_id").sort_index()
    expected = expected.set_index("config_id").sort_index()
    if len(actual) != 16 or not actual.index.equals(expected.index):
        raise AssertionError("paper-seed simulation must cover all 16 EHOR configurations")
    for field in ("nrmse", "alpha", "feature_dim", "readout_params", "fixed_random_params"):
        np.testing.assert_allclose(actual[field], expected[field], rtol=1e-7, atol=1e-10,
                                   err_msg=f"paper seed: {field}")
    print("PASS: simulated Advection K=8 seed 0 matches all 16 recorded paper rows", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cached-only", action="store_true", help="skip the paper-seed simulation")
    args = parser.parse_args()
    check_cached_results()
    if not args.cached_only:
        check_paper_seed()
    print("Reproduction checks passed. No scientific artifacts written and no hardware jobs submitted.")


if __name__ == "__main__":
    main()
