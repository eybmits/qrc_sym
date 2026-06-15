# Final reviewer-strengthening experiments

This directory is the reviewer-facing SymQRC evidence package. The final
structure is organized around five experiment lines, now with paired
statistical evidence tables rather than mean-only reporting.

Canonical documentation:

- `REPRODUCE.md`: short human-facing quickstart for validating or re-running
  the final package.
- `FINAL_REPORT.md`: self-contained methods, baselines, statistical
  protocol, result verdict tables, claim boundaries, and validation counts.
- `ARTIFACT_MANIFEST.csv`: machine-readable index of final CSV/plot/report
  artifacts, including row counts for CSV outputs.
- `validate_package.py`: machine-facing validation script with row-count,
  column, statistical-table, and plot-existence checks.
- `plot_publication_figures.py`: publication-figure renderer for Exp. 1--3,
  the realistic-K Exp. 1/5 paper figures, and static Exp. 4 paper copies,
  using only the final CSVs/provenance
  artifacts and writing PDF/PNG/PGF outputs to `publication_figures/`.
- `sync_paper_figures.py`: deterministic copy step for the selected
  paper-facing PDFs from `publication_figures/` into
  `paper/v3_final/symqrc_paper_v3/gfx/`.
- `publication_figures/FIGURE_REFERENCES.md`: stable figure filenames,
  suggested LaTeX labels, and copy-paste captions for later paper references.
- `plot_prediction_traces.py`: publication-figure renderer for the compact
  QRC-vs-Sym-QRC prediction-trace panels. The trace variants are regenerated
  from the same final data/model pipeline used for the saved experiments; they
  are not hand-drawn illustrative curves.
- `run_exp4_ibm_measurement_visible_symmetry.py`: optional IBM hardware
  pilot for Exp. 4 with saved backend, layout, calibration, job, counts, and
  transpilation provenance.
- `run_exp5_dissipative_spin_ring_validation.py`: supporting reset-based
  dissipative spin-ring QRC validation of the aligned-versus-scrambled
  measurement-visible symmetry mechanism.

The directory is intentionally final-only. Pilot/scout folders, Lorenz-only
intermediate result folders, old `results_*` directories, and obsolete helper
scripts were removed. The remaining Python files are either one of the five
final experiment runners, a plotting/statistics/validation entrypoint, or a
shared helper imported by those runners.

## Final experiment map

| Experiment | Question | Final folder | Main evidence |
|---|---|---|---|
| 1 | Where should cyclic symmetry be placed in QRC? | `exp1_symmetry_placement_factorial/` | Full `2^4` E/H/O/R factorial across 12 dataset/K settings, 20 seeds, train `100/200/400`. |
| 2 | Is full-symmetry QRC sample-efficient against strong ESNs in low data? | `exp2_low_data_qrc_vs_esn/` | Same 12 dataset/K settings, 20 paired seeds, train `10..100`, ESN feature-matched through ESN-5000. |
| 3 | Is there a bounded quantum feature-map gain under matched cyclic RF controls? | `exp3_quantum_feature_map_vs_cyclic_rf/` | Same 12 dataset/K settings, 20 paired seeds, horizon `1..30`, train `10/20/50/100/200/400/800/1000/1200`, equal candidate budget against cyclic RF-61. |
| 4 | Is symmetry still useful when the same measured observable pool is scrambled before readout? | `exp4_measurement_visible_symmetry/` | Simulated hardware-style control on Advection `K=6`, 20 paired seeds, train `100/200/400`, exact/1024/4096-shot features, five fixed non-cyclic scrambled assignments. Optional IBM pilot: one real Full-QRC hardware run, aligned/cyclic/scrambled variants built offline from the same counts. |
| 5 | Does the same mechanism survive in a second QRC implementation? | `exp5_dissipative_spin_ring_validation/` | Supporting reset-based mean-field dissipative spin-ring QRC on the same 12 dataset/K settings, 20 seeds, train `50/100/200/400`, gamma `0/0.03/0.08`, exact/1024/4096-shot feature noise, five fixed scrambled assignments. |

The twelve main dataset/K settings are three periodic task families at
`K=6,8,10,12`:

- `Lorenz96_K6`
- `Lorenz96_K8`
- `Lorenz96_K10`
- `Lorenz96_K12`
- `Advection_K6`
- `Advection_K8`
- `Advection_K10`
- `Advection_K12`
- `KuramotoSivashinsky_K6`
- `KuramotoSivashinsky_K8`
- `KuramotoSivashinsky_K10`
- `KuramotoSivashinsky_K12`

`CoupledMapLattice_K6` remains available in the data helpers as a stress-test,
but it is not part of the final main grid because its absolute NRMSE is poor
despite a positive relative symmetry-placement gain.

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

## Paper-facing interpretation

- Exp. 1 is the main symmetry-placement result: all 12 dataset/K settings show
  positive full-symmetry gains over the all-untied QRC baseline; 11 satisfy the
  strict robust-positive criterion, while Kuramoto-Sivashinsky `K=6` is
  borderline-positive under the conservative CI rule.
- Exp. 2 is the low-data sample-efficiency result: full-symmetry QRC is
  strongest on advection and remains broadly positive on Kuramoto-Sivashinsky,
  with Lorenz-96 showing a more mixed low-data regime.
- Exp. 3 is the matched-control quantum feature-map result: gains are localized
  rather than global, strongest on advection, and present only in bounded
  horizon/train cells for Lorenz-96. This is not a general quantum-advantage
  claim.
- Exp. 4 is the simulated hardware-control preparation: aligned observable
  assignment is compared against offline-scrambled assignments built from the
  same simulated measurement tensor. This tests measurement-visible symmetry
  without changing feature count, measured Pauli pool, circuit depth, shot
  count, split, ridge grid, or noise exposure.
- Exp. 5 is a supporting two-implementation check: the same aligned-versus-
  scrambled mechanism is tested in a reset-based mean-field dissipative
  spin-ring QRC across the same 12 dataset/K settings. The paper-facing
  protocol fixes `train_size=400` for every setting; all 12 settings are
  robust-positive, and each is robust in all 9 gamma/noise cells. The full
  train/noise/gamma grid is retained in the CSVs and validator. This supports a
  bounded symmetry-design principle, not a universal advantage claim.
- The optional Exp. 4 IBM pilot is a mechanistic hardware validation of the
  same idea. It does not compare two hardware circuits: it executes one
  symmetric Full-QRC circuit family and reuses the same raw counts to build
  aligned, cyclic-shifted, and non-cyclic scrambled feature assignments
  offline.

## One-command full run

The long run is intended to be launched under `caffeinate`. In the Codex
desktop environment, use `screen` so the process is detached from the current
tool call:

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

## Experiment 1: symmetry-placement factorial

Claim: symmetry placement is strongest when encoding, Hamiltonian, observable
orbits, and readout are aligned jointly. The observable layer is the largest
single interface, while full EHOR symmetry is the best end-to-end configuration
in the saved dataset/K settings.

Run:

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

Key files:

- `exp1_symmetry_placement_factorial/exp1_trials.csv`
- `exp1_symmetry_placement_factorial/exp1_paired_statistics.csv`
- `exp1_symmetry_placement_factorial/exp1_by_train_statistics.csv`
- `exp1_symmetry_placement_factorial/exp1_full_symmetry_statistics.csv`
- `exp1_symmetry_placement_factorial/plots/exp1_full_symmetry_gain_ci.png`

## Experiment 2: low-data QRC vs ESN

Claim: in low-data regimes, full-symmetry QRC can be more sample-efficient
than strong ESN baselines. The cross-dataset version reports where this holds
robustly and where it does not.

Run:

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

Key files:

- `exp2_low_data_qrc_vs_esn/exp2_trials.csv`
- `exp2_low_data_qrc_vs_esn/exp2_paired_vs_esn.csv`
- `exp2_low_data_qrc_vs_esn/exp2_best_esn.csv`
- `exp2_low_data_qrc_vs_esn/exp2_dataset_summary.csv`
- `exp2_low_data_qrc_vs_esn/plots/`

## Experiment 3: quantum feature-map gain

Claim: if a quantum feature-map contribution exists beyond cyclic feature
engineering, it must survive a matched cyclic RF control with the same feature
count, shared readout, ridge protocol, seeds, splits, and validation-selected
candidate budget. The cross-dataset version reports bounded robust cells rather
than a blanket quantum-advantage claim.

Run:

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

Key files:

- `exp3_quantum_feature_map_vs_cyclic_rf/exp3_trials.csv`
- `exp3_quantum_feature_map_vs_cyclic_rf/exp3_summary.csv`
- `exp3_quantum_feature_map_vs_cyclic_rf/exp3_paired_vs_rf.csv`
- `exp3_quantum_feature_map_vs_cyclic_rf/exp3_robust_positive_cells.csv`
- `exp3_quantum_feature_map_vs_cyclic_rf/exp3_dataset_summary.csv`
- `exp3_quantum_feature_map_vs_cyclic_rf/plots/`

## Experiment 4: measurement-visible symmetry control

Claim: on a hardware-style measurement pipeline, the observable-orbit pool is
most useful when the measured expectation values are assigned to the site-wise
readout in a symmetry-compatible order. The aligned and scrambled models use
the same simulated Hamiltonian QRC feature tensor; scrambling is an offline
non-cyclic derangement of measured feature channels.

Run:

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

Key files:

- `exp4_measurement_visible_symmetry/exp4_trials.csv`
- `exp4_measurement_visible_symmetry/exp4_scrambled_mean_trials.csv`
- `exp4_measurement_visible_symmetry/exp4_paired_aligned_vs_scrambled_mean.csv`
- `exp4_measurement_visible_symmetry/exp4_by_train_statistics.csv`
- `exp4_measurement_visible_symmetry/exp4_per_scramble_statistics.csv`
- `exp4_measurement_visible_symmetry/scramble_plans.json`
- `exp4_measurement_visible_symmetry/plots/`

Completed IBM hardware pilot:

```bash
python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py prepare
python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py submit
python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py collect --wait
python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py analyze
```

Default hardware scope: `Advection_K6`, train `12`, validation `6`, test
`12`, seed `0`, `256` shots, five fixed scrambles. This is the completed
Open-Plan pilot that fits comfortably into a 10-minute hardware budget. The
runner uses the saved IBM account label `default-ibm-quantum-platform`, prefers
`ibm_marrakesh`, chunks `390` circuits into two jobs, and aborts rather than
silently changing the shot count or dataset.

Hardware pilot files are stored in
`exp4_measurement_visible_symmetry/hardware_ibm_advection_k6_train12_val6_test12_256/`.
That folder includes the measurement plan, observable-to-feature mapping,
backend metadata, selected physical-qubit calibration snapshot, transpilation
metadata, job manifest, raw counts, raw expectations, feature tensors, and
aligned-vs-scrambled analysis files when collection is complete. No IBM token
or credential file is written.

Current real-hardware result: on `ibm_marrakesh`, aligned observable assignment
achieves test NRMSE `0.0739` versus non-cyclic scrambled mean `0.0918`, a
`+17.3%` relative NRMSE gain over the five fixed scrambles. This is a
mechanistic hardware demonstration, not a hardware quantum-advantage claim.

## Validation

Use this after completed runs:

```bash
python3 experiments/final_reviewer_experiments/plot_publication_figures.py
python3 experiments/final_reviewer_experiments/sync_paper_figures.py
python3 experiments/final_reviewer_experiments/plot_prediction_traces.py
python3 -m compileall -q experiments/final_reviewer_experiments
python3 experiments/final_reviewer_experiments/validate_package.py

python3 - <<'PY'
import pandas as pd
from pathlib import Path

root = Path("experiments/final_reviewer_experiments")

exp1 = pd.read_csv(root / "exp1_symmetry_placement_factorial" / "exp1_trials.csv")
assert len(exp1) == 12 * 20 * 3 * 16
assert exp1["dataset_key"].nunique() == 12
assert exp1["seed"].nunique() == 20
assert exp1["train_size"].nunique() == 3
assert exp1["config_id"].astype(str).str.zfill(4).nunique() == 16
assert (root / "exp1_symmetry_placement_factorial" / "exp1_full_symmetry_statistics.csv").exists()

exp2 = pd.read_csv(root / "exp2_low_data_qrc_vs_esn" / "exp2_trials.csv")
assert exp2["dataset_key"].nunique() == 12
assert exp2["seed"].nunique() == 20
assert set(exp2["train_size"].unique()) == set(range(10, 101, 10))
assert {"full_symmetry_1111_qrc", "esn_strong_5000"}.issubset(set(exp2["model"]))

exp3 = pd.read_csv(root / "exp3_quantum_feature_map_vs_cyclic_rf" / "exp3_trials.csv")
assert exp3["dataset_key"].nunique() == 12
assert exp3["seed"].nunique() == 20
assert set(exp3["horizon"].unique()) == set(range(1, 31))
assert {10, 20, 50, 100, 200, 400, 800, 1000, 1200}.issubset(set(exp3["train_size"]))
assert {"ham_cyclic_rich_context_qrc_best_grid", "classical_equiv_rf_best_61"}.issubset(set(exp3["model"]))

exp4 = pd.read_csv(root / "exp4_measurement_visible_symmetry" / "exp4_trials.csv")
assert len(exp4) == 20 * 3 * 3 * 6
assert set(exp4["dataset_key"].unique()) == {"Advection_K6"}
assert set(exp4["noise_condition"].unique()) == {"exact", "shot1024", "shot4096"}
assert {"aligned_observable_assignment_qrc", "scrambled_observable_assignment_qrc"}.issubset(set(exp4["model"]))
print("extended reviewer package checks passed")
PY
```

## Claim boundary

The package supports three separate claim types. First, symmetry-aware QRC is best
understood as a joint placement problem across encoding, Hamiltonian dynamics,
observable orbits, and readout. Second, any quantum feature-map gain is reported
only as a bounded matched-control result in the cells where paired statistics
support it. Third, the simulated measurement-visible symmetry control tests
aligned versus scrambled observable assignment without changing the measured
feature pool. If the optional IBM pilot is collected, it is framed only as a
mechanistic hardware validation of measurement-visible symmetry under identical
hardware counts, not as a hardware quantum-advantage claim. The package does
not claim general quantum advantage.
