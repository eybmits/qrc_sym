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

## Saved result directories

- `results_journal_scaling_20seeds/`: final stronger scaling run, 20 paired
  seeds for K=8/K=10/K=12. Use this for the current manuscript claim.
- `results_cross_dataset_20seeds/`: final cross-dataset rerun with 20 paired
  seeds per dataset and the same exact/Gaussian/gate noise conditions.
- `results_cross_task_ho_ablation_20seeds/`: final cross-task
  Hamiltonian/Observable ladder, adding one-body, pairs, HamRich, and
  random-rich shared controls to every task under the matched 20-seed protocol.
- `results_journal_scaling/`: earlier 10/10/4-seed scaling snapshot retained
  for reproducibility.
