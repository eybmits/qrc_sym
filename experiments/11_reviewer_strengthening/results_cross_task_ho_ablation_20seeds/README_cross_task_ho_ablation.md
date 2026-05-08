# Cross-task Hamiltonian/Observable ablation

This table separates readout-level symmetry from the Hamiltonian/Observable ladder. `HamRich vs Shared` is the cross-task proxy for the extra Hamiltonian+observable contribution beyond readout sharing. The full factorial HxO interaction is established on Lorenz-96 K=6; this cross-task table tests how the ladder transfers.

## Aggregate ladder

| Dataset | K | Seeds | Shared vs Local | Ham one-body vs Shared | Ham pairs vs Shared | HamRich vs Shared | Random-rich vs Shared | HamRich vs Local | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Lorenz-96 | 6 | 20 | +4.14% (9/9) | -6.59% (0/9) | +4.70% (9/9) | +12.87% (9/9) | -4.75% (0/9) | +16.52% (9/9) | H/O ladder supports equivariant Hamiltonian-observable stack |
| Lorenz-96 | 8 | 20 | -0.03% (4/9) | -0.76% (1/9) | +2.63% (9/9) | +3.30% (9/9) | -0.88% (0/9) | +3.28% (9/9) | H/O ladder supports equivariant Hamiltonian-observable stack |
| Coupled Map Lattice | 6 | 20 | +7.74% (9/9) | -11.94% (0/9) | +4.42% (9/9) | +17.03% (9/9) | -15.33% (0/9) | +23.45% (9/9) | H/O ladder supports equivariant Hamiltonian-observable stack |
| Advection | 6 | 20 | +6.65% (4/9) | -59.19% (0/9) | -15.31% (0/9) | +41.10% (9/9) | -44.76% (0/9) | +45.37% (9/9) | H/O ladder supports equivariant Hamiltonian-observable stack |
| Burgers | 6 | 20 | +87.25% (9/9) | -2.25% (3/9) | +0.51% (7/9) | -10.86% (1/9) | -21.40% (0/9) | +86.95% (9/9) | readout/data-pooling effect; no extra HamRich gain |
| Kuramoto-Sivashinsky | 8 | 20 | +10.62% (9/9) | -0.90% (2/9) | +0.26% (6/9) | +2.78% (9/9) | -2.07% (0/9) | +13.23% (9/9) | H/O ladder supports equivariant Hamiltonian-observable stack |
| Mackey-Glass wrong cyclic | 8 | 20 | -74.98% (0/9) | -11.31% (0/9) | -9.50% (0/9) | +4.48% (5/9) | +14.89% (9/9) | -65.90% (0/9) | wrong-symmetry control; judge against local baseline |

## Per-train/noise detail

The CSV `cross_task_ho_ladder_detail.csv` contains one row per dataset, model, train size, and noise condition. Positive gains mean the listed model improves over `readout_shared_sym_qrc`.

| dataset_key   | dataset   |   K | noise_condition   |   train_size | baseline               | model                         |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   n_pairs |   p_wilcoxon |      p_holm |
|:--------------|:----------|----:|:------------------|-------------:|:-----------------------|:------------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|----------:|-------------:|------------:|
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.264649 |     0.283165 |             -0.07168 |   -0.09522 |    -0.04828 |       0.1  |        20 |  3.62396e-05 | 7.24792e-05 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.264649 |     0.249988 |              0.05345 |    0.01939 |     0.08728 |       0.75 |        20 |  0.0106888   | 0.0106888   |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |        0.264649 |     0.222197 |              0.15912 |    0.12035 |     0.19672 |       0.9  |        20 |  9.53674e-06 | 3.8147e-05  |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |          100 | readout_shared_sym_qrc | global_random_rich_shared_qrc |        0.264649 |     0.28001  |             -0.05963 |   -0.08027 |    -0.0405  |       0.05 |        20 |  9.53674e-06 | 3.8147e-05  |
| Lorenz96_K6   | Lorenz-96 |   6 | gate_nominal      |          100 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.267437 |     0.283802 |             -0.06256 |   -0.08416 |    -0.0416  |       0.1  |        20 |  3.62396e-05 | 7.24792e-05 |
| Lorenz96_K6   | Lorenz-96 |   6 | gate_nominal      |          100 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.267437 |     0.255751 |              0.04213 |    0.01249 |     0.07253 |       0.75 |        20 |  0.0192337   | 0.0192337   |
| Lorenz96_K6   | Lorenz-96 |   6 | gate_nominal      |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |        0.267437 |     0.239422 |              0.10367 |    0.07065 |     0.13585 |       0.9  |        20 |  1.90735e-05 | 5.72205e-05 |
| Lorenz96_K6   | Lorenz-96 |   6 | gate_nominal      |          100 | readout_shared_sym_qrc | global_random_rich_shared_qrc |        0.267437 |     0.281882 |             -0.0552  |   -0.07276 |    -0.0389  |       0.05 |        20 |  3.8147e-06  | 1.52588e-05 |
| Lorenz96_K6   | Lorenz-96 |   6 | gaussian64        |          100 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.267251 |     0.283678 |             -0.06284 |   -0.08369 |    -0.04149 |       0.1  |        20 |  4.76837e-05 | 9.53674e-05 |
| Lorenz96_K6   | Lorenz-96 |   6 | gaussian64        |          100 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.267251 |     0.253614 |              0.04943 |    0.01674 |     0.08055 |       0.75 |        20 |  0.0120792   | 0.0120792   |
| Lorenz96_K6   | Lorenz-96 |   6 | gaussian64        |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |        0.267251 |     0.236204 |              0.11508 |    0.08534 |     0.14554 |       0.9  |        20 |  9.53674e-06 | 3.8147e-05  |
| Lorenz96_K6   | Lorenz-96 |   6 | gaussian64        |          100 | readout_shared_sym_qrc | global_random_rich_shared_qrc |        0.267251 |     0.281502 |             -0.05461 |   -0.07312 |    -0.03923 |       0.1  |        20 |  9.53674e-06 | 3.8147e-05  |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |          200 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.264507 |     0.28316  |             -0.07204 |   -0.09404 |    -0.04921 |       0.1  |        20 |  2.67029e-05 | 8.01086e-05 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |          200 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.264507 |     0.250435 |              0.05161 |    0.0177  |     0.08451 |       0.75 |        20 |  0.0120792   | 0.0120792   |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |        0.264507 |     0.221088 |              0.16304 |    0.12484 |     0.20269 |       0.95 |        20 |  3.8147e-06  | 1.52588e-05 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |          200 | readout_shared_sym_qrc | global_random_rich_shared_qrc |        0.264507 |     0.276929 |             -0.04838 |   -0.06782 |    -0.02913 |       0.15 |        20 |  8.2016e-05  | 0.000164032 |
| Lorenz96_K6   | Lorenz-96 |   6 | gate_nominal      |          200 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.267305 |     0.283803 |             -0.06302 |   -0.08422 |    -0.04325 |       0.1  |        20 |  4.76837e-05 | 0.000108719 |
| Lorenz96_K6   | Lorenz-96 |   6 | gate_nominal      |          200 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.267305 |     0.255852 |              0.04136 |    0.00886 |     0.06881 |       0.75 |        20 |  0.0153122   | 0.0153122   |
| Lorenz96_K6   | Lorenz-96 |   6 | gate_nominal      |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |        0.267305 |     0.237515 |              0.11043 |    0.08026 |     0.14066 |       0.95 |        20 |  9.53674e-06 | 3.8147e-05  |
| Lorenz96_K6   | Lorenz-96 |   6 | gate_nominal      |          200 | readout_shared_sym_qrc | global_random_rich_shared_qrc |        0.267305 |     0.279758 |             -0.04776 |   -0.06468 |    -0.03062 |       0.15 |        20 |  3.62396e-05 | 0.000108719 |
| Lorenz96_K6   | Lorenz-96 |   6 | gaussian64        |          200 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.266638 |     0.283664 |             -0.06515 |   -0.08523 |    -0.04384 |       0.1  |        20 |  4.76837e-05 | 0.000143051 |
| Lorenz96_K6   | Lorenz-96 |   6 | gaussian64        |          200 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.266638 |     0.253777 |              0.0468  |    0.01593 |     0.07767 |       0.75 |        20 |  0.0106888   | 0.0106888   |
| Lorenz96_K6   | Lorenz-96 |   6 | gaussian64        |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |        0.266638 |     0.234959 |              0.11769 |    0.08705 |     0.15028 |       0.95 |        20 |  9.53674e-06 | 3.8147e-05  |
| Lorenz96_K6   | Lorenz-96 |   6 | gaussian64        |          200 | readout_shared_sym_qrc | global_random_rich_shared_qrc |        0.266638 |     0.278513 |             -0.04575 |   -0.06468 |    -0.02853 |       0.15 |        20 |  6.29425e-05 | 0.000143051 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |          400 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.265218 |     0.283462 |             -0.07031 |   -0.09174 |    -0.04783 |       0.1  |        20 |  3.62396e-05 | 0.000108719 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |          400 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.265218 |     0.251372 |              0.05059 |    0.01783 |     0.08418 |       0.75 |        20 |  0.0171814   | 0.0171814   |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |        0.265218 |     0.222391 |              0.1603  |    0.12265 |     0.19715 |       0.95 |        20 |  3.8147e-06  | 1.52588e-05 |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |          400 | readout_shared_sym_qrc | global_random_rich_shared_qrc |        0.265218 |     0.27493  |             -0.03789 |   -0.05572 |    -0.02004 |       0.2  |        20 |  0.00101662  | 0.00203323  |
| Lorenz96_K6   | Lorenz-96 |   6 | gate_nominal      |          400 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |        0.267785 |     0.28386  |             -0.06128 |   -0.0797  |    -0.04087 |       0.1  |        20 |  3.62396e-05 | 0.000108719 |
| Lorenz96_K6   | Lorenz-96 |   6 | gate_nominal      |          400 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |        0.267785 |     0.256111 |              0.04215 |    0.01334 |     0.07132 |       0.75 |        20 |  0.0153122   | 0.0153122   |

## Files

- `cross_task_ho_trials.csv`: model-level trials before aggregation.
- `cross_task_ho_summary.csv`: model-level NRMSE summary.
- `cross_task_ho_paired_vs_shared.csv`: paired gains against the readout-shared baseline.
- `cross_task_ho_paired_vs_local.csv`: paired gains against the local-untied baseline.
- `cross_task_ho_ladder_summary.csv`: aggregate mechanism table.
- `cross_task_ho_ladder_detail.csv`: per-setting mechanism table.
- `cross_task_ho_ladder_wide.csv`: per-setting mechanism table with one row per dataset/train/noise setting.
