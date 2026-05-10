# Experiment 1: Cross-dataset E/H/O/R symmetry-placement factorial

## Question and claim

Question: where should cyclic symmetry be placed in the QRC pipeline?

Claim: full symmetry placement across encoding (`E`), Hamiltonian (`H`),
observable orbits (`O`), and readout (`R`) is the best end-to-end configuration
across all saved dataset/K settings. Observable orbits are the strongest
individual interface, but full EHOR alignment is the most reliable final model.

## Exact commands

```bash
python3 experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial.py \
  --out_dir experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial \
  --datasets Lorenz96_K6 Lorenz96_K8 Lorenz96_K10 Lorenz96_K12 CoupledMapLattice_K6 Advection_K6 KuramotoSivashinsky_K8 \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180

python3 experiments/11_reviewer_strengthening/plot_experiment_1_cross_dataset_ehor.py \
  --trials experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial/experiment_1_cross_dataset_ehor_factorial_trials.csv \
  --plot_dir experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial/plots_completed \
  --train_sizes 100 200 400 \
  --min_seeds 20
```

## Protocol

- Datasets: `Lorenz96_K6`, `Lorenz96_K8`, `Lorenz96_K10`, `Lorenz96_K12`, `CoupledMapLattice_K6`, `Advection_K6`, `KuramotoSivashinsky_K8`.
- Seeds: `20` paired seeds.
- Train sizes: `100`, `200`, `400`.
- Noise condition: `exact`.
- Factors: `E` cyclic encoding, `H` cyclic Hamiltonian, `O` rich Pauli-observable orbits, `R` shared cyclic readout.
- Baseline: `0000`, fully untied.
- Positive gain means lower NRMSE than `0000` on the same paired split.

## Compact verdict

| dataset | K | full symmetry gain | best EHOR |
|---|---:|---:|---:|
| Lorenz-96 | 6 | +19.50% | 1111 |
| Lorenz-96 | 8 | +5.28% | 1111 |
| Lorenz-96 | 10 | +18.25% | 1111 |
| Lorenz-96 | 12 | +16.17% | 1111 |
| Coupled Map Lattice | 6 | +33.05% | 1111 |
| Advection | 6 | +82.91% | 1111 |
| Kuramoto-Sivashinsky | 8 | +14.64% | 1111 |

Full symmetry is the best configuration in all seven dataset/K settings. The
complete 16-cell table is stored in
`experiment_1_cross_dataset_ehor_factorial_main_table_formatted.csv`.

## Produced files

- `experiment_1_cross_dataset_ehor_factorial_trials.csv`: 6720 paired trial rows.
- `experiment_1_cross_dataset_ehor_factorial_main_table.csv`: full numeric 16-cell table.
- `experiment_1_cross_dataset_ehor_factorial_main_table_formatted.csv`: paper-readable 16-cell table.
- `experiment_1_cross_dataset_ehor_factorial_by_train.csv`: train-split table.
- `experiment_1_cross_dataset_ehor_factorial_compact_summary.csv`: compact numeric verdict.
- `experiment_1_cross_dataset_ehor_factorial_compact_summary_formatted.csv`: compact formatted verdict.
- `experiment_1_cross_dataset_ehor_factorial_paired_vs_baseline.csv`: paired gain table.
- `plots_completed/`: per-dataset table plots, per-dataset gain plots, and the combined gain plot.
- `metadata.json`: run settings.
- `experiment_1_cross_dataset_ehor_factorial_run.log`: saved run log.

## Limitation

This experiment supports a symmetry-placement mechanism claim. It does not by
itself separate quantum feature-map effects from all possible classical
equivariant feature engineering; that control is handled in Experiment 3.
