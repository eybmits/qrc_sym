# Lorenz-96 ESN baseline

Classical echo-state networks are run on the same Lorenz-96 K=6 train/validation/test split as the reviewer-strengthening QRC tables. `esn_feature_matched` uses 54 recurrent states, so bias + 6 inputs + 54 reservoir states gives 61 readout features, matching HamRich's feature count. `esn_strong_200` is a larger reference ESN and is not parameter matched.

## Mean NRMSE

| model                       |   train_size |   mean_nrmse |   std_nrmse |   seeds |   mean_feature_dim |   mean_readout_params |
|:----------------------------|-------------:|-------------:|------------:|--------:|-------------------:|----------------------:|
| ham_cyclic_rich_context_qrc |           10 |     0.267901 | 0.016146    |      20 |                 61 |                    61 |
| readout_shared_sym_qrc      |           10 |     0.28636  | 0.00694342  |      20 |                 25 |                    25 |
| esn_strong_2000             |           10 |     0.294506 | 0.00102911  |      20 |               2007 |                 12042 |
| esn_strong_5000             |           10 |     0.312868 | 0.00111435  |      20 |               5007 |                 30042 |
| local_untied_qrc            |           10 |     0.337385 | 0.00664135  |      20 |                 25 |                   150 |
| ham_cyclic_rich_context_qrc |           20 |     0.26211  | 0.0200798   |      20 |                 61 |                    61 |
| esn_strong_2000             |           20 |     0.274817 | 0.000829704 |      20 |               2007 |                 12042 |
| readout_shared_sym_qrc      |           20 |     0.285125 | 0.00878248  |      20 |                 25 |                    25 |
| esn_strong_5000             |           20 |     0.28984  | 0.00118843  |      20 |               5007 |                 30042 |
| local_untied_qrc            |           20 |     0.297736 | 0.00236202  |      20 |                 25 |                   150 |
| ham_cyclic_rich_context_qrc |           30 |     0.25495  | 0.0202329   |      20 |                 61 |                    61 |
| esn_strong_2000             |           30 |     0.262531 | 0.00104755  |      20 |               2007 |                 12042 |
| esn_strong_5000             |           30 |     0.275298 | 0.00115301  |      20 |               5007 |                 30042 |
| readout_shared_sym_qrc      |           30 |     0.282766 | 0.00752436  |      20 |                 25 |                    25 |
| local_untied_qrc            |           30 |     0.297011 | 0.000985652 |      20 |                 25 |                   150 |
| ham_cyclic_rich_context_qrc |           40 |     0.242335 | 0.023499    |      20 |                 61 |                    61 |
| esn_strong_2000             |           40 |     0.262963 | 0.00160595  |      20 |               2007 |                 12042 |
| readout_shared_sym_qrc      |           40 |     0.27684  | 0.00891301  |      20 |                 25 |                    25 |
| esn_strong_5000             |           40 |     0.28942  | 0.00203265  |      20 |               5007 |                 30042 |
| local_untied_qrc            |           40 |     0.294319 | 0.00232672  |      20 |                 25 |                   150 |
| ham_cyclic_rich_context_qrc |           50 |     0.235379 | 0.0255772   |      20 |                 61 |                    61 |
| esn_strong_2000             |           50 |     0.27203  | 0.00218961  |      20 |               2007 |                 12042 |
| readout_shared_sym_qrc      |           50 |     0.274874 | 0.0097948   |      20 |                 25 |                    25 |
| local_untied_qrc            |           50 |     0.293428 | 0.00275296  |      20 |                 25 |                   150 |
| esn_strong_5000             |           50 |     0.297359 | 0.00175222  |      20 |               5007 |                 30042 |
| ham_cyclic_rich_context_qrc |           60 |     0.231223 | 0.0250993   |      20 |                 61 |                    61 |
| esn_strong_5000             |           60 |     0.244343 | 0.00358409  |      20 |               5007 |                 30042 |
| esn_strong_2000             |           60 |     0.247336 | 0.00651277  |      20 |               2007 |                 12042 |
| readout_shared_sym_qrc      |           60 |     0.27331  | 0.00982842  |      20 |                 25 |                    25 |
| local_untied_qrc            |           60 |     0.28964  | 0.00353149  |      20 |                 25 |                   150 |
| esn_strong_5000             |           70 |     0.175669 | 0.00226829  |      20 |               5007 |                 30042 |
| esn_strong_2000             |           70 |     0.176812 | 0.00269711  |      20 |               2007 |                 12042 |
| ham_cyclic_rich_context_qrc |           70 |     0.226927 | 0.0259265   |      20 |                 61 |                    61 |
| readout_shared_sym_qrc      |           70 |     0.271479 | 0.0102338   |      20 |                 25 |                    25 |
| local_untied_qrc            |           70 |     0.288856 | 0.0042733   |      20 |                 25 |                   150 |
| esn_strong_5000             |           80 |     0.163935 | 0.00225694  |      20 |               5007 |                 30042 |
| esn_strong_2000             |           80 |     0.16549  | 0.00308003  |      20 |               2007 |                 12042 |
| ham_cyclic_rich_context_qrc |           80 |     0.225785 | 0.0265898   |      20 |                 61 |                    61 |
| readout_shared_sym_qrc      |           80 |     0.270803 | 0.0100878   |      20 |                 25 |                    25 |
| local_untied_qrc            |           80 |     0.287375 | 0.0041555   |      20 |                 25 |                   150 |
| esn_strong_5000             |           90 |     0.153345 | 0.0022181   |      20 |               5007 |                 30042 |
| esn_strong_2000             |           90 |     0.153429 | 0.00278858  |      20 |               2007 |                 12042 |
| ham_cyclic_rich_context_qrc |           90 |     0.224511 | 0.0266112   |      20 |                 61 |                    61 |
| readout_shared_sym_qrc      |           90 |     0.270516 | 0.0100622   |      20 |                 25 |                    25 |
| local_untied_qrc            |           90 |     0.286565 | 0.00422158  |      20 |                 25 |                   150 |
| esn_strong_2000             |          100 |     0.129159 | 0.00223451  |      20 |               2007 |                 12042 |
| esn_strong_5000             |          100 |     0.129649 | 0.00175337  |      20 |               5007 |                 30042 |
| ham_cyclic_rich_context_qrc |          100 |     0.224177 | 0.0265556   |      20 |                 61 |                    61 |
| readout_shared_sym_qrc      |          100 |     0.270555 | 0.0100934   |      20 |                 25 |                    25 |
| local_untied_qrc            |          100 |     0.286177 | 0.00447351  |      20 |                 25 |                   150 |

## Paired Gains

Positive gain means the listed model has lower NRMSE than the baseline.

|   train_size | baseline                    | model                       |   n_pairs |   mean_baseline |   mean_model |   mean_relative_gain |   win_rate |
|-------------:|:----------------------------|:----------------------------|----------:|----------------:|-------------:|---------------------:|-----------:|
|           10 | local_untied_qrc            | esn_strong_2000             |        20 |        0.337385 |     0.294506 |            0.126759  |       1    |
|           10 | local_untied_qrc            | esn_strong_5000             |        20 |        0.337385 |     0.312868 |            0.072306  |       1    |
|           10 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.337385 |     0.267901 |            0.20568   |       1    |
|           10 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.337385 |     0.28636  |            0.151096  |       1    |
|           10 | ham_cyclic_rich_context_qrc | esn_strong_2000             |        20 |        0.267901 |     0.294506 |           -0.103256  |       0    |
|           10 | ham_cyclic_rich_context_qrc | esn_strong_5000             |        20 |        0.267901 |     0.312868 |           -0.171953  |       0    |
|           10 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.267901 |     0.337385 |           -0.263811  |       0    |
|           10 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.267901 |     0.28636  |           -0.0731282 |       0.15 |
|           20 | local_untied_qrc            | esn_strong_2000             |        20 |        0.297736 |     0.274817 |            0.0769279 |       1    |
|           20 | local_untied_qrc            | esn_strong_5000             |        20 |        0.297736 |     0.28984  |            0.0264523 |       0.95 |
|           20 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.297736 |     0.26211  |            0.119492  |       1    |
|           20 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.297736 |     0.285125 |            0.0423578 |       0.95 |
|           20 | ham_cyclic_rich_context_qrc | esn_strong_2000             |        20 |        0.26211  |     0.274817 |           -0.0547046 |       0.25 |
|           20 | ham_cyclic_rich_context_qrc | esn_strong_5000             |        20 |        0.26211  |     0.28984  |           -0.112372  |       0.05 |
|           20 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.26211  |     0.297736 |           -0.142775  |       0    |
|           20 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.26211  |     0.285125 |           -0.0935711 |       0.1  |
|           30 | local_untied_qrc            | esn_strong_2000             |        20 |        0.297011 |     0.262531 |            0.116084  |       1    |
|           30 | local_untied_qrc            | esn_strong_5000             |        20 |        0.297011 |     0.275298 |            0.0730949 |       1    |
|           30 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.297011 |     0.25495  |            0.141565  |       1    |
|           30 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.297011 |     0.282766 |            0.0479972 |       1    |
|           30 | ham_cyclic_rich_context_qrc | esn_strong_2000             |        20 |        0.25495  |     0.262531 |           -0.0362282 |       0.3  |
|           30 | ham_cyclic_rich_context_qrc | esn_strong_5000             |        20 |        0.25495  |     0.275298 |           -0.0864578 |       0.25 |
|           30 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.25495  |     0.297011 |           -0.172253  |       0    |
|           30 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.25495  |     0.282766 |           -0.115847  |       0.1  |
|           40 | local_untied_qrc            | esn_strong_2000             |        20 |        0.294319 |     0.262963 |            0.106491  |       1    |
|           40 | local_untied_qrc            | esn_strong_5000             |        20 |        0.294319 |     0.28942  |            0.0165923 |       0.95 |
|           40 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.294319 |     0.242335 |            0.176515  |       1    |
|           40 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.294319 |     0.27684  |            0.0595118 |       1    |
|           40 | ham_cyclic_rich_context_qrc | esn_strong_2000             |        20 |        0.242335 |     0.262963 |           -0.0950345 |       0.25 |
|           40 | ham_cyclic_rich_context_qrc | esn_strong_5000             |        20 |        0.242335 |     0.28942  |           -0.205064  |       0    |
|           40 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.242335 |     0.294319 |           -0.22563   |       0    |
|           40 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.242335 |     0.27684  |           -0.152555  |       0.1  |
|           50 | local_untied_qrc            | esn_strong_2000             |        20 |        0.293428 |     0.27203  |            0.0728614 |       1    |
|           50 | local_untied_qrc            | esn_strong_5000             |        20 |        0.293428 |     0.297359 |           -0.0134824 |       0.15 |
|           50 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.293428 |     0.235379 |            0.19772   |       1    |
|           50 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.293428 |     0.274874 |            0.0633989 |       1    |
|           50 | ham_cyclic_rich_context_qrc | esn_strong_2000             |        20 |        0.235379 |     0.27203  |           -0.169227  |       0.15 |
|           50 | ham_cyclic_rich_context_qrc | esn_strong_5000             |        20 |        0.235379 |     0.297359 |           -0.277947  |       0    |
|           50 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.235379 |     0.293428 |           -0.261133  |       0    |
|           50 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.235379 |     0.274874 |           -0.180937  |       0.1  |
|           60 | local_untied_qrc            | esn_strong_2000             |        20 |        0.28964  |     0.247336 |            0.145909  |       1    |
|           60 | local_untied_qrc            | esn_strong_5000             |        20 |        0.28964  |     0.244343 |            0.156321  |       1    |
|           60 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.28964  |     0.231223 |            0.201636  |       1    |
|           60 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.28964  |     0.27331  |            0.0565855 |       1    |
|           60 | ham_cyclic_rich_context_qrc | esn_strong_2000             |        20 |        0.231223 |     0.247336 |           -0.0826509 |       0.25 |
|           60 | ham_cyclic_rich_context_qrc | esn_strong_5000             |        20 |        0.231223 |     0.244343 |           -0.069427  |       0.25 |
|           60 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.231223 |     0.28964  |           -0.267104  |       0    |
|           60 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.231223 |     0.27331  |           -0.195001  |       0.1  |
|           70 | local_untied_qrc            | esn_strong_2000             |        20 |        0.288856 |     0.176812 |            0.38779   |       1    |
|           70 | local_untied_qrc            | esn_strong_5000             |        20 |        0.288856 |     0.175669 |            0.391737  |       1    |
|           70 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.288856 |     0.226927 |            0.214301  |       1    |
|           70 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.288856 |     0.271479 |            0.0604091 |       1    |
|           70 | ham_cyclic_rich_context_qrc | esn_strong_2000             |        20 |        0.226927 |     0.176812 |            0.210928  |       0.95 |
|           70 | ham_cyclic_rich_context_qrc | esn_strong_5000             |        20 |        0.226927 |     0.175669 |            0.215641  |       0.95 |
|           70 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.226927 |     0.288856 |           -0.289126  |       0    |
|           70 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.226927 |     0.271479 |           -0.211081  |       0.1  |
|           80 | local_untied_qrc            | esn_strong_2000             |        20 |        0.287375 |     0.16549  |            0.424017  |       1    |
|           80 | local_untied_qrc            | esn_strong_5000             |        20 |        0.287375 |     0.163935 |            0.429433  |       1    |
|           80 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.287375 |     0.225785 |            0.214272  |       1    |
|           80 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.287375 |     0.270803 |            0.0578967 |       1    |
|           80 | ham_cyclic_rich_context_qrc | esn_strong_2000             |        20 |        0.225785 |     0.16549  |            0.25695   |       1    |
|           80 | ham_cyclic_rich_context_qrc | esn_strong_5000             |        20 |        0.225785 |     0.163935 |            0.263736  |       1    |
|           80 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.225785 |     0.287375 |           -0.289936  |       0    |
|           80 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.225785 |     0.270803 |           -0.215285  |       0.1  |
|           90 | local_untied_qrc            | esn_strong_2000             |        20 |        0.286565 |     0.153429 |            0.464509  |       1    |
|           90 | local_untied_qrc            | esn_strong_5000             |        20 |        0.286565 |     0.153345 |            0.464793  |       1    |
|           90 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.286565 |     0.224511 |            0.216537  |       1    |
|           90 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.286565 |     0.270516 |            0.0562308 |       1    |
|           90 | ham_cyclic_rich_context_qrc | esn_strong_2000             |        20 |        0.224511 |     0.153429 |            0.306972  |       1    |
|           90 | ham_cyclic_rich_context_qrc | esn_strong_5000             |        20 |        0.224511 |     0.153345 |            0.307478  |       1    |
|           90 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.224511 |     0.286565 |           -0.293702  |       0    |
|           90 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.224511 |     0.270516 |           -0.221103  |       0.1  |
|          100 | local_untied_qrc            | esn_strong_2000             |        20 |        0.286177 |     0.129159 |            0.548558  |       1    |
|          100 | local_untied_qrc            | esn_strong_5000             |        20 |        0.286177 |     0.129649 |            0.546875  |       1    |
|          100 | local_untied_qrc            | ham_cyclic_rich_context_qrc |        20 |        0.286177 |     0.224177 |            0.216409  |       1    |
|          100 | local_untied_qrc            | readout_shared_sym_qrc      |        20 |        0.286177 |     0.270555 |            0.0548402 |       1    |
|          100 | ham_cyclic_rich_context_qrc | esn_strong_2000             |        20 |        0.224177 |     0.129159 |            0.415371  |       1    |
|          100 | ham_cyclic_rich_context_qrc | esn_strong_5000             |        20 |        0.224177 |     0.129649 |            0.413714  |       1    |
|          100 | ham_cyclic_rich_context_qrc | local_untied_qrc            |        20 |        0.224177 |     0.286177 |           -0.294179  |       0    |
|          100 | ham_cyclic_rich_context_qrc | readout_shared_sym_qrc      |        20 |        0.224177 |     0.270555 |           -0.223037  |       0.1  |

## Files

- `lorenz96_esn_trials.csv`
- `lorenz96_esn_vs_qrc_trials.csv`
- `lorenz96_esn_vs_qrc_summary.csv`
- `lorenz96_esn_vs_qrc_paired.csv`
- `lorenz96_k6_qrc_vs_esn_overlay.png`
