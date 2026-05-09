# Reviewer-strengthening SymQRC experiments

This directory contains the reviewer-focused experiment bundle for realistic
noise, measurement grouping, resource estimates, scaling, Hamiltonian x
Observable diagnostics, and cross-dataset evidence classification.

The final saved reviewer-strengthening result set is
`results_journal_scaling_20seeds/`. It contains the 20 paired-seed Lorenz-96
scaling sweep for `K=8`, `K=10`, and `K=12`, all with train sizes
`100,200,400` and noise conditions `exact`, `gaussian64`, and `gate_nominal`.
The final cross-dataset rerun with the same 20-seed/noise protocol is in
`results_cross_dataset_20seeds/`.
See `FINAL_RESULTS.md` for the compact claim, artifact map, and manuscript
insertion notes.

## Quick commands

Smoke test:

```bash
python3 experiments/11_reviewer_strengthening/reviewer_strengthening_experiments.py \
  --profile smoke \
  --out_dir /tmp/symqrc_reviewer_smoke
```

Pilot run:

```bash
python3 experiments/11_reviewer_strengthening/reviewer_strengthening_experiments.py \
  --profile pilot
```

Journal scaling run:

```bash
python3 experiments/11_reviewer_strengthening/reviewer_strengthening_experiments.py \
  --profile journal_scaling \
  --skip_hxo \
  --out_dir experiments/11_reviewer_strengthening/results_journal_scaling
```

Journal scaling with 20 seeds for every K:

```bash
python3 experiments/11_reviewer_strengthening/reviewer_strengthening_experiments.py \
  --profile journal_scaling_20seeds \
  --skip_hxo \
  --out_dir experiments/11_reviewer_strengthening/results_journal_scaling_20seeds
```

Cross-dataset rerun with 20 seeds for every dataset:

```bash
python3 experiments/11_reviewer_strengthening/cross_dataset_20seed_experiments.py \
  --out_dir experiments/11_reviewer_strengthening/results_cross_dataset_20seeds \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_val 220 \
  --n_test 420
```

Regenerate the symmetry-isolation control table from the saved 20-seed
cross-dataset trials:

```bash
python3 experiments/11_reviewer_strengthening/symmetry_isolation_tables.py \
  --out_dir experiments/11_reviewer_strengthening/results_cross_dataset_20seeds
```

Cross-task Hamiltonian/Observable ladder with 20 seeds for every dataset:

```bash
python3 experiments/11_reviewer_strengthening/cross_task_ho_ablation_experiments.py \
  --out_dir experiments/11_reviewer_strengthening/results_cross_task_ho_ablation_20seeds \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_val 220 \
  --n_test 420 \
  --noise_conditions exact gaussian64 gate_nominal \
  --reuse_base_trials
```

Low-data Lorenz-96 QRC/ESN comparison:

```bash
python3 experiments/11_reviewer_strengthening/cross_task_ho_ablation_experiments.py \
  --out_dir experiments/11_reviewer_strengthening/results_lowdata_train10_100 \
  --datasets Lorenz96_K6 \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 \
  --noise_conditions exact \
  --no_reuse_base_trials

python3 experiments/11_reviewer_strengthening/esn_lorenz96_baseline.py \
  --out_dir experiments/11_reviewer_strengthening/results_lowdata_train10_100 \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 \
  --profiles feature_matched strong_200 \
  --grid quick \
  --plot_train_size 100

python3 experiments/11_reviewer_strengthening/esn_lorenz96_baseline.py \
  --out_dir experiments/11_reviewer_strengthening/results_lowdata_esn5000_stress \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 \
  --profiles strong_2000 strong_5000 \
  --grid quick \
  --plot_train_size 100

python3 experiments/11_reviewer_strengthening/summarize_esn5000_stress.py
```

Classical equivariant random-feature control:

```bash
python3 experiments/11_reviewer_strengthening/classical_equivariant_rf_ablation.py \
  --out_dir experiments/11_reviewer_strengthening/results_classical_equiv_rf_ablation_lowdata \
  --datasets Lorenz96_K6 \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 \
  --n_reps 3 \
  --scales 0.5 1.0 2.0 4.0 \
  --qrc_trials_path experiments/11_reviewer_strengthening/results_lowdata_train10_100/cross_task_ho_trials.csv

python3 experiments/11_reviewer_strengthening/classical_equivariant_rf_ablation.py \
  --out_dir experiments/11_reviewer_strengthening/results_classical_equiv_rf_ablation_cross_task \
  --datasets Lorenz96_K6 Lorenz96_K8 CoupledMapLattice_K6 Advection_K6 Burgers_K6 KuramotoSivashinsky_K8 MackeyGlass_wrongCyclic_K8 \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_reps 3 \
  --scales 0.5 1.0 2.0 4.0 \
  --qrc_trials_path experiments/11_reviewer_strengthening/results_cross_task_ho_ablation_20seeds/cross_task_ho_trials.csv
```

Full paper-grade run:

```bash
python3 experiments/11_reviewer_strengthening/reviewer_strengthening_experiments.py \
  --profile full
```

The full profile targets K=8 and K=10 with 20 paired seeds each, plus a K=12
pilot with 8 paired seeds and the HxO diagnostics. The
`journal_scaling_20seeds` profile is the frozen stronger scaling profile with
20 paired seeds for every reported K. These profiles can be slow because the
Hamiltonian feature map is still statevector-based.

## Outputs

- `noise_trials.csv`
- `noise_paired_vs_shared.csv`
- `noise_sensitivity.png`
- `measurement_groups.json`
- `resource_estimates.csv`
- `resource_report.md`
- `scaling_trials.csv`
- `scaling_paired_vs_shared.csv`
- `scaling_paired_vs_local_untied.csv`
- `hxo_trials.csv`
- `hxo_diagnostics.csv`
- `README_reviewer_strengthening.md`
- `journal_scaling_hamrich_summary.csv`
- `journal_scaling_hamrich_aggregate.csv`
- `cross_dataset_evidence_classification.csv`
- `cross_dataset_20seed_verdict.csv`
- `cross_dataset_20seed_by_noise.csv`
- `cross_dataset_20seed_hamrich_detail.csv`
- `cross_dataset_20seed_symmetry_isolation_summary.csv`
- `cross_dataset_20seed_symmetry_isolation_table.csv`
- `cross_dataset_20seed_symmetry_isolation_long.csv`
- `README_symmetry_isolation.md`
- `cross_task_ho_trials.csv`
- `cross_task_ho_summary.csv`
- `cross_task_ho_paired_vs_shared.csv`
- `cross_task_ho_paired_vs_local.csv`
- `cross_task_ho_ladder_summary.csv`
- `cross_task_ho_ladder_wide.csv`
- `cross_task_ho_ladder_detail.csv`
- `README_cross_task_ho_ablation.md`
- `lowdata_train10_100_key_table.csv`
- `lowdata_train10_100_ablation_summary.csv`
- `lowdata_train10_100_ablation_nrmse.png`
- `lowdata_train10_100_gains.png`
- `lowdata_train10_100_esn5000_key_table.csv`
- `lowdata_train10_100_esn5000_ablation_summary.csv`
- `lowdata_train10_100_esn5000_combined_trials.csv`
- `lowdata_train10_100_esn5000_nrmse.png`
- `lowdata_train10_100_esn5000_gains.png`
- `lorenz96_esn_vs_qrc_summary.csv`
- `lorenz96_esn_vs_qrc_paired.csv`
- `classical_equiv_rf_trials.csv`
- `classical_equiv_rf_combined_trials.csv`
- `classical_equiv_rf_summary.csv`
- `classical_equiv_rf_key_table.csv`
- `classical_equiv_rf_paired_vs_hamrich.csv`
- `classical_equiv_rf_equivariance.csv`
- `classical_equiv_rf_nrmse.png`
- `classical_equiv_rf_hamrich_vs_best_rf_gain.png`

## Saved result directories

- `results_journal_scaling_20seeds/`: final stronger scaling run, 20 paired
  seeds for K=8/K=10/K=12. Use this for the current manuscript claim.
- `results_cross_dataset_20seeds/`: final cross-dataset rerun with 20 paired
  seeds per dataset and the same exact/Gaussian/gate noise conditions.
- `results_cross_task_ho_ablation_20seeds/`: final cross-task
  Hamiltonian/Observable ladder, adding one-body, pairs, HamRich, and
  random-rich shared controls to every task under the matched 20-seed protocol.
- `results_lowdata_train10_100/`: Lorenz-96 K=6 low-data sweep with 20 seeds,
  train sizes 10-100, full QRC ladder, feature-matched ESN, and the combined
  ESN stress test up to 5000 recurrent states.
- `results_lowdata_esn5000_stress/`: raw ESN-2000/ESN-5000 stress-test sweep
  used by `summarize_esn5000_stress.py`.
- `results_classical_equiv_rf_ablation_lowdata/`: Lorenz-96 K=6 low-data
  control against 61-feature cyclic/equivariant classical random features.
- `results_classical_equiv_rf_ablation_cross_task/`: paper-split cross-task
  control against 61-feature cyclic/equivariant classical random features.
- `results_journal_scaling/`: earlier 10/10/4-seed scaling snapshot retained
  for reproducibility.

## Current claim boundary

The ESN stress test supports a bounded statement against non-symmetric
classical reservoirs. The stronger cyclic/equivariant classical RF control does
not support a quantum-specific performance advantage: it beats HamRich on all
Lorenz-96 low-data splits and on 19 of 21 cross-task paper splits. Use the
classical RF control as the source of truth when wording reviewer-facing claims.
