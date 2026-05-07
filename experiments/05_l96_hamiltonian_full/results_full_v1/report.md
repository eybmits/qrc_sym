# Hamiltonian-level cyclic Sym-QRC on Lorenz-96

## Configuration

K=8, train_sizes=[25, 50, 100, 200], shots=[-1, 64, 256], seeds completed=3, target=residual.

## What is implemented

`ham_cyclic_rich_context_qrc` implements cyclic data re-uploading, translationally invariant XX/YY/ZZ ring couplings, orbit-covariant local Pauli observables, invariant global context features, and a shared cyclic readout. This is Hamiltonian-/circuit-level symmetry rather than only readout tying.

## Equivariance diagnostics

| feature_map                 |   mean |   std |
|:----------------------------|-------:|------:|
| local_patch_shared_features |      0 |     0 |
| ham_cyclic_compact_qrc      |      0 |     0 |
| ham_cyclic_rich_qrc         |      0 |     0 |
| ham_cyclic_rich_context_qrc |      0 |     0 |

## Mean residual test NRMSE

|                |   cyclic_data_aug_pool_qrc |   ham_cyclic_compact_qrc |   ham_cyclic_rich_context_qrc |   ham_cyclic_rich_qrc |   local_untied_qrc |   readout_shared_sym_qrc |
|:---------------|---------------------------:|-------------------------:|------------------------------:|----------------------:|-------------------:|-------------------------:|
| ('256', 25)    |                     0.2501 |                   0.2549 |                        0.2506 |                0.2506 |             0.2585 |                   0.2501 |
| ('256', 50)    |                     0.2517 |                   0.2545 |                        0.2477 |                0.2481 |             0.2535 |                   0.2517 |
| ('256', 100)   |                     0.2527 |                   0.254  |                        0.2459 |                0.2473 |             0.2526 |                   0.2527 |
| ('256', 200)   |                     0.2521 |                   0.2534 |                        0.2434 |                0.247  |             0.2515 |                   0.2521 |
| ('64', 25)     |                     0.2503 |                   0.2535 |                        0.2506 |                0.2507 |             0.2586 |                   0.2503 |
| ('64', 50)     |                     0.2521 |                   0.2536 |                        0.2476 |                0.2485 |             0.2536 |                   0.2521 |
| ('64', 100)    |                     0.2526 |                   0.2543 |                        0.246  |                0.2483 |             0.2528 |                   0.2526 |
| ('64', 200)    |                     0.2519 |                   0.2534 |                        0.2436 |                0.2485 |             0.2518 |                   0.2519 |
| ('exact', 25)  |                     0.2502 |                   0.255  |                        0.2476 |                0.2504 |             0.2585 |                   0.2502 |
| ('exact', 50)  |                     0.2516 |                   0.2538 |                        0.2473 |                0.2479 |             0.2536 |                   0.2516 |
| ('exact', 100) |                     0.2525 |                   0.2543 |                        0.2454 |                0.2468 |             0.2527 |                   0.2525 |
| ('exact', 200) |                     0.2518 |                   0.2537 |                        0.2425 |                0.2461 |             0.2516 |                   0.2518 |

## Paired gains vs local untied QRC

| shots   |   train_size | model                       |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   p_wilcoxon |
|:--------|-------------:|:----------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|-------------:|
| 256     |           25 | ham_cyclic_compact_qrc      |          0.2585 |       0.2549 |               0.0136 |     0.0024 |      0.0249 |     1      |        0.125 |
| 256     |           25 | ham_cyclic_rich_context_qrc |          0.2585 |       0.2506 |               0.0303 |     0.0145 |      0.0466 |     1      |        0.125 |
| 256     |           25 | ham_cyclic_rich_qrc         |          0.2585 |       0.2506 |               0.0306 |     0.0102 |      0.0569 |     1      |        0.125 |
| 256     |           25 | readout_shared_sym_qrc      |          0.2585 |       0.2501 |               0.0322 |     0.0192 |      0.043  |     1      |        0.125 |
| 256     |           50 | ham_cyclic_compact_qrc      |          0.2535 |       0.2545 |              -0.0041 |    -0.0186 |      0.0101 |     0.3333 |        0.75  |
| 256     |           50 | ham_cyclic_rich_context_qrc |          0.2535 |       0.2477 |               0.0229 |    -0.0073 |      0.062  |     0.6667 |        0.25  |
| 256     |           50 | ham_cyclic_rich_qrc         |          0.2535 |       0.2481 |               0.0212 |    -0.0171 |      0.059  |     0.6667 |        0.25  |
| 256     |           50 | readout_shared_sym_qrc      |          0.2535 |       0.2517 |               0.0072 |    -0.0105 |      0.0186 |     0.6667 |        0.25  |
| 256     |          100 | ham_cyclic_compact_qrc      |          0.2526 |       0.254  |              -0.0055 |    -0.0161 |      0.005  |     0.3333 |        0.875 |
| 256     |          100 | ham_cyclic_rich_context_qrc |          0.2526 |       0.2459 |               0.0262 |    -0.015  |      0.0782 |     0.6667 |        0.25  |
| 256     |          100 | ham_cyclic_rich_qrc         |          0.2526 |       0.2473 |               0.021  |    -0.0417 |      0.0746 |     0.6667 |        0.375 |
| 256     |          100 | readout_shared_sym_qrc      |          0.2526 |       0.2527 |              -0.0004 |    -0.0084 |      0.0059 |     0.6667 |        0.625 |
| 256     |          200 | ham_cyclic_compact_qrc      |          0.2515 |       0.2534 |              -0.0079 |    -0.0216 |      0.007  |     0.3333 |        0.875 |
| 256     |          200 | ham_cyclic_rich_context_qrc |          0.2515 |       0.2434 |               0.0317 |    -0.0231 |      0.0949 |     0.6667 |        0.25  |
| 256     |          200 | ham_cyclic_rich_qrc         |          0.2515 |       0.247  |               0.0175 |    -0.0638 |      0.0779 |     0.6667 |        0.375 |
| 256     |          200 | readout_shared_sym_qrc      |          0.2515 |       0.2521 |              -0.0022 |    -0.0121 |      0.0052 |     0.6667 |        0.625 |
| 64      |           25 | ham_cyclic_compact_qrc      |          0.2586 |       0.2535 |               0.0195 |     0.0136 |      0.025  |     1      |        0.125 |
| 64      |           25 | ham_cyclic_rich_context_qrc |          0.2586 |       0.2506 |               0.031  |     0.014  |      0.05   |     1      |        0.125 |
| 64      |           25 | ham_cyclic_rich_qrc         |          0.2586 |       0.2507 |               0.0306 |     0.0103 |      0.054  |     1      |        0.125 |
| 64      |           25 | readout_shared_sym_qrc      |          0.2586 |       0.2503 |               0.0319 |     0.0181 |      0.0444 |     1      |        0.125 |
| 64      |           50 | ham_cyclic_compact_qrc      |          0.2536 |       0.2536 |               0.0002 |    -0.0058 |      0.0097 |     0.3333 |        0.625 |
| 64      |           50 | ham_cyclic_rich_context_qrc |          0.2536 |       0.2476 |               0.0235 |    -0.0093 |      0.0652 |     0.6667 |        0.25  |
| 64      |           50 | ham_cyclic_rich_qrc         |          0.2536 |       0.2485 |               0.0202 |    -0.0195 |      0.0579 |     0.6667 |        0.25  |
| 64      |           50 | readout_shared_sym_qrc      |          0.2536 |       0.2521 |               0.0062 |    -0.0115 |      0.021  |     0.6667 |        0.375 |
| 64      |          100 | ham_cyclic_compact_qrc      |          0.2528 |       0.2543 |              -0.0059 |    -0.0166 |      0.0037 |     0.3333 |        0.875 |
| 64      |          100 | ham_cyclic_rich_context_qrc |          0.2528 |       0.246  |               0.0264 |    -0.0179 |      0.0806 |     0.6667 |        0.375 |
| 64      |          100 | ham_cyclic_rich_qrc         |          0.2528 |       0.2483 |               0.0175 |    -0.047  |      0.0742 |     0.6667 |        0.375 |
| 64      |          100 | readout_shared_sym_qrc      |          0.2528 |       0.2526 |               0.0008 |    -0.0061 |      0.0074 |     0.6667 |        0.375 |
| 64      |          200 | ham_cyclic_compact_qrc      |          0.2518 |       0.2534 |              -0.0064 |    -0.0166 |      0.0059 |     0.3333 |        0.875 |
| 64      |          200 | ham_cyclic_rich_context_qrc |          0.2518 |       0.2436 |               0.032  |    -0.0217 |      0.0939 |     0.6667 |        0.25  |
| 64      |          200 | ham_cyclic_rich_qrc         |          0.2518 |       0.2485 |               0.0128 |    -0.0699 |      0.076  |     0.6667 |        0.375 |
| 64      |          200 | readout_shared_sym_qrc      |          0.2518 |       0.2519 |              -0.0003 |    -0.0086 |      0.005  |     0.6667 |        0.625 |
| exact   |           25 | ham_cyclic_compact_qrc      |          0.2585 |       0.255  |               0.0137 |     0.0033 |      0.0243 |     1      |        0.125 |
| exact   |           25 | ham_cyclic_rich_context_qrc |          0.2585 |       0.2476 |               0.0422 |     0.015  |      0.0633 |     1      |        0.125 |
| exact   |           25 | ham_cyclic_rich_qrc         |          0.2585 |       0.2504 |               0.0313 |     0.0112 |      0.0573 |     1      |        0.125 |
| exact   |           25 | readout_shared_sym_qrc      |          0.2585 |       0.2502 |               0.0322 |     0.019  |      0.0438 |     1      |        0.125 |
| exact   |           50 | ham_cyclic_compact_qrc      |          0.2536 |       0.2538 |              -0.0005 |    -0.0074 |      0.0094 |     0.3333 |        0.625 |
| exact   |           50 | ham_cyclic_rich_context_qrc |          0.2536 |       0.2473 |               0.0247 |    -0.0069 |      0.0636 |     0.6667 |        0.25  |
| exact   |           50 | ham_cyclic_rich_qrc         |          0.2536 |       0.2479 |               0.0223 |    -0.0155 |      0.0599 |     0.6667 |        0.25  |
| exact   |           50 | readout_shared_sym_qrc      |          0.2536 |       0.2516 |               0.0079 |    -0.0104 |      0.0209 |     0.6667 |        0.25  |
| exact   |          100 | ham_cyclic_compact_qrc      |          0.2527 |       0.2543 |              -0.0061 |    -0.0164 |      0.0032 |     0.3333 |        0.875 |
| exact   |          100 | ham_cyclic_rich_context_qrc |          0.2527 |       0.2454 |               0.0288 |    -0.0138 |      0.0794 |     0.6667 |        0.25  |
| exact   |          100 | ham_cyclic_rich_qrc         |          0.2527 |       0.2468 |               0.0232 |    -0.0392 |      0.0765 |     0.6667 |        0.375 |
| exact   |          100 | readout_shared_sym_qrc      |          0.2527 |       0.2525 |               0.0008 |    -0.0076 |      0.0083 |     0.6667 |        0.375 |
| exact   |          200 | ham_cyclic_compact_qrc      |          0.2516 |       0.2537 |              -0.0087 |    -0.0215 |      0.0049 |     0.3333 |        0.875 |
| exact   |          200 | ham_cyclic_rich_context_qrc |          0.2516 |       0.2425 |               0.0354 |    -0.0208 |      0.0954 |     0.6667 |        0.25  |
| exact   |          200 | ham_cyclic_rich_qrc         |          0.2516 |       0.2461 |               0.0215 |    -0.061  |      0.081  |     0.6667 |        0.375 |
| exact   |          200 | readout_shared_sym_qrc      |          0.2516 |       0.2518 |              -0.001  |    -0.0114 |      0.0054 |     0.6667 |        0.625 |

## Paired gains vs readout-shared local QRC

| shots   |   train_size | model                       |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   p_wilcoxon |
|:--------|-------------:|:----------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|-------------:|
| 256     |           25 | ham_cyclic_compact_qrc      |          0.2501 |       0.2549 |              -0.0194 |    -0.0425 |      0.0058 |     0.3333 |        0.875 |
| 256     |           25 | ham_cyclic_rich_context_qrc |          0.2501 |       0.2506 |              -0.0022 |    -0.0298 |      0.0279 |     0.3333 |        0.75  |
| 256     |           25 | ham_cyclic_rich_qrc         |          0.2501 |       0.2506 |              -0.0018 |    -0.0343 |      0.0232 |     0.6667 |        0.625 |
| 256     |           50 | ham_cyclic_compact_qrc      |          0.2517 |       0.2545 |              -0.0117 |    -0.0379 |      0.0203 |     0.3333 |        0.75  |
| 256     |           50 | ham_cyclic_rich_context_qrc |          0.2517 |       0.2477 |               0.0154 |    -0.0264 |      0.0717 |     0.6667 |        0.375 |
| 256     |           50 | ham_cyclic_rich_qrc         |          0.2517 |       0.2481 |               0.0139 |    -0.0364 |      0.0462 |     0.6667 |        0.375 |
| 256     |          100 | ham_cyclic_compact_qrc      |          0.2527 |       0.254  |              -0.0052 |    -0.0221 |      0.0036 |     0.6667 |        0.625 |
| 256     |          100 | ham_cyclic_rich_context_qrc |          0.2527 |       0.2459 |               0.0265 |    -0.0209 |      0.0769 |     0.6667 |        0.25  |
| 256     |          100 | ham_cyclic_rich_qrc         |          0.2527 |       0.2473 |               0.021  |    -0.0479 |      0.0823 |     0.6667 |        0.375 |
| 256     |          200 | ham_cyclic_compact_qrc      |          0.2521 |       0.2534 |              -0.0056 |    -0.0217 |      0.0031 |     0.6667 |        0.625 |
| 256     |          200 | ham_cyclic_rich_context_qrc |          0.2521 |       0.2434 |               0.034  |    -0.0233 |      0.0902 |     0.6667 |        0.25  |
| 256     |          200 | ham_cyclic_rich_qrc         |          0.2521 |       0.247  |               0.0195 |    -0.064  |      0.0889 |     0.6667 |        0.375 |
| 64      |           25 | ham_cyclic_compact_qrc      |          0.2503 |       0.2535 |              -0.013  |    -0.0256 |      0.007  |     0.3333 |        0.875 |
| 64      |           25 | ham_cyclic_rich_context_qrc |          0.2503 |       0.2506 |              -0.0013 |    -0.0319 |      0.0325 |     0.3333 |        0.625 |
| 64      |           25 | ham_cyclic_rich_qrc         |          0.2503 |       0.2507 |              -0.0015 |    -0.0357 |      0.0215 |     0.6667 |        0.625 |
| 64      |           50 | ham_cyclic_compact_qrc      |          0.2521 |       0.2536 |              -0.0063 |    -0.0273 |      0.021  |     0.3333 |        0.75  |
| 64      |           50 | ham_cyclic_rich_context_qrc |          0.2521 |       0.2476 |               0.0168 |    -0.031  |      0.0758 |     0.6667 |        0.375 |
| 64      |           50 | ham_cyclic_rich_qrc         |          0.2521 |       0.2485 |               0.0137 |    -0.0414 |      0.0492 |     0.6667 |        0.375 |
| 64      |          100 | ham_cyclic_compact_qrc      |          0.2526 |       0.2543 |              -0.0067 |    -0.0243 |      0.0027 |     0.6667 |        0.625 |
| 64      |          100 | ham_cyclic_rich_context_qrc |          0.2526 |       0.246  |               0.0255 |    -0.0256 |      0.0796 |     0.6667 |        0.375 |
| 64      |          100 | ham_cyclic_rich_qrc         |          0.2526 |       0.2483 |               0.0164 |    -0.0549 |      0.0798 |     0.6667 |        0.375 |
| 64      |          200 | ham_cyclic_compact_qrc      |          0.2519 |       0.2534 |              -0.0061 |    -0.0193 |      0.0009 |     0.6667 |        0.625 |
| 64      |          200 | ham_cyclic_rich_context_qrc |          0.2519 |       0.2436 |               0.0324 |    -0.0243 |      0.0894 |     0.6667 |        0.25  |
| 64      |          200 | ham_cyclic_rich_qrc         |          0.2519 |       0.2485 |               0.0129 |    -0.0726 |      0.0839 |     0.6667 |        0.375 |
| exact   |           25 | ham_cyclic_compact_qrc      |          0.2502 |       0.255  |              -0.0193 |    -0.0423 |      0.0054 |     0.3333 |        0.875 |
| exact   |           25 | ham_cyclic_rich_context_qrc |          0.2502 |       0.2476 |               0.0101 |    -0.0301 |      0.0304 |     0.6667 |        0.25  |
| exact   |           25 | ham_cyclic_rich_qrc         |          0.2502 |       0.2504 |              -0.0011 |    -0.0341 |      0.0242 |     0.6667 |        0.625 |
| exact   |           50 | ham_cyclic_compact_qrc      |          0.2516 |       0.2538 |              -0.0088 |    -0.029  |      0.0196 |     0.3333 |        0.75  |
| exact   |           50 | ham_cyclic_rich_context_qrc |          0.2516 |       0.2473 |               0.0164 |    -0.0285 |      0.0732 |     0.6667 |        0.375 |
| exact   |           50 | ham_cyclic_rich_qrc         |          0.2516 |       0.2479 |               0.0143 |    -0.0372 |      0.0474 |     0.6667 |        0.375 |
| exact   |          100 | ham_cyclic_compact_qrc      |          0.2525 |       0.2543 |              -0.007  |    -0.0249 |      0.0024 |     0.6667 |        0.625 |
| exact   |          100 | ham_cyclic_rich_context_qrc |          0.2525 |       0.2454 |               0.028  |    -0.0223 |      0.078  |     0.6667 |        0.25  |
| exact   |          100 | ham_cyclic_rich_qrc         |          0.2525 |       0.2468 |               0.0221 |    -0.0479 |      0.0835 |     0.6667 |        0.375 |
| exact   |          200 | ham_cyclic_compact_qrc      |          0.2518 |       0.2537 |              -0.0077 |    -0.0246 |      0.002  |     0.3333 |        0.75  |
| exact   |          200 | ham_cyclic_rich_context_qrc |          0.2518 |       0.2425 |               0.0364 |    -0.024  |      0.0905 |     0.6667 |        0.25  |
| exact   |          200 | ham_cyclic_rich_qrc         |          0.2518 |       0.2461 |               0.0222 |    -0.0642 |      0.0914 |     0.6667 |        0.375 |

## Interpretation

1. The cyclic Hamiltonian models have numerical equivariance error around machine precision, confirming that symmetry is preserved by the full quantum feature pipeline.
2. Compact Hamiltonian observables are too weak. The rich oriented observable set and especially invariant context improve the Hamiltonian-level model.
3. In this small 3-seed run, `ham_cyclic_rich_context_qrc` beats the local untied QRC in every tested setting and often beats the local readout-shared/data-pooling baseline for train sizes >=50. This is promising but still not a final robust claim.
