# Final Reviewer Experiment Report

This is the canonical report for the completed reviewer-strengthening experiment package under `experiments/final_reviewer_experiments/`.

## Canonical Scope

| Experiment | Folder | Scope | Completed rows |
|---|---|---|---:|
| Exp. 1 | `exp1_symmetry_placement_factorial/` | Cross-dataset `2^4` E/H/O/R symmetry-placement factorial, 12 dataset/K settings, 20 seeds, train `100/200/400` | 11520 |
| Exp. 2 | `exp2_low_data_qrc_vs_esn/` | Cross-dataset low-data full-symmetry QRC vs ESN grid, 12 dataset/K settings, 20 seeds, train `10..100` | 16800 |
| Exp. 3 | `exp3_quantum_feature_map_vs_cyclic_rf/` | Cross-dataset horizon/train quantum feature-map vs matched cyclic RF, 12 dataset/K settings, 20 seeds, horizons `1..30` | 194400 |

The final main grid uses three periodic task families across `K=6,8,10,12`: Lorenz--96, advection, and Kuramoto--Sivashinsky. Coupled map lattice is excluded from the main grid because it is a hard stress-test with poor absolute NRMSE, despite a positive relative symmetry-placement gain.

## Dataset/K Settings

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

## Methods Details

Lorenz-96 uses `F=8`, RK4 integration, `dt=0.01`, sample stride `5`, burn-in `1500`, and seed `123`. Periodic advection uses `64` grid points, Fourier-random initial conditions, transport speed `c=1`, `dt=0.04`, and equally spaced sensors. Kuramoto-Sivashinsky uses ETDRK4 on `64` grid points with `L=22`, `dt=0.10`, burn-in `900`, and equally spaced sensors.

All data are normalized with the training-prefix mean and standard deviation. Validation and test windows are fixed after the largest training prefix. Final runs use `n_val=220` and `n_test=420`.

Quantum feature maps use cyclic local patches with offsets `[-2,-1,0,1,2]`, depth-2 Hamiltonian reservoirs in Exp. 1/2, and validation-selected depths `1/2/3` in Exp. 3. All trainable parameters are classical ridge-readout weights, selected on validation data before test NRMSE is reported.

## Statistical Reporting

All main comparisons are paired by seed and split. Statistical CSVs report mean/std NRMSE, absolute and relative gain, standard error, bootstrap 95% confidence intervals, Wilcoxon signed-rank `p`, Benjamini-Hochberg `q`, paired win-rate, paired Cohen `dz`, and `robust_positive`. A robust-positive cell requires positive mean gain, positive lower CI, `q < 0.05`, and win-rate at least `0.70`.

## Paper-Facing Interpretation

Exp. 1 is the main symmetry-placement result: all 12 dataset/K settings show positive full-symmetry gains over the all-untied QRC baseline; 11 satisfy the strict robust-positive criterion, while Kuramoto--Sivashinsky `K=6` is borderline-positive under the conservative CI rule.

Exp. 2 is the low-data sample-efficiency result: full-symmetry QRC is strongest on advection and remains broadly positive on Kuramoto--Sivashinsky, with Lorenz--96 showing a more mixed low-data regime.

Exp. 3 is the matched-control quantum feature-map result: gains are localized rather than global, strongest on advection, and present only in bounded horizon/train cells for Lorenz--96. This is not a general quantum-advantage claim.

## Result Verdicts

### Exp. 1: Full-Symmetry Gain vs All-Untied Baseline

| dataset_key             | dataset              |   K |   n_pairs |   full_symmetry_nrmse | gain_pct   | ci95_pct           |   win_rate |     q_value | robust_positive   |
|:------------------------|:---------------------|----:|----------:|----------------------:|:-----------|:-------------------|-----------:|------------:|:------------------|
| Advection_K10           | Advection            |  10 |        60 |            0.0166941  | +77.29%    | [+76.43%, +78.08%] |   1        | 6.8566e-11  | True              |
| Advection_K12           | Advection            |  12 |        60 |            0.0143165  | +80.28%    | [+79.32%, +81.27%] |   1        | 6.8566e-11  | True              |
| Advection_K6            | Advection            |   6 |        60 |            0.0123463  | +82.91%    | [+82.21%, +83.56%] |   1        | 6.8566e-11  | True              |
| Advection_K8            | Advection            |   8 |        60 |            0.00191163 | +97.38%    | [+96.92%, +97.81%] |   1        | 6.8566e-11  | True              |
| KuramotoSivashinsky_K10 | Kuramoto-Sivashinsky |  10 |        60 |            0.0185077  | +11.62%    | [+8.58%, +14.79%]  |   0.866667 | 6.5667e-09  | True              |
| KuramotoSivashinsky_K12 | Kuramoto-Sivashinsky |  12 |        60 |            0.0186711  | +13.09%    | [+10.31%, +16.02%] |   0.866667 | 3.11496e-09 | True              |
| KuramotoSivashinsky_K6  | Kuramoto-Sivashinsky |   6 |        60 |            0.0149138  | +8.35%     | [-0.04%, +16.20%]  |   0.666667 | 0.00138447  | False             |
| KuramotoSivashinsky_K8  | Kuramoto-Sivashinsky |   8 |        60 |            0.0205389  | +14.64%    | [+12.05%, +17.16%] |   1        | 6.8566e-11  | True              |
| Lorenz96_K10            | Lorenz-96            |  10 |        60 |            0.195669   | +18.25%    | [+15.78%, +20.71%] |   1        | 6.8566e-11  | True              |
| Lorenz96_K12            | Lorenz-96            |  12 |        60 |            0.211408   | +16.17%    | [+13.47%, +18.94%] |   1        | 6.8566e-11  | True              |
| Lorenz96_K6             | Lorenz-96            |   6 |        60 |            0.225724   | +19.50%    | [+16.85%, +22.12%] |   1        | 6.8566e-11  | True              |
| Lorenz96_K8             | Lorenz-96            |   8 |        60 |            0.245859   | +5.28%     | [+3.17%, +7.65%]   |   0.766667 | 2.43828e-06 | True              |

### Exp. 2: Full-Symmetry QRC vs Best ESN by Dataset

| dataset_key             | dataset              |   K | train_sizes                    | positive_train_sizes           | robust_train_sizes             |   mean_gain_vs_best_esn |   max_gain_vs_best_esn |   min_gain_vs_best_esn |   mean_win_rate | mean_gain_pct   | max_gain_pct   |
|:------------------------|:---------------------|----:|:-------------------------------|:-------------------------------|:-------------------------------|------------------------:|-----------------------:|-----------------------:|----------------:|:----------------|:---------------|
| Advection_K10           | Advection            |  10 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40,50,60,70,80,90,100 |               0.747718  |              0.774247  |             0.64623    |           1     | +74.77%         | +77.42%        |
| Advection_K12           | Advection            |  12 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40,50,60,70,80,90,100 |               0.781838  |              0.817885  |             0.711312   |           1     | +78.18%         | +81.79%        |
| Advection_K6            | Advection            |   6 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40,50,60,70,80,90,100 |               0.745869  |              0.819712  |             0.415406   |           0.995 | +74.59%         | +81.97%        |
| Advection_K8            | Advection            |   8 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40,50,60,70,80,90,100 |               0.94381   |              0.97771   |             0.655856   |           1     | +94.38%         | +97.77%        |
| KuramotoSivashinsky_K10 | Kuramoto-Sivashinsky |  10 | 10,20,30,40,50,60,70,80,90,100 | 60,70,80,90,100                | 70,80,90,100                   |               0.0171903 |              0.0737353 |            -0.0235405  |           0.48  | +1.72%          | +7.37%         |
| KuramotoSivashinsky_K12 | Kuramoto-Sivashinsky |  12 | 10,20,30,40,50,60,70,80,90,100 | 10,40,50,60,70,80,90,100       | 50,60,70,80,90,100             |               0.0515217 |              0.130518  |            -0.00622216 |           0.71  | +5.15%          | +13.05%        |
| KuramotoSivashinsky_K6  | Kuramoto-Sivashinsky |   6 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40,50,60,70,80,90,100 |               0.130521  |              0.280262  |             0.00518553 |           0.96  | +13.05%         | +28.03%        |
| KuramotoSivashinsky_K8  | Kuramoto-Sivashinsky |   8 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40,50,60,70,80,90,100 | 20,30,40,50,60,70,80,90,100    |               0.113314  |              0.222328  |             0.00237625 |           0.98  | +11.33%         | +22.23%        |
| Lorenz96_K10            | Lorenz-96            |  10 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40,50,60,70           | 10,20,30,40                    |               0.0220395 |              0.0577274 |            -0.0332003  |           0.66  | +2.20%          | +5.77%         |
| Lorenz96_K12            | Lorenz-96            |  12 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40                    |               0.0510853 |              0.0856705 |             0.0155413  |           0.64  | +5.11%          | +8.57%         |
| Lorenz96_K6             | Lorenz-96            |   6 | 10,20,30,40,50,60,70,80,90,100 | 10,20,30,40,50,60              | 10,50                          |              -0.15476   |              0.102894  |            -0.745468   |           0.385 | -15.48%         | +10.29%        |
| Lorenz96_K8             | Lorenz-96            |   8 | 10,20,30,40,50,60,70,80,90,100 | 10                             | 10                             |              -0.165231  |              0.0487419 |            -0.399381   |           0.18  | -16.52%         | +4.87%         |

### Exp. 3: Quantum Feature Map vs Matched Cyclic RF by Dataset

| dataset_key             | dataset              |   K |   cells |   positive_cells |   robust_positive_cells |   mean_gain |   max_gain |   min_gain |   mean_win_rate |   best_horizon |   best_train_size |   best_gain |   best_q_value | mean_gain_pct   | max_gain_pct   | best_gain_pct   |
|:------------------------|:---------------------|----:|--------:|-----------------:|------------------------:|------------:|-----------:|-----------:|----------------:|---------------:|------------------:|------------:|---------------:|:----------------|:---------------|:----------------|
| Advection_K10           | Advection            |  10 |     270 |              231 |                     175 |   0.0606904 |  0.133783  | -0.0546238 |       0.80037   |              7 |              1000 |   0.133783  |    8.60698e-06 | +6.07%          | +13.38%        | +13.38%         |
| Advection_K12           | Advection            |  12 |     270 |              270 |                     268 |   0.23836   |  0.391382  |  0.0307272 |       0.986111  |              9 |                50 |   0.391382  |    8.60698e-06 | +23.84%         | +39.14%        | +39.14%         |
| Advection_K6            | Advection            |   6 |     270 |              264 |                     257 |   0.152117  |  0.31479   | -0.0491652 |       0.947407  |             15 |                10 |   0.31479   |    8.60698e-06 | +15.21%         | +31.48%        | +31.48%         |
| Advection_K8            | Advection            |   8 |     270 |                0 |                       0 |  -0.488117  | -0.0399186 | -1.829     |       0.391481  |              9 |              1200 |  -0.0399186 |    0.898036    | -48.81%         | -3.99%         | -3.99%          |
| KuramotoSivashinsky_K10 | Kuramoto-Sivashinsky |  10 |     270 |                0 |                       0 |  -0.224314  | -0.0407632 | -0.438638  |       0.0962963 |             27 |                50 |  -0.0407632 |    0.00176898  | -22.43%         | -4.08%         | -4.08%          |
| KuramotoSivashinsky_K12 | Kuramoto-Sivashinsky |  12 |     270 |                0 |                       0 |  -0.232355  | -0.0249612 | -0.434624  |       0.104815  |             29 |                10 |  -0.0249612 |    0.0245449   | -23.24%         | -2.50%         | -2.50%          |
| KuramotoSivashinsky_K6  | Kuramoto-Sivashinsky |   6 |     270 |               61 |                       0 |  -0.030802  |  0.0239783 | -0.0830598 |       0.396481  |             17 |                50 |   0.0239783 |    0.0911235   | -3.08%          | +2.40%         | +2.40%          |
| KuramotoSivashinsky_K8  | Kuramoto-Sivashinsky |   8 |     270 |                0 |                       0 |  -0.118422  | -0.0071885 | -0.257871  |       0.151296  |              5 |                10 |  -0.0071885 |    0.218787    | -11.84%         | -0.72%         | -0.72%          |
| Lorenz96_K10            | Lorenz-96            |  10 |     270 |              136 |                     112 |  -0.0783601 |  0.1074    | -1.30649   |       0.527778  |             14 |               800 |   0.1074    |    8.60698e-06 | -7.84%          | +10.74%        | +10.74%         |
| Lorenz96_K12            | Lorenz-96            |  12 |     270 |               60 |                      42 |  -0.0827608 |  0.0377434 | -1.11895   |       0.325556  |             13 |               800 |   0.0377434 |    7.07419e-05 | -8.28%          | +3.77%         | +3.77%          |
| Lorenz96_K6             | Lorenz-96            |   6 |     270 |               53 |                      10 |  -0.0368667 |  0.0446152 | -0.54538   |       0.402593  |             11 |                50 |   0.0446152 |    0.000748082 | -3.69%          | +4.46%         | +4.46%          |
| Lorenz96_K8             | Lorenz-96            |   8 |     270 |              106 |                      79 |  -0.0563998 |  0.0947761 | -1.11056   |       0.448333  |             16 |              1200 |   0.0947761 |    8.60698e-06 | -5.64%          | +9.48%         | +9.48%          |

## Claim Boundary

This package is an exact-expectation simulation package. It supports a symmetry-placement design principle for QRC and bounded matched-control quantum feature-map gains in cells where paired statistics support them. It does not claim hardware execution, noise robustness, or general quantum advantage.
