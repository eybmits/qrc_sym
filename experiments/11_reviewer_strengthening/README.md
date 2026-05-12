# Final reviewer-strengthening experiments

This directory is the reviewer-facing SymQRC evidence package. The final
structure is organized around three experiment lines, now with paired
statistical evidence tables rather than mean-only reporting.

Canonical documentation:

- `REPRODUCE.md`: short human-facing quickstart for validating or re-running
  the final package.
- `FINAL_EXPERIMENT_REPORT.md`: self-contained methods, baselines, statistical
  protocol, result verdict tables, claim boundaries, and validation counts.
- `RESULTS_MANIFEST.csv`: machine-readable index of final CSV/plot/report
  artifacts, including row counts for CSV outputs.
- `validate_final_package.py`: machine-facing validation script with row-count,
  column, statistical-table, and plot-existence checks.

The directory is intentionally final-only. Pilot/scout folders, Lorenz-only
intermediate result folders, old `results_*` directories, and obsolete helper
scripts were removed. The remaining Python files are either one of the three
final experiment runners, a plotting/statistics/validation entrypoint, or a
shared helper imported by those runners.

## Final experiment map

| Experiment | Question | Final folder | Main evidence |
|---|---|---|---|
| 1 | Where should cyclic symmetry be placed in QRC? | `experiment_1_cross_dataset_ehor_factorial/` | Full `2^4` E/H/O/R factorial across 7 dataset/K settings, 20 seeds, train `100/200/400`. |
| 2 | Is full-symmetry QRC sample-efficient against strong ESNs in low data? | `experiment_2_cross_dataset_lowdata_fullsym_vs_esn/` | Same 7 dataset/K settings, 20 paired seeds, train `10..100`, ESN feature-matched through ESN-5000. |
| 3 | Is there a bounded quantum feature-map gain under matched cyclic RF controls? | `experiment_3_cross_dataset_h_train_quantum_featuremap_vs_best_rf/` | Same 7 dataset/K settings, 20 paired seeds, horizon `1..30`, train `10/20/50/100/200/400/800/1000/1200`, equal candidate budget against cyclic RF-61. |

The seven dataset/K settings are:

- `Lorenz96_K6`
- `Lorenz96_K8`
- `Lorenz96_K10`
- `Lorenz96_K12`
- `CoupledMapLattice_K6`
- `Advection_K6`
- `KuramotoSivashinsky_K8`

## Statistical reporting

All new paired evidence tables report:

- paired seed count
- mean NRMSE for baseline and tested model
- absolute and relative gain
- standard error
- paired bootstrap 95% confidence interval
- Wilcoxon signed-rank p-value
- Benjamini-Hochberg q-value
- paired win-rate
- paired Cohen `dz`
- `robust_positive`, defined as positive mean gain, positive lower 95% CI,
  `q < 0.05`, and win-rate at least `0.70`

Positive gain always means the SymQRC/quantum model has lower NRMSE than the
comparison model.

## One-command full run

The long run is intended to be launched under `caffeinate`. In the Codex
desktop environment, use `screen` so the process is detached from the current
tool call:

```bash
mkdir -p experiments/11_reviewer_strengthening/run_logs
screen -dmS symqrc_extended_review bash -lc \
  'cd /Users/superposition/Coding/qrc_sym && PYTHON_BIN=/Users/superposition/miniconda3/bin/python3 caffeinate -disu bash experiments/11_reviewer_strengthening/run_extended_reviewer_experiments_caffeinated.sh > experiments/11_reviewer_strengthening/run_logs/extended_reviewer_experiments.log 2>&1'
```

Monitor:

```bash
tail -f experiments/11_reviewer_strengthening/run_logs/extended_reviewer_experiments.log
screen -ls
```

## Experiment 1: symmetry-placement factorial

Claim: symmetry placement is strongest when encoding, Hamiltonian, observable
orbits, and readout are aligned jointly. The observable layer is the largest
single interface, while full EHOR symmetry is the best end-to-end configuration
in the saved dataset/K settings.

Run:

```bash
python3 experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial.py \
  --out_dir experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial \
  --datasets Lorenz96_K6 Lorenz96_K8 Lorenz96_K10 Lorenz96_K12 CoupledMapLattice_K6 Advection_K6 KuramotoSivashinsky_K8 \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180

python3 experiments/11_reviewer_strengthening/experiment_1_add_statistical_evidence.py \
  --out_dir experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial

python3 experiments/11_reviewer_strengthening/plot_experiment_1_cross_dataset_ehor.py \
  --trials experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial/experiment_1_cross_dataset_ehor_factorial_trials.csv \
  --plot_dir experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial/plots_completed \
  --train_sizes 100 200 400 \
  --min_seeds 20
```

Key files:

- `experiment_1_cross_dataset_ehor_factorial/experiment_1_cross_dataset_ehor_factorial_trials.csv`
- `experiment_1_cross_dataset_ehor_factorial/experiment_1_cross_dataset_ehor_factorial_statistical_tests.csv`
- `experiment_1_cross_dataset_ehor_factorial/experiment_1_cross_dataset_ehor_factorial_by_train_statistical_tests.csv`
- `experiment_1_cross_dataset_ehor_factorial/experiment_1_cross_dataset_ehor_factorial_full_symmetry_stats.csv`
- `experiment_1_cross_dataset_ehor_factorial/plots_completed/experiment_1_full_symmetry_gain_ci.png`

## Experiment 2: low-data QRC vs ESN

Claim: in low-data regimes, full-symmetry QRC can be more sample-efficient
than strong ESN baselines. The cross-dataset version reports where this holds
robustly and where it does not.

Run:

```bash
python3 experiments/11_reviewer_strengthening/experiment_2_cross_dataset_lowdata_fullsym_vs_esn.py \
  --out_dir experiments/11_reviewer_strengthening/experiment_2_cross_dataset_lowdata_fullsym_vs_esn \
  --datasets Lorenz96_K6 Lorenz96_K8 Lorenz96_K10 Lorenz96_K12 CoupledMapLattice_K6 Advection_K6 KuramotoSivashinsky_K8 \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 \
  --profiles feature_matched strong_200 strong_500 strong_1000 strong_2000 strong_5000 \
  --grid quick \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180
```

Key files:

- `experiment_2_cross_dataset_lowdata_fullsym_vs_esn/experiment_2_cross_dataset_lowdata_trials.csv`
- `experiment_2_cross_dataset_lowdata_fullsym_vs_esn/experiment_2_cross_dataset_lowdata_paired_vs_esn.csv`
- `experiment_2_cross_dataset_lowdata_fullsym_vs_esn/experiment_2_cross_dataset_lowdata_best_esn.csv`
- `experiment_2_cross_dataset_lowdata_fullsym_vs_esn/experiment_2_cross_dataset_lowdata_dataset_summary.csv`
- `experiment_2_cross_dataset_lowdata_fullsym_vs_esn/plots/`

## Experiment 3: quantum feature-map gain

Claim: if a quantum feature-map contribution exists beyond cyclic feature
engineering, it must survive a matched cyclic RF control with the same feature
count, shared readout, ridge protocol, seeds, splits, and validation-selected
candidate budget. The cross-dataset version reports bounded robust cells rather
than a blanket quantum-advantage claim.

Run:

```bash
python3 experiments/11_reviewer_strengthening/experiment_3_cross_dataset_h_train_quantum_featuremap_vs_best_rf.py \
  --out_dir experiments/11_reviewer_strengthening/experiment_3_cross_dataset_h_train_quantum_featuremap_vs_best_rf \
  --datasets Lorenz96_K6 Lorenz96_K8 Lorenz96_K10 Lorenz96_K12 CoupledMapLattice_K6 Advection_K6 KuramotoSivashinsky_K8 \
  --n_seeds 20 \
  --horizons 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 \
  --train_sizes 10 20 50 100 200 400 800 1000 1200 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 80 \
  --depths 1 2 3 \
  --enc_scales 0.5 1.0 1.5 2.0 \
  --ham_scales 0.5 1.0 1.5 \
  --quantum_reps 1 \
  --rf_scales 0.5 1.0 2.0 4.0 \
  --rf_reps 3
```

Key files:

- `experiment_3_cross_dataset_h_train_quantum_featuremap_vs_best_rf/experiment_3_cross_dataset_quantum_vs_best_rf_trials.csv`
- `experiment_3_cross_dataset_h_train_quantum_featuremap_vs_best_rf/experiment_3_cross_dataset_quantum_vs_best_rf_summary.csv`
- `experiment_3_cross_dataset_h_train_quantum_featuremap_vs_best_rf/experiment_3_cross_dataset_quantum_vs_best_rf_paired.csv`
- `experiment_3_cross_dataset_h_train_quantum_featuremap_vs_best_rf/experiment_3_cross_dataset_quantum_vs_best_rf_robust_positive_cells.csv`
- `experiment_3_cross_dataset_h_train_quantum_featuremap_vs_best_rf/experiment_3_cross_dataset_quantum_vs_best_rf_dataset_summary.csv`
- `experiment_3_cross_dataset_h_train_quantum_featuremap_vs_best_rf/plots/`

## Validation

Use this after completed runs:

```bash
python3 -m compileall -q experiments/11_reviewer_strengthening
python3 experiments/11_reviewer_strengthening/validate_final_package.py

python3 - <<'PY'
import pandas as pd
from pathlib import Path

root = Path("experiments/11_reviewer_strengthening")

exp1 = pd.read_csv(root / "experiment_1_cross_dataset_ehor_factorial" / "experiment_1_cross_dataset_ehor_factorial_trials.csv")
assert len(exp1) == 7 * 20 * 3 * 16
assert exp1["dataset_key"].nunique() == 7
assert exp1["seed"].nunique() == 20
assert exp1["train_size"].nunique() == 3
assert exp1["config_id"].astype(str).str.zfill(4).nunique() == 16
assert (root / "experiment_1_cross_dataset_ehor_factorial" / "experiment_1_cross_dataset_ehor_factorial_full_symmetry_stats.csv").exists()

exp2 = pd.read_csv(root / "experiment_2_cross_dataset_lowdata_fullsym_vs_esn" / "experiment_2_cross_dataset_lowdata_trials.csv")
assert exp2["dataset_key"].nunique() == 7
assert exp2["seed"].nunique() == 20
assert set(exp2["train_size"].unique()) == set(range(10, 101, 10))
assert {"full_symmetry_1111_qrc", "esn_strong_5000"}.issubset(set(exp2["model"]))

exp3 = pd.read_csv(root / "experiment_3_cross_dataset_h_train_quantum_featuremap_vs_best_rf" / "experiment_3_cross_dataset_quantum_vs_best_rf_trials.csv")
assert exp3["dataset_key"].nunique() == 7
assert exp3["seed"].nunique() == 20
assert set(exp3["horizon"].unique()) == set(range(1, 31))
assert {10, 20, 50, 100, 200, 400, 800, 1000, 1200}.issubset(set(exp3["train_size"]))
assert {"ham_cyclic_rich_context_qrc_best_grid", "classical_equiv_rf_best_61"}.issubset(set(exp3["model"]))
print("extended reviewer package checks passed")
PY
```

## Claim boundary

The package supports two separate claim types. First, symmetry-aware QRC is best
understood as a joint placement problem across encoding, Hamiltonian dynamics,
observable orbits, and readout. Second, any quantum feature-map gain is reported
only as a bounded matched-control result in the cells where paired statistics
support it. The package does not claim general quantum advantage.
