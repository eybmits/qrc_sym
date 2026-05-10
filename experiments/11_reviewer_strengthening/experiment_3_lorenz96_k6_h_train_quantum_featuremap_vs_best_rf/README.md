# Experiment 3: Lorenz-96 K=6 quantum feature-map gain vs matched cyclic RF

## Question and claim

Question: after matching cyclic structure, shared readout, feature count,
ridge protocol, random-feature selection budget, seeds, and splits, does the
Hamiltonian quantum feature map contribute more than classical equivariant
random features?

Claim: on Lorenz-96 `K=6`, the answer is yes in a localized regime, not
globally. The strongest robust cell is `h=11`, `train=50`, where the
validation-selected quantum feature map reaches NRMSE `0.7765` versus `0.8135`
for the best matched cyclic RF baseline, a `+4.46%` relative gain.

## Exact command

```bash
python3 experiments/11_reviewer_strengthening/lorenz_quantum_grid_vs_rf_search.py \
  --out_dir experiments/11_reviewer_strengthening/experiment_3_lorenz96_k6_h_train_quantum_featuremap_vs_best_rf \
  --K 6 \
  --horizons 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 \
  --train_sizes 10 20 50 100 200 400 800 1000 1200 \
  --n_seeds 20 \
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

## Protocol

- Dataset: Lorenz-96.
- System size: `K=6`.
- Horizons: `1..30`.
- Train sizes: `10`, `20`, `50`, `100`, `200`, `400`, `800`, `1000`, `1200`.
- Seeds: `20` paired seeds per horizon/train cell.
- Quantum candidates: `36` validation-selected Sym-QRC Hamiltonian maps.
- Classical RF candidates: `36` validation-selected cyclic random-feature maps.
- Validation/test: `220/420`.
- Robust-positive gate: positive absolute gain, positive bootstrap lower CI, win rate `>= 0.70`, Wilcoxon `p < 0.05`.

## Compact verdict

- Raw positive cells: `53/270`.
- Robust positive cells: `11/270`.
- Best robust cell with quantum NRMSE below `1`: `h=11`, `train=50`, `+4.46%`.
- Robust mid-horizon cluster: `h=11..14`, `train=50`.

Top robust cells:

| horizon | train | quantum NRMSE | best RF NRMSE | relative gain | win rate | Wilcoxon p |
|---:|---:|---:|---:|---:|---:|---:|
| 11 | 50 | 0.7765 | 0.8135 | +4.46% | 0.80 | 0.0004 |
| 13 | 50 | 0.8357 | 0.8672 | +3.58% | 0.90 | 0.0003 |
| 12 | 50 | 0.8093 | 0.8394 | +3.53% | 0.80 | 0.0009 |
| 14 | 50 | 0.8585 | 0.8817 | +2.60% | 0.90 | 0.0027 |

## Produced files

- `experiment_3_k6_h_train_quantum_vs_best_rf_20seed_long.csv`: final paired grid table.
- `experiment_3_k6_h_train_gain_percent_wide.csv`: gain heatmap source table.
- `experiment_3_k6_h_train_quantum_nrmse_wide.csv`: quantum NRMSE grid.
- `experiment_3_k6_h_train_best_rf_nrmse_wide.csv`: best RF NRMSE grid.
- `experiment_3_k6_robust_positive_cells.csv`: robust-positive cells.
- `experiment_3_k6_raw_positive_cells.csv`: raw positive cells.
- `experiment_3_k6_by_horizon_summary.csv`: horizon aggregate.
- `experiment_3_k6_by_train_summary.csv`: train-size aggregate.
- `experiment_3_k6_h_train_gain_heatmap_20seed.png`: final heatmap.
- `lorenz_quantum_grid_vs_rf_trials.csv`: raw candidate-level trials.
- `lorenz_quantum_grid_vs_rf_summary.csv`: raw model summary.
- `lorenz_quantum_grid_vs_rf_paired.csv`: raw paired quantum-vs-RF table.
- `metadata.json`: run settings.

## Limitation

The result is a bounded quantum feature-map gain, not a global quantum
advantage. Most horizon/train cells are not positive; the paper claim should
emphasize the localized regime and the matched-control design.
