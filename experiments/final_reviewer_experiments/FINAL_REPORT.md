# Final Reviewer Experiment Report

This is the canonical report for the completed reviewer-strengthening experiment package under `experiments/final_reviewer_experiments/`.

## Canonical Scope

The final evidence package contains three experiment lines:

| Experiment | Folder | Scope | Completed rows |
|---|---|---|---:|
| Exp. 1 | `exp1_symmetry_placement_factorial/` | Cross-dataset `2^4` E/H/O/R symmetry-placement factorial, 7 dataset/K settings, 20 seeds, train `100/200/400` | 6720 |
| Exp. 2 | `exp2_low_data_qrc_vs_esn/` | Cross-dataset low-data full-symmetry QRC vs ESN grid, 7 dataset/K settings, 20 seeds, train `10..100` | 9800 |
| Exp. 3 | `exp3_quantum_feature_map_vs_cyclic_rf/` | Cross-dataset horizon/train quantum feature-map vs matched cyclic RF, 7 dataset/K settings, 20 seeds, horizons `1..30` | 113400 |

Superseded Lorenz-only folders and pilot/scout artifacts were removed from the final package. The cross-dataset folders above are the source of truth for new paper claims.

## Dataset/K Settings

- `Lorenz96_K6`
- `Lorenz96_K8`
- `Lorenz96_K10`
- `Lorenz96_K12`
- `CoupledMapLattice_K6`
- `Advection_K6`
- `KuramotoSivashinsky_K8`

## Methods Details

### Data Generation

Lorenz-96 uses `F=8`, RK4 integration, `dt=0.01`, sample stride `5`, burn-in `1500`, and seed `123`. Periodic advection uses `64` grid points, Fourier-random initial conditions, transport speed `c=1`, `dt=0.04`, and equally spaced sensors. The coupled map lattice uses logistic local dynamics with `a=1.8`, coupling `eps=0.2`, and burn-in `1000`. Kuramoto-Sivashinsky uses ETDRK4 on `64` grid points with `L=22`, `dt=0.10`, burn-in `900`, and equally spaced sensors.

All data are normalized with the training-prefix mean and standard deviation. Validation and test windows are fixed after the largest training prefix. Final runs use `n_val=220` and `n_test=420`.

### Quantum Feature Maps

The quantum feature maps use cyclic local patches with offsets `[-2, -1, 0, 1, 2]`. The default Hamiltonian reservoir depth is `2`; Experiment 3 also validation-selects depths `1/2/3`. Encoding uses data-dependent `RY`, `RZ`, and `RX` rotations. Hamiltonian blocks use single-qubit `RX/RY/RZ` rotations and cyclic `RZZ` couplings at nearest and next-nearest ring distance.

Random Hamiltonian-QRC draws are fixed after initialization and not trained: `Wy,Wz ~ N(0,0.55^2)`, `Wx ~ N(0,0.22^2)`, `by,bz ~ U(-pi,pi)`, `bx ~ U(-0.45,0.45)`, `hx ~ U(-0.50,0.50)`, `hy,hz ~ U(-0.35,0.35)`, `J1 ~ U(-0.95,0.95)`, and `J2 ~ U(-0.55,0.55)`.

### Observable Sets

The rich Hamiltonian-orbit model has `61` readout features per site: one bias, `51` site-local Pauli-orbit features, and `9` invariant context features. Site features include one-body `Z/X/Y` observables on offsets `0,-1,1,-2,2`, same-Pauli pairs at offsets `+/-1,+/-2`, mixed `ZX/XZ/ZY/YZ` pairs at offsets `+/-1,+/-2`, and local three-body stencils. Context features are orbit-averaged one-body `Z/X/Y` and same-Pauli pair observables at ring distances `1` and `2`.

### Readout and Validation

All trainable parameters are classical ridge-readout weights. The readout learns the residual `Y-X`, and predictions are `X + r_hat`. Ridge alpha is validation-selected from `12` log-spaced values from `1e-8` to `1e4`. Test NRMSE is reported only after validation selection.

### Baselines

Exp. 2 ESNs include a feature-matched model and reservoirs with `200`, `500`, `1000`, `2000`, and `5000` units. The quick ESN grid uses spectral radii `0.6/0.9`, input scales `0.3/0.7`, leak rates `0.5/1.0`, and density `0.15`.

Exp. 3 compares against `classical_equiv_rf_best_61`, a symmetry-aware cyclic random-feature baseline with the same local cyclic patches, shared readout, feature count `61`, ridge grid, validation protocol, seeds, splits, and candidate-selection budget. It contains tanh RF, RFF, and polynomial RF candidates with `48` site-local and `12` invariant context features plus bias. Scales are `0.5/1.0/2.0/4.0`, with `3` repetitions per family, giving `36` RF candidates. The quantum side also gets `36` candidates via depths `1/2/3`, encoding scales `0.5/1.0/1.5/2.0`, and Hamiltonian scales `0.5/1.0/1.5`.

## Statistical Reporting

All main comparisons are paired by seed and split. Statistical CSVs report mean/std NRMSE, absolute and relative gain, standard error, bootstrap `95%` confidence intervals, Wilcoxon signed-rank `p`, Benjamini-Hochberg `q`, paired win-rate, paired Cohen `dz`, and `robust_positive`. A robust-positive cell requires positive mean gain, positive lower CI, `q < 0.05`, and win-rate at least `0.70`.

## Result Verdicts

### Exp. 1: Full-Symmetry Gain vs All-Untied Baseline

| Dataset key            | Dataset              |   K |   Pairs |   Full-sym NRMSE | Gain    | 95% CI             |   Win-rate |     q-value | Robust   |
|:-----------------------|:---------------------|----:|--------:|-----------------:|:--------|:-------------------|-----------:|------------:|:---------|
| Advection_K6           | Advection            |   6 |      60 |        0.0123463 | +82.91% | [+82.21%, +83.56%] |   1        | 6.52824e-11 | True     |
| CoupledMapLattice_K6   | Coupled Map Lattice  |   6 |      60 |        1.20221   | +33.05% | [+29.45%, +36.63%] |   1        | 6.52824e-11 | True     |
| KuramotoSivashinsky_K8 | Kuramoto-Sivashinsky |   8 |      60 |        0.0205389 | +14.64% | [+12.05%, +17.16%] |   1        | 6.52824e-11 | True     |
| Lorenz96_K10           | Lorenz-96            |  10 |      60 |        0.195669  | +18.25% | [+15.78%, +20.71%] |   1        | 6.52824e-11 | True     |
| Lorenz96_K12           | Lorenz-96            |  12 |      60 |        0.211408  | +16.17% | [+13.47%, +18.94%] |   1        | 6.52824e-11 | True     |
| Lorenz96_K6            | Lorenz-96            |   6 |      60 |        0.225724  | +19.50% | [+16.85%, +22.12%] |   1        | 6.52824e-11 | True     |
| Lorenz96_K8            | Lorenz-96            |   8 |      60 |        0.245859  | +5.28%  | [+3.17%, +7.65%]   |   0.766667 | 2.40878e-06 | True     |

### Exp. 2: Full-Symmetry QRC vs Best ESN by Dataset

| Dataset key            | Dataset              |   K | Positive train sizes           | Robust train sizes             | Mean gain vs best ESN   | Max gain vs best ESN   |   Mean win-rate |
|:-----------------------|:---------------------|----:|:-------------------------------|:-------------------------------|:------------------------|:-----------------------|----------------:|
| Advection_K6           | Advection            |   6 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40,50,60,70,80,90,100 | +74.59%                 | +81.97%                |           0.995 |
| CoupledMapLattice_K6   | Coupled Map Lattice  |   6 | none                           | none                           | -212.89%                | -29.88%                |           0     |
| KuramotoSivashinsky_K8 | Kuramoto-Sivashinsky |   8 | 10,20,30,40,50,60,70,80,90,100 | 20,30,40,50,60,70,80,90,100    | +11.33%                 | +22.23%                |           0.98  |
| Lorenz96_K10           | Lorenz-96            |  10 | 10,20,30,40,50,60,70           | 10,20,30,40                    | +2.20%                  | +5.77%                 |           0.66  |
| Lorenz96_K12           | Lorenz-96            |  12 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40                    | +5.11%                  | +8.57%                 |           0.64  |
| Lorenz96_K6            | Lorenz-96            |   6 | 10,20,30,40,50,60              | 10,50                          | -15.48%                 | +10.29%                |           0.385 |
| Lorenz96_K8            | Lorenz-96            |   8 | 10                             | 10                             | -16.52%                 | +4.87%                 |           0.18  |

### Exp. 3: Quantum Feature Map vs Matched Cyclic RF

| Dataset key            | Dataset              |   K |   Cells |   Positive cells |   Robust cells | Mean gain   | Max gain   |   Best horizon |   Best train | Best gain   |   Mean win-rate |
|:-----------------------|:---------------------|----:|--------:|-----------------:|---------------:|:------------|:-----------|---------------:|-------------:|:------------|----------------:|
| Advection_K6           | Advection            |   6 |     270 |              264 |            257 | +15.21%     | +31.48%    |             15 |           10 | +31.48%     |        0.947407 |
| CoupledMapLattice_K6   | Coupled Map Lattice  |   6 |     270 |                3 |              0 | -8.06%      | +0.07%     |             20 |         1200 | +0.07%      |        0.183148 |
| KuramotoSivashinsky_K8 | Kuramoto-Sivashinsky |   8 |     270 |                0 |              0 | -11.84%     | -0.72%     |              5 |           10 | -0.72%      |        0.151296 |
| Lorenz96_K10           | Lorenz-96            |  10 |     270 |              136 |            112 | -7.84%      | +10.74%    |             14 |          800 | +10.74%     |        0.527778 |
| Lorenz96_K12           | Lorenz-96            |  12 |     270 |               60 |             42 | -8.28%      | +3.77%     |             13 |          800 | +3.77%      |        0.325556 |
| Lorenz96_K6            | Lorenz-96            |   6 |     270 |               53 |             10 | -3.69%      | +4.46%     |             11 |           50 | +4.46%      |        0.402593 |
| Lorenz96_K8            | Lorenz-96            |   8 |     270 |              106 |             79 | -5.64%      | +9.48%     |             16 |         1200 | +9.48%      |        0.448333 |

## Claim Boundary

This package supports two separate claim types. First, symmetry-aware QRC is best understood as a joint placement problem across encoding, Hamiltonian dynamics, observable orbits, and readout. Second, any quantum feature-map gain is reported only as a bounded matched-control result in cells where paired statistics support it. The package does not claim a general quantum advantage or hardware/noise robustness.

The strongest matched-control quantum feature-map gain occurs on `Advection_K6`, where `257/270` cells are robust-positive and the maximum gain is `+31.48%`. `KuramotoSivashinsky_K8` is a clean limitations case with `0/270` positive cells and `0/270` robust-positive cells.

## Reproducibility Package

A convenience CSV ZIP was also written outside the repo at:

`/Users/superposition/Downloads/symqrc_final_experiment_csvs_2026-05-11.zip`

It contains the final CSV outputs for Exp. 1, Exp. 2, and Exp. 3. The repo-local source of truth remains the experiment folders listed above.

For a short reproduction guide, use `REPRODUCE.md`. For automated validation,
run:

```bash
python3 experiments/final_reviewer_experiments/plot_publication_figures.py
python3 experiments/final_reviewer_experiments/validate_package.py
```

## Validation Counts

- Exp. 1 trials: `6720` rows
- Exp. 1 statistical tests: `105` rows
- Exp. 1 by-train statistical tests: `315` rows
- Exp. 2 trials: `9800` rows
- Exp. 2 paired ESN tests: `420` rows
- Exp. 2 best-ESN table: `70` rows
- Exp. 3 trials: `113400` rows
- Exp. 3 paired RF tests: `1890` rows
- Exp. 3 robust-positive cells: `500` rows
- Publication figures: `publication_figures/` contains PDF, PNG, and PGF
  versions of the final `fig-exp1`, `fig-exp2`, `fig-exp3`, and compact
  prediction-trace figures. PGF image assets for `fig-exp3` are stored beside
  the PGF file.
