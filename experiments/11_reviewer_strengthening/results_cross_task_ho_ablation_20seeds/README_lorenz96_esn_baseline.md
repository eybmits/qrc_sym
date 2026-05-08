# Lorenz-96 ESN baseline

Classical echo-state networks are run on the same Lorenz-96 K=6 train/validation/test split as the reviewer-strengthening QRC tables. `esn_feature_matched` uses 54 recurrent states, so bias + 6 inputs + 54 reservoir states gives 61 readout features, matching HamRich's feature count. `esn_strong_200` is a larger reference ESN and is not parameter matched.

## Mean NRMSE

| model                       |   train_size |   mean_nrmse |   std_nrmse |   seeds |   mean_feature_dim |   mean_readout_params |
|:----------------------------|-------------:|-------------:|------------:|--------:|-------------------:|----------------------:|
| esn_strong_200              |          100 |    0.144089  |  0.00739186 |      20 |                207 |                  1242 |
| esn_feature_matched         |          100 |    0.17739   |  0.00895882 |      20 |                 61 |                   366 |
| ham_cyclic_rich_context_qrc |          100 |    0.222197  |  0.0221176  |      20 |                 61 |                    61 |
| readout_shared_sym_qrc      |          100 |    0.264649  |  0.0102528  |      20 |                 25 |                    25 |
| local_untied_qrc            |          100 |    0.282021  |  0.00453547 |      20 |                 25 |                   150 |
| esn_strong_200              |          200 |    0.0974943 |  0.00464955 |      20 |                207 |                  1242 |
| esn_feature_matched         |          200 |    0.132501  |  0.0107759  |      20 |                 61 |                   366 |
| ham_cyclic_rich_context_qrc |          200 |    0.221088  |  0.0224593  |      20 |                 61 |                    61 |
| readout_shared_sym_qrc      |          200 |    0.264507  |  0.00971379 |      20 |                 25 |                    25 |
| local_untied_qrc            |          200 |    0.276964  |  0.00667146 |      20 |                 25 |                   150 |
| esn_strong_200              |          400 |    0.0648582 |  0.00455191 |      20 |                207 |                  1242 |
| esn_feature_matched         |          400 |    0.107504  |  0.00790273 |      20 |                 61 |                   366 |
| ham_cyclic_rich_context_qrc |          400 |    0.222391  |  0.0219292  |      20 |                 61 |                    61 |
| readout_shared_sym_qrc      |          400 |    0.265218  |  0.00962883 |      20 |                 25 |                    25 |
| local_untied_qrc            |          400 |    0.272367  |  0.00745507 |      20 |                 25 |                   150 |

## Paired Gains

Positive gain means the listed model has lower NRMSE than the baseline.

|   train_size | baseline                    | model                       |   n_pairs |   mean_baseline |   mean_model |   mean_relative_gain |   win_rate |
|-------------:|:----------------------------|:----------------------------|----------:|----------------:|-------------:|---------------------:|-----------:|
|          100 | local_untied_qrc            | esn_feature_matched         |        20 |        0.282021 |    0.17739   |            0.370791  |       1    |
|          100 | local_untied_qrc            | esn_strong_200              |        20 |        0.282021 |    0.144089  |            0.489008  |       1    |
|          100 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.282021 |    0.222197  |            0.211923  |       1    |
|          100 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.282021 |    0.264649  |            0.0618473 |       1    |
|          100 | ham_cyclic_rich_context_qrc | esn_feature_matched         |        20 |        0.222197 |    0.17739   |            0.193819  |       0.95 |
|          100 | ham_cyclic_rich_context_qrc | esn_strong_200              |        20 |        0.222197 |    0.144089  |            0.344066  |       1    |
|          100 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.222197 |    0.282021  |           -0.281634  |       0    |
|          100 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.222197 |    0.264649  |           -0.20261   |       0.1  |
|          200 | local_untied_qrc            | esn_feature_matched         |        20 |        0.276964 |    0.132501  |            0.521825  |       1    |
|          200 | local_untied_qrc            | esn_strong_200              |        20 |        0.276964 |    0.0974943 |            0.647697  |       1    |
|          200 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.276964 |    0.221088  |            0.201185  |       1    |
|          200 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.276964 |    0.264507  |            0.0451932 |       1    |
|          200 | ham_cyclic_rich_context_qrc | esn_feature_matched         |        20 |        0.221088 |    0.132501  |            0.39463   |       1    |
|          200 | ham_cyclic_rich_context_qrc | esn_strong_200              |        20 |        0.221088 |    0.0974943 |            0.554962  |       1    |
|          200 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.221088 |    0.276964  |           -0.265526  |       0    |
|          200 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.221088 |    0.264507  |           -0.208397  |       0.05 |
|          400 | local_untied_qrc            | esn_feature_matched         |        20 |        0.272367 |    0.107504  |            0.605535  |       1    |
|          400 | local_untied_qrc            | esn_strong_200              |        20 |        0.272367 |    0.0648582 |            0.761773  |       1    |
|          400 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.272367 |    0.222391  |            0.182891  |       1    |
|          400 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.272367 |    0.265218  |            0.02646   |       1    |
|          400 | ham_cyclic_rich_context_qrc | esn_feature_matched         |        20 |        0.222391 |    0.107504  |            0.51195   |       1    |
|          400 | ham_cyclic_rich_context_qrc | esn_strong_200              |        20 |        0.222391 |    0.0648582 |            0.706178  |       1    |
|          400 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.222391 |    0.272367  |           -0.236361  |       0    |
|          400 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.222391 |    0.265218  |           -0.204033  |       0.05 |

## Files

- `lorenz96_esn_trials.csv`
- `lorenz96_esn_vs_qrc_trials.csv`
- `lorenz96_esn_vs_qrc_summary.csv`
- `lorenz96_esn_vs_qrc_paired.csv`
- `lorenz96_k6_qrc_vs_esn_overlay.png`
