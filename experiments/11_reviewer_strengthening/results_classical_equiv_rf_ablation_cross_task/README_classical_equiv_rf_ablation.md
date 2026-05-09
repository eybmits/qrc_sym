# Classical equivariant random-feature ablation

This ablation compares HamRich Sym-QRC to cyclic/equivariant classical random-feature maps with the same local cyclic patches, shared readout, ridge grid, train/test protocol, and 61 readout features. Each classical RF row uses 48 site-local nonlinear features plus 12 invariant context features formed by orbit-averaging shared local random features.

Positive HamRich gain means HamRich has lower NRMSE than the best classical RF control.

## Verdict

Across the paper-split cross-task protocol, HamRich beats the best 61-feature cyclic/equivariant classical RF control only on Burgers at train sizes 200 and 400. It loses on the remaining 19 of 21 dataset/train settings, including Lorenz-96 K=6/K=8 and the wrong-symmetry Mackey-Glass control. This makes the reviewer objection substantive: the current evidence supports symmetry-aware equivariant feature design, not a quantum-specific performance advantage over matched classical equivariant features.

## Key Table

| dataset_key                | dataset                   |   K |   train_size |   hamrich_nrmse |   classical_tanh_rf_nrmse |   classical_rff_nrmse |   classical_poly_rf_nrmse |   classical_best_rf_nrmse | best_classical_label                |   best_classical_nrmse |   hamrich_gain_vs_best_classical | hamrich_better_than_best_classical   |
|:---------------------------|:--------------------------|----:|-------------:|----------------:|--------------------------:|----------------------:|--------------------------:|--------------------------:|:------------------------------------|-----------------------:|---------------------------------:|:-------------------------------------|
| Advection_K6               | Advection                 |   6 |          100 |        0.012454 |                  0.010986 |              0.010605 |                  0.012732 |                  0.010509 | best classical equivariant RF       |               0.010509 |                        -0.185091 | False                                |
| Advection_K6               | Advection                 |   6 |          200 |        0.012399 |                  0.010906 |              0.010513 |                  0.012665 |                  0.010429 | best classical equivariant RF       |               0.010429 |                        -0.188947 | False                                |
| Advection_K6               | Advection                 |   6 |          400 |        0.012297 |                  0.010810 |              0.010423 |                  0.012552 |                  0.010338 | best classical equivariant RF       |               0.010338 |                        -0.189485 | False                                |
| Burgers_K6                 | Burgers                   |   6 |          100 |        0.004547 |                  0.005265 |              0.003515 |                  0.002880 |                  0.004310 | classical equivariant polynomial RF |               0.002880 |                        -0.579048 | False                                |
| Burgers_K6                 | Burgers                   |   6 |          200 |        0.002031 |                  0.004380 |              0.003400 |                  0.004751 |                  0.004754 | classical equivariant RFF           |               0.003400 |                         0.402679 | True                                 |
| Burgers_K6                 | Burgers                   |   6 |          400 |        0.002405 |                  0.004408 |              0.003669 |                  0.004552 |                  0.005107 | classical equivariant RFF           |               0.003669 |                         0.344558 | True                                 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 |          100 |        1.232537 |                  0.115913 |              0.088829 |                  0.498223 |                  0.080742 | best classical equivariant RF       |               0.080742 |                       -14.265176 | False                                |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 |          200 |        1.209099 |                  0.112518 |              0.085916 |                  0.487630 |                  0.078260 | best classical equivariant RF       |               0.078260 |                       -14.449855 | False                                |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 |          400 |        1.219475 |                  0.113360 |              0.086370 |                  0.490290 |                  0.078017 | best classical equivariant RF       |               0.078017 |                       -14.630880 | False                                |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 |          100 |        0.021336 |                  0.020266 |              0.020495 |                  0.019434 |                  0.019487 | classical equivariant polynomial RF |               0.019434 |                        -0.097897 | False                                |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 |          200 |        0.020697 |                  0.017130 |              0.016938 |                  0.017457 |                  0.016713 | best classical equivariant RF       |               0.016713 |                        -0.238356 | False                                |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 |          400 |        0.019937 |                  0.014002 |              0.012765 |                  0.015460 |                  0.012682 | best classical equivariant RF       |               0.012682 |                        -0.572112 | False                                |
| Lorenz96_K6                | Lorenz-96                 |   6 |          100 |        0.222197 |                  0.059644 |              0.048749 |                  0.105182 |                  0.047650 | best classical equivariant RF       |               0.047650 |                        -3.663114 | False                                |
| Lorenz96_K6                | Lorenz-96                 |   6 |          200 |        0.221088 |                  0.058957 |              0.048034 |                  0.105157 |                  0.046864 | best classical equivariant RF       |               0.046864 |                        -3.717613 | False                                |
| Lorenz96_K6                | Lorenz-96                 |   6 |          400 |        0.222391 |                  0.059380 |              0.048815 |                  0.106106 |                  0.047486 | best classical equivariant RF       |               0.047486 |                        -3.683288 | False                                |
| Lorenz96_K8                | Lorenz-96                 |   8 |          100 |        0.253267 |                  0.107838 |              0.089421 |                  0.145292 |                  0.088885 | best classical equivariant RF       |               0.088885 |                        -1.849378 | False                                |
| Lorenz96_K8                | Lorenz-96                 |   8 |          200 |        0.253172 |                  0.107659 |              0.086537 |                  0.144704 |                  0.086208 | best classical equivariant RF       |               0.086208 |                        -1.936779 | False                                |
| Lorenz96_K8                | Lorenz-96                 |   8 |          400 |        0.238700 |                  0.067145 |              0.056000 |                  0.110989 |                  0.055445 | best classical equivariant RF       |               0.055445 |                        -3.305122 | False                                |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 |          100 |        0.118968 |                  0.073005 |              0.074934 |                  0.083315 |                  0.070706 | best classical equivariant RF       |               0.070706 |                        -0.682565 | False                                |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 |          200 |        0.114456 |                  0.068780 |              0.068717 |                  0.078610 |                  0.066707 | best classical equivariant RF       |               0.066707 |                        -0.715788 | False                                |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 |          400 |        0.111923 |                  0.067014 |              0.067673 |                  0.076487 |                  0.065468 | best classical equivariant RF       |               0.065468 |                        -0.709578 | False                                |

## Equivariance Checks

| dataset_key                | dataset                   |   K | family   |     scale |   rep |   feature_dim |   equivariance_error |
|:---------------------------|:--------------------------|----:|:---------|----------:|------:|--------------:|---------------------:|
| Lorenz96_K6                | Lorenz-96                 |   6 | tanh     | 5.000e-01 |     0 |            61 |            3.936e-17 |
| Lorenz96_K6                | Lorenz-96                 |   6 | tanh     | 1.000e+00 |     0 |            61 |            3.012e-17 |
| Lorenz96_K6                | Lorenz-96                 |   6 | tanh     | 2.000e+00 |     0 |            61 |            3.048e-17 |
| Lorenz96_K6                | Lorenz-96                 |   6 | tanh     | 4.000e+00 |     0 |            61 |            2.158e-17 |
| Lorenz96_K6                | Lorenz-96                 |   6 | rff      | 5.000e-01 |     0 |            61 |            3.373e-17 |
| Lorenz96_K6                | Lorenz-96                 |   6 | rff      | 1.000e+00 |     0 |            61 |            2.981e-17 |
| Lorenz96_K6                | Lorenz-96                 |   6 | rff      | 2.000e+00 |     0 |            61 |            2.246e-17 |
| Lorenz96_K6                | Lorenz-96                 |   6 | rff      | 4.000e+00 |     0 |            61 |            2.456e-17 |
| Lorenz96_K6                | Lorenz-96                 |   6 | poly     | 5.000e-01 |     0 |            61 |            3.787e-17 |
| Lorenz96_K6                | Lorenz-96                 |   6 | poly     | 1.000e+00 |     0 |            61 |            2.905e-17 |
| Lorenz96_K6                | Lorenz-96                 |   6 | poly     | 2.000e+00 |     0 |            61 |            2.781e-17 |
| Lorenz96_K6                | Lorenz-96                 |   6 | poly     | 4.000e+00 |     0 |            61 |            2.328e-17 |
| Lorenz96_K8                | Lorenz-96                 |   8 | tanh     | 5.000e-01 |     0 |            61 |            3.619e-17 |
| Lorenz96_K8                | Lorenz-96                 |   8 | tanh     | 1.000e+00 |     0 |            61 |            2.936e-17 |
| Lorenz96_K8                | Lorenz-96                 |   8 | tanh     | 2.000e+00 |     0 |            61 |            2.486e-17 |
| Lorenz96_K8                | Lorenz-96                 |   8 | tanh     | 4.000e+00 |     0 |            61 |            1.885e-17 |
| Lorenz96_K8                | Lorenz-96                 |   8 | rff      | 5.000e-01 |     0 |            61 |            3.656e-17 |
| Lorenz96_K8                | Lorenz-96                 |   8 | rff      | 1.000e+00 |     0 |            61 |            2.491e-17 |
| Lorenz96_K8                | Lorenz-96                 |   8 | rff      | 2.000e+00 |     0 |            61 |            2.450e-17 |
| Lorenz96_K8                | Lorenz-96                 |   8 | rff      | 4.000e+00 |     0 |            61 |            2.303e-17 |
| Lorenz96_K8                | Lorenz-96                 |   8 | poly     | 5.000e-01 |     0 |            61 |            3.104e-17 |
| Lorenz96_K8                | Lorenz-96                 |   8 | poly     | 1.000e+00 |     0 |            61 |            2.912e-17 |
| Lorenz96_K8                | Lorenz-96                 |   8 | poly     | 2.000e+00 |     0 |            61 |            2.698e-17 |
| Lorenz96_K8                | Lorenz-96                 |   8 | poly     | 4.000e+00 |     0 |            61 |            2.318e-17 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 | tanh     | 5.000e-01 |     0 |            61 |            4.099e-17 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 | tanh     | 1.000e+00 |     0 |            61 |            3.804e-17 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 | tanh     | 2.000e+00 |     0 |            61 |            3.767e-17 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 | tanh     | 4.000e+00 |     0 |            61 |            2.752e-17 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 | rff      | 5.000e-01 |     0 |            61 |            4.067e-17 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 | rff      | 1.000e+00 |     0 |            61 |            3.229e-17 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 | rff      | 2.000e+00 |     0 |            61 |            2.443e-17 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 | rff      | 4.000e+00 |     0 |            61 |            2.555e-17 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 | poly     | 5.000e-01 |     0 |            61 |            3.868e-17 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 | poly     | 1.000e+00 |     0 |            61 |            3.584e-17 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 | poly     | 2.000e+00 |     0 |            61 |            2.982e-17 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 | poly     | 4.000e+00 |     0 |            61 |            2.799e-17 |
| Advection_K6               | Advection                 |   6 | tanh     | 5.000e-01 |     0 |            61 |            4.233e-17 |
| Advection_K6               | Advection                 |   6 | tanh     | 1.000e+00 |     0 |            61 |            3.167e-17 |
| Advection_K6               | Advection                 |   6 | tanh     | 2.000e+00 |     0 |            61 |            2.563e-17 |
| Advection_K6               | Advection                 |   6 | tanh     | 4.000e+00 |     0 |            61 |            1.991e-17 |
| Advection_K6               | Advection                 |   6 | rff      | 5.000e-01 |     0 |            61 |            3.692e-17 |
| Advection_K6               | Advection                 |   6 | rff      | 1.000e+00 |     0 |            61 |            2.632e-17 |
| Advection_K6               | Advection                 |   6 | rff      | 2.000e+00 |     0 |            61 |            2.587e-17 |
| Advection_K6               | Advection                 |   6 | rff      | 4.000e+00 |     0 |            61 |            2.459e-17 |
| Advection_K6               | Advection                 |   6 | poly     | 5.000e-01 |     0 |            61 |            3.765e-17 |
| Advection_K6               | Advection                 |   6 | poly     | 1.000e+00 |     0 |            61 |            2.853e-17 |
| Advection_K6               | Advection                 |   6 | poly     | 2.000e+00 |     0 |            61 |            2.761e-17 |
| Advection_K6               | Advection                 |   6 | poly     | 4.000e+00 |     0 |            61 |            2.310e-17 |
| Burgers_K6                 | Burgers                   |   6 | tanh     | 5.000e-01 |     0 |            61 |            3.410e-17 |
| Burgers_K6                 | Burgers                   |   6 | tanh     | 1.000e+00 |     0 |            61 |            2.690e-17 |
| Burgers_K6                 | Burgers                   |   6 | tanh     | 2.000e+00 |     0 |            61 |            2.225e-17 |
| Burgers_K6                 | Burgers                   |   6 | tanh     | 4.000e+00 |     0 |            61 |            1.947e-17 |
| Burgers_K6                 | Burgers                   |   6 | rff      | 5.000e-01 |     0 |            61 |            3.390e-17 |
| Burgers_K6                 | Burgers                   |   6 | rff      | 1.000e+00 |     0 |            61 |            2.622e-17 |
| Burgers_K6                 | Burgers                   |   6 | rff      | 2.000e+00 |     0 |            61 |            2.580e-17 |
| Burgers_K6                 | Burgers                   |   6 | rff      | 4.000e+00 |     0 |            61 |            2.645e-17 |
| Burgers_K6                 | Burgers                   |   6 | poly     | 5.000e-01 |     0 |            61 |            3.512e-17 |
| Burgers_K6                 | Burgers                   |   6 | poly     | 1.000e+00 |     0 |            61 |            2.986e-17 |
| Burgers_K6                 | Burgers                   |   6 | poly     | 2.000e+00 |     0 |            61 |            2.537e-17 |
| Burgers_K6                 | Burgers                   |   6 | poly     | 4.000e+00 |     0 |            61 |            2.238e-17 |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 | tanh     | 5.000e-01 |     0 |            61 |            3.547e-17 |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 | tanh     | 1.000e+00 |     0 |            61 |            2.582e-17 |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 | tanh     | 2.000e+00 |     0 |            61 |            2.241e-17 |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 | tanh     | 4.000e+00 |     0 |            61 |            1.667e-17 |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 | rff      | 5.000e-01 |     0 |            61 |            2.984e-17 |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 | rff      | 1.000e+00 |     0 |            61 |            2.783e-17 |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 | rff      | 2.000e+00 |     0 |            61 |            2.383e-17 |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 | rff      | 4.000e+00 |     0 |            61 |            2.651e-17 |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 | poly     | 5.000e-01 |     0 |            61 |            3.304e-17 |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 | poly     | 1.000e+00 |     0 |            61 |            2.763e-17 |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 | poly     | 2.000e+00 |     0 |            61 |            2.924e-17 |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 | poly     | 4.000e+00 |     0 |            61 |            2.606e-17 |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 | tanh     | 5.000e-01 |     0 |            61 |            3.996e-17 |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 | tanh     | 1.000e+00 |     0 |            61 |            3.617e-17 |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 | tanh     | 2.000e+00 |     0 |            61 |            3.505e-17 |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 | tanh     | 4.000e+00 |     0 |            61 |            3.359e-17 |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 | rff      | 5.000e-01 |     0 |            61 |            3.695e-17 |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 | rff      | 1.000e+00 |     0 |            61 |            3.709e-17 |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 | rff      | 2.000e+00 |     0 |            61 |            3.289e-17 |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 | rff      | 4.000e+00 |     0 |            61 |            3.099e-17 |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 | poly     | 5.000e-01 |     0 |            61 |            3.639e-17 |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 | poly     | 1.000e+00 |     0 |            61 |            3.834e-17 |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 | poly     | 2.000e+00 |     0 |            61 |            3.249e-17 |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 | poly     | 4.000e+00 |     0 |            61 |            2.539e-17 |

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
