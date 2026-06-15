# Reproduce the Final Reviewer Experiments

This file is the shortest path from a fresh checkout to verifying or
re-running the final reviewer-strengthening experiments.

## What Is Final

The final package consists of five experiment lines:

| Experiment | Folder | Scope |
|---|---|---|
| Exp. 1 | `exp1_symmetry_placement_factorial/` | Cross-dataset `2^4` Encoding/Hamiltonian/Observable/Readout factorial. |
| Exp. 2 | `exp2_low_data_qrc_vs_esn/` | Cross-dataset low-data full-symmetry QRC versus ESN grid. |
| Exp. 3 | `exp3_quantum_feature_map_vs_cyclic_rf/` | Cross-dataset horizon/train quantum feature-map versus matched cyclic RF. |
| Exp. 4 | `exp4_measurement_visible_symmetry/` | Simulated hardware-style aligned observable assignment versus offline-scrambled observable assignment; optional IBM hardware pilot in a provenance subfolder. |
| Exp. 5 | `exp5_dissipative_spin_ring_validation/` | Supporting reset-based mean-field dissipative spin-ring QRC aligned-versus-scrambled check. |

Superseded Lorenz-only folders and pilot/scout artifacts were removed from the
final package. New paper claims should use only the final folders above.

## Fast Verification

Run this first. It checks that the saved results are complete, statistically
annotated, and plot-backed.

```bash
python3 experiments/final_reviewer_experiments/plot_publication_figures.py
python3 experiments/final_reviewer_experiments/sync_paper_figures.py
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
- Exp. 4 has `1080` trials: `1 dataset x 20 seeds x 3 train sizes x 3 noise conditions x (1 aligned + 5 scrambled assignments)`
- Exp. 5 has `69120` trials: `12 dataset/K settings x 20 seeds x 4 train sizes x 3 dephasing rates x 3 noise conditions x (aligned + cyclic shift + 5 scrambled assignments + scrambled mean)`
- if the optional Exp. 4 IBM hardware folder exists, its measurement plan,
  backend/layout/calibration metadata, job manifest, and collected analysis
  artifacts are checked according to the stage reached
- paired statistical CSVs exist and include CI, standard error, Wilcoxon `p`,
  BH `q`, win-rate, Cohen `dz`, and `robust_positive`
- Exp. 1/2/3/4 plots exist
- Exp. 5 supporting CSVs and PDF/PNG figure exist
- publication-ready PDF/PNG/PGF figures exist in `publication_figures/`
- prediction-trace variants are regenerated from the real final data/model
  pipeline rather than illustrative redrawn curves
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
python3 experiments/final_reviewer_experiments/sync_paper_figures.py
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

### Exp. 4

```bash
python3 experiments/final_reviewer_experiments/run_exp4_measurement_visible_symmetry.py \
  --out_dir experiments/final_reviewer_experiments/exp4_measurement_visible_symmetry \
  --dataset Advection_K6 \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180 \
  --noise_conditions exact shot1024 shot4096 \
  --n_scrambles 5
```

### Exp. 5

```bash
python3 experiments/final_reviewer_experiments/run_exp5_dissipative_spin_ring_validation.py
```

This supporting run covers the same 12 dataset/K settings as Exp. 1--3 with
20 reservoir seeds, train `50/100/200/400`, validation `160`, test `320`,
dephasing rates `0/0.03/0.08`, exact/1024/4096-shot feature noise, and five
fixed non-cyclic scrambled observable assignments. It is a reset-based
mean-field dissipative spin-ring simulation, not a full Lindblad-master-
equation or analog-hardware claim. The paper-facing figure and report use the
fixed `train_size=400` summary for a consistent protocol; the full
train/noise/gamma grid remains in the CSVs.

### Optional Exp. 4 IBM Hardware Pilot

This is not part of the long simulation run because it consumes IBM Open Plan
quota. It executes only one symmetric Full-QRC hardware circuit family and
builds aligned, cyclic-shifted, and non-cyclic scrambled feature assignments
offline from the same measured counts.

Default scope: `Advection_K6`, train `12`, validation `6`, test `12`, seed
`0`, `256` shots, five fixed scrambles, IBM account label
`default-ibm-quantum-platform`, preferred backend `ibm_marrakesh`.

```bash
python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py prepare
python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py submit
python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py collect --wait
python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py analyze
```

The default output folder is:

```text
experiments/final_reviewer_experiments/exp4_measurement_visible_symmetry/hardware_ibm_advection_k6_train12_val6_test12_256/
```

Important files:

- `measurement_plan.json`, `observable_feature_map.csv`, `circuit_manifest.csv`
- `hardware_preflight.json`, `backend_metadata.json`,
  `backend_calibration_snapshot.json`, `transpilation_metadata.json`
- `job_manifest.csv`, `counts.jsonl.gz`
- `raw_expectations.npz`, `feature_tensors.npz`
- `hardware_trials.csv`, `aligned_vs_scrambled.csv`,
  `aligned_vs_cyclic_shifted.csv`, `per_scramble.csv`
- `hardware_result_summary.csv`, `hardware_provenance_summary.csv`
- `plots/hardware_aligned_vs_scrambled.{pdf,png}`,
  `plots/hardware_timeseries_site2.{pdf,png}`

The saved completed pilot on `ibm_marrakesh` used `390` circuits in `2` jobs at
`256` shots. It produced aligned test NRMSE `0.0739`, cyclic-shifted NRMSE
`0.0582`, non-cyclic scrambled mean NRMSE `0.0918`, and a `+17.3%` aligned
gain versus the fixed non-cyclic scrambles. This is a mechanistic hardware
demonstration with identical raw counts for all assignments, not a hardware
quantum-advantage claim.

The runner never writes IBM tokens or credential files. It stores only the
saved account label, backend name, job ids, and hardware metadata required to
audit the run.

## Output Map

Use `ARTIFACT_MANIFEST.csv` for machine-readable artifact lookup. It lists the
purpose, existence, CSV row count, and plot count for every final result file.

Use `publication_figures/` for paper-ready PDF/PNG figures. PGF files are also
generated when a local LaTeX installation is available. Use
`sync_paper_figures.py` to copy the selected paper-facing PDFs into the paper
`gfx/` directory without touching the older audit PNGs under `gfx/results/`.

The paper-facing interpretation lives in `FINAL_REPORT.md`.

## Claim Boundary

This package is primarily a simulation package. Exp. 1--3 use exact
expectation-value quantum features; Exp. 4 additionally simulates finite-shot
measurement features for the aligned-vs-scrambled hardware control. Exp. 5
adds a reset-based mean-field dissipative spin-ring QRC implementation as supporting
evidence for the same measurement-visible symmetry mechanism. The
optional IBM pilot, when collected, is a mechanistic hardware validation with
full backend/layout/calibration/job/counts provenance. It supports:

1. a broad symmetry-placement design principle for QRC;
2. bounded matched-control quantum feature-map gains where paired statistics
   support them, especially on periodic advection;
3. a measurement-visible symmetry control where aligned observable assignment
   is tested against offline-scrambled assignment using the same measured
   feature tensor, simulated by default and optionally from IBM hardware counts.
4. a bounded two-implementation symmetry story: the aligned-vs-scrambled
   mechanism appears in the main gate-reservoir QRC and in the supporting
   reset-based mean-field dissipative spin-ring QRC, with the paper-facing
   report fixed at `train_size=400` and audited by the full grid.

It does not claim general quantum advantage, analog-hardware advantage, or full
Lindblad robustness.
