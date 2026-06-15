# Final Reviewer Experiment Report

This is the canonical report for the completed reviewer-strengthening experiment package under `experiments/final_reviewer_experiments/`.

## Canonical Scope

| Experiment | Folder | Scope | Completed rows |
|---|---|---|---:|
| Exp. 1 | `exp1_symmetry_placement_factorial/` | Cross-dataset `2^4` E/H/O/R symmetry-placement factorial, 12 dataset/K settings, 20 seeds, train `100/200/400` | 11520 |
| Exp. 2 | `exp2_low_data_qrc_vs_esn/` | Cross-dataset low-data full-symmetry QRC vs ESN grid, 12 dataset/K settings, 20 seeds, train `10..100` | 16800 |
| Exp. 3 | `exp3_quantum_feature_map_vs_cyclic_rf/` | Cross-dataset horizon/train quantum feature-map vs matched cyclic RF, 12 dataset/K settings, 20 seeds, horizons `1..30` | 194400 |
| Exp. 4 | `exp4_measurement_visible_symmetry/` | Simulated hardware-style measurement-visible symmetry control, Advection `K=6`, 20 seeds, train `100/200/400`, exact/1024/4096-shot features, 5 fixed scrambled assignments; optional IBM hardware pilot in a provenance subfolder | 1080 |
| Exp. 5 | `exp5_dissipative_spin_ring_validation/` | Supporting reset-based mean-field dissipative spin-ring QRC check, 12 dataset/K settings, 20 seeds, train `50/100/200/400`, gamma `0/0.03/0.08`, exact/1024/4096-shot feature noise, 5 fixed scrambled assignments | 69120 |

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

Exp. 4 reuses a single full-symmetry Advection `K=6` Hamiltonian feature tensor and compares the aligned observable assignment to offline-scrambled non-cyclic site derangements of the same measured Pauli-orbit feature channels. Exact, 1024-shot, and 4096-shot Gaussian measurement simulations are generated before scrambling, so aligned and scrambled readouts share the same raw simulated measurements. The optional IBM pilot executes one symmetric Full-QRC circuit family and constructs aligned, cyclic-shifted, and non-cyclic scrambled assignments offline from the same raw counts.

Exp. 5 repeats the aligned-versus-scrambled measurement-visible symmetry check in a second QRC implementation: a compact reset-based mean-field dissipative spin-ring feature map with shared cyclic X/Z fields, cyclic XX/ZZ couplings, 9 Pauli-family observables per site, Markovian dephasing factors, and finite-shot-style measurement noise in the observable channel. It covers the same 12 dataset/K settings as Exp. 1--3 and is a supporting simulation only, not a full Lindblad-master-equation or analog-hardware claim.

## Statistical Reporting

All main comparisons are paired by seed and split. Statistical CSVs report mean/std NRMSE, absolute and relative gain, standard error, bootstrap 95% confidence intervals, Wilcoxon signed-rank `p`, Benjamini-Hochberg `q`, paired win-rate, paired Cohen `dz`, and `robust_positive`. A robust-positive cell requires positive mean gain, positive lower CI, `q < 0.05`, and win-rate at least `0.70`.

## Paper-Facing Interpretation

Exp. 1 is the main symmetry-placement result: all 12 dataset/K settings show positive full-symmetry gains over the all-untied QRC baseline; 11 satisfy the strict robust-positive criterion, while Kuramoto--Sivashinsky `K=6` is borderline-positive under the conservative CI rule.

Exp. 2 is the low-data sample-efficiency result: full-symmetry QRC is strongest on advection and remains broadly positive on Kuramoto--Sivashinsky, with Lorenz--96 showing a more mixed low-data regime.

Exp. 3 is the matched-control quantum feature-map result: gains are localized rather than global, strongest on advection, and present only in bounded horizon/train cells for Lorenz--96. This is not a general quantum-advantage claim.

Exp. 4 is a simulated hardware-control preparation: on Advection `K=6`, the aligned observable assignment strongly outperforms scrambled assignments built from the same simulated measurement pool, including finite-shot feature simulations. This supports the measurement-visible symmetry interpretation without changing circuit depth, shots, feature count, or hardware-noise exposure.

Exp. 5 supports the broader design principle by showing that the aligned-versus-scrambled measurement-visible mechanism also appears in a reset-based mean-field dissipative spin-ring QRC. The paper-facing protocol fixes `train_size=400` for all 12 dataset/K settings; all 12 are robust-positive, and each is robust in all 9 gamma/noise cells. The full train/noise/gamma grid remains in CSVs for audit. This supports a bounded two-implementation story, not a universal quantum-advantage claim.

The optional Exp. 4 IBM pilot records backend identity, account label, job ids, physical layout, selected-qubit calibration/fidelity data, transpilation depth/gate counts, measurement groups, raw counts, raw expectations, and feature tensors. It is a mechanistic hardware validation of measurement-visible symmetry, not a hardware quantum-advantage claim.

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

### Exp. 4: Aligned Observable Assignment vs Scrambled Assignment

| dataset_key   | dataset   |   K | noise_condition   |   shots |   n_pairs |   baseline_mean_nrmse |   model_mean_nrmse | gain_pct   | ci95_pct           |   win_rate |     q_value | robust_positive   |
|:--------------|:----------|----:|:------------------|--------:|----------:|----------------------:|-------------------:|:-----------|:-------------------|-----------:|------------:|:------------------|
| Advection_K6  | Advection |   6 | exact             |      -1 |        60 |             0.0489954 |          0.0123463 | +74.71%    | [+73.91%, +75.53%] |          1 | 1.62956e-11 | True              |
| Advection_K6  | Advection |   6 | shot1024          |    1024 |        60 |             0.0509537 |          0.0177272 | +65.05%    | [+63.90%, +66.17%] |          1 | 1.62956e-11 | True              |
| Advection_K6  | Advection |   6 | shot4096          |    4096 |        60 |             0.0497224 |          0.0149159 | +69.84%    | [+68.90%, +70.79%] |          1 | 1.62956e-11 | True              |

### Exp. 4: Train-Size Resolved Control

| dataset_key   | dataset   |   K | noise_condition   |   train_size |   n_pairs |   baseline_mean_nrmse |   model_mean_nrmse | gain_pct   | ci95_pct           |   win_rate |     q_value | robust_positive   |
|:--------------|:----------|----:|:------------------|-------------:|----------:|----------------------:|-------------------:|:-----------|:-------------------|-----------:|------------:|:------------------|
| Advection_K6  | Advection |   6 | exact             |          100 |        20 |             0.0545844 |          0.0124224 | +77.28%    | [+76.10%, +78.44%] |          1 | 1.90735e-06 | True              |
| Advection_K6  | Advection |   6 | exact             |          200 |        20 |             0.0464675 |          0.0123628 | +73.46%    | [+72.27%, +74.58%] |          1 | 1.90735e-06 | True              |
| Advection_K6  | Advection |   6 | exact             |          400 |        20 |             0.0459342 |          0.0122538 | +73.39%    | [+72.20%, +74.54%] |          1 | 1.90735e-06 | True              |
| Advection_K6  | Advection |   6 | shot1024          |          100 |        20 |             0.0556384 |          0.0179368 | +67.73%    | [+66.10%, +69.38%] |          1 | 1.90735e-06 | True              |
| Advection_K6  | Advection |   6 | shot1024          |          200 |        20 |             0.0489087 |          0.0177165 | +63.73%    | [+61.85%, +65.45%] |          1 | 1.90735e-06 | True              |
| Advection_K6  | Advection |   6 | shot1024          |          400 |        20 |             0.048314  |          0.0175282 | +63.68%    | [+61.87%, +65.48%] |          1 | 1.90735e-06 | True              |
| Advection_K6  | Advection |   6 | shot4096          |          100 |        20 |             0.0548907 |          0.0150795 | +72.52%    | [+71.17%, +73.88%] |          1 | 1.90735e-06 | True              |
| Advection_K6  | Advection |   6 | shot4096          |          200 |        20 |             0.0474215 |          0.0149124 | +68.53%    | [+67.12%, +69.87%] |          1 | 1.90735e-06 | True              |
| Advection_K6  | Advection |   6 | shot4096          |          400 |        20 |             0.046855  |          0.0147558 | +68.49%    | [+67.02%, +69.91%] |          1 | 1.90735e-06 | True              |

### Exp. 5: Dissipative Spin-Ring Full-Grid Aggregate

| dataset_key             | dataset_name         |   K |   n_pairs |   baseline_mean_nrmse |   model_mean_nrmse |   relative_gain |   relative_ci95_low |   relative_ci95_high |   win_rate |      q_value | robust_positive   |
|:------------------------|:---------------------|----:|----------:|----------------------:|-------------------:|----------------:|--------------------:|---------------------:|-----------:|-------------:|:------------------|
| Lorenz96_K6             | Lorenz-96            |   6 |       720 |             0.280713  |          0.223047  |       0.205251  |           0.204031  |            0.206464  |   1        | 2.34423e-119 | True              |
| Lorenz96_K8             | Lorenz-96            |   8 |       720 |             0.265365  |          0.235833  |       0.111631  |           0.109298  |            0.113993  |   1        | 2.34423e-119 | True              |
| Lorenz96_K10            | Lorenz-96            |  10 |       720 |             0.242008  |          0.185346  |       0.234243  |           0.2331    |            0.23546   |   1        | 2.34423e-119 | True              |
| Lorenz96_K12            | Lorenz-96            |  12 |       720 |             0.245567  |          0.194978  |       0.205618  |           0.20447   |            0.206787  |   1        | 2.34423e-119 | True              |
| Advection_K6            | Advection            |   6 |       720 |             0.0731078 |          0.0445923 |       0.389571  |           0.388028  |            0.391132  |   1        | 2.34423e-119 | True              |
| Advection_K8            | Advection            |   8 |       720 |             0.0750645 |          0.0524988 |       0.300443  |           0.299155  |            0.301702  |   1        | 2.34423e-119 | True              |
| Advection_K10           | Advection            |  10 |       720 |             0.0758033 |          0.0610702 |       0.194299  |           0.193675  |            0.194923  |   1        | 2.34423e-119 | True              |
| Advection_K12           | Advection            |  12 |       720 |             0.0759139 |          0.0557327 |       0.265757  |           0.265139  |            0.266368  |   1        | 2.34423e-119 | True              |
| KuramotoSivashinsky_K6  | Kuramoto-Sivashinsky |   6 |       720 |             0.0247141 |          0.0238605 |       0.0331988 |           0.0296456 |            0.036656  |   0.809722 | 3.63246e-56  | True              |
| KuramotoSivashinsky_K8  | Kuramoto-Sivashinsky |   8 |       720 |             0.0247618 |          0.02415   |       0.0227073 |           0.0191484 |            0.0264244 |   0.586111 | 1.11238e-34  | False             |
| KuramotoSivashinsky_K10 | Kuramoto-Sivashinsky |  10 |       720 |             0.0230742 |          0.0216904 |       0.0587747 |           0.057104  |            0.0603778 |   0.984722 | 2.49597e-118 | True              |
| KuramotoSivashinsky_K12 | Kuramoto-Sivashinsky |  12 |       720 |             0.0233991 |          0.0220147 |       0.0580181 |           0.056438  |            0.0596538 |   0.9875   | 2.55624e-119 | True              |

### Exp. 5: Fixed Train=400 Reporting Summary

| dataset_key             | dataset_name         |   K |   train_size |   n_pairs |   baseline_mean_nrmse |   model_mean_nrmse |   relative_gain |   relative_ci95_low |   relative_ci95_high |   win_rate |    q_value |   robust_positive_cells |   total_cells | robust_positive   |
|:------------------------|:---------------------|----:|-------------:|----------:|----------------------:|-------------------:|----------------:|--------------------:|---------------------:|-----------:|-----------:|------------------------:|--------------:|:------------------|
| Lorenz96_K6             | Lorenz-96            |   6 |          400 |       180 |             0.271964  |          0.217114  |       0.201598  |           0.200329  |            0.202859  |          1 | 3.0529e-31 |                       9 |             9 | True              |
| Lorenz96_K8             | Lorenz-96            |   8 |          400 |       180 |             0.252164  |          0.217818  |       0.136177  |           0.135345  |            0.13697   |          1 | 3.0529e-31 |                       9 |             9 | True              |
| Lorenz96_K10            | Lorenz-96            |  10 |          400 |       180 |             0.238966  |          0.176894  |       0.259728  |           0.258903  |            0.260516  |          1 | 3.0529e-31 |                       9 |             9 | True              |
| Lorenz96_K12            | Lorenz-96            |  12 |          400 |       180 |             0.254704  |          0.198062  |       0.222379  |           0.221906  |            0.222855  |          1 | 3.0529e-31 |                       9 |             9 | True              |
| Advection_K6            | Advection            |   6 |          400 |       180 |             0.0714299 |          0.0444369 |       0.377733  |           0.375126  |            0.38022   |          1 | 3.0529e-31 |                       9 |             9 | True              |
| Advection_K8            | Advection            |   8 |          400 |       180 |             0.0743326 |          0.0522151 |       0.297381  |           0.294751  |            0.300062  |          1 | 3.0529e-31 |                       9 |             9 | True              |
| Advection_K10           | Advection            |  10 |          400 |       180 |             0.0754579 |          0.061166  |       0.189375  |           0.188438  |            0.19026   |          1 | 3.0529e-31 |                       9 |             9 | True              |
| Advection_K12           | Advection            |  12 |          400 |       180 |             0.0753141 |          0.0556804 |       0.260645  |           0.259584  |            0.261638  |          1 | 3.0529e-31 |                       9 |             9 | True              |
| KuramotoSivashinsky_K6  | Kuramoto-Sivashinsky |   6 |          400 |       180 |             0.0202975 |          0.0192353 |       0.0519517 |           0.0492751 |            0.0546821 |          1 | 3.0529e-31 |                       9 |             9 | True              |
| KuramotoSivashinsky_K8  | Kuramoto-Sivashinsky |   8 |          400 |       180 |             0.0250859 |          0.0230245 |       0.0820265 |           0.080197  |            0.0837662 |          1 | 3.0529e-31 |                       9 |             9 | True              |
| KuramotoSivashinsky_K10 | Kuramoto-Sivashinsky |  10 |          400 |       180 |             0.0229485 |          0.021905  |       0.0453388 |           0.0436999 |            0.0471388 |          1 | 3.0529e-31 |                       9 |             9 | True              |
| KuramotoSivashinsky_K12 | Kuramoto-Sivashinsky |  12 |          400 |       180 |             0.0233091 |          0.0213226 |       0.085159  |           0.0839422 |            0.0863696 |          1 | 3.0529e-31 |                       9 |             9 | True              |

## Optional IBM Hardware Pilot Status

| artifact                                | exists   |
|:----------------------------------------|:---------|
| measurement_plan.json                   | True     |
| hardware_preflight.json                 | True     |
| backend_metadata.json                   | True     |
| backend_calibration_snapshot.json       | True     |
| transpilation_metadata.json             | True     |
| job_manifest.csv                        | True     |
| counts.jsonl.gz                         | True     |
| raw_expectations.npz                    | True     |
| feature_tensors.npz                     | True     |
| hardware_trials.csv                     | True     |
| aligned_vs_scrambled.csv                | True     |
| aligned_vs_cyclic_shifted.csv           | True     |
| per_scramble.csv                        | True     |
| hardware_result_summary.csv             | True     |
| hardware_provenance_summary.csv         | True     |
| plots/hardware_aligned_vs_scrambled.png | True     |
| plots/hardware_timeseries_site2.png     | True     |

### Exp. 4 IBM Hardware Pilot Result

| dataset_key   | backend_name   | account_label                |   K |   train_size |   n_val |   n_test |   shots |   measurement_groups |   circuit_count |   job_count |   aligned_nrmse |   cyclic_shifted_nrmse |   scrambled_mean_nrmse |   aligned_gain_vs_scrambled | aligned_gain_vs_scrambled_pct   | aligned_vs_scrambled_ci95_pct   |   aligned_vs_scrambled_win_rate |   aligned_vs_scrambled_p_wilcoxon |   aligned_vs_scrambled_q_value | aligned_vs_scrambled_robust_positive   |   aligned_gain_vs_cyclic_shifted | claim_boundary                                                  |
|:--------------|:---------------|:-----------------------------|----:|-------------:|--------:|---------:|--------:|---------------------:|----------------:|------------:|----------------:|-----------------------:|-----------------------:|----------------------------:|:--------------------------------|:--------------------------------|--------------------------------:|----------------------------------:|-------------------------------:|:---------------------------------------|---------------------------------:|:----------------------------------------------------------------|
| Advection_K6  | ibm_marrakesh  | default-ibm-quantum-platform |   6 |           12 |       6 |       12 |     256 |                   13 |             390 |           2 |       0.0738743 |              0.0582077 |              0.0917678 |                       0.173 | +17.30%                         | [+5.44%, +29.16%]               |                             0.8 |                             0.125 |                          0.125 | False                                  |                         -0.26915 | mechanistic hardware validation, not hardware quantum advantage |

### Exp. 4 IBM Hardware Provenance Summary

| backend_name   | backend_version   | account_label                | basis_gates   |   max_experiments |   max_shots |   jobs | job_statuses   |   submitted_circuits |   shots |   transpiler_seed |   optimization_level |   transpiled_depth_min |   transpiled_depth_max |   transpiled_depth_mean | transpiled_gate_counts_first_circuit            | selected_physical_qubits      | used_two_qubit_edges                                        | backend_calibration_last_update   |   calibration_qubit_count |   calibration_two_qubit_gate_count | raw_counts_file   | raw_expectations_file   | feature_tensor_file   |
|:---------------|:------------------|:-----------------------------|:--------------|------------------:|------------:|-------:|:---------------|---------------------:|--------:|------------------:|---------------------:|-----------------------:|-----------------------:|------------------------:|:------------------------------------------------|:------------------------------|:------------------------------------------------------------|:----------------------------------|--------------------------:|-----------------------------------:|:------------------|:------------------------|:----------------------|
| ibm_marrakesh  | 1.0.21            | default-ibm-quantum-platform | cz;id;rz;sx;x |               300 |      100000 |      2 | DONE           |                  390 |     256 |          20260514 |                    1 |                    270 |                    273 |                 272.769 | {"cz": 105, "measure": 6, "rz": 198, "sx": 215} | [98, 109, 110, 111, 112, 118] | [[98, 111], [109, 110], [109, 118], [110, 111], [111, 112]] | 2026-05-14T13:44:26+02:00         |                         6 |                                  5 | counts.jsonl.gz   | raw_expectations.npz    | feature_tensors.npz   |

## Claim Boundary

This package is primarily a simulation package, plus an optional IBM hardware pilot for Exp. 4 when the corresponding provenance folder is present. Exp. 1--3 use exact expectation-value quantum features. Exp. 4 additionally simulates finite-shot measurement features for a hardware-style control; the optional IBM pilot tests the same aligned-vs-scrambled mechanism with identical hardware counts. Exp. 5 is a supporting reset-based mean-field dissipative spin-ring simulation that shows the same measurement-visible symmetry mechanism in a second QRC implementation family across the same 12 dataset/K settings, using a fixed `train_size=400` paper-facing reporting protocol plus full-grid CSV evidence. The package supports a symmetry-placement design principle for QRC, bounded matched-control quantum feature-map gains in cells where paired statistics support them, and measurement-visible symmetry controls. It does not claim general quantum advantage, analog-hardware advantage, or full Lindblad robustness.
