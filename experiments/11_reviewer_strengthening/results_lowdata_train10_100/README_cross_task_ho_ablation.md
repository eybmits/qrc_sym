# Cross-task Hamiltonian/Observable ablation

This table separates readout-level symmetry from the Hamiltonian/Observable ladder. `HamRich vs Shared` is the cross-task proxy for the extra Hamiltonian+observable contribution beyond readout sharing. The full factorial HxO interaction is established on Lorenz-96 K=6; this cross-task table tests how the ladder transfers.

## Aggregate ladder

| Dataset | K | Seeds | Shared vs Local | Ham one-body vs Shared | Ham pairs vs Shared | HamRich vs Shared | Random-rich vs Shared | HamRich vs Local | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Lorenz-96 | 6 | 20 | +6.50% (10/10) | -4.38% (0/10) | +5.83% (10/10) | +13.29% (10/10) | -5.14% (0/10) | +19.04% (10/10) | H/O ladder supports equivariant Hamiltonian-observable stack |

## Per-train/noise detail

The CSV `cross_task_ho_ladder_detail.csv` contains one row per dataset, model, train size, and noise condition. Positive gains mean the listed model improves over `readout_shared_sym_qrc`.

| dataset_key   | dataset   |   K | noise_condition   |   train_size | baseline               | model                         |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   n_pairs |   p_wilcoxon |      p_holm |
|:--------------|:----------|----:|:------------------|-------------:|:-----------------------|:------------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|----------:|-------------:|------------:|
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           10 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.28636  |     0.289795 |             -0.01267 |   -0.0278  |     0.00052 |       0.3  |        20 |  0.089695    | 0.089695    |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           10 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.28636  |     0.273141 |              0.04531 |    0.02102 |     0.069   |       0.75 |        20 |  0.00198555  | 0.0039711   |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           10 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |        0.28636  |     0.267901 |              0.06354 |    0.03187 |     0.09014 |       0.85 |        20 |  0.000482559 | 0.00144768  |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           10 | readout_shared_sym_qrc | global_random_rich_shared_qrc |        0.28636  |     0.293384 |             -0.0251  |   -0.03765 |    -0.01552 |       0    |        20 |  1.90735e-06 | 9.53674e-06 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           20 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.285125 |     0.290689 |             -0.02053 |   -0.03811 |    -0.00482 |       0.25 |        20 |  0.0295753   | 0.0295753   |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           20 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.285125 |     0.270338 |              0.05031 |    0.02176 |     0.07727 |       0.75 |        20 |  0.00315285  | 0.00630569  |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           20 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |        0.285125 |     0.26211  |              0.08033 |    0.04652 |     0.11017 |       0.9  |        20 |  0.000167847 | 0.00050354  |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           20 | readout_shared_sym_qrc | global_random_rich_shared_qrc |        0.285125 |     0.294182 |             -0.03268 |   -0.04664 |    -0.01994 |       0.05 |        20 |  2.67029e-05 | 0.000106812 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           30 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.282766 |     0.289323 |             -0.02399 |   -0.03999 |    -0.00684 |       0.3  |        20 |  0.0171814   | 0.0171814   |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           30 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.282766 |     0.264806 |              0.06229 |    0.03396 |     0.08982 |       0.8  |        20 |  0.000850677 | 0.00170135  |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           30 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |        0.282766 |     0.25495  |              0.09776 |    0.0664  |     0.12984 |       0.9  |        20 |  6.29425e-05 | 0.000188828 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           30 | readout_shared_sym_qrc | global_random_rich_shared_qrc |        0.282766 |     0.293358 |             -0.03818 |   -0.05102 |    -0.0256  |       0    |        20 |  1.90735e-06 | 9.53674e-06 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           40 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.27684  |     0.287385 |             -0.03918 |   -0.05739 |    -0.02102 |       0.1  |        20 |  0.000585556 | 0.00117111  |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           40 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.27684  |     0.259814 |              0.05993 |    0.02752 |     0.08818 |       0.8  |        20 |  0.00422096  | 0.00422096  |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           40 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |        0.27684  |     0.242335 |              0.12372 |    0.08353 |     0.16084 |       0.9  |        20 |  4.76837e-05 | 0.000143051 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           40 | readout_shared_sym_qrc | global_random_rich_shared_qrc |        0.27684  |     0.292347 |             -0.05709 |   -0.07475 |    -0.04239 |       0    |        20 |  1.90735e-06 | 9.53674e-06 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           50 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.274874 |     0.287351 |             -0.04672 |   -0.066   |    -0.02901 |       0.15 |        20 |  0.000104904 | 0.000209808 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           50 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.274874 |     0.256854 |              0.06391 |    0.0319  |     0.09728 |       0.85 |        20 |  0.00143242  | 0.00143242  |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           50 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |        0.274874 |     0.235379 |              0.14267 |    0.09812 |     0.18438 |       0.9  |        20 |  4.76837e-05 | 0.000143051 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           50 | readout_shared_sym_qrc | global_random_rich_shared_qrc |        0.274874 |     0.291853 |             -0.06311 |   -0.08029 |    -0.0468  |       0    |        20 |  1.90735e-06 | 9.53674e-06 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           60 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.27331  |     0.287056 |             -0.05167 |   -0.07137 |    -0.03219 |       0.1  |        20 |  6.29425e-05 | 0.000125885 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           60 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.27331  |     0.255504 |              0.06341 |    0.02805 |     0.09516 |       0.85 |        20 |  0.00143242  | 0.00143242  |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           60 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |        0.27331  |     0.231223 |              0.15321 |    0.10981 |     0.19145 |       0.9  |        20 |  1.90735e-05 | 5.72205e-05 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           60 | readout_shared_sym_qrc | global_random_rich_shared_qrc |        0.27331  |     0.289305 |             -0.05998 |   -0.08005 |    -0.04101 |       0.1  |        20 |  9.53674e-06 | 3.8147e-05  |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           70 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.271479 |     0.286859 |             -0.05815 |   -0.07891 |    -0.03787 |       0.05 |        20 |  9.53674e-06 | 3.8147e-05  |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           70 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.271479 |     0.254147 |              0.06215 |    0.0304  |     0.09418 |       0.8  |        20 |  0.00198555  | 0.00198555  |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           70 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |        0.271479 |     0.226927 |              0.16311 |    0.11821 |     0.20565 |       0.9  |        20 |  9.53674e-06 | 3.8147e-05  |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           70 | readout_shared_sym_qrc | global_random_rich_shared_qrc |        0.271479 |     0.287468 |             -0.06048 |   -0.08009 |    -0.04153 |       0.1  |        20 |  9.53674e-06 | 3.8147e-05  |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           80 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.270803 |     0.286887 |             -0.06084 |   -0.08133 |    -0.04088 |       0.05 |        20 |  9.53674e-06 | 2.86102e-05 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |           80 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.270803 |     0.254152 |              0.05992 |    0.02662 |     0.09146 |       0.85 |        20 |  0.00168991  | 0.00168991  |

## Files

- `cross_task_ho_trials.csv`: model-level trials before aggregation.
- `cross_task_ho_summary.csv`: model-level NRMSE summary.
- `cross_task_ho_paired_vs_shared.csv`: paired gains against the readout-shared baseline.
- `cross_task_ho_paired_vs_local.csv`: paired gains against the local-untied baseline.
- `cross_task_ho_ladder_summary.csv`: aggregate mechanism table.
- `cross_task_ho_ladder_detail.csv`: per-setting mechanism table.
- `cross_task_ho_ladder_wide.csv`: per-setting mechanism table with one row per dataset/train/noise setting.
