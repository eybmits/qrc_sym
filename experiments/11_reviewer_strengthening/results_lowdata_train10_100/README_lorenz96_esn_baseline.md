# Lorenz-96 ESN baseline

Classical echo-state networks are run on the same Lorenz-96 K=6 train/validation/test split as the reviewer-strengthening QRC tables. `esn_feature_matched` uses 54 recurrent states, so bias + 6 inputs + 54 reservoir states gives 61 readout features, matching HamRich's feature count. `esn_strong_200` is a larger reference ESN and is not parameter matched.

## Mean NRMSE

| model                       |   train_size |   mean_nrmse |   std_nrmse |   seeds |   mean_feature_dim |   mean_readout_params |
|:----------------------------|-------------:|-------------:|------------:|--------:|-------------------:|----------------------:|
| ham_cyclic_rich_context_qrc |           10 |     0.267901 | 0.016146    |      20 |                 61 |                    61 |
| readout_shared_sym_qrc      |           10 |     0.28636  | 0.00694342  |      20 |                 25 |                    25 |
| esn_strong_500              |           10 |     0.288818 | 0.000482584 |      20 |                507 |                  3042 |
| esn_strong_1000             |           10 |     0.28934  | 0.000465368 |      20 |               1007 |                  6042 |
| esn_strong_200              |           10 |     0.322933 | 0.0017543   |      20 |                207 |                  1242 |
| esn_feature_matched         |           10 |     0.327054 | 0.00248151  |      20 |                 61 |                   366 |
| local_untied_qrc            |           10 |     0.337385 | 0.00664135  |      20 |                 25 |                   150 |
| ham_cyclic_rich_context_qrc |           20 |     0.26211  | 0.0200798   |      20 |                 61 |                    61 |
| esn_strong_1000             |           20 |     0.274534 | 0.000759101 |      20 |               1007 |                  6042 |
| esn_strong_500              |           20 |     0.278232 | 0.000639936 |      20 |                507 |                  3042 |
| esn_feature_matched         |           20 |     0.280888 | 0.00172652  |      20 |                 61 |                   366 |
| readout_shared_sym_qrc      |           20 |     0.285125 | 0.00878248  |      20 |                 25 |                    25 |
| esn_strong_200              |           20 |     0.286118 | 0.00439934  |      20 |                207 |                  1242 |
| local_untied_qrc            |           20 |     0.297736 | 0.00236202  |      20 |                 25 |                   150 |
| ham_cyclic_rich_context_qrc |           30 |     0.25495  | 0.0202329   |      20 |                 61 |                    61 |
| esn_strong_1000             |           30 |     0.264196 | 0.000804782 |      20 |               1007 |                  6042 |
| esn_strong_200              |           30 |     0.266237 | 0.00327248  |      20 |                207 |                  1242 |
| esn_feature_matched         |           30 |     0.269764 | 0.00172823  |      20 |                 61 |                   366 |
| esn_strong_500              |           30 |     0.271187 | 0.00177022  |      20 |                507 |                  3042 |
| readout_shared_sym_qrc      |           30 |     0.282766 | 0.00752436  |      20 |                 25 |                    25 |
| local_untied_qrc            |           30 |     0.297011 | 0.000985652 |      20 |                 25 |                   150 |
| ham_cyclic_rich_context_qrc |           40 |     0.242335 | 0.023499    |      20 |                 61 |                    61 |
| esn_strong_1000             |           40 |     0.258231 | 0.00120133  |      20 |               1007 |                  6042 |
| esn_feature_matched         |           40 |     0.260672 | 0.0028531   |      20 |                 61 |                   366 |
| esn_strong_500              |           40 |     0.262764 | 0.000780646 |      20 |                507 |                  3042 |
| esn_strong_200              |           40 |     0.270241 | 0.00477107  |      20 |                207 |                  1242 |
| readout_shared_sym_qrc      |           40 |     0.27684  | 0.00891301  |      20 |                 25 |                    25 |
| local_untied_qrc            |           40 |     0.294319 | 0.00232672  |      20 |                 25 |                   150 |
| ham_cyclic_rich_context_qrc |           50 |     0.235379 | 0.0255772   |      20 |                 61 |                    61 |
| esn_strong_1000             |           50 |     0.264116 | 0.00162568  |      20 |               1007 |                  6042 |
| esn_strong_500              |           50 |     0.265432 | 0.00102825  |      20 |                507 |                  3042 |
| esn_feature_matched         |           50 |     0.268201 | 0.00357259  |      20 |                 61 |                   366 |
| readout_shared_sym_qrc      |           50 |     0.274874 | 0.0097948   |      20 |                 25 |                    25 |
| esn_strong_200              |           50 |     0.278531 | 0.000733441 |      20 |                207 |                  1242 |
| local_untied_qrc            |           50 |     0.293428 | 0.00275296  |      20 |                 25 |                   150 |
| ham_cyclic_rich_context_qrc |           60 |     0.231223 | 0.0250993   |      20 |                 61 |                    61 |
| esn_strong_1000             |           60 |     0.250487 | 0.00429939  |      20 |               1007 |                  6042 |
| esn_feature_matched         |           60 |     0.255139 | 0.00269407  |      20 |                 61 |                   366 |
| esn_strong_500              |           60 |     0.255141 | 0.00718797  |      20 |                507 |                  3042 |
| esn_strong_200              |           60 |     0.268673 | 0.00667467  |      20 |                207 |                  1242 |
| readout_shared_sym_qrc      |           60 |     0.27331  | 0.00982842  |      20 |                 25 |                    25 |
| local_untied_qrc            |           60 |     0.28964  | 0.00353149  |      20 |                 25 |                   150 |
| esn_strong_1000             |           70 |     0.179006 | 0.00416872  |      20 |               1007 |                  6042 |
| esn_strong_500              |           70 |     0.180197 | 0.00560386  |      20 |                507 |                  3042 |
| esn_strong_200              |           70 |     0.197646 | 0.00596466  |      20 |                207 |                  1242 |
| ham_cyclic_rich_context_qrc |           70 |     0.226927 | 0.0259265   |      20 |                 61 |                    61 |
| esn_feature_matched         |           70 |     0.233851 | 0.0162562   |      20 |                 61 |                   366 |
| readout_shared_sym_qrc      |           70 |     0.271479 | 0.0102338   |      20 |                 25 |                    25 |
| local_untied_qrc            |           70 |     0.288856 | 0.0042733   |      20 |                 25 |                   150 |
| esn_strong_1000             |           80 |     0.16727  | 0.00351542  |      20 |               1007 |                  6042 |
| esn_strong_500              |           80 |     0.168307 | 0.00550111  |      20 |                507 |                  3042 |
| esn_strong_200              |           80 |     0.183797 | 0.00756677  |      20 |                207 |                  1242 |
| esn_feature_matched         |           80 |     0.211929 | 0.0116749   |      20 |                 61 |                   366 |
| ham_cyclic_rich_context_qrc |           80 |     0.225785 | 0.0265898   |      20 |                 61 |                    61 |
| readout_shared_sym_qrc      |           80 |     0.270803 | 0.0100878   |      20 |                 25 |                    25 |
| local_untied_qrc            |           80 |     0.287375 | 0.0041555   |      20 |                 25 |                   150 |
| esn_strong_1000             |           90 |     0.156367 | 0.00447994  |      20 |               1007 |                  6042 |
| esn_strong_500              |           90 |     0.157337 | 0.00473344  |      20 |                507 |                  3042 |
| esn_strong_200              |           90 |     0.169147 | 0.00921263  |      20 |                207 |                  1242 |
| esn_feature_matched         |           90 |     0.195503 | 0.0130924   |      20 |                 61 |                   366 |
| ham_cyclic_rich_context_qrc |           90 |     0.224511 | 0.0266112   |      20 |                 61 |                    61 |
| readout_shared_sym_qrc      |           90 |     0.270516 | 0.0100622   |      20 |                 25 |                    25 |
| local_untied_qrc            |           90 |     0.286565 | 0.00422158  |      20 |                 25 |                   150 |
| esn_strong_1000             |          100 |     0.132287 | 0.0034106   |      20 |               1007 |                  6042 |
| esn_strong_500              |          100 |     0.13471  | 0.00477562  |      20 |                507 |                  3042 |
| esn_strong_200              |          100 |     0.148303 | 0.00780823  |      20 |                207 |                  1242 |
| esn_feature_matched         |          100 |     0.183195 | 0.0109137   |      20 |                 61 |                   366 |
| ham_cyclic_rich_context_qrc |          100 |     0.224177 | 0.0265556   |      20 |                 61 |                    61 |
| readout_shared_sym_qrc      |          100 |     0.270555 | 0.0100934   |      20 |                 25 |                    25 |
| local_untied_qrc            |          100 |     0.286177 | 0.00447351  |      20 |                 25 |                   150 |

## Paired Gains

Positive gain means the listed model has lower NRMSE than the baseline.

|   train_size | baseline                    | model                       |   n_pairs |   mean_baseline |   mean_model |   mean_relative_gain |   win_rate |
|-------------:|:----------------------------|:----------------------------|----------:|----------------:|-------------:|---------------------:|-----------:|
|           10 | local_untied_qrc            | esn_feature_matched         |        20 |        0.337385 |     0.327054 |            0.0301925 |       0.95 |
|           10 | local_untied_qrc            | esn_strong_1000             |        20 |        0.337385 |     0.28934  |            0.142088  |       1    |
|           10 | local_untied_qrc            | esn_strong_200              |        20 |        0.337385 |     0.322933 |            0.0424625 |       0.95 |
|           10 | local_untied_qrc            | esn_strong_500              |        20 |        0.337385 |     0.288818 |            0.143619  |       1    |
|           10 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.337385 |     0.267901 |            0.20568   |       1    |
|           10 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.337385 |     0.28636  |            0.151096  |       1    |
|           10 | ham_cyclic_rich_context_qrc | esn_feature_matched         |        20 |        0.267901 |     0.327054 |           -0.2251    |       0    |
|           10 | ham_cyclic_rich_context_qrc | esn_strong_1000             |        20 |        0.267901 |     0.28934  |           -0.0839452 |       0.05 |
|           10 | ham_cyclic_rich_context_qrc | esn_strong_200              |        20 |        0.267901 |     0.322933 |           -0.209724  |       0    |
|           10 | ham_cyclic_rich_context_qrc | esn_strong_500              |        20 |        0.267901 |     0.288818 |           -0.0819819 |       0.05 |
|           10 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.267901 |     0.337385 |           -0.263811  |       0    |
|           10 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.267901 |     0.28636  |           -0.0731282 |       0.15 |
|           20 | local_untied_qrc            | esn_feature_matched         |        20 |        0.297736 |     0.280888 |            0.056537  |       1    |
|           20 | local_untied_qrc            | esn_strong_1000             |        20 |        0.297736 |     0.274534 |            0.0778684 |       1    |
|           20 | local_untied_qrc            | esn_strong_200              |        20 |        0.297736 |     0.286118 |            0.0389061 |       0.95 |
|           20 | local_untied_qrc            | esn_strong_500              |        20 |        0.297736 |     0.278232 |            0.0654527 |       1    |
|           20 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.297736 |     0.26211  |            0.119492  |       1    |
|           20 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.297736 |     0.285125 |            0.0423578 |       0.95 |
|           20 | ham_cyclic_rich_context_qrc | esn_feature_matched         |        20 |        0.26211  |     0.280888 |           -0.078058  |       0.25 |
|           20 | ham_cyclic_rich_context_qrc | esn_strong_1000             |        20 |        0.26211  |     0.274534 |           -0.0535819 |       0.25 |
|           20 | ham_cyclic_rich_context_qrc | esn_strong_200              |        20 |        0.26211  |     0.286118 |           -0.0979529 |       0.15 |
|           20 | ham_cyclic_rich_context_qrc | esn_strong_500              |        20 |        0.26211  |     0.278232 |           -0.0679134 |       0.25 |
|           20 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.26211  |     0.297736 |           -0.142775  |       0    |
|           20 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.26211  |     0.285125 |           -0.0935711 |       0.1  |
|           30 | local_untied_qrc            | esn_feature_matched         |        20 |        0.297011 |     0.269764 |            0.0917359 |       1    |
|           30 | local_untied_qrc            | esn_strong_1000             |        20 |        0.297011 |     0.264196 |            0.110473  |       1    |
|           30 | local_untied_qrc            | esn_strong_200              |        20 |        0.297011 |     0.266237 |            0.103625  |       1    |
|           30 | local_untied_qrc            | esn_strong_500              |        20 |        0.297011 |     0.271187 |            0.0869336 |       1    |
|           30 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.297011 |     0.25495  |            0.141565  |       1    |
|           30 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.297011 |     0.282766 |            0.0479972 |       1    |
|           30 | ham_cyclic_rich_context_qrc | esn_feature_matched         |        20 |        0.25495  |     0.269764 |           -0.064908  |       0.25 |
|           30 | ham_cyclic_rich_context_qrc | esn_strong_1000             |        20 |        0.25495  |     0.264196 |           -0.0426496 |       0.3  |
|           30 | ham_cyclic_rich_context_qrc | esn_strong_200              |        20 |        0.25495  |     0.266237 |           -0.0507575 |       0.3  |
|           30 | ham_cyclic_rich_context_qrc | esn_strong_500              |        20 |        0.25495  |     0.271187 |           -0.0704028 |       0.25 |
|           30 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.25495  |     0.297011 |           -0.172253  |       0    |
|           30 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.25495  |     0.282766 |           -0.115847  |       0.1  |
|           40 | local_untied_qrc            | esn_feature_matched         |        20 |        0.294319 |     0.260672 |            0.114276  |       1    |
|           40 | local_untied_qrc            | esn_strong_1000             |        20 |        0.294319 |     0.258231 |            0.122564  |       1    |
|           40 | local_untied_qrc            | esn_strong_200              |        20 |        0.294319 |     0.270241 |            0.0817654 |       1    |
|           40 | local_untied_qrc            | esn_strong_500              |        20 |        0.294319 |     0.262764 |            0.107155  |       1    |
|           40 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.294319 |     0.242335 |            0.176515  |       1    |
|           40 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.294319 |     0.27684  |            0.0595118 |       1    |
|           40 | ham_cyclic_rich_context_qrc | esn_feature_matched         |        20 |        0.242335 |     0.260672 |           -0.0855314 |       0.25 |
|           40 | ham_cyclic_rich_context_qrc | esn_strong_1000             |        20 |        0.242335 |     0.258231 |           -0.0751923 |       0.25 |
|           40 | ham_cyclic_rich_context_qrc | esn_strong_200              |        20 |        0.242335 |     0.270241 |           -0.125111  |       0.15 |
|           40 | ham_cyclic_rich_context_qrc | esn_strong_500              |        20 |        0.242335 |     0.262764 |           -0.0942228 |       0.25 |
|           40 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.242335 |     0.294319 |           -0.22563   |       0    |
|           40 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.242335 |     0.27684  |           -0.152555  |       0.1  |
|           50 | local_untied_qrc            | esn_feature_matched         |        20 |        0.293428 |     0.268201 |            0.0859219 |       1    |
|           50 | local_untied_qrc            | esn_strong_1000             |        20 |        0.293428 |     0.264116 |            0.0998074 |       1    |
|           50 | local_untied_qrc            | esn_strong_200              |        20 |        0.293428 |     0.278531 |            0.0506912 |       1    |
|           50 | local_untied_qrc            | esn_strong_500              |        20 |        0.293428 |     0.265432 |            0.0953347 |       1    |
|           50 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.293428 |     0.235379 |            0.19772   |       1    |
|           50 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.293428 |     0.274874 |            0.0633989 |       1    |
|           50 | ham_cyclic_rich_context_qrc | esn_feature_matched         |        20 |        0.235379 |     0.268201 |           -0.153042  |       0.15 |
|           50 | ham_cyclic_rich_context_qrc | esn_strong_1000             |        20 |        0.235379 |     0.264116 |           -0.134903  |       0.2  |
|           50 | ham_cyclic_rich_context_qrc | esn_strong_200              |        20 |        0.235379 |     0.278531 |           -0.197103  |       0    |
|           50 | ham_cyclic_rich_context_qrc | esn_strong_500              |        20 |        0.235379 |     0.265432 |           -0.141011  |       0.15 |
|           50 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.235379 |     0.293428 |           -0.261133  |       0    |
|           50 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.235379 |     0.274874 |           -0.180937  |       0.1  |
|           60 | local_untied_qrc            | esn_feature_matched         |        20 |        0.28964  |     0.255139 |            0.11901   |       1    |
|           60 | local_untied_qrc            | esn_strong_1000             |        20 |        0.28964  |     0.250487 |            0.135078  |       1    |
|           60 | local_untied_qrc            | esn_strong_200              |        20 |        0.28964  |     0.268673 |            0.0723502 |       1    |
|           60 | local_untied_qrc            | esn_strong_500              |        20 |        0.28964  |     0.255141 |            0.118891  |       1    |
|           60 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.28964  |     0.231223 |            0.201636  |       1    |
|           60 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.28964  |     0.27331  |            0.0565855 |       1    |
|           60 | ham_cyclic_rich_context_qrc | esn_feature_matched         |        20 |        0.231223 |     0.255139 |           -0.116271  |       0.25 |
|           60 | ham_cyclic_rich_context_qrc | esn_strong_1000             |        20 |        0.231223 |     0.250487 |           -0.0965793 |       0.25 |
|           60 | ham_cyclic_rich_context_qrc | esn_strong_200              |        20 |        0.231223 |     0.268673 |           -0.175831  |       0.05 |
|           60 | ham_cyclic_rich_context_qrc | esn_strong_500              |        20 |        0.231223 |     0.255141 |           -0.116447  |       0.25 |
|           60 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.231223 |     0.28964  |           -0.267104  |       0    |
|           60 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.231223 |     0.27331  |           -0.195001  |       0.1  |
|           70 | local_untied_qrc            | esn_feature_matched         |        20 |        0.288856 |     0.233851 |            0.190382  |       1    |
|           70 | local_untied_qrc            | esn_strong_1000             |        20 |        0.288856 |     0.179006 |            0.380129  |       1    |
|           70 | local_untied_qrc            | esn_strong_200              |        20 |        0.288856 |     0.197646 |            0.315514  |       1    |
|           70 | local_untied_qrc            | esn_strong_500              |        20 |        0.288856 |     0.180197 |            0.37604   |       1    |
|           70 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.288856 |     0.226927 |            0.214301  |       1    |
|           70 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.288856 |     0.271479 |            0.0604091 |       1    |
|           70 | ham_cyclic_rich_context_qrc | esn_feature_matched         |        20 |        0.226927 |     0.233851 |           -0.0475186 |       0.3  |
|           70 | ham_cyclic_rich_context_qrc | esn_strong_1000             |        20 |        0.226927 |     0.179006 |            0.201025  |       0.95 |
|           70 | ham_cyclic_rich_context_qrc | esn_strong_200              |        20 |        0.226927 |     0.197646 |            0.117504  |       0.9  |
|           70 | ham_cyclic_rich_context_qrc | esn_strong_500              |        20 |        0.226927 |     0.180197 |            0.195948  |       0.95 |
|           70 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.226927 |     0.288856 |           -0.289126  |       0    |
|           70 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.226927 |     0.271479 |           -0.211081  |       0.1  |
|           80 | local_untied_qrc            | esn_feature_matched         |        20 |        0.287375 |     0.211929 |            0.262413  |       1    |
|           80 | local_untied_qrc            | esn_strong_1000             |        20 |        0.287375 |     0.16727  |            0.417806  |       1    |
|           80 | local_untied_qrc            | esn_strong_200              |        20 |        0.287375 |     0.183797 |            0.360295  |       1    |
|           80 | local_untied_qrc            | esn_strong_500              |        20 |        0.287375 |     0.168307 |            0.414214  |       1    |
|           80 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.287375 |     0.225785 |            0.214272  |       1    |
|           80 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.287375 |     0.270803 |            0.0578967 |       1    |
|           80 | ham_cyclic_rich_context_qrc | esn_feature_matched         |        20 |        0.225785 |     0.211929 |            0.0462933 |       0.6  |
|           80 | ham_cyclic_rich_context_qrc | esn_strong_1000             |        20 |        0.225785 |     0.16727  |            0.248441  |       1    |
|           80 | ham_cyclic_rich_context_qrc | esn_strong_200              |        20 |        0.225785 |     0.183797 |            0.173892  |       0.9  |
|           80 | ham_cyclic_rich_context_qrc | esn_strong_500              |        20 |        0.225785 |     0.168307 |            0.244575  |       1    |
|           80 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.225785 |     0.287375 |           -0.289936  |       0    |
|           80 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.225785 |     0.270803 |           -0.215285  |       0.1  |
|           90 | local_untied_qrc            | esn_feature_matched         |        20 |        0.286565 |     0.195503 |            0.317666  |       1    |
|           90 | local_untied_qrc            | esn_strong_1000             |        20 |        0.286565 |     0.156367 |            0.454155  |       1    |
|           90 | local_untied_qrc            | esn_strong_200              |        20 |        0.286565 |     0.169147 |            0.409708  |       1    |
|           90 | local_untied_qrc            | esn_strong_500              |        20 |        0.286565 |     0.157337 |            0.450836  |       1    |
|           90 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.286565 |     0.224511 |            0.216537  |       1    |
|           90 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.286565 |     0.270516 |            0.0562308 |       1    |
|           90 | ham_cyclic_rich_context_qrc | esn_feature_matched         |        20 |        0.224511 |     0.195503 |            0.115785  |       0.95 |
|           90 | ham_cyclic_rich_context_qrc | esn_strong_1000             |        20 |        0.224511 |     0.156367 |            0.293424  |       1    |
|           90 | ham_cyclic_rich_context_qrc | esn_strong_200              |        20 |        0.224511 |     0.169147 |            0.235887  |       0.95 |
|           90 | ham_cyclic_rich_context_qrc | esn_strong_500              |        20 |        0.224511 |     0.157337 |            0.289155  |       1    |
|           90 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.224511 |     0.286565 |           -0.293702  |       0    |
|           90 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.224511 |     0.270516 |           -0.221103  |       0.1  |
|          100 | local_untied_qrc            | esn_feature_matched         |        20 |        0.286177 |     0.183195 |            0.359689  |       1    |
|          100 | local_untied_qrc            | esn_strong_1000             |        20 |        0.286177 |     0.132287 |            0.537604  |       1    |
|          100 | local_untied_qrc            | esn_strong_200              |        20 |        0.286177 |     0.148303 |            0.481703  |       1    |
|          100 | local_untied_qrc            | esn_strong_500              |        20 |        0.286177 |     0.13471  |            0.529144  |       1    |
|          100 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.286177 |     0.224177 |            0.216409  |       1    |
|          100 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.286177 |     0.270555 |            0.0548402 |       1    |
|          100 | ham_cyclic_rich_context_qrc | esn_feature_matched         |        20 |        0.224177 |     0.183195 |            0.171834  |       0.95 |
|          100 | ham_cyclic_rich_context_qrc | esn_strong_1000             |        20 |        0.224177 |     0.132287 |            0.401436  |       1    |
|          100 | ham_cyclic_rich_context_qrc | esn_strong_200              |        20 |        0.224177 |     0.148303 |            0.327785  |       1    |
|          100 | ham_cyclic_rich_context_qrc | esn_strong_500              |        20 |        0.224177 |     0.13471  |            0.39035   |       1    |
|          100 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.224177 |     0.286177 |           -0.294179  |       0    |
|          100 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.224177 |     0.270555 |           -0.223037  |       0.1  |

## Files

- `lorenz96_esn_trials.csv`
- `lorenz96_esn_vs_qrc_trials.csv`
- `lorenz96_esn_vs_qrc_summary.csv`
- `lorenz96_esn_vs_qrc_paired.csv`
- `lorenz96_k6_qrc_vs_esn_overlay.png`
