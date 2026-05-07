# KS periodic sensor validation

Runtime 19.7s; K=8; seeds=4; train sizes=[50, 100, 200]; shots=[-1, 64].

## Main model vs readout-shared

| dataset             |   K | shots   |   train_size | baseline               | model                       |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   n_pairs |   p_wilcoxon |   p_holm |
|:--------------------|----:|:--------|-------------:|:-----------------------|:----------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|----------:|-------------:|---------:|
| KS_periodic_sensors |   8 | 64      |           50 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.0508 |       0.0496 |               0.0232 |     0.0016 |      0.0468 |       0.75 |         4 |        0.25  |        1 |
| KS_periodic_sensors |   8 | 64      |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.0504 |       0.0492 |               0.0226 |    -0.0196 |      0.0714 |       0.5  |         4 |        0.875 |        1 |
| KS_periodic_sensors |   8 | 64      |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.0498 |       0.0484 |               0.0281 |    -0.0157 |      0.0682 |       0.75 |         4 |        0.375 |        1 |
| KS_periodic_sensors |   8 | exact   |           50 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.0508 |       0.0492 |               0.0321 |     0.0072 |      0.0642 |       1    |         4 |        0.125 |        1 |
| KS_periodic_sensors |   8 | exact   |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.0504 |       0.0478 |               0.0511 |    -0.0024 |      0.1002 |       0.75 |         4 |        0.25  |        1 |
| KS_periodic_sensors |   8 | exact   |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |          0.0499 |       0.0472 |               0.0536 |    -0.0081 |      0.1122 |       0.75 |         4 |        0.25  |        1 |

## Mean NRMSE

|                |   cyclic_data_aug_pool_qrc |   global_random_rich_flat_qrc |   global_random_rich_shared_qrc |   ham_cyclic_onebody_qrc |   ham_cyclic_pairs_qrc |   ham_cyclic_rich_context_qrc |   ham_cyclic_rich_untied_readout_qrc |   local_untied_qrc |   persistence |   readout_shared_sym_qrc |
|:---------------|---------------------------:|------------------------------:|--------------------------------:|-------------------------:|-----------------------:|------------------------------:|-------------------------------------:|-------------------:|--------------:|-------------------------:|
| ('64', 50)     |                     0.0508 |                        0.0542 |                          0.0507 |                   0.0509 |                 0.0512 |                        0.0496 |                               0.0543 |             0.0545 |        0.0509 |                   0.0508 |
| ('64', 100)    |                     0.0504 |                        0.0521 |                          0.0504 |                   0.051  |                 0.0489 |                        0.0492 |                               0.0522 |             0.0526 |        0.0509 |                   0.0504 |
| ('64', 200)    |                     0.0498 |                        0.0503 |                          0.0503 |                   0.0509 |                 0.0483 |                        0.0484 |                               0.0505 |             0.051  |        0.0509 |                   0.0498 |
| ('exact', 50)  |                     0.0508 |                        0.0522 |                          0.0507 |                   0.0509 |                 0.0508 |                        0.0492 |                               0.0539 |             0.0545 |        0.0509 |                   0.0508 |
| ('exact', 100) |                     0.0504 |                        0.0521 |                          0.0505 |                   0.051  |                 0.0488 |                        0.0478 |                               0.0522 |             0.0526 |        0.0509 |                   0.0504 |
| ('exact', 200) |                     0.0499 |                        0.0503 |                          0.0502 |                   0.0508 |                 0.048  |                        0.0472 |                               0.0505 |             0.051  |        0.0509 |                   0.0499 |