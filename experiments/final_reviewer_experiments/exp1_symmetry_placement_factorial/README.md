# Experiment 1C: Cross-dataset full E/H/O/R factorial

This is the full 16-cell symmetry-placement ablation across the Experiment-1 datasets. Each dataset uses the same four binary factors: `E` shared/cyclic encoding weights, `H` cyclic Hamiltonian couplings, `O` rich Pauli-observable orbits, and `R` shared cyclic readout. The `0000` baseline is fully untied.

## Protocol

- Datasets: Lorenz96_K6, Lorenz96_K8, Lorenz96_K10, Lorenz96_K12, Advection_K6, Advection_K8, Advection_K10, Advection_K12, KuramotoSivashinsky_K6, KuramotoSivashinsky_K8, KuramotoSivashinsky_K10, KuramotoSivashinsky_K12.
- Seeds: 20 paired seeds.
- Train sizes: 100, 200, 400.
- Noise condition: exact.
- Positive gains mean lower NRMSE than the `0000` all-untied baseline for the same dataset.

## Compact Summary

| dataset              |   K |   seeds | observable_only_gain   | H_plus_O_gain   | full_symmetry_gain   |   best_EHOR | best_configuration   | best_gain   |
|:---------------------|----:|--------:|:-----------------------|:----------------|:---------------------|------------:|:---------------------|:------------|
| Lorenz-96            |   6 |      20 | +12.05%                | +12.88%         | +19.50%              |        1111 | Full symmetry        | +19.50%     |
| Lorenz-96            |   8 |      20 | +4.46%                 | +4.09%          | +5.28%               |        1111 | Full symmetry        | +5.28%      |
| Lorenz-96            |  10 |      20 | +9.24%                 | +9.66%          | +18.25%              |        1111 | Full symmetry        | +18.25%     |
| Lorenz-96            |  12 |      20 | +6.85%                 | +6.94%          | +16.17%              |        1111 | Full symmetry        | +16.17%     |
| Advection            |   6 |      20 | +72.08%                | +72.84%         | +82.91%              |        1111 | Full symmetry        | +82.91%     |
| Advection            |   8 |      20 | +73.82%                | +74.01%         | +97.38%              |        1111 | Full symmetry        | +97.38%     |
| Advection            |  10 |      20 | +72.43%                | +74.61%         | +77.29%              |        1111 | Full symmetry        | +77.29%     |
| Advection            |  12 |      20 | +74.71%                | +74.76%         | +80.28%              |        1111 | Full symmetry        | +80.28%     |
| Kuramoto-Sivashinsky |   6 |      20 | +1.76%                 | +0.52%          | +8.35%               |        0101 | H+R                  | +22.28%     |
| Kuramoto-Sivashinsky |   8 |      20 | -0.26%                 | -1.07%          | +14.64%              |        1111 | Full symmetry        | +14.64%     |
| Kuramoto-Sivashinsky |  10 |      20 | -0.56%                 | -0.16%          | +11.62%              |        0001 | readout shared only  | +11.54%     |
| Kuramoto-Sivashinsky |  12 |      20 | -0.69%                 | -2.45%          | +13.09%              |        1111 | Full symmetry        | +13.09%     |

## Full 16-Cell Table

| dataset              |   K |   # |   EHOR | configuration          |   mean_nrmse | gain_vs_baseline_pct   | win_rate_vs_baseline   |   feature_dim |   readout_params |
|:---------------------|----:|----:|-------:|:-----------------------|-------------:|:-----------------------|:-----------------------|--------------:|-----------------:|
| Lorenz-96            |   6 |   1 |   0000 | Baseline (all untied)  |       0.2804 | baseline               | -                      |             4 |               24 |
| Lorenz-96            |   6 |   2 |   1000 | encoding tied only     |       0.2806 | -0.07%                 | 42%                    |             4 |               24 |
| Lorenz-96            |   6 |   3 |   0100 | Hamiltonian tied only  |       0.2823 | -0.71%                 | 45%                    |             4 |               24 |
| Lorenz-96            |   6 |   4 |   0010 | observable orbits only |       0.2466 | +12.05%                | 100%                   |            61 |              366 |
| Lorenz-96            |   6 |   5 |   0001 | readout shared only    |       0.2887 | -2.98%                 | 2%                     |             4 |                4 |
| Lorenz-96            |   6 |   6 |   1100 | E+H                    |       0.2777 | +0.93%                 | 40%                    |             4 |               24 |
| Lorenz-96            |   6 |   7 |   1010 | E+O                    |       0.2408 | +14.17%                | 98%                    |            61 |              366 |
| Lorenz-96            |   6 |   8 |   1001 | E+R                    |       0.2816 | -0.44%                 | 33%                    |             4 |                4 |
| Lorenz-96            |   6 |   9 |   0110 | H+O                    |       0.2443 | +12.88%                | 100%                   |            61 |              366 |
| Lorenz-96            |   6 |  10 |   0101 | H+R                    |       0.289  | -3.10%                 | 3%                     |             4 |                4 |
| Lorenz-96            |   6 |  11 |   0011 | O+R                    |       0.2777 | +0.94%                 | 65%                    |            61 |               61 |
| Lorenz-96            |   6 |  12 |   1110 | E+H+O                  |       0.252  | +10.16%                | 97%                    |            61 |              366 |
| Lorenz-96            |   6 |  13 |   1101 | E+H+R                  |       0.2752 | +1.85%                 | 68%                    |             4 |                4 |
| Lorenz-96            |   6 |  14 |   1011 | E+O+R                  |       0.2526 | +9.90%                 | 95%                    |            61 |               61 |
| Lorenz-96            |   6 |  15 |   0111 | H+O+R                  |       0.2774 | +1.07%                 | 70%                    |            61 |               61 |
| Lorenz-96            |   6 |  16 |   1111 | Full symmetry          |       0.2257 | +19.50%                | 100%                   |            61 |               61 |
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
| Advection            |   6 |   1 |   0000 | Baseline (all untied)  |       0.0724 | baseline               | -                      |             4 |               24 |
| Advection            |   6 |   2 |   1000 | encoding tied only     |       0.072  | +0.49%                 | 53%                    |             4 |               24 |
| Advection            |   6 |   3 |   0100 | Hamiltonian tied only  |       0.073  | -0.95%                 | 42%                    |             4 |               24 |
| Advection            |   6 |   4 |   0010 | observable orbits only |       0.0208 | +72.08%                | 100%                   |            61 |              366 |
| Advection            |   6 |   5 |   0001 | readout shared only    |       0.0772 | -6.79%                 | 7%                     |             4 |                4 |
| Advection            |   6 |   6 |   1100 | E+H                    |       0.071  | +1.78%                 | 53%                    |             4 |               24 |
| Advection            |   6 |   7 |   1010 | E+O                    |       0.0205 | +72.53%                | 100%                   |            61 |              366 |
| Advection            |   6 |   8 |   1001 | E+R                    |       0.0732 | -1.31%                 | 38%                    |             4 |                4 |
| Advection            |   6 |   9 |   0110 | H+O                    |       0.0203 | +72.84%                | 100%                   |            61 |              366 |
| Advection            |   6 |  10 |   0101 | H+R                    |       0.0771 | -6.65%                 | 8%                     |             4 |                4 |
| Advection            |   6 |  11 |   0011 | O+R                    |       0.0617 | +14.83%                | 100%                   |            61 |               61 |
| Advection            |   6 |  12 |   1110 | E+H+O                  |       0.0195 | +73.87%                | 100%                   |            61 |              366 |
| Advection            |   6 |  13 |   1101 | E+H+R                  |       0.0698 | +3.37%                 | 63%                    |             4 |                4 |
| Advection            |   6 |  14 |   1011 | E+O+R                  |       0.0485 | +33.11%                | 100%                   |            61 |               61 |
| Advection            |   6 |  15 |   0111 | H+O+R                  |       0.0621 | +14.23%                | 100%                   |            61 |               61 |
| Advection            |   6 |  16 |   1111 | Full symmetry          |       0.0123 | +82.91%                | 100%                   |            61 |               61 |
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
| Advection            |  10 |   1 |   0000 | Baseline (all untied)  |       0.0736 | baseline               | -                      |             4 |               40 |
| Advection            |  10 |   2 |   1000 | encoding tied only     |       0.0732 | +0.46%                 | 43%                    |             4 |               40 |
| Advection            |  10 |   3 |   0100 | Hamiltonian tied only  |       0.0731 | +0.56%                 | 57%                    |             4 |               40 |
| Advection            |  10 |   4 |   0010 | observable orbits only |       0.0209 | +72.43%                | 100%                   |            61 |              610 |
| Advection            |  10 |   5 |   0001 | readout shared only    |       0.0778 | -5.84%                 | 3%                     |             4 |                4 |
| Advection            |  10 |   6 |   1100 | E+H                    |       0.0718 | +2.36%                 | 55%                    |             4 |               40 |
| Advection            |  10 |   7 |   1010 | E+O                    |       0.0206 | +72.76%                | 100%                   |            61 |              610 |
| Advection            |  10 |   8 |   1001 | E+R                    |       0.0748 | -1.79%                 | 28%                    |             4 |                4 |
| Advection            |  10 |   9 |   0110 | H+O                    |       0.0192 | +74.61%                | 100%                   |            61 |              610 |
| Advection            |  10 |  10 |   0101 | H+R                    |       0.0778 | -5.84%                 | 3%                     |             4 |                4 |
| Advection            |  10 |  11 |   0011 | O+R                    |       0.07   | +4.80%                 | 90%                    |            61 |               61 |
| Advection            |  10 |  12 |   1110 | E+H+O                  |       0.0198 | +73.92%                | 100%                   |            61 |              610 |
| Advection            |  10 |  13 |   1101 | E+H+R                  |       0.0707 | +3.81%                 | 65%                    |             4 |                4 |
| Advection            |  10 |  14 |   1011 | E+O+R                  |       0.0554 | +24.59%                | 100%                   |            61 |               61 |
| Advection            |  10 |  15 |   0111 | H+O+R                  |       0.0701 | +4.60%                 | 93%                    |            61 |               61 |
| Advection            |  10 |  16 |   1111 | Full symmetry          |       0.0167 | +77.29%                | 100%                   |            61 |               61 |
| Advection            |  12 |   1 |   0000 | Baseline (all untied)  |       0.0727 | baseline               | -                      |             4 |               48 |
| Advection            |  12 |   2 |   1000 | encoding tied only     |       0.072  | +0.94%                 | 60%                    |             4 |               48 |
| Advection            |  12 |   3 |   0100 | Hamiltonian tied only  |       0.0725 | +0.24%                 | 50%                    |             4 |               48 |
| Advection            |  12 |   4 |   0010 | observable orbits only |       0.0191 | +74.71%                | 100%                   |            61 |              732 |
| Advection            |  12 |   5 |   0001 | readout shared only    |       0.0778 | -7.11%                 | 2%                     |             4 |                4 |
| Advection            |  12 |   6 |   1100 | E+H                    |       0.0711 | +2.08%                 | 48%                    |             4 |               48 |
| Advection            |  12 |   7 |   1010 | E+O                    |       0.0193 | +74.50%                | 100%                   |            61 |              732 |
| Advection            |  12 |   8 |   1001 | E+R                    |       0.0743 | -2.25%                 | 30%                    |             4 |                4 |
| Advection            |  12 |   9 |   0110 | H+O                    |       0.0191 | +74.76%                | 100%                   |            61 |              732 |
| Advection            |  12 |  10 |   0101 | H+R                    |       0.0775 | -6.75%                 | 5%                     |             4 |                4 |
| Advection            |  12 |  11 |   0011 | O+R                    |       0.0708 | +2.59%                 | 82%                    |            61 |               61 |
| Advection            |  12 |  12 |   1110 | E+H+O                  |       0.0198 | +73.74%                | 100%                   |            61 |              732 |
| Advection            |  12 |  13 |   1101 | E+H+R                  |       0.0697 | +3.97%                 | 60%                    |             4 |                4 |
| Advection            |  12 |  14 |   1011 | E+O+R                  |       0.0522 | +28.19%                | 100%                   |            61 |               61 |
| Advection            |  12 |  15 |   0111 | H+O+R                  |       0.0701 | +3.55%                 | 80%                    |            61 |               61 |
| Advection            |  12 |  16 |   1111 | Full symmetry          |       0.0143 | +80.28%                | 100%                   |            61 |               61 |
| Kuramoto-Sivashinsky |   6 |   1 |   0000 | Baseline (all untied)  |       0.0175 | baseline               | -                      |             4 |               24 |
| Kuramoto-Sivashinsky |   6 |   2 |   1000 | encoding tied only     |       0.0173 | +0.62%                 | 47%                    |             4 |               24 |
| Kuramoto-Sivashinsky |   6 |   3 |   0100 | Hamiltonian tied only  |       0.0172 | +0.95%                 | 52%                    |             4 |               24 |
| Kuramoto-Sivashinsky |   6 |   4 |   0010 | observable orbits only |       0.0171 | +1.76%                 | 45%                    |            61 |              366 |
| Kuramoto-Sivashinsky |   6 |   5 |   0001 | readout shared only    |       0.0128 | +21.43%                | 95%                    |             4 |                4 |
| Kuramoto-Sivashinsky |   6 |   6 |   1100 | E+H                    |       0.017  | +2.09%                 | 60%                    |             4 |               24 |
| Kuramoto-Sivashinsky |   6 |   7 |   1010 | E+O                    |       0.0173 | +0.27%                 | 33%                    |            61 |              366 |
| Kuramoto-Sivashinsky |   6 |   8 |   1001 | E+R                    |       0.0128 | +21.43%                | 90%                    |             4 |                4 |
| Kuramoto-Sivashinsky |   6 |   9 |   0110 | H+O                    |       0.0173 | +0.52%                 | 35%                    |            61 |              366 |
| Kuramoto-Sivashinsky |   6 |  10 |   0101 | H+R                    |       0.0127 | +22.28%                | 95%                    |             4 |                4 |
| Kuramoto-Sivashinsky |   6 |  11 |   0011 | O+R                    |       0.0131 | +19.53%                | 92%                    |            61 |               61 |
| Kuramoto-Sivashinsky |   6 |  12 |   1110 | E+H+O                  |       0.0172 | +1.37%                 | 35%                    |            61 |              366 |
| Kuramoto-Sivashinsky |   6 |  13 |   1101 | E+H+R                  |       0.0131 | +19.47%                | 82%                    |             4 |                4 |
| Kuramoto-Sivashinsky |   6 |  14 |   1011 | E+O+R                  |       0.0141 | +13.80%                | 73%                    |            61 |               61 |
| Kuramoto-Sivashinsky |   6 |  15 |   0111 | H+O+R                  |       0.0128 | +21.71%                | 92%                    |            61 |               61 |
| Kuramoto-Sivashinsky |   6 |  16 |   1111 | Full symmetry          |       0.0149 | +8.35%                 | 67%                    |            61 |               61 |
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
| Kuramoto-Sivashinsky |  10 |   1 |   0000 | Baseline (all untied)  |       0.0213 | baseline               | -                      |             4 |               40 |
| Kuramoto-Sivashinsky |  10 |   2 |   1000 | encoding tied only     |       0.0211 | +0.68%                 | 58%                    |             4 |               40 |
| Kuramoto-Sivashinsky |  10 |   3 |   0100 | Hamiltonian tied only  |       0.021  | +0.96%                 | 58%                    |             4 |               40 |
| Kuramoto-Sivashinsky |  10 |   4 |   0010 | observable orbits only |       0.0214 | -0.56%                 | 38%                    |            61 |              610 |
| Kuramoto-Sivashinsky |  10 |   5 |   0001 | readout shared only    |       0.0185 | +11.54%                | 98%                    |             4 |                4 |
| Kuramoto-Sivashinsky |  10 |   6 |   1100 | E+H                    |       0.0212 | +0.36%                 | 62%                    |             4 |               40 |
| Kuramoto-Sivashinsky |  10 |   7 |   1010 | E+O                    |       0.0214 | -0.93%                 | 38%                    |            61 |              610 |
| Kuramoto-Sivashinsky |  10 |   8 |   1001 | E+R                    |       0.0186 | +10.97%                | 90%                    |             4 |                4 |
| Kuramoto-Sivashinsky |  10 |   9 |   0110 | H+O                    |       0.0213 | -0.16%                 | 43%                    |            61 |              610 |
| Kuramoto-Sivashinsky |  10 |  10 |   0101 | H+R                    |       0.0185 | +11.27%                | 95%                    |             4 |                4 |
| Kuramoto-Sivashinsky |  10 |  11 |   0011 | O+R                    |       0.0186 | +11.14%                | 97%                    |            61 |               61 |
| Kuramoto-Sivashinsky |  10 |  12 |   1110 | E+H+O                  |       0.0217 | -2.27%                 | 37%                    |            61 |              610 |
| Kuramoto-Sivashinsky |  10 |  13 |   1101 | E+H+R                  |       0.0185 | +11.44%                | 100%                   |             4 |                4 |
| Kuramoto-Sivashinsky |  10 |  14 |   1011 | E+O+R                  |       0.0187 | +10.44%                | 87%                    |            61 |               61 |
| Kuramoto-Sivashinsky |  10 |  15 |   0111 | H+O+R                  |       0.0188 | +10.00%                | 87%                    |            61 |               61 |
| Kuramoto-Sivashinsky |  10 |  16 |   1111 | Full symmetry          |       0.0185 | +11.62%                | 87%                    |            61 |               61 |
| Kuramoto-Sivashinsky |  12 |   1 |   0000 | Baseline (all untied)  |       0.0217 | baseline               | -                      |             4 |               48 |
| Kuramoto-Sivashinsky |  12 |   2 |   1000 | encoding tied only     |       0.0216 | +0.55%                 | 60%                    |             4 |               48 |
| Kuramoto-Sivashinsky |  12 |   3 |   0100 | Hamiltonian tied only  |       0.0218 | -0.04%                 | 58%                    |             4 |               48 |
| Kuramoto-Sivashinsky |  12 |   4 |   0010 | observable orbits only |       0.0219 | -0.69%                 | 37%                    |            61 |              732 |
| Kuramoto-Sivashinsky |  12 |   5 |   0001 | readout shared only    |       0.0192 | +10.21%                | 95%                    |             4 |                4 |
| Kuramoto-Sivashinsky |  12 |   6 |   1100 | E+H                    |       0.0219 | -1.15%                 | 55%                    |             4 |               48 |
| Kuramoto-Sivashinsky |  12 |   7 |   1010 | E+O                    |       0.0221 | -1.96%                 | 40%                    |            61 |              732 |
| Kuramoto-Sivashinsky |  12 |   8 |   1001 | E+R                    |       0.0191 | +10.76%                | 100%                   |             4 |                4 |
| Kuramoto-Sivashinsky |  12 |   9 |   0110 | H+O                    |       0.0223 | -2.45%                 | 33%                    |            61 |              732 |
| Kuramoto-Sivashinsky |  12 |  10 |   0101 | H+R                    |       0.0192 | +10.19%                | 97%                    |             4 |                4 |
| Kuramoto-Sivashinsky |  12 |  11 |   0011 | O+R                    |       0.0194 | +9.66%                 | 92%                    |            61 |               61 |
| Kuramoto-Sivashinsky |  12 |  12 |   1110 | E+H+O                  |       0.0222 | -2.51%                 | 35%                    |            61 |              732 |
| Kuramoto-Sivashinsky |  12 |  13 |   1101 | E+H+R                  |       0.0192 | +10.41%                | 97%                    |             4 |                4 |
| Kuramoto-Sivashinsky |  12 |  14 |   1011 | E+O+R                  |       0.0195 | +8.76%                 | 80%                    |            61 |               61 |
| Kuramoto-Sivashinsky |  12 |  15 |   0111 | H+O+R                  |       0.0194 | +9.42%                 | 88%                    |            61 |               61 |
| Kuramoto-Sivashinsky |  12 |  16 |   1111 | Full symmetry          |       0.0187 | +13.09%                | 87%                    |            61 |               61 |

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
