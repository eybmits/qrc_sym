# Reproduce the Final Reviewer Experiments

This file is the shortest path from a fresh checkout to verifying or
re-running the final reviewer-strengthening experiments.

## What Is Final

The final package consists of exactly three experiment lines:

| Experiment | Folder | Scope |
|---|---|---|
| Exp. 1 | `exp1_symmetry_placement_factorial/` | Cross-dataset `2^4` Encoding/Hamiltonian/Observable/Readout factorial. |
| Exp. 2 | `exp2_low_data_qrc_vs_esn/` | Cross-dataset low-data full-symmetry QRC versus ESN grid. |
| Exp. 3 | `exp3_quantum_feature_map_vs_cyclic_rf/` | Cross-dataset horizon/train quantum feature-map versus matched cyclic RF. |

Superseded Lorenz-only folders and pilot/scout artifacts were removed from the
final package. New paper claims should use only the three cross-dataset folders
above.

## Fast Verification

Run this first. It checks that the saved results are complete, statistically
annotated, and plot-backed.

```bash
python3 experiments/final_reviewer_experiments/plot_publication_figures.py
python3 experiments/final_reviewer_experiments/plot_prediction_traces.py
python3 experiments/final_reviewer_experiments/validate_package.py
```

Expected final line:

```text
final reviewer package validation passed
```

The validator checks:

- Exp. 1 has `11520` trials: `12 datasets x 20 seeds x 3 train sizes x 16 EHOR configs`
- Exp. 2 has `16800` trials: `12 datasets x 20 seeds x 10 train sizes x 7 models`
- Exp. 3 has `194400` trials: `12 datasets x 20 seeds x 30 horizons x 9 train sizes x 3 models`
- paired statistical CSVs exist and include CI, standard error, Wilcoxon `p`,
  BH `q`, win-rate, Cohen `dz`, and `robust_positive`
- Exp. 1/2/3 plots exist
- publication-ready PDF/PNG/PGF figures exist in `publication_figures/`
- `ARTIFACT_MANIFEST.csv` points only to existing artifacts

## Full Reproduction

The full run is long. Use `caffeinate` on macOS. In detached Codex/terminal
sessions, `screen` is the most reliable wrapper:

```bash
mkdir -p experiments/final_reviewer_experiments/run_logs
screen -dmS symqrc_extended_review bash -lc \
  'cd /Users/superposition/Coding/qrc_sym && PYTHON_BIN=/Users/superposition/miniconda3/bin/python3 caffeinate -disu bash experiments/final_reviewer_experiments/run_all_final_experiments.sh > experiments/final_reviewer_experiments/run_logs/extended_reviewer_experiments.log 2>&1'
```

Monitor:

```bash
tail -f experiments/final_reviewer_experiments/run_logs/extended_reviewer_experiments.log
screen -ls
```

When the run finishes, validate:

```bash
python3 experiments/final_reviewer_experiments/plot_publication_figures.py
python3 experiments/final_reviewer_experiments/plot_prediction_traces.py
python3 experiments/final_reviewer_experiments/validate_package.py
```

## Re-run Individual Experiments

### Exp. 1

```bash
python3 experiments/final_reviewer_experiments/run_exp1_symmetry_placement.py \
  --out_dir experiments/final_reviewer_experiments/exp1_symmetry_placement_factorial \
  --datasets Lorenz96_K6 Lorenz96_K8 Lorenz96_K10 Lorenz96_K12 Advection_K6 Advection_K8 Advection_K10 Advection_K12 KuramotoSivashinsky_K6 KuramotoSivashinsky_K8 KuramotoSivashinsky_K10 KuramotoSivashinsky_K12 \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180

python3 experiments/final_reviewer_experiments/add_exp1_statistics.py \
  --out_dir experiments/final_reviewer_experiments/exp1_symmetry_placement_factorial
```

### Exp. 2

```bash
python3 experiments/final_reviewer_experiments/run_exp2_low_data_qrc_vs_esn.py \
  --out_dir experiments/final_reviewer_experiments/exp2_low_data_qrc_vs_esn \
  --datasets Lorenz96_K6 Lorenz96_K8 Lorenz96_K10 Lorenz96_K12 Advection_K6 Advection_K8 Advection_K10 Advection_K12 KuramotoSivashinsky_K6 KuramotoSivashinsky_K8 KuramotoSivashinsky_K10 KuramotoSivashinsky_K12 \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 \
  --profiles feature_matched strong_200 strong_500 strong_1000 strong_2000 strong_5000 \
  --grid quick \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180
```

### Exp. 3

```bash
python3 experiments/final_reviewer_experiments/run_exp3_quantum_feature_map.py \
  --out_dir experiments/final_reviewer_experiments/exp3_quantum_feature_map_vs_cyclic_rf \
  --datasets Lorenz96_K6 Lorenz96_K8 Lorenz96_K10 Lorenz96_K12 Advection_K6 Advection_K8 Advection_K10 Advection_K12 KuramotoSivashinsky_K6 KuramotoSivashinsky_K8 KuramotoSivashinsky_K10 KuramotoSivashinsky_K12 \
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

## Output Map

Use `ARTIFACT_MANIFEST.csv` for machine-readable artifact lookup. It lists the
purpose, existence, CSV row count, and plot count for every final result file.

Use `publication_figures/` for paper-ready PDF/PNG figures. PGF files are also
generated when a local LaTeX installation is available.

The paper-facing interpretation lives in `FINAL_REPORT.md`.

## Claim Boundary

This package is an exact-expectation simulation package. It supports:

1. a broad symmetry-placement design principle for QRC;
2. bounded matched-control quantum feature-map gains where paired statistics
   support them, especially on periodic advection.

It does not claim hardware execution, noise robustness, or general quantum
advantage.
