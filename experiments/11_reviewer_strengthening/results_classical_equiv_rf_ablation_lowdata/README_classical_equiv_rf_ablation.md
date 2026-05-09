# Classical equivariant random-feature ablation

This ablation compares HamRich Sym-QRC to cyclic/equivariant classical random-feature maps with the same local cyclic patches, shared readout, ridge grid, train/test protocol, and 61 readout features. Each classical RF row uses 48 site-local nonlinear features plus 12 invariant context features formed by orbit-averaging shared local random features.

Positive HamRich gain means HamRich has lower NRMSE than the best classical RF control.

## Verdict

The stronger equivariant classical RF control beats HamRich on every Lorenz-96 K=6 low-data split. This rules out the stronger claim that the reported low-data effect is quantum-specific once a feature-matched cyclic/equivariant classical random-feature baseline is included. The defensible conclusion is narrower: the previous ESN result shows that generic non-symmetric reservoir capacity is not enough, but a well-engineered equivariant classical feature map explains the performance much better than HamRich on this protocol.

## Key Table

| dataset_key   | dataset   |   K |   train_size |   hamrich_nrmse |   classical_tanh_rf_nrmse |   classical_rff_nrmse |   classical_poly_rf_nrmse |   classical_best_rf_nrmse | best_classical_label          |   best_classical_nrmse |   hamrich_gain_vs_best_classical | hamrich_better_than_best_classical   |
|:--------------|:----------|----:|-------------:|----------------:|--------------------------:|----------------------:|--------------------------:|--------------------------:|:------------------------------|-----------------------:|---------------------------------:|:-------------------------------------|
| Lorenz96_K6   | Lorenz-96 |   6 |           10 |        0.267901 |                  0.126688 |              0.109113 |                  0.154181 |                  0.108484 | best classical equivariant RF |               0.108484 |                        -1.469492 | False                                |
| Lorenz96_K6   | Lorenz-96 |   6 |           20 |        0.262110 |                  0.106913 |              0.092066 |                  0.139907 |                  0.087970 | best classical equivariant RF |               0.087970 |                        -1.979530 | False                                |
| Lorenz96_K6   | Lorenz-96 |   6 |           30 |        0.254950 |                  0.089603 |              0.073004 |                  0.127217 |                  0.071341 | best classical equivariant RF |               0.071341 |                        -2.573657 | False                                |
| Lorenz96_K6   | Lorenz-96 |   6 |           40 |        0.242335 |                  0.070635 |              0.059492 |                  0.111919 |                  0.057613 | best classical equivariant RF |               0.057613 |                        -3.206241 | False                                |
| Lorenz96_K6   | Lorenz-96 |   6 |           50 |        0.235379 |                  0.061271 |              0.051290 |                  0.104648 |                  0.049487 | best classical equivariant RF |               0.049487 |                        -3.756401 | False                                |
| Lorenz96_K6   | Lorenz-96 |   6 |           60 |        0.231223 |                  0.060096 |              0.049877 |                  0.103359 |                  0.048296 | best classical equivariant RF |               0.048296 |                        -3.787634 | False                                |
| Lorenz96_K6   | Lorenz-96 |   6 |           70 |        0.226927 |                  0.057042 |              0.047526 |                  0.102018 |                  0.045838 | best classical equivariant RF |               0.045838 |                        -3.950647 | False                                |
| Lorenz96_K6   | Lorenz-96 |   6 |           80 |        0.225785 |                  0.056616 |              0.046367 |                  0.101325 |                  0.045079 | best classical equivariant RF |               0.045079 |                        -4.008630 | False                                |
| Lorenz96_K6   | Lorenz-96 |   6 |           90 |        0.224511 |                  0.055981 |              0.045355 |                  0.100824 |                  0.044270 | best classical equivariant RF |               0.044270 |                        -4.071380 | False                                |
| Lorenz96_K6   | Lorenz-96 |   6 |          100 |        0.224177 |                  0.055949 |              0.045347 |                  0.101180 |                  0.044323 | best classical equivariant RF |               0.044323 |                        -4.057790 | False                                |

## Equivariance Checks

| dataset_key   | dataset   |   K | family   |     scale |   rep |   feature_dim |   equivariance_error |
|:--------------|:----------|----:|:---------|----------:|------:|--------------:|---------------------:|
| Lorenz96_K6   | Lorenz-96 |   6 | tanh     | 5.000e-01 |     0 |            61 |            3.945e-17 |
| Lorenz96_K6   | Lorenz-96 |   6 | tanh     | 1.000e+00 |     0 |            61 |            3.261e-17 |
| Lorenz96_K6   | Lorenz-96 |   6 | tanh     | 2.000e+00 |     0 |            61 |            3.118e-17 |
| Lorenz96_K6   | Lorenz-96 |   6 | tanh     | 4.000e+00 |     0 |            61 |            2.292e-17 |
| Lorenz96_K6   | Lorenz-96 |   6 | rff      | 5.000e-01 |     0 |            61 |            3.630e-17 |
| Lorenz96_K6   | Lorenz-96 |   6 | rff      | 1.000e+00 |     0 |            61 |            2.528e-17 |
| Lorenz96_K6   | Lorenz-96 |   6 | rff      | 2.000e+00 |     0 |            61 |            2.545e-17 |
| Lorenz96_K6   | Lorenz-96 |   6 | rff      | 4.000e+00 |     0 |            61 |            2.377e-17 |
| Lorenz96_K6   | Lorenz-96 |   6 | poly     | 5.000e-01 |     0 |            61 |            3.389e-17 |
| Lorenz96_K6   | Lorenz-96 |   6 | poly     | 1.000e+00 |     0 |            61 |            3.010e-17 |
| Lorenz96_K6   | Lorenz-96 |   6 | poly     | 2.000e+00 |     0 |            61 |            2.784e-17 |
| Lorenz96_K6   | Lorenz-96 |   6 | poly     | 4.000e+00 |     0 |            61 |            2.479e-17 |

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
