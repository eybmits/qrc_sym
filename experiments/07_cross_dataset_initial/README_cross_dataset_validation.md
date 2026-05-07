# Cross-dataset validation summary

Main model: ham_cyclic_rich_context_qrc. Baseline: readout_shared_sym_qrc / cyclic data-pooling baseline.

| dataset               |   K | shots   |   train_size |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   n_pairs |   p_wilcoxon |   p_holm |
|:----------------------|----:|:--------|-------------:|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|----------:|-------------:|---------:|
| Lorenz96_K6_robust    |   6 | 256     |           25 |          0.2791 |       0.252  |               0.0962 |     0.0623 |      0.1295 |       0.85 |        20 |       0.0001 |   0.0007 |
| Lorenz96_K6_robust    |   6 | 256     |           50 |          0.2761 |       0.2432 |               0.1181 |     0.0765 |      0.1579 |       0.85 |        20 |       0      |   0.0003 |
| Lorenz96_K6_robust    |   6 | 256     |          100 |          0.2655 |       0.2279 |               0.1403 |     0.1032 |      0.1749 |       0.9  |        20 |       0      |   0.0001 |
| Lorenz96_K6_robust    |   6 | 256     |          200 |          0.2651 |       0.2272 |               0.1421 |     0.1078 |      0.1744 |       0.95 |        20 |       0      |   0      |
| Lorenz96_K6_robust    |   6 | 256     |          400 |          0.2656 |       0.2281 |               0.1403 |     0.1058 |      0.1729 |       0.95 |        20 |       0      |   0      |
| Lorenz96_K6_robust    |   6 | 64      |           25 |          0.2799 |       0.2561 |               0.0847 |     0.0553 |      0.1145 |       0.9  |        20 |       0.0001 |   0.0003 |
| Lorenz96_K6_robust    |   6 | 64      |           50 |          0.2768 |       0.2504 |               0.0942 |     0.0611 |      0.1285 |       0.9  |        20 |       0      |   0.0003 |
| Lorenz96_K6_robust    |   6 | 64      |          100 |          0.2672 |       0.2362 |               0.1151 |     0.083  |      0.1457 |       0.9  |        20 |       0      |   0.0001 |
| Lorenz96_K6_robust    |   6 | 64      |          200 |          0.2668 |       0.2346 |               0.1198 |     0.089  |      0.149  |       0.95 |        20 |       0      |   0      |
| Lorenz96_K6_robust    |   6 | 64      |          400 |          0.2671 |       0.2351 |               0.1189 |     0.0877 |      0.1501 |       0.95 |        20 |       0      |   0      |
| Lorenz96_K6_robust    |   6 | exact   |           25 |          0.2782 |       0.2498 |               0.1009 |     0.0657 |      0.1354 |       0.9  |        20 |       0.0001 |   0.0004 |
| Lorenz96_K6_robust    |   6 | exact   |           50 |          0.2755 |       0.2411 |               0.1239 |     0.0828 |      0.1614 |       0.85 |        20 |       0      |   0.0002 |
| Lorenz96_K6_robust    |   6 | exact   |          100 |          0.2646 |       0.2222 |               0.1591 |     0.1197 |      0.1979 |       0.9  |        20 |       0      |   0.0001 |
| Lorenz96_K6_robust    |   6 | exact   |          200 |          0.2645 |       0.2211 |               0.163  |     0.1247 |      0.2026 |       0.95 |        20 |       0      |   0      |
| Lorenz96_K6_robust    |   6 | exact   |          400 |          0.2652 |       0.2224 |               0.1603 |     0.1216 |      0.1988 |       0.95 |        20 |       0      |   0      |
| Lorenz96_K8_pilot     |   8 | 64      |           50 |          0.249  |       0.2175 |               0.1248 |     0.0135 |      0.236  |       0.75 |         4 |       0.25   |   1      |
| Lorenz96_K8_pilot     |   8 | 64      |          100 |          0.2509 |       0.2199 |               0.1218 |     0.0208 |      0.2227 |       0.75 |         4 |       0.25   |   1      |
| Lorenz96_K8_pilot     |   8 | 64      |          200 |          0.2579 |       0.2233 |               0.1317 |     0.0144 |      0.2491 |       0.75 |         4 |       0.25   |   1      |
| Lorenz96_K8_pilot     |   8 | exact   |           50 |          0.2482 |       0.211  |               0.1485 |     0.0207 |      0.2764 |       0.75 |         4 |       0.25   |   1      |
| Lorenz96_K8_pilot     |   8 | exact   |          100 |          0.2494 |       0.2164 |               0.1302 |     0.0217 |      0.2486 |       0.75 |         4 |       0.25   |   1      |
| Lorenz96_K8_pilot     |   8 | exact   |          200 |          0.2579 |       0.2157 |               0.1597 |    -0.0076 |      0.3037 |       0.75 |         4 |       0.25   |   1      |
| KS_periodic_sensors   |   8 | 64      |           50 |          0.0508 |       0.0496 |               0.0232 |     0.0016 |      0.0468 |       0.75 |         4 |       0.25   |   1      |
| KS_periodic_sensors   |   8 | 64      |          100 |          0.0504 |       0.0492 |               0.0226 |    -0.0196 |      0.0714 |       0.5  |         4 |       0.875  |   1      |
| KS_periodic_sensors   |   8 | 64      |          200 |          0.0498 |       0.0484 |               0.0281 |    -0.0157 |      0.0682 |       0.75 |         4 |       0.375  |   1      |
| KS_periodic_sensors   |   8 | exact   |           50 |          0.0508 |       0.0492 |               0.0321 |     0.0072 |      0.0642 |       1    |         4 |       0.125  |   1      |
| KS_periodic_sensors   |   8 | exact   |          100 |          0.0504 |       0.0478 |               0.0511 |    -0.0024 |      0.1002 |       0.75 |         4 |       0.25   |   1      |
| KS_periodic_sensors   |   8 | exact   |          200 |          0.0499 |       0.0472 |               0.0536 |    -0.0081 |      0.1122 |       0.75 |         4 |       0.25   |   1      |
| MG_delay_wrong_cyclic |   8 | 64      |           50 |          0.1391 |       0.1451 |              -0.0437 |    -0.0747 |     -0.0127 |       0    |         4 |       0.125  |   1      |
| MG_delay_wrong_cyclic |   8 | 64      |          100 |          0.139  |       0.1414 |              -0.0172 |    -0.0539 |      0.0195 |       0.5  |         4 |       0.625  |   1      |
| MG_delay_wrong_cyclic |   8 | 64      |          200 |          0.1362 |       0.1377 |              -0.0114 |    -0.0447 |      0.0218 |       0.5  |         4 |       0.875  |   1      |
| MG_delay_wrong_cyclic |   8 | exact   |           50 |          0.1345 |       0.1368 |              -0.0181 |    -0.0525 |      0.0249 |       0.25 |         4 |       0.625  |   1      |
| MG_delay_wrong_cyclic |   8 | exact   |          100 |          0.1339 |       0.1269 |               0.0521 |    -0.0175 |      0.1218 |       0.5  |         4 |       0.625  |   1      |
| MG_delay_wrong_cyclic |   8 | exact   |          200 |          0.1303 |       0.122  |               0.0633 |     0.0114 |      0.1151 |       1    |         4 |       0.125  |   1      |

Interpretation:
- Lorenz-96 K=6 is the robust main result with 20 seeds.
- Lorenz-96 K=8 is a small scaling pilot with 4 seeds; gains transfer but are not yet statistically powered.
- KS periodic sensors is a different spatiotemporal benchmark with periodic translation symmetry; gains are positive but small in this pilot.
- Mackey-Glass delay embedding is a wrong-cyclic negative control; gains are not systematic and can turn negative, which supports the claim that the method requires a real cyclic symmetry.
