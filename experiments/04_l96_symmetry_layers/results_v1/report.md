# Lorenz-96 QRC symmetry-layer comparison

## What was compared

- `local_untied_qrc`: same local QRC features per coordinate, but separate readout per site.
- `readout_shared_sym_qrc`: exactly the same local features, but one shared/tied readout across cyclic positions. This is the fairest readout-level symmetry comparison.
- `cyclic_data_aug_pool_qrc`: pooled cyclic training baseline. For local patches this is mathematically equivalent to the shared-readout estimator, so it is intentionally reported as an equivalence check.
- `observable_orbit_random_qrc`: global K-qubit reservoir with cyclic orbit observables and shared readout, but untied encoding and random site-dependent couplings.
- `encoding_cyclic_random_ham_qrc`: global reservoir with cyclic/shared local input encoding and orbit observables, but random site-dependent couplings.
- `full_cyclic_hamiltonian_qrc`: shared encoding, orbit observables, shared readout, and cyclic/circulant RZZ reservoir couplings.

Setup: standard Lorenz-96 K=6, F=8.0, horizon=1, train sizes=[25, 50, 100, 200], shots=[-1, 64], seeds=6.

## Mean NRMSE tables

### target=state, shots=64

|   train_size |   cyclic_data_aug_pool_qrc |   encoding_cyclic_random_ham_qrc |   full_cyclic_hamiltonian_qrc |   local_untied_qrc |   observable_orbit_random_qrc |   raw_global_random_qrc |   readout_shared_sym_qrc |
|-------------:|---------------------------:|---------------------------------:|------------------------------:|-------------------:|------------------------------:|------------------------:|-------------------------:|
|           25 |                     0.705  |                           0.8527 |                        0.8659 |             1.1222 |                        0.9792 |                  1.0969 |                   0.705  |
|           50 |                     0.6598 |                           0.8363 |                        0.8521 |             0.97   |                        0.9722 |                  0.9551 |                   0.6598 |
|          100 |                     0.6577 |                           0.8348 |                        0.8542 |             0.7696 |                        0.9685 |                  0.6861 |                   0.6577 |
|          200 |                     0.6514 |                           0.8331 |                        0.8519 |             0.6933 |                        0.9672 |                  0.5908 |                   0.6514 |

### target=state, shots=exact

|   train_size |   cyclic_data_aug_pool_qrc |   encoding_cyclic_random_ham_qrc |   full_cyclic_hamiltonian_qrc |   local_untied_qrc |   observable_orbit_random_qrc |   raw_global_random_qrc |   readout_shared_sym_qrc |
|-------------:|---------------------------:|---------------------------------:|------------------------------:|-------------------:|------------------------------:|------------------------:|-------------------------:|
|           25 |                     0.6649 |                           0.8366 |                        0.858  |             1.0971 |                        0.9758 |                  1.0736 |                   0.6649 |
|           50 |                     0.6219 |                           0.8203 |                        0.841  |             0.9534 |                        0.9698 |                  0.9545 |                   0.6219 |
|          100 |                     0.6188 |                           0.8205 |                        0.8437 |             0.7486 |                        0.9641 |                  0.6529 |                   0.6188 |
|          200 |                     0.6115 |                           0.8183 |                        0.8419 |             0.6628 |                        0.9628 |                  0.547  |                   0.6115 |

### target=residual, shots=64

|   train_size |   cyclic_data_aug_pool_qrc |   encoding_cyclic_random_ham_qrc |   full_cyclic_hamiltonian_qrc |   local_untied_qrc |   observable_orbit_random_qrc |   raw_global_random_qrc |   readout_shared_sym_qrc |
|-------------:|---------------------------:|---------------------------------:|------------------------------:|-------------------:|------------------------------:|------------------------:|-------------------------:|
|           25 |                     0.2501 |                           0.269  |                        0.2731 |             0.2848 |                        0.2912 |                  0.2829 |                   0.2501 |
|           50 |                     0.2302 |                           0.2634 |                        0.2681 |             0.2788 |                        0.2898 |                  0.2782 |                   0.2302 |
|          100 |                     0.2276 |                           0.262  |                        0.2686 |             0.2496 |                        0.2879 |                  0.2338 |                   0.2276 |
|          200 |                     0.2255 |                           0.2612 |                        0.2678 |             0.2356 |                        0.2869 |                  0.216  |                   0.2255 |

### target=residual, shots=exact

|   train_size |   cyclic_data_aug_pool_qrc |   encoding_cyclic_random_ham_qrc |   full_cyclic_hamiltonian_qrc |   local_untied_qrc |   observable_orbit_random_qrc |   raw_global_random_qrc |   readout_shared_sym_qrc |
|-------------:|---------------------------:|---------------------------------:|------------------------------:|-------------------:|------------------------------:|------------------------:|-------------------------:|
|           25 |                     0.2434 |                           0.2674 |                        0.2719 |             0.2851 |                        0.291  |                  0.2858 |                   0.2434 |
|           50 |                     0.2235 |                           0.2601 |                        0.2662 |             0.2783 |                        0.2898 |                  0.2797 |                   0.2235 |
|          100 |                     0.2219 |                           0.2589 |                        0.267  |             0.2473 |                        0.2874 |                  0.2288 |                   0.2219 |
|          200 |                     0.2192 |                           0.2584 |                        0.2663 |             0.2312 |                        0.2863 |                  0.2057 |                   0.2192 |

## Feature equivariance diagnostics

| feature_map                    |    mean |      std |
|:-------------------------------|--------:|---------:|
| local_patch_shared_features    | 0       | 0        |
| full_cyclic_hamiltonian_qrc    | 0       | 0        |
| encoding_cyclic_random_ham_qrc | 0.35347 | 0.106362 |
| raw_global_random_qrc          | 1.03209 | 0.062783 |
| observable_orbit_random_qrc    | 1.0428  | 0.053127 |

## Paired gains vs local_untied_qrc

| target_mode   | shots   |   train_size | model                          |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   p_wilcoxon |
|:--------------|:--------|-------------:|:-------------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|-------------:|
| residual      | 64      |           25 | cyclic_data_aug_pool_qrc       |          0.2848 |       0.2501 |               0.1232 |     0.0642 |      0.1797 |     1      |       0.0156 |
| residual      | 64      |           25 | encoding_cyclic_random_ham_qrc |          0.2848 |       0.269  |               0.0551 |     0.0056 |      0.1062 |     0.8333 |       0.0781 |
| residual      | 64      |           25 | full_cyclic_hamiltonian_qrc    |          0.2848 |       0.2731 |               0.0395 |    -0.0113 |      0.1073 |     0.6667 |       0.1562 |
| residual      | 64      |           25 | observable_orbit_random_qrc    |          0.2848 |       0.2912 |              -0.0231 |    -0.0481 |     -0.0033 |     0.3333 |       0.9219 |
| residual      | 64      |           25 | raw_global_random_qrc          |          0.2848 |       0.2829 |               0.0056 |    -0.0244 |      0.0265 |     0.5    |       0.4219 |
| residual      | 64      |           25 | readout_shared_sym_qrc         |          0.2848 |       0.2501 |               0.1232 |     0.0632 |      0.1787 |     1      |       0.0156 |
| residual      | 64      |           50 | cyclic_data_aug_pool_qrc       |          0.2788 |       0.2302 |               0.1768 |     0.1208 |      0.2267 |     1      |       0.0156 |
| residual      | 64      |           50 | encoding_cyclic_random_ham_qrc |          0.2788 |       0.2634 |               0.0544 |    -0.001  |      0.1113 |     0.8333 |       0.0781 |
| residual      | 64      |           50 | full_cyclic_hamiltonian_qrc    |          0.2788 |       0.2681 |               0.0344 |    -0.0324 |      0.1209 |     0.5    |       0.4219 |
| residual      | 64      |           50 | observable_orbit_random_qrc    |          0.2788 |       0.2898 |              -0.0425 |    -0.09   |     -0.002  |     0.5    |       0.8438 |
| residual      | 64      |           50 | raw_global_random_qrc          |          0.2788 |       0.2782 |              -0.0019 |    -0.06   |      0.0579 |     0.5    |       0.5781 |
| residual      | 64      |           50 | readout_shared_sym_qrc         |          0.2788 |       0.2302 |               0.1768 |     0.1161 |      0.2267 |     1      |       0.0156 |
| residual      | 64      |          100 | cyclic_data_aug_pool_qrc       |          0.2496 |       0.2276 |               0.0907 |     0.0676 |      0.1137 |     1      |       0.0156 |
| residual      | 64      |          100 | encoding_cyclic_random_ham_qrc |          0.2496 |       0.262  |              -0.0547 |    -0.1348 |      0.0131 |     0.3333 |       0.8906 |
| residual      | 64      |          100 | full_cyclic_hamiltonian_qrc    |          0.2496 |       0.2686 |              -0.086  |    -0.1881 |      0.0195 |     0.3333 |       0.9219 |
| residual      | 64      |          100 | observable_orbit_random_qrc    |          0.2496 |       0.2879 |              -0.1634 |    -0.2439 |     -0.0764 |     0.1667 |       0.9844 |
| residual      | 64      |          100 | raw_global_random_qrc          |          0.2496 |       0.2338 |               0.0547 |    -0.02   |      0.134  |     0.5    |       0.2188 |
| residual      | 64      |          100 | readout_shared_sym_qrc         |          0.2496 |       0.2276 |               0.0907 |     0.0673 |      0.1137 |     1      |       0.0156 |
| residual      | 64      |          200 | cyclic_data_aug_pool_qrc       |          0.2356 |       0.2255 |               0.0442 |     0.0337 |      0.0565 |     1      |       0.0156 |
| residual      | 64      |          200 | encoding_cyclic_random_ham_qrc |          0.2356 |       0.2612 |              -0.1161 |    -0.2051 |     -0.0411 |     0      |       1      |
| residual      | 64      |          200 | full_cyclic_hamiltonian_qrc    |          0.2356 |       0.2678 |              -0.1507 |    -0.2664 |     -0.0324 |     0.3333 |       0.9531 |
| residual      | 64      |          200 | observable_orbit_random_qrc    |          0.2356 |       0.2869 |              -0.2327 |    -0.335  |     -0.1203 |     0      |       1      |
| residual      | 64      |          200 | raw_global_random_qrc          |          0.2356 |       0.216  |               0.0706 |    -0.0285 |      0.1827 |     0.6667 |       0.2188 |
| residual      | 64      |          200 | readout_shared_sym_qrc         |          0.2356 |       0.2255 |               0.0442 |     0.0335 |      0.0574 |     1      |       0.0156 |
| residual      | exact   |           25 | cyclic_data_aug_pool_qrc       |          0.2851 |       0.2434 |               0.1474 |     0.077  |      0.2171 |     1      |       0.0156 |
| residual      | exact   |           25 | encoding_cyclic_random_ham_qrc |          0.2851 |       0.2674 |               0.0618 |     0.0096 |      0.1168 |     0.8333 |       0.0469 |
| residual      | exact   |           25 | full_cyclic_hamiltonian_qrc    |          0.2851 |       0.2719 |               0.0452 |    -0.0082 |      0.1132 |     0.6667 |       0.1094 |
| residual      | exact   |           25 | observable_orbit_random_qrc    |          0.2851 |       0.291  |              -0.0215 |    -0.0463 |     -0.0026 |     0.3333 |       0.8906 |
| residual      | exact   |           25 | raw_global_random_qrc          |          0.2851 |       0.2858 |              -0.0029 |    -0.028  |      0.0208 |     0.6667 |       0.5781 |
| residual      | exact   |           25 | readout_shared_sym_qrc         |          0.2851 |       0.2434 |               0.1474 |     0.0772 |      0.2176 |     1      |       0.0156 |
| residual      | exact   |           50 | cyclic_data_aug_pool_qrc       |          0.2783 |       0.2235 |               0.1997 |     0.1341 |      0.2531 |     1      |       0.0156 |
| residual      | exact   |           50 | encoding_cyclic_random_ham_qrc |          0.2783 |       0.2601 |               0.065  |     0.0052 |      0.1247 |     0.8333 |       0.0781 |
| residual      | exact   |           50 | full_cyclic_hamiltonian_qrc    |          0.2783 |       0.2662 |               0.039  |    -0.0285 |      0.1368 |     0.5    |       0.2812 |
| residual      | exact   |           50 | observable_orbit_random_qrc    |          0.2783 |       0.2898 |              -0.0448 |    -0.0948 |      0.0003 |     0.5    |       0.8438 |
| residual      | exact   |           50 | raw_global_random_qrc          |          0.2783 |       0.2797 |              -0.01   |    -0.083  |      0.0585 |     0.5    |       0.5781 |
| residual      | exact   |           50 | readout_shared_sym_qrc         |          0.2783 |       0.2235 |               0.1997 |     0.1341 |      0.2551 |     1      |       0.0156 |
| residual      | exact   |          100 | cyclic_data_aug_pool_qrc       |          0.2473 |       0.2219 |               0.1066 |     0.0711 |      0.1409 |     1      |       0.0156 |
| residual      | exact   |          100 | encoding_cyclic_random_ham_qrc |          0.2473 |       0.2589 |              -0.0508 |    -0.133  |      0.0136 |     0.3333 |       0.8438 |
| residual      | exact   |          100 | full_cyclic_hamiltonian_qrc    |          0.2473 |       0.267  |              -0.0889 |    -0.1961 |      0.0246 |     0.3333 |       0.9219 |
| residual      | exact   |          100 | observable_orbit_random_qrc    |          0.2473 |       0.2874 |              -0.1716 |    -0.2508 |     -0.0901 |     0      |       1      |
| residual      | exact   |          100 | raw_global_random_qrc          |          0.2473 |       0.2288 |               0.0665 |    -0.0147 |      0.1469 |     0.5    |       0.2188 |
| residual      | exact   |          100 | readout_shared_sym_qrc         |          0.2473 |       0.2219 |               0.1066 |     0.0725 |      0.1374 |     1      |       0.0156 |
| residual      | exact   |          200 | cyclic_data_aug_pool_qrc       |          0.2312 |       0.2192 |               0.0535 |     0.0391 |      0.0684 |     1      |       0.0156 |
| residual      | exact   |          200 | encoding_cyclic_random_ham_qrc |          0.2312 |       0.2584 |              -0.1266 |    -0.2289 |     -0.0445 |     0.1667 |       0.9844 |
| residual      | exact   |          200 | full_cyclic_hamiltonian_qrc    |          0.2312 |       0.2663 |              -0.1689 |    -0.3001 |     -0.0415 |     0.1667 |       0.9688 |
| residual      | exact   |          200 | observable_orbit_random_qrc    |          0.2312 |       0.2863 |              -0.2564 |    -0.3658 |     -0.134  |     0      |       1      |
| residual      | exact   |          200 | raw_global_random_qrc          |          0.2312 |       0.2057 |               0.0969 |    -0.0081 |      0.2096 |     0.8333 |       0.0781 |
| residual      | exact   |          200 | readout_shared_sym_qrc         |          0.2312 |       0.2192 |               0.0535 |     0.0384 |      0.0691 |     1      |       0.0156 |
| state         | 64      |           25 | cyclic_data_aug_pool_qrc       |          1.1222 |       0.705  |               0.3743 |     0.3158 |      0.4481 |     1      |       0.0156 |
| state         | 64      |           25 | encoding_cyclic_random_ham_qrc |          1.1222 |       0.8527 |               0.2348 |     0.1557 |      0.3128 |     1      |       0.0156 |
| state         | 64      |           25 | full_cyclic_hamiltonian_qrc    |          1.1222 |       0.8659 |               0.2308 |     0.1802 |      0.3071 |     1      |       0.0156 |
| state         | 64      |           25 | observable_orbit_random_qrc    |          1.1222 |       0.9792 |               0.1244 |     0.0836 |      0.1693 |     1      |       0.0156 |
| state         | 64      |           25 | raw_global_random_qrc          |          1.1222 |       1.0969 |               0.0189 |    -0.0347 |      0.0717 |     0.6667 |       0.1562 |
| state         | 64      |           25 | readout_shared_sym_qrc         |          1.1222 |       0.705  |               0.3743 |     0.3152 |      0.4472 |     1      |       0.0156 |
| state         | 64      |           50 | cyclic_data_aug_pool_qrc       |          0.97   |       0.6598 |               0.326  |     0.2829 |      0.3745 |     1      |       0.0156 |
| state         | 64      |           50 | encoding_cyclic_random_ham_qrc |          0.97   |       0.8363 |               0.106  |    -0.0789 |      0.256  |     0.6667 |       0.1094 |
| state         | 64      |           50 | full_cyclic_hamiltonian_qrc    |          0.97   |       0.8521 |               0.1032 |    -0.0639 |      0.2329 |     0.8333 |       0.1562 |
| state         | 64      |           50 | observable_orbit_random_qrc    |          0.97   |       0.9722 |              -0.0318 |    -0.1967 |      0.0907 |     0.5    |       0.4219 |
| state         | 64      |           50 | raw_global_random_qrc          |          0.97   |       0.9551 |              -0.0215 |    -0.2479 |      0.1377 |     0.6667 |       0.3438 |
| state         | 64      |           50 | readout_shared_sym_qrc         |          0.97   |       0.6598 |               0.326  |     0.2828 |      0.3795 |     1      |       0.0156 |
| state         | 64      |          100 | cyclic_data_aug_pool_qrc       |          0.7696 |       0.6577 |               0.15   |     0.1201 |      0.1815 |     1      |       0.0156 |
| state         | 64      |          100 | encoding_cyclic_random_ham_qrc |          0.7696 |       0.8348 |              -0.1407 |    -0.4155 |      0.0678 |     0.5    |       0.8438 |
| state         | 64      |          100 | full_cyclic_hamiltonian_qrc    |          0.7696 |       0.8542 |              -0.1478 |    -0.3888 |      0.0357 |     0.1667 |       0.9219 |
| state         | 64      |          100 | observable_orbit_random_qrc    |          0.7696 |       0.9685 |              -0.3127 |    -0.5913 |     -0.1223 |     0      |       1      |
| state         | 64      |          100 | raw_global_random_qrc          |          0.7696 |       0.6861 |               0.0585 |    -0.1902 |      0.2437 |     0.8333 |       0.1562 |
| state         | 64      |          100 | readout_shared_sym_qrc         |          0.7696 |       0.6577 |               0.15   |     0.1201 |      0.1826 |     1      |       0.0156 |
| state         | 64      |          200 | cyclic_data_aug_pool_qrc       |          0.6933 |       0.6514 |               0.0608 |     0.0492 |      0.0732 |     1      |       0.0156 |
| state         | 64      |          200 | encoding_cyclic_random_ham_qrc |          0.6933 |       0.8331 |              -0.2813 |    -0.5975 |     -0.0174 |     0.3333 |       0.8906 |
| state         | 64      |          200 | full_cyclic_hamiltonian_qrc    |          0.6933 |       0.8519 |              -0.2893 |    -0.6186 |     -0.054  |     0.1667 |       0.9844 |
| state         | 64      |          200 | observable_orbit_random_qrc    |          0.6933 |       0.9672 |              -0.4745 |    -0.8359 |     -0.2226 |     0      |       1      |
| state         | 64      |          200 | raw_global_random_qrc          |          0.6933 |       0.5908 |               0.081  |    -0.2186 |      0.2923 |     0.8333 |       0.1562 |
| state         | 64      |          200 | readout_shared_sym_qrc         |          0.6933 |       0.6514 |               0.0608 |     0.0487 |      0.0734 |     1      |       0.0156 |
| state         | exact   |           25 | cyclic_data_aug_pool_qrc       |          1.0971 |       0.6649 |               0.3993 |     0.3371 |      0.482  |     1      |       0.0156 |
| state         | exact   |           25 | encoding_cyclic_random_ham_qrc |          1.0971 |       0.8366 |               0.2286 |     0.1423 |      0.3182 |     1      |       0.0156 |
| state         | exact   |           25 | full_cyclic_hamiltonian_qrc    |          1.0971 |       0.858  |               0.2179 |     0.1487 |      0.3087 |     1      |       0.0156 |
| state         | exact   |           25 | observable_orbit_random_qrc    |          1.0971 |       0.9758 |               0.1042 |     0.0448 |      0.1669 |     1      |       0.0156 |
| state         | exact   |           25 | raw_global_random_qrc          |          1.0971 |       1.0736 |               0.0136 |    -0.0721 |      0.0949 |     0.5    |       0.4219 |
| state         | exact   |           25 | readout_shared_sym_qrc         |          1.0971 |       0.6649 |               0.3993 |     0.3369 |      0.4829 |     1      |       0.0156 |
| state         | exact   |           50 | cyclic_data_aug_pool_qrc       |          0.9534 |       0.6219 |               0.3551 |     0.314  |      0.4043 |     1      |       0.0156 |
| state         | exact   |           50 | encoding_cyclic_random_ham_qrc |          0.9534 |       0.8203 |               0.0937 |    -0.1383 |      0.2629 |     0.8333 |       0.0781 |
| state         | exact   |           50 | full_cyclic_hamiltonian_qrc    |          0.9534 |       0.841  |               0.0855 |    -0.1313 |      0.2455 |     0.8333 |       0.1562 |
| state         | exact   |           50 | observable_orbit_random_qrc    |          0.9534 |       0.9698 |              -0.0632 |    -0.2999 |      0.0907 |     0.5    |       0.4219 |
| state         | exact   |           50 | raw_global_random_qrc          |          0.9534 |       0.9545 |              -0.0564 |    -0.344  |      0.1281 |     0.6667 |       0.3438 |
| state         | exact   |           50 | readout_shared_sym_qrc         |          0.9534 |       0.6219 |               0.3551 |     0.3109 |      0.4042 |     1      |       0.0156 |
| state         | exact   |          100 | cyclic_data_aug_pool_qrc       |          0.7486 |       0.6188 |               0.1809 |     0.1431 |      0.2263 |     1      |       0.0156 |
| state         | exact   |          100 | encoding_cyclic_random_ham_qrc |          0.7486 |       0.8205 |              -0.1652 |    -0.4829 |      0.074  |     0.5    |       0.8438 |
| state         | exact   |          100 | full_cyclic_hamiltonian_qrc    |          0.7486 |       0.8437 |              -0.1784 |    -0.4621 |      0.0364 |     0.1667 |       0.9219 |
| state         | exact   |          100 | observable_orbit_random_qrc    |          0.7486 |       0.9641 |              -0.3578 |    -0.67   |     -0.1339 |     0      |       1      |
| state         | exact   |          100 | raw_global_random_qrc          |          0.7486 |       0.6529 |               0.0629 |    -0.2481 |      0.2752 |     0.8333 |       0.1562 |
| state         | exact   |          100 | readout_shared_sym_qrc         |          0.7486 |       0.6188 |               0.1809 |     0.1439 |      0.226  |     1      |       0.0156 |
| state         | exact   |          200 | cyclic_data_aug_pool_qrc       |          0.6628 |       0.6115 |               0.0777 |     0.06   |      0.0969 |     1      |       0.0156 |
| state         | exact   |          200 | encoding_cyclic_random_ham_qrc |          0.6628 |       0.8183 |              -0.3467 |    -0.7595 |     -0.0367 |     0.3333 |       0.9219 |
| state         | exact   |          200 | full_cyclic_hamiltonian_qrc    |          0.6628 |       0.8419 |              -0.3636 |    -0.8006 |     -0.0641 |     0.1667 |       0.9844 |
| state         | exact   |          200 | observable_orbit_random_qrc    |          0.6628 |       0.9628 |              -0.569  |    -1.0428 |     -0.2566 |     0      |       1      |
| state         | exact   |          200 | raw_global_random_qrc          |          0.6628 |       0.547  |               0.0793 |    -0.3223 |      0.3485 |     0.8333 |       0.1562 |
| state         | exact   |          200 | readout_shared_sym_qrc         |          0.6628 |       0.6115 |               0.0777 |     0.0581 |      0.0972 |     1      |       0.0156 |

## Main interpretation

1. Readout-level tying is the cleanest currently useful layer: it uses the identical local QRC feature tensor as the untied baseline and reduces the readout from K independent maps to one shared local rule.
2. The cyclic data augmentation/pooled baseline collapses to the same estimator in this local-patch formulation. Therefore readout tying should not be sold as beating data augmentation; it is the architectural version of the same symmetry prior.
3. Observable orbits alone are not enough if encoding and Hamiltonian break the group action. The equivariance diagnostic makes this visible.
4. The full cyclic Hamiltonian map is the only global lattice feature map here that is genuinely equivariant by construction. Its forecasting accuracy in this small statevector prototype is not automatically better than the local readout-tied baseline, but it is the most quantum-architectural symmetry mechanism and the most novel direction relative to classical RC readout tying.
