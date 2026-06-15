# Experiment 1C: Cross-dataset full E/H/O/R factorial

This is the full 16-cell symmetry-placement ablation across the Experiment-1 datasets. Each dataset uses the same four binary factors: `E` shared/cyclic encoding weights, `H` cyclic Hamiltonian couplings, `O` rich Pauli-observable orbits, and `R` shared cyclic readout. The `0000` baseline is fully untied.

## Protocol

- Datasets: Lorenz96_K8, Lorenz96_K10, Lorenz96_K12, Advection_K8, KuramotoSivashinsky_K8.
- Seeds: 20 paired seeds.
- Train sizes: 100, 200, 400.
- Noise condition: exact.
- Positive gains mean lower NRMSE than the `0000` all-untied baseline for the same dataset.

## Compact Summary

| dataset              |   K |   seeds | observable_only_gain   | H_plus_O_gain   | full_symmetry_gain   |   best_EHOR | best_configuration   | best_gain   |
|:---------------------|----:|--------:|:-----------------------|:----------------|:---------------------|------------:|:---------------------|:------------|
| Lorenz-96            |   8 |      20 | +4.46%                 | +4.09%          | +5.28%               |        1111 | Full symmetry        | +5.28%      |
| Lorenz-96            |  10 |      20 | +9.24%                 | +9.66%          | +18.25%              |        1111 | Full symmetry        | +18.25%     |
| Lorenz-96            |  12 |      20 | +6.85%                 | +6.94%          | +16.17%              |        1111 | Full symmetry        | +16.17%     |
| Advection            |   8 |      20 | +73.82%                | +74.01%         | +97.38%              |        1111 | Full symmetry        | +97.38%     |
| Kuramoto-Sivashinsky |   8 |      20 | -0.26%                 | -1.07%          | +14.64%              |        1111 | Full symmetry        | +14.64%     |

## Full 16-Cell Table

| dataset              |   K |   # |   EHOR | configuration          |   mean_nrmse | gain_vs_baseline_pct   | win_rate_vs_baseline   |   feature_dim |   readout_params |
|:---------------------|----:|----:|-------:|:-----------------------|-------------:|:-----------------------|:-----------------------|--------------:|-----------------:|
| Lorenz-96            |   8 |   1 |   0000 | Baseline (all untied)  |       0.2596 | baseline               | -                      |             4 |               32 |
| Lorenz-96            |   8 |   2 |   1000 | encoding tied only     |       0.2595 | +0.00%                 | 33%                    |             4 |               32 |
| Lorenz-96            |   8 |   3 |   0100 | Hamiltonian tied only  |       0.2596 | -0.02%                 | 48%                    |             4 |               32 |
| Lorenz-96            |   8 |   4 |   0010 | observable orbits only |       0.248  | +4.46%                 | 97%                    |            61 |              488 |
| Lorenz-96            |   8 |   5 |   0001 | readout shared only    |       0.2619 | -0.89%                 | 10%                    |             4 |                4 |
| Lorenz-96            |   8 |   6 |   1100 | E+H                    |       0.2573 | +0.86%                 | 65%                    |             4 |               32 |
| Lorenz-96            |   8 |   7 |   1010 | E+O                    |       0.2466 | +4.99%                 | 97%                    |            61 |              488 |
| Lorenz-96            |   8 |   8 |   1001 | E+R                    |       0.2604 | -0.34%                 | 30%                    |             4 |                4 |
| Lorenz-96            |   8 |   9 |   0110 | H+O                    |       0.249  | +4.09%                 | 93%                    |            61 |              488 |
| Lorenz-96            |   8 |  10 |   0101 | H+R                    |       0.262  | -0.94%                 | 25%                    |             4 |                4 |
| Lorenz-96            |   8 |  11 |   0011 | O+R                    |       0.2605 | -0.38%                 | 38%                    |            61 |               61 |
| Lorenz-96            |   8 |  12 |   1110 | E+H+O                  |       0.2498 | +3.77%                 | 80%                    |            61 |              488 |
| Lorenz-96            |   8 |  13 |   1101 | E+H+R                  |       0.2571 | +0.95%                 | 67%                    |             4 |                4 |
| Lorenz-96            |   8 |  14 |   1011 | E+O+R                  |       0.2515 | +3.12%                 | 92%                    |            61 |               61 |
| Lorenz-96            |   8 |  15 |   0111 | H+O+R                  |       0.261  | -0.54%                 | 32%                    |            61 |               61 |
| Lorenz-96            |   8 |  16 |   1111 | Full symmetry          |       0.2459 | +5.28%                 | 77%                    |            61 |               61 |
| Lorenz-96            |  10 |   1 |   0000 | Baseline (all untied)  |       0.2394 | baseline               | -                      |             4 |               40 |
| Lorenz-96            |  10 |   2 |   1000 | encoding tied only     |       0.2369 | +1.03%                 | 58%                    |             4 |               40 |
| Lorenz-96            |  10 |   3 |   0100 | Hamiltonian tied only  |       0.2391 | +0.09%                 | 55%                    |             4 |               40 |
| Lorenz-96            |  10 |   4 |   0010 | observable orbits only |       0.2172 | +9.24%                 | 100%                   |            61 |              610 |
| Lorenz-96            |  10 |   5 |   0001 | readout shared only    |       0.2458 | -2.73%                 | 2%                     |             4 |                4 |
| Lorenz-96            |  10 |   6 |   1100 | E+H                    |       0.2324 | +2.88%                 | 67%                    |             4 |               40 |
| Lorenz-96            |  10 |   7 |   1010 | E+O                    |       0.2117 | +11.54%                | 100%                   |            61 |              610 |
| Lorenz-96            |  10 |   8 |   1001 | E+R                    |       0.2379 | +0.60%                 | 37%                    |             4 |                4 |
| Lorenz-96            |  10 |   9 |   0110 | H+O                    |       0.2162 | +9.66%                 | 100%                   |            61 |              610 |
| Lorenz-96            |  10 |  10 |   0101 | H+R                    |       0.2454 | -2.53%                 | 5%                     |             4 |                4 |
| Lorenz-96            |  10 |  11 |   0011 | O+R                    |       0.2414 | -0.88%                 | 30%                    |            61 |               61 |
| Lorenz-96            |  10 |  12 |   1110 | E+H+O                  |       0.2167 | +9.45%                 | 92%                    |            61 |              610 |
| Lorenz-96            |  10 |  13 |   1101 | E+H+R                  |       0.2288 | +4.38%                 | 77%                    |             4 |                4 |
| Lorenz-96            |  10 |  14 |   1011 | E+O+R                  |       0.212  | +11.44%                | 100%                   |            61 |               61 |
| Lorenz-96            |  10 |  15 |   0111 | H+O+R                  |       0.2424 | -1.31%                 | 23%                    |            61 |               61 |
| Lorenz-96            |  10 |  16 |   1111 | Full symmetry          |       0.1957 | +18.25%                | 100%                   |            61 |               61 |
| Lorenz-96            |  12 |   1 |   0000 | Baseline (all untied)  |       0.2522 | baseline               | -                      |             4 |               48 |
| Lorenz-96            |  12 |   2 |   1000 | encoding tied only     |       0.2498 | +0.94%                 | 53%                    |             4 |               48 |
| Lorenz-96            |  12 |   3 |   0100 | Hamiltonian tied only  |       0.2511 | +0.44%                 | 68%                    |             4 |               48 |
| Lorenz-96            |  12 |   4 |   0010 | observable orbits only |       0.2349 | +6.85%                 | 100%                   |            61 |              732 |
| Lorenz-96            |  12 |   5 |   0001 | readout shared only    |       0.2561 | -1.57%                 | 2%                     |             4 |                4 |
| Lorenz-96            |  12 |   6 |   1100 | E+H                    |       0.2471 | +2.02%                 | 67%                    |             4 |               48 |
| Lorenz-96            |  12 |   7 |   1010 | E+O                    |       0.2328 | +7.71%                 | 98%                    |            61 |              732 |
| Lorenz-96            |  12 |   8 |   1001 | E+R                    |       0.2496 | +1.03%                 | 50%                    |             4 |                4 |
| Lorenz-96            |  12 |   9 |   0110 | H+O                    |       0.2347 | +6.94%                 | 100%                   |            61 |              732 |
| Lorenz-96            |  12 |  10 |   0101 | H+R                    |       0.2559 | -1.47%                 | 7%                     |             4 |                4 |
| Lorenz-96            |  12 |  11 |   0011 | O+R                    |       0.2539 | -0.67%                 | 22%                    |            61 |               61 |
| Lorenz-96            |  12 |  12 |   1110 | E+H+O                  |       0.2349 | +6.88%                 | 87%                    |            61 |              732 |
| Lorenz-96            |  12 |  13 |   1101 | E+H+R                  |       0.2428 | +3.73%                 | 90%                    |             4 |                4 |
| Lorenz-96            |  12 |  14 |   1011 | E+O+R                  |       0.2311 | +8.37%                 | 100%                   |            61 |               61 |
| Lorenz-96            |  12 |  15 |   0111 | H+O+R                  |       0.2543 | -0.82%                 | 15%                    |            61 |               61 |
| Lorenz-96            |  12 |  16 |   1111 | Full symmetry          |       0.2114 | +16.17%                | 100%                   |            61 |               61 |
| Advection            |   8 |   1 |   0000 | Baseline (all untied)  |       0.0732 | baseline               | -                      |             4 |               32 |
| Advection            |   8 |   2 |   1000 | encoding tied only     |       0.072  | +1.61%                 | 55%                    |             4 |               32 |
| Advection            |   8 |   3 |   0100 | Hamiltonian tied only  |       0.0731 | +0.05%                 | 53%                    |             4 |               32 |
| Advection            |   8 |   4 |   0010 | observable orbits only |       0.0199 | +73.82%                | 100%                   |            61 |              488 |
| Advection            |   8 |   5 |   0001 | readout shared only    |       0.0774 | -5.84%                 | 8%                     |             4 |                4 |
| Advection            |   8 |   6 |   1100 | E+H                    |       0.073  | +0.25%                 | 43%                    |             4 |               32 |
| Advection            |   8 |   7 |   1010 | E+O                    |       0.0197 | +74.13%                | 100%                   |            61 |              488 |
| Advection            |   8 |   8 |   1001 | E+R                    |       0.0734 | -0.50%                 | 50%                    |             4 |                4 |
| Advection            |   8 |   9 |   0110 | H+O                    |       0.0197 | +74.01%                | 100%                   |            61 |              488 |
| Advection            |   8 |  10 |   0101 | H+R                    |       0.0775 | -6.07%                 | 10%                    |             4 |                4 |
| Advection            |   8 |  11 |   0011 | O+R                    |       0.066  | +9.77%                 | 98%                    |            61 |               61 |
| Advection            |   8 |  12 |   1110 | E+H+O                  |       0.0203 | +73.24%                | 100%                   |            61 |              488 |
| Advection            |   8 |  13 |   1101 | E+H+R                  |       0.0713 | +2.48%                 | 58%                    |             4 |                4 |
| Advection            |   8 |  14 |   1011 | E+O+R                  |       0.0493 | +32.67%                | 100%                   |            61 |               61 |
| Advection            |   8 |  15 |   0111 | H+O+R                  |       0.0666 | +9.05%                 | 98%                    |            61 |               61 |
| Advection            |   8 |  16 |   1111 | Full symmetry          |       0.0019 | +97.38%                | 100%                   |            61 |               61 |
| Kuramoto-Sivashinsky |   8 |   1 |   0000 | Baseline (all untied)  |       0.0243 | baseline               | -                      |             4 |               32 |
| Kuramoto-Sivashinsky |   8 |   2 |   1000 | encoding tied only     |       0.0242 | +0.60%                 | 60%                    |             4 |               32 |
| Kuramoto-Sivashinsky |   8 |   3 |   0100 | Hamiltonian tied only  |       0.0241 | +0.76%                 | 58%                    |             4 |               32 |
| Kuramoto-Sivashinsky |   8 |   4 |   0010 | observable orbits only |       0.0244 | -0.26%                 | 48%                    |            61 |              488 |
| Kuramoto-Sivashinsky |   8 |   5 |   0001 | readout shared only    |       0.0219 | +8.89%                 | 90%                    |             4 |                4 |
| Kuramoto-Sivashinsky |   8 |   6 |   1100 | E+H                    |       0.0242 | +0.54%                 | 62%                    |             4 |               32 |
| Kuramoto-Sivashinsky |   8 |   7 |   1010 | E+O                    |       0.0247 | -1.79%                 | 45%                    |            61 |              488 |
| Kuramoto-Sivashinsky |   8 |   8 |   1001 | E+R                    |       0.0216 | +9.88%                 | 97%                    |             4 |                4 |
| Kuramoto-Sivashinsky |   8 |   9 |   0110 | H+O                    |       0.0246 | -1.07%                 | 48%                    |            61 |              488 |
| Kuramoto-Sivashinsky |   8 |  10 |   0101 | H+R                    |       0.0218 | +9.19%                 | 95%                    |             4 |                4 |
| Kuramoto-Sivashinsky |   8 |  11 |   0011 | O+R                    |       0.0218 | +9.00%                 | 87%                    |            61 |               61 |
| Kuramoto-Sivashinsky |   8 |  12 |   1110 | E+H+O                  |       0.0244 | -0.57%                 | 40%                    |            61 |              488 |
| Kuramoto-Sivashinsky |   8 |  13 |   1101 | E+H+R                  |       0.0214 | +10.80%                | 100%                   |             4 |                4 |
| Kuramoto-Sivashinsky |   8 |  14 |   1011 | E+O+R                  |       0.0215 | +10.34%                | 95%                    |            61 |               61 |
| Kuramoto-Sivashinsky |   8 |  15 |   0111 | H+O+R                  |       0.0218 | +9.30%                 | 92%                    |            61 |               61 |
| Kuramoto-Sivashinsky |   8 |  16 |   1111 | Full symmetry          |       0.0205 | +14.64%                | 100%                   |            61 |               61 |

## Files

- `exp1_trials.csv`
- `exp1_factorial_table.csv`
- `exp1_factorial_table_formatted.csv`
- `exp1_by_train.csv`
- `exp1_by_train_formatted.csv`
- `exp1_compact_summary.csv`
- `exp1_compact_summary_formatted.csv`
- `exp1_paired_vs_baseline.csv`
- `metadata.json`
