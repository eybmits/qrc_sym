# Classical equivariant random-feature ablation

This ablation compares HamRich Sym-QRC to cyclic/equivariant classical random-feature maps with the same local cyclic patches, shared readout, ridge grid, train/test protocol, and 61 readout features. Each classical RF row uses 48 site-local nonlinear features plus 12 invariant context features formed by orbit-averaging shared local random features.

Positive HamRich gain means HamRich has lower NRMSE than the best classical RF control.

## Verdict

HamRich beats the best 61-feature cyclic/equivariant classical RF control on 3 of 9 settings: Burgers_K6@50, Burgers_K6@150, Burgers_K6@500. It loses on 6 settings, so any quantum-specific performance claim must be restricted to the positive cells.

## Key Table

| dataset_key   | dataset   |   K |   train_size |   hamrich_nrmse |   classical_tanh_rf_nrmse |   classical_rff_nrmse |   classical_poly_rf_nrmse |   classical_best_rf_nrmse | best_classical_label                |   best_classical_nrmse |   hamrich_gain_vs_best_classical | hamrich_better_than_best_classical   |
|:--------------|:----------|----:|-------------:|----------------:|--------------------------:|----------------------:|--------------------------:|--------------------------:|:------------------------------------|-----------------------:|---------------------------------:|:-------------------------------------|
| Burgers_K6    | Burgers   |   6 |           50 |        0.002057 |                  0.002132 |              0.002321 |                  0.003047 |                  0.002299 | classical equivariant tanh RF       |               0.002132 |                         0.035260 | True                                 |
| Burgers_K6    | Burgers   |   6 |          100 |        0.005295 |                  0.003748 |              0.002929 |                  0.002753 |                  0.002851 | classical equivariant polynomial RF |               0.002753 |                        -0.923442 | False                                |
| Burgers_K6    | Burgers   |   6 |          150 |        0.002721 |                  0.003117 |              0.002777 |                  0.003331 |                  0.003117 | classical equivariant RFF           |               0.002777 |                         0.020006 | True                                 |
| Burgers_K6    | Burgers   |   6 |          200 |        0.002266 |                  0.002533 |              0.002135 |                  0.003368 |                  0.002453 | classical equivariant RFF           |               0.002135 |                        -0.061424 | False                                |
| Burgers_K6    | Burgers   |   6 |          250 |        0.002311 |                  0.002387 |              0.002036 |                  0.003056 |                  0.002664 | classical equivariant RFF           |               0.002036 |                        -0.135064 | False                                |
| Burgers_K6    | Burgers   |   6 |          300 |        0.002454 |                  0.001947 |              0.002352 |                  0.003257 |                  0.002335 | classical equivariant tanh RF       |               0.001947 |                        -0.260307 | False                                |
| Burgers_K6    | Burgers   |   6 |          350 |        0.002482 |                  0.001812 |              0.002061 |                  0.002955 |                  0.002370 | classical equivariant tanh RF       |               0.001812 |                        -0.369973 | False                                |
| Burgers_K6    | Burgers   |   6 |          400 |        0.002287 |                  0.002000 |              0.001984 |                  0.002812 |                  0.002443 | classical equivariant RFF           |               0.001984 |                        -0.152588 | False                                |
| Burgers_K6    | Burgers   |   6 |          500 |        0.002198 |                  0.002732 |              0.002723 |                  0.002979 |                  0.003648 | classical equivariant RFF           |               0.002723 |                         0.192705 | True                                 |

## Equivariance Checks

| dataset_key   | dataset   |   K | family   |     scale |   rep |   feature_dim |   equivariance_error |
|:--------------|:----------|----:|:---------|----------:|------:|--------------:|---------------------:|
| Burgers_K6    | Burgers   |   6 | tanh     | 5.000e-01 |     0 |            61 |            3.333e-17 |
| Burgers_K6    | Burgers   |   6 | tanh     | 1.000e+00 |     0 |            61 |            2.578e-17 |
| Burgers_K6    | Burgers   |   6 | tanh     | 2.000e+00 |     0 |            61 |            2.195e-17 |
| Burgers_K6    | Burgers   |   6 | tanh     | 4.000e+00 |     0 |            61 |            1.914e-17 |
| Burgers_K6    | Burgers   |   6 | rff      | 5.000e-01 |     0 |            61 |            3.307e-17 |
| Burgers_K6    | Burgers   |   6 | rff      | 1.000e+00 |     0 |            61 |            2.733e-17 |
| Burgers_K6    | Burgers   |   6 | rff      | 2.000e+00 |     0 |            61 |            2.610e-17 |
| Burgers_K6    | Burgers   |   6 | rff      | 4.000e+00 |     0 |            61 |            2.803e-17 |
| Burgers_K6    | Burgers   |   6 | poly     | 5.000e-01 |     0 |            61 |            3.356e-17 |
| Burgers_K6    | Burgers   |   6 | poly     | 1.000e+00 |     0 |            61 |            2.725e-17 |
| Burgers_K6    | Burgers   |   6 | poly     | 2.000e+00 |     0 |            61 |            2.529e-17 |
| Burgers_K6    | Burgers   |   6 | poly     | 4.000e+00 |     0 |            61 |            1.796e-17 |

## Files

- `classical_equiv_rf_trials.csv`
- `classical_equiv_rf_combined_trials.csv`
- `classical_equiv_rf_summary.csv`
- `classical_equiv_rf_paired_vs_hamrich.csv`
- `classical_equiv_rf_paired_vs_best_rf.csv`
- `classical_equiv_rf_key_table.csv`
- `classical_equiv_rf_equivariance.csv`
- `classical_equiv_rf_nrmse.png`
- `classical_equiv_rf_hamrich_vs_best_rf_gain.png`
