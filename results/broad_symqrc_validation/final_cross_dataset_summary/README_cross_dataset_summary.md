# Cross-dataset validation summary

Main comparison: `ham_cyclic_rich_context_qrc` against `readout_shared_sym_qrc`, the strong readout-level / cyclic data-pooling baseline. Positive gains mean Hamiltonian-level symmetry plus rich observable orbits improves over readout-only symmetry.

## Verdict by dataset

| dataset_label                              |   settings |   seeds |   mean_gain_vs_shared |   median_gain_vs_shared |   min_gain_vs_shared |   max_gain_vs_shared |   positive_settings | all_settings_positive   |   mean_win_rate |   mean_ci_low |   settings_ci_positive |   mean_baseline_nrmse |   mean_model_nrmse |
|:-------------------------------------------|-----------:|--------:|----------------------:|------------------------:|---------------------:|---------------------:|--------------------:|:------------------------|----------------:|--------------:|-----------------------:|----------------------:|-------------------:|
| Lorenz96_K6_10seeds                        |          6 |      10 |                0.1266 |                  0.1209 |               0.0928 |               0.1845 |                   6 | True                    |          0.9    |        0.072  |                      6 |                0.2646 |             0.2309 |
| Lorenz96_K8_4seeds                         |          6 |       4 |                0.1361 |                  0.131  |               0.1218 |               0.1597 |                   6 | True                    |          0.75   |        0.0139 |                      5 |                0.2522 |             0.2173 |
| CoupledMapLattice_K6_10seeds               |          6 |      10 |                0.1394 |                  0.1335 |               0.1018 |               0.1817 |                   6 | True                    |          0.9    |        0.069  |                      6 |                1.5928 |             1.3693 |
| Advection_K6_5seeds                        |          6 |       5 |                0.1489 |                  0.1161 |               0.086  |               0.2704 |                   6 | True                    |          0.8667 |        0.0553 |                      4 |                0.0604 |             0.0514 |
| Burgers_K6_17seeds                         |         12 |      17 |                0.0177 |                  0.0156 |               0.0126 |               0.0281 |                  12 | True                    |          0.8235 |        0.0094 |                     12 |                0.0199 |             0.0195 |
| KuramotoSivashinsky_K8_4seeds              |          6 |       4 |                0.0351 |                  0.0301 |               0.0226 |               0.0536 |                   6 | True                    |          0.75   |       -0.0062 |                      2 |                0.0503 |             0.0486 |
| MackeyGlass_wrongCyclic_negative_K8_4seeds |          6 |       4 |                0.0042 |                 -0.0143 |              -0.0437 |               0.0633 |                   2 | False                   |          0.4583 |       -0.0387 |                      1 |                0.1355 |             0.135  |

## Paired settings

| source_label                               | shots   |   train_size |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   n_pairs |
|:-------------------------------------------|:--------|-------------:|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|----------:|
| Lorenz96_K6_10seeds                        | 64      |           50 |          0.2719 |       0.2464 |               0.0928 |     0.0415 |      0.1436 |     0.9    |        10 |
| Lorenz96_K6_10seeds                        | 64      |          100 |          0.2653 |       0.2366 |               0.1072 |     0.0586 |      0.1594 |     0.9    |        10 |
| Lorenz96_K6_10seeds                        | 64      |          200 |          0.2595 |       0.2254 |               0.1308 |     0.0835 |      0.177  |     0.9    |        10 |
| Lorenz96_K6_10seeds                        | exact   |           50 |          0.2703 |       0.2399 |               0.111  |     0.0547 |      0.1637 |     0.9    |        10 |
| Lorenz96_K6_10seeds                        | exact   |          100 |          0.2632 |       0.2278 |               0.1331 |     0.0703 |      0.1969 |     0.9    |        10 |
| Lorenz96_K6_10seeds                        | exact   |          200 |          0.2571 |       0.2093 |               0.1845 |     0.1232 |      0.2496 |     0.9    |        10 |
| Lorenz96_K8_4seeds                         | 64      |           50 |          0.249  |       0.2175 |               0.1248 |     0.0135 |      0.236  |     0.75   |         4 |
| Lorenz96_K8_4seeds                         | 64      |          100 |          0.2509 |       0.2199 |               0.1218 |     0.0208 |      0.2227 |     0.75   |         4 |
| Lorenz96_K8_4seeds                         | 64      |          200 |          0.2579 |       0.2233 |               0.1317 |     0.0144 |      0.2491 |     0.75   |         4 |
| Lorenz96_K8_4seeds                         | exact   |           50 |          0.2482 |       0.211  |               0.1485 |     0.0207 |      0.2764 |     0.75   |         4 |
| Lorenz96_K8_4seeds                         | exact   |          100 |          0.2494 |       0.2164 |               0.1302 |     0.0217 |      0.2486 |     0.75   |         4 |
| Lorenz96_K8_4seeds                         | exact   |          200 |          0.2579 |       0.2157 |               0.1597 |    -0.0076 |      0.3037 |     0.75   |         4 |
| CoupledMapLattice_K6_10seeds               | 64      |           50 |          1.6369 |       1.4692 |               0.1018 |     0.0416 |      0.1705 |     0.9    |        10 |
| CoupledMapLattice_K6_10seeds               | 64      |          100 |          1.5978 |       1.3845 |               0.1317 |     0.0701 |      0.2095 |     0.9    |        10 |
| CoupledMapLattice_K6_10seeds               | 64      |          200 |          1.586  |       1.369  |               0.1353 |     0.0638 |      0.2115 |     0.9    |        10 |
| CoupledMapLattice_K6_10seeds               | exact   |           50 |          1.6079 |       1.4151 |               0.1185 |     0.0362 |      0.1978 |     0.9    |        10 |
| CoupledMapLattice_K6_10seeds               | exact   |          100 |          1.5704 |       1.3059 |               0.1671 |     0.0961 |      0.2503 |     0.9    |        10 |
| CoupledMapLattice_K6_10seeds               | exact   |          200 |          1.5577 |       1.272  |               0.1817 |     0.1062 |      0.2611 |     0.9    |        10 |
| Advection_K6_5seeds                        | 64      |           50 |          0.0634 |       0.0578 |               0.086  |    -0.0079 |      0.1547 |     0.8    |         5 |
| Advection_K6_5seeds                        | 64      |          100 |          0.0615 |       0.055  |               0.1034 |     0.0048 |      0.1784 |     0.8    |         5 |
| Advection_K6_5seeds                        | 64      |          200 |          0.06   |       0.0521 |               0.1288 |     0.028  |      0.2119 |     0.8    |         5 |
| Advection_K6_5seeds                        | exact   |           50 |          0.062  |       0.0557 |               0.0987 |    -0.0019 |      0.1782 |     0.8    |         5 |
| Advection_K6_5seeds                        | exact   |          100 |          0.0587 |       0.0465 |               0.2063 |     0.1226 |      0.2702 |     1      |         5 |
| Advection_K6_5seeds                        | exact   |          200 |          0.0568 |       0.0413 |               0.2704 |     0.186  |      0.3409 |     1      |         5 |
| Burgers_K6_17seeds                         | 256     |           50 |          0.02   |       0.0197 |               0.0144 |     0.0076 |      0.0217 |     0.8235 |        17 |
| Burgers_K6_17seeds                         | 256     |          100 |          0.0199 |       0.0196 |               0.0127 |     0.0036 |      0.0219 |     0.7647 |        17 |
| Burgers_K6_17seeds                         | 256     |          200 |          0.0198 |       0.0194 |               0.0207 |     0.0115 |      0.0303 |     0.8235 |        17 |
| Burgers_K6_17seeds                         | 256     |          400 |          0.0197 |       0.0193 |               0.0241 |     0.015  |      0.0337 |     0.9412 |        17 |
| Burgers_K6_17seeds                         | 64      |           50 |          0.02   |       0.0197 |               0.013  |     0.0069 |      0.0196 |     0.7647 |        17 |
| Burgers_K6_17seeds                         | 64      |          100 |          0.0199 |       0.0196 |               0.0132 |     0.0058 |      0.0208 |     0.7647 |        17 |
| Burgers_K6_17seeds                         | 64      |          200 |          0.0198 |       0.0195 |               0.0169 |     0.0091 |      0.0252 |     0.7647 |        17 |
| Burgers_K6_17seeds                         | 64      |          400 |          0.0198 |       0.0194 |               0.0198 |     0.0116 |      0.0285 |     0.8824 |        17 |
| Burgers_K6_17seeds                         | exact   |           50 |          0.02   |       0.0197 |               0.0126 |     0.0052 |      0.0207 |     0.8235 |        17 |
| Burgers_K6_17seeds                         | exact   |          100 |          0.0199 |       0.0196 |               0.0136 |     0.0053 |      0.0224 |     0.7647 |        17 |
| Burgers_K6_17seeds                         | exact   |          200 |          0.0198 |       0.0193 |               0.0229 |     0.0137 |      0.0328 |     0.8824 |        17 |
| Burgers_K6_17seeds                         | exact   |          400 |          0.0197 |       0.0192 |               0.0281 |     0.0178 |      0.0383 |     0.8824 |        17 |
| KuramotoSivashinsky_K8_4seeds              | 64      |           50 |          0.0508 |       0.0496 |               0.0232 |     0.0016 |      0.0468 |     0.75   |         4 |
| KuramotoSivashinsky_K8_4seeds              | 64      |          100 |          0.0504 |       0.0492 |               0.0226 |    -0.0196 |      0.0714 |     0.5    |         4 |
| KuramotoSivashinsky_K8_4seeds              | 64      |          200 |          0.0498 |       0.0484 |               0.0281 |    -0.0157 |      0.0682 |     0.75   |         4 |
| KuramotoSivashinsky_K8_4seeds              | exact   |           50 |          0.0508 |       0.0492 |               0.0321 |     0.0072 |      0.0642 |     1      |         4 |
| KuramotoSivashinsky_K8_4seeds              | exact   |          100 |          0.0504 |       0.0478 |               0.0511 |    -0.0024 |      0.1002 |     0.75   |         4 |
| KuramotoSivashinsky_K8_4seeds              | exact   |          200 |          0.0499 |       0.0472 |               0.0536 |    -0.0081 |      0.1122 |     0.75   |         4 |
| MackeyGlass_wrongCyclic_negative_K8_4seeds | 64      |           50 |          0.1391 |       0.1451 |              -0.0437 |    -0.0747 |     -0.0127 |     0      |         4 |
| MackeyGlass_wrongCyclic_negative_K8_4seeds | 64      |          100 |          0.139  |       0.1414 |              -0.0172 |    -0.0539 |      0.0195 |     0.5    |         4 |
| MackeyGlass_wrongCyclic_negative_K8_4seeds | 64      |          200 |          0.1362 |       0.1377 |              -0.0114 |    -0.0447 |      0.0218 |     0.5    |         4 |
| MackeyGlass_wrongCyclic_negative_K8_4seeds | exact   |           50 |          0.1345 |       0.1368 |              -0.0181 |    -0.0525 |      0.0249 |     0.25   |         4 |
| MackeyGlass_wrongCyclic_negative_K8_4seeds | exact   |          100 |          0.1339 |       0.1269 |               0.0521 |    -0.0175 |      0.1218 |     0.5    |         4 |
| MackeyGlass_wrongCyclic_negative_K8_4seeds | exact   |          200 |          0.1303 |       0.122  |               0.0633 |     0.0114 |      0.1151 |     1      |         4 |

## Interpretation

- Strong and consistent gains: Lorenz-96 K6/K8 and Coupled Map Lattice.
- Positive but smaller transfer gains: periodic Burgers/Advection and Kuramoto-Sivashinsky sensors.
- Negative control: Mackey-Glass delay embedding does not show systematic gains when a false cyclic channel symmetry is imposed.
- Conclusion: the benefit is robust across several systems with real cyclic/translation symmetry, but it is not universal and becomes weak for near-linear or persistence-dominated PDE sensors.
