# Sym-QRC final extensions (without classical ESN baselines)

## K=10 pilot

|   K | shots   |   train_size | baseline               | model                       |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   n_pairs |   p_wilcoxon |   p_holm |
|----:|:--------|-------------:|:-----------------------|:----------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|----------:|-------------:|---------:|
|  10 | 64      |          100 | readout_shared_sym_qrc | cyclic_data_aug_pool_qrc    |          0.2152 |       0.2152 |               0      |     0      |      0      |     0      |         3 |          1   |        1 |
|  10 | 64      |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2152 |       0.1841 |               0.1344 |    -0.0983 |      0.3371 |     0.6667 |         3 |          0.5 |        1 |
|  10 | 64      |          400 | readout_shared_sym_qrc | cyclic_data_aug_pool_qrc    |          0.1967 |       0.1967 |               0      |     0      |      0      |     0      |         3 |          1   |        1 |
|  10 | 64      |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.1967 |       0.1638 |               0.1559 |     0.0155 |      0.3453 |     0.6667 |         3 |          0.5 |        1 |
|  10 | exact   |          100 | readout_shared_sym_qrc | cyclic_data_aug_pool_qrc    |          0.2102 |       0.2102 |               0      |     0      |      0      |     0      |         3 |          1   |        1 |
|  10 | exact   |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2102 |       0.1786 |               0.1402 |    -0.105  |      0.291  |     0.6667 |         3 |          0.5 |        1 |
|  10 | exact   |          400 | readout_shared_sym_qrc | cyclic_data_aug_pool_qrc    |          0.191  |       0.191  |               0      |     0      |      0      |     0      |         3 |          1   |        1 |
|  10 | exact   |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.191  |       0.1554 |               0.1745 |    -0.0918 |      0.3665 |     0.6667 |         3 |          0.5 |        1 |

## Shot sweep

|   K | shots   |   train_size | baseline               | model                       |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   n_pairs |   p_wilcoxon |   p_holm |
|----:|:--------|-------------:|:-----------------------|:----------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|----------:|-------------:|---------:|
|   6 | 128     |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2748 |       0.2408 |               0.1219 |     0.0451 |      0.1929 |     0.8333 |         6 |       0.0625 |   0.0625 |
|   6 | 128     |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2727 |       0.2336 |               0.1415 |     0.0626 |      0.2174 |     0.8333 |         6 |       0.0625 |   0.0625 |
|   6 | 16      |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2805 |       0.2594 |               0.0744 |     0.0142 |      0.1287 |     0.8333 |         6 |       0.0938 |   0.0938 |
|   6 | 16      |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2772 |       0.2531 |               0.0862 |     0.0264 |      0.1388 |     0.8333 |         6 |       0.0938 |   0.0938 |
|   6 | 256     |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2736 |       0.2374 |               0.1309 |     0.0547 |      0.2025 |     0.8333 |         6 |       0.0625 |   0.0625 |
|   6 | 256     |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2719 |       0.2289 |               0.1561 |     0.0715 |      0.2414 |     0.8333 |         6 |       0.0625 |   0.0625 |
|   6 | 32      |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2783 |       0.2517 |               0.0949 |     0.03   |      0.1616 |     0.8333 |         6 |       0.0938 |   0.0938 |
|   6 | 32      |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2763 |       0.2474 |               0.1028 |     0.0255 |      0.1713 |     0.8333 |         6 |       0.0625 |   0.0625 |
|   6 | 512     |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2736 |       0.2363 |               0.1348 |     0.06   |      0.2097 |     0.8333 |         6 |       0.0625 |   0.0625 |
|   6 | 512     |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2721 |       0.2269 |               0.1644 |     0.0729 |      0.2469 |     0.8333 |         6 |       0.0625 |   0.0625 |
|   6 | 64      |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2749 |       0.2444 |               0.1097 |     0.0399 |      0.1761 |     0.8333 |         6 |       0.0625 |   0.0625 |
|   6 | 64      |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2735 |       0.2386 |               0.1259 |     0.0454 |      0.1996 |     0.8333 |         6 |       0.0625 |   0.0625 |
|   6 | exact   |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2735 |       0.2355 |               0.1374 |     0.0481 |      0.2094 |     0.8333 |         6 |       0.0625 |   0.0625 |
|   6 | exact   |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.2719 |       0.2234 |               0.1762 |     0.0859 |      0.2647 |     0.8333 |         6 |       0.0625 |   0.0625 |

## Budget fair

|   K |   total_budget |   train_size |   mean_baseline |   mean_model |   mean_relative_gain |   win_rate |   n_pairs |   shots_shared |   shots_ham |
|----:|---------------:|-------------:|----------------:|-------------:|---------------------:|-----------:|----------:|---------------:|------------:|
|   6 |            512 |          100 |          0.2795 |       0.269  |               0.0364 |     0.6667 |         6 |             21 |           8 |
|   6 |            512 |          400 |          0.2772 |       0.2617 |               0.0544 |     0.8333 |         6 |             21 |           8 |
|   6 |           1024 |          100 |          0.2759 |       0.2587 |               0.0613 |     0.6667 |         6 |             42 |          17 |
|   6 |           1024 |          400 |          0.2737 |       0.2524 |               0.0766 |     0.8333 |         6 |             42 |          17 |
|   6 |           2048 |          100 |          0.2762 |       0.2498 |               0.0949 |     0.8333 |         6 |             85 |          34 |
|   6 |           2048 |          400 |          0.2744 |       0.244  |               0.1094 |     0.8333 |         6 |             85 |          34 |
|   6 |           4096 |          100 |          0.2744 |       0.2429 |               0.1135 |     0.8333 |         6 |            170 |          68 |
|   6 |           4096 |          400 |          0.2725 |       0.2371 |               0.1279 |     0.8333 |         6 |            170 |          68 |
|   6 |           8192 |          100 |          0.2744 |       0.2403 |               0.1224 |     0.8333 |         6 |            341 |         136 |
|   6 |           8192 |          400 |          0.2723 |       0.2334 |               0.1409 |     0.8333 |         6 |            341 |         136 |

## Observable ablation

| shots   |   train_size | model            |   mean |    std |   count |
|:--------|-------------:|:-----------------|-------:|-------:|--------:|
| 64      |          100 | all_onebody      | 0.2655 | 0.019  |       8 |
| 64      |          100 | context_only     | 0.2947 | 0.0013 |       8 |
| 64      |          100 | equal_pairs      | 0.259  | 0.0208 |       8 |
| 64      |          100 | mixed_pairs      | 0.2488 | 0.0218 |       8 |
| 64      |          100 | rich_context     | 0.2461 | 0.0218 |       8 |
| 64      |          100 | rich_no_context  | 0.247  | 0.0216 |       8 |
| 64      |          100 | three_no_context | 0.247  | 0.0216 |       8 |
| 64      |          400 | all_onebody      | 0.264  | 0.0185 |       8 |
| 64      |          400 | context_only     | 0.2939 | 0.0017 |       8 |
| 64      |          400 | equal_pairs      | 0.2558 | 0.0207 |       8 |
| 64      |          400 | mixed_pairs      | 0.2445 | 0.0233 |       8 |
| 64      |          400 | rich_context     | 0.2409 | 0.0231 |       8 |
| 64      |          400 | rich_no_context  | 0.2418 | 0.0232 |       8 |
| 64      |          400 | three_no_context | 0.2418 | 0.0232 |       8 |
| exact   |          100 | all_onebody      | 0.2624 | 0.0207 |       8 |
| exact   |          100 | context_only     | 0.2926 | 0.0014 |       8 |
| exact   |          100 | equal_pairs      | 0.2535 | 0.0233 |       8 |
| exact   |          100 | mixed_pairs      | 0.2409 | 0.0247 |       8 |
| exact   |          100 | rich_context     | 0.235  | 0.0265 |       8 |
| exact   |          100 | rich_no_context  | 0.238  | 0.0241 |       8 |
| exact   |          100 | three_no_context | 0.238  | 0.0241 |       8 |
| exact   |          400 | all_onebody      | 0.261  | 0.0203 |       8 |
| exact   |          400 | context_only     | 0.2919 | 0.0012 |       8 |
| exact   |          400 | equal_pairs      | 0.2505 | 0.0233 |       8 |
| exact   |          400 | mixed_pairs      | 0.2363 | 0.0266 |       8 |
| exact   |          400 | rich_context     | 0.2252 | 0.03   |       8 |
| exact   |          400 | rich_no_context  | 0.2319 | 0.0268 |       8 |
| exact   |          400 | three_no_context | 0.2319 | 0.0268 |       8 |

## Rollout/VPT

| dataset         | metric   |   baseline |     ham |   relative_gain |   win_rate |   n_pairs |
|:----------------|:---------|-----------:|--------:|----------------:|-----------:|----------:|
| CML_periodic_K6 | mean_vpt |     0.0417 |  0.0833 |          0.3333 |     0.3333 |         3 |
| CML_periodic_K6 | nrmse5   |     2.3701 |  3.3802 |         -0.4406 |     0      |         3 |
| CML_periodic_K6 | nrmse10  |     3.7391 |  5.574  |         -0.5292 |     0      |         3 |
| CML_periodic_K6 | nrmse25  |     7.9789 | 14.7629 |         -0.8492 |     0      |         3 |
| Lorenz96_K6     | mean_vpt |     2      |  2.9167 |          0.5802 |     0.6667 |         3 |
| Lorenz96_K6     | nrmse5   |     1.0892 |  0.9396 |          0.128  |     0.6667 |         3 |
| Lorenz96_K6     | nrmse10  |     1.8331 |  1.7149 |          0.061  |     0.6667 |         3 |
| Lorenz96_K6     | nrmse25  |     2.3877 |  2.2734 |          0.0428 |     0.6667 |         3 |

## Prior broad cross-dataset verdict

| dataset_label                              |   settings |   seeds |   mean_gain_vs_shared |   median_gain_vs_shared |   min_gain_vs_shared |   max_gain_vs_shared |   positive_settings | all_settings_positive   |   mean_win_rate |   mean_ci_low |   settings_ci_positive |   mean_baseline_nrmse |   mean_model_nrmse |
|:-------------------------------------------|-----------:|--------:|----------------------:|------------------------:|---------------------:|---------------------:|--------------------:|:------------------------|----------------:|--------------:|-----------------------:|----------------------:|-------------------:|
| Lorenz96_K6_10seeds                        |          6 |      10 |                0.1266 |                  0.1209 |               0.0928 |               0.1845 |                   6 | True                    |          0.9    |        0.072  |                      6 |                0.2646 |             0.2309 |
| Lorenz96_K8_4seeds                         |          6 |       4 |                0.1361 |                  0.131  |               0.1218 |               0.1597 |                   6 | True                    |          0.75   |        0.0139 |                      5 |                0.2522 |             0.2173 |
| CoupledMapLattice_K6_10seeds               |          6 |      10 |                0.1394 |                  0.1335 |               0.1018 |               0.1817 |                   6 | True                    |          0.9    |        0.069  |                      6 |                1.5928 |             1.3693 |
| Advection_K6_5seeds                        |          6 |       5 |                0.1489 |                  0.1161 |               0.086  |               0.2704 |                   6 | True                    |          0.8667 |        0.0553 |                      4 |                0.0604 |             0.0514 |
| Burgers_K6_17seeds                         |         12 |      17 |                0.0177 |                  0.0156 |               0.0126 |               0.0281 |                  12 | True                    |          0.8235 |        0.0094 |                     12 |                0.0199 |             0.0195 |
| KuramotoSivashinsky_K8_4seeds              |          6 |       4 |                0.0351 |                  0.0301 |               0.0226 |               0.0536 |                   6 | True                    |          0.75   |       -0.0062 |                      2 |                0.0503 |             0.0486 |
| MackeyGlass_wrongCyclic_negative_K8_4seeds |          6 |       4 |                0.0042 |                 -0.0143 |              -0.0437 |               0.0633 |                   2 | False                   |          0.4583 |       -0.0387 |                      1 |                0.1355 |             0.135  |

