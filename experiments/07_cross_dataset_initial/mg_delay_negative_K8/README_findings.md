# Mackey-Glass delay wrong-cyclic negative control

Runtime 19.0s; K=8; seeds=4; artificial delay vector has no cyclic symmetry.

## Main model vs readout-shared

| dataset               |   K | shots   |   train_size | baseline               | model                       |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   n_pairs |   p_wilcoxon |   p_holm |
|:----------------------|----:|:--------|-------------:|:-----------------------|:----------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|----------:|-------------:|---------:|
| MG_delay_wrong_cyclic |   8 | 64      |           50 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.1391 |       0.1451 |              -0.0437 |    -0.0747 |     -0.0127 |       0    |         4 |        0.125 |        1 |
| MG_delay_wrong_cyclic |   8 | 64      |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.139  |       0.1414 |              -0.0172 |    -0.0539 |      0.0195 |       0.5  |         4 |        0.625 |        1 |
| MG_delay_wrong_cyclic |   8 | 64      |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.1362 |       0.1377 |              -0.0114 |    -0.0447 |      0.0218 |       0.5  |         4 |        0.875 |        1 |
| MG_delay_wrong_cyclic |   8 | exact   |           50 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.1345 |       0.1368 |              -0.0181 |    -0.0525 |      0.0249 |       0.25 |         4 |        0.625 |        1 |
| MG_delay_wrong_cyclic |   8 | exact   |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.1339 |       0.1269 |               0.0521 |    -0.0175 |      0.1218 |       0.5  |         4 |        0.625 |        1 |
| MG_delay_wrong_cyclic |   8 | exact   |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.1303 |       0.122  |               0.0633 |     0.0114 |      0.1151 |       1    |         4 |        0.125 |        1 |

## Mean NRMSE

|                |   cyclic_data_aug_pool_qrc |   global_random_rich_flat_qrc |   global_random_rich_shared_qrc |   ham_cyclic_onebody_qrc |   ham_cyclic_pairs_qrc |   ham_cyclic_rich_context_qrc |   ham_cyclic_rich_untied_readout_qrc |   local_untied_qrc |   persistence |   readout_shared_sym_qrc |
|:---------------|---------------------------:|------------------------------:|--------------------------------:|-------------------------:|-----------------------:|------------------------------:|-------------------------------------:|-------------------:|--------------:|-------------------------:|
| ('64', 50)     |                     0.1391 |                        0.0607 |                          0.1273 |                   0.1515 |                 0.1509 |                        0.1451 |                               0.0913 |             0.1008 |        0.1523 |                   0.1391 |
| ('64', 100)    |                     0.139  |                        0.0511 |                          0.1243 |                   0.1516 |                 0.1509 |                        0.1414 |                               0.0846 |             0.0927 |        0.1523 |                   0.139  |
| ('64', 200)    |                     0.1362 |                        0.0359 |                          0.1212 |                   0.1515 |                 0.1499 |                        0.1377 |                               0.0722 |             0.0855 |        0.1523 |                   0.1362 |
| ('exact', 50)  |                     0.1345 |                        0.057  |                          0.1074 |                   0.1516 |                 0.1496 |                        0.1368 |                               0.0708 |             0.0887 |        0.1523 |                   0.1345 |
| ('exact', 100) |                     0.1339 |                        0.0373 |                          0.0997 |                   0.1516 |                 0.1498 |                        0.1269 |                               0.0532 |             0.0779 |        0.1523 |                   0.1339 |
| ('exact', 200) |                     0.1303 |                        0.0113 |                          0.0953 |                   0.1515 |                 0.1491 |                        0.122  |                               0.0256 |             0.0625 |        0.1523 |                   0.1303 |