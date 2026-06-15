# Experiment 2: Cross-dataset low-data full-symmetry QRC versus ESNs

This experiment repeats the low-data ESN comparison for every dataset/K setting used in Experiment 1. All comparisons are paired by seed and train split. Positive gain means full-symmetry QRC has lower NRMSE than the ESN baseline.

## Protocol

- Datasets: KuramotoSivashinsky_K8, Lorenz96_K12
- Seeds: 5
- Train sizes: 50, 100, 150, 200, 300, 400
- ESN profiles: feature_matched, strong_200, strong_500, strong_1000
- Noise condition: exact
- Statistics: paired bootstrap 95% CI, standard error, Wilcoxon signed-rank p-value, Benjamini-Hochberg q-value, win-rate, paired Cohen dz.

## Dataset summary

| dataset_key            | dataset              |   K |            train_sizes |   positive_train_sizes | robust_train_sizes   |   mean_gain_vs_best_esn |   max_gain_vs_best_esn |   min_gain_vs_best_esn |   mean_win_rate | mean_gain_pct   | max_gain_pct   |
|:-----------------------|:---------------------|----:|-----------------------:|-----------------------:|:---------------------|------------------------:|-----------------------:|-----------------------:|----------------:|:----------------|:---------------|
| KuramotoSivashinsky_K8 | Kuramoto-Sivashinsky |   8 | 50,100,150,200,300,400 | 50,100,150,200,300,400 |                      |               0.149964  |               0.212288 |              0.0767679 |             1   | +15.00%         | +21.23%        |
| Lorenz96_K12           | Lorenz-96            |  12 | 50,100,150,200,300,400 |             50,100,150 |                      |              -0.0932852 |               0.105484 |             -0.417039  |             0.4 | -9.33%          | +10.55%        |

## Best-ESN paired table

| dataset_key            | dataset              |   K |   train_size | best_esn            | model                  |   n_pairs |   baseline_mean_nrmse |   model_mean_nrmse |   baseline_std_nrmse |   model_std_nrmse |    abs_gain |   abs_gain_se |   abs_ci95_low |   abs_ci95_high |   relative_gain |   relative_gain_se |   relative_ci95_low |   relative_ci95_high |   win_rate |   p_wilcoxon |   cohen_dz |   q_value | robust_positive   | gain_pct   | gain_vs_best_esn_pct   | ci95_pct           |
|:-----------------------|:---------------------|----:|-------------:|:--------------------|:-----------------------|----------:|----------------------:|-------------------:|---------------------:|------------------:|------------:|--------------:|---------------:|----------------:|----------------:|-------------------:|--------------------:|---------------------:|-----------:|-------------:|-----------:|----------:|:------------------|:-----------|:-----------------------|:-------------------|
| KuramotoSivashinsky_K8 | Kuramoto-Sivashinsky |   8 |           50 | esn_strong_200      | full_symmetry_1111_qrc |         5 |             0.023105  |          0.0213311 |          3.50523e-05 |       0.000593926 |  0.00177388 |   0.000268594 |     0.00143972 |      0.00230556 |       0.0767679 |          0.0116091 |          0.0623358  |            0.099716  |        1   |       0.0625 |   2.95353  |  0.107143 | False             | +7.68%     | +7.68%                 | [+6.23%, +9.97%]   |
| KuramotoSivashinsky_K8 | Kuramoto-Sivashinsky |   8 |          100 | esn_strong_200      | full_symmetry_1111_qrc |         5 |             0.0254389 |          0.0209698 |          0.00251085  |       0.00121489  |  0.00446906 |   0.000989549 |     0.00273641 |      0.00618355 |       0.1711    |          0.0330739 |          0.112989   |            0.226499  |        1   |       0.0625 |   2.01973  |  0.107143 | False             | +17.11%    | +17.11%                | [+11.30%, +22.65%] |
| KuramotoSivashinsky_K8 | Kuramoto-Sivashinsky |   8 |          150 | esn_strong_500      | full_symmetry_1111_qrc |         5 |             0.0253065 |          0.0210267 |          0.00204053  |       0.000951305 |  0.00427985 |   0.00133306  |     0.00257456 |      0.00691672 |       0.16297   |          0.0428716 |          0.10481    |            0.246868  |        1   |       0.0625 |   1.4358   |  0.107143 | False             | +16.30%    | +16.30%                | [+10.48%, +24.69%] |
| KuramotoSivashinsky_K8 | Kuramoto-Sivashinsky |   8 |          200 | esn_feature_matched | full_symmetry_1111_qrc |         5 |             0.0236417 |          0.0208724 |          0.000261185 |       0.00103605  |  0.00276928 |   0.000369628 |     0.00218756 |      0.00350426 |       0.117379  |          0.0162039 |          0.0920264  |            0.148148  |        1   |       0.0625 |   3.35055  |  0.107143 | False             | +11.74%    | +11.74%                | [+9.20%, +14.81%]  |
| KuramotoSivashinsky_K8 | Kuramoto-Sivashinsky |   8 |          300 | esn_feature_matched | full_symmetry_1111_qrc |         5 |             0.0235712 |          0.0198079 |          0.000380998 |       0.00131722  |  0.00376336 |   0.000657579 |     0.00256228 |      0.00481028 |       0.15928   |          0.0276354 |          0.108549   |            0.2033    |        1   |       0.0625 |   2.55943  |  0.107143 | False             | +15.93%    | +15.93%                | [+10.85%, +20.33%] |
| KuramotoSivashinsky_K8 | Kuramoto-Sivashinsky |   8 |          400 | esn_feature_matched | full_symmetry_1111_qrc |         5 |             0.0235344 |          0.0185132 |          0.000365396 |       0.00181036  |  0.00502118 |   0.000964486 |     0.00307928 |      0.00614633 |       0.212288  |          0.0403447 |          0.130761   |            0.25896   |        1   |       0.0625 |   2.32823  |  0.107143 | False             | +21.23%    | +21.23%                | [+13.08%, +25.90%] |
| Lorenz96_K12           | Lorenz-96            |  12 |           50 | esn_strong_1000     | full_symmetry_1111_qrc |         5 |             0.23783   |          0.212739  |          0.000433736 |       0.0327365   |  0.0250903  |   0.0146516   |     0.00175461 |      0.0534528  |       0.105484  |          0.0616606 |          0.00922698 |            0.223074  |        0.8 |       0.1875 |   0.765836 |  0.272727 | False             | +10.55%    | +10.55%                | [+0.92%, +22.31%]  |
| Lorenz96_K12           | Lorenz-96            |  12 |          100 | esn_strong_1000     | full_symmetry_1111_qrc |         5 |             0.223743  |          0.206583  |          0.000307995 |       0.0316641   |  0.0171594  |   0.0140304   |    -0.00552875 |      0.0403186  |       0.0768389 |          0.0628008 |         -0.0219253  |            0.197434  |        0.6 |       0.625  |   0.546951 |  0.714286 | False             | +7.68%     | +7.68%                 | [-2.19%, +19.74%]  |
| Lorenz96_K12           | Lorenz-96            |  12 |          150 | esn_strong_1000     | full_symmetry_1111_qrc |         5 |             0.211968  |          0.205062  |          0.00218447  |       0.0309901   |  0.00690535 |   0.0130471   |    -0.0142376  |      0.0334154  |       0.0335147 |          0.062056  |         -0.0667642  |            0.149898  |        0.4 |       0.8125 |   0.236694 |  0.866667 | False             | +3.35%     | +3.35%                 | [-6.68%, +14.99%]  |
| Lorenz96_K12           | Lorenz-96            |  12 |          200 | esn_strong_1000     | full_symmetry_1111_qrc |         5 |             0.186724  |          0.204638  |          0.000849182 |       0.03106     | -0.017914   |   0.0141311   |    -0.0408968  |      0.00880239 |      -0.0963345 |          0.0757794 |         -0.219644   |            0.0469119 |        0.4 |       0.3125 |  -0.566931 |  0.405405 | False             | -9.63%     | -9.63%                 | [-21.96%, +4.69%]  |
| Lorenz96_K12           | Lorenz-96            |  12 |          300 | esn_strong_1000     | full_symmetry_1111_qrc |         5 |             0.160132  |          0.202292  |          0.00223908  |       0.0309239   | -0.0421596  |   0.0132512   |    -0.0635908  |     -0.0177362  |      -0.262176  |          0.0825982 |         -0.395571   |           -0.101205  |        0.2 |       0.125  |  -1.42284  |  0.2      | False             | -26.22%    | -26.22%                | [-39.56%, -10.12%] |
| Lorenz96_K12           | Lorenz-96            |  12 |          400 | esn_strong_1000     | full_symmetry_1111_qrc |         5 |             0.139699  |          0.197941  |          0.00256071  |       0.0309764   | -0.0582412  |   0.0138      |    -0.0798149  |     -0.0320463  |      -0.417039  |          0.0993345 |         -0.580005   |           -0.2406    |        0   |       0.0625 |  -1.88741  |  0.107143 | False             | -41.70%    | -41.70%                | [-58.00%, -24.06%] |

## Files

- `exp2_trials.csv`
- `exp2_paired_vs_esn.csv`
- `exp2_best_esn.csv`
- `exp2_dataset_summary.csv`
- `plots/`
- `metadata.json`
