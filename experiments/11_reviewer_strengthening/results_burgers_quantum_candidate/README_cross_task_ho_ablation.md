# Cross-task Hamiltonian/Observable ablation

This table separates readout-level symmetry from the Hamiltonian/Observable ladder. `HamRich vs Shared` is the cross-task proxy for the extra Hamiltonian+observable contribution beyond readout sharing. The full factorial HxO interaction is established on Lorenz-96 K=6; this cross-task table tests how the ladder transfers.

## Aggregate ladder

| Dataset | K | Seeds | Shared vs Local | Ham one-body vs Shared | Ham pairs vs Shared | HamRich vs Shared | Random-rich vs Shared | HamRich vs Local | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Burgers | 6 | 20 | +88.42% (9/9) | -1.03% (5/9) | -6.75% (1/9) | -14.68% (1/9) | -13.09% (1/9) | +87.01% (9/9) | readout/data-pooling effect; no extra HamRich gain |

## Per-train/noise detail

The CSV `cross_task_ho_ladder_detail.csv` contains one row per dataset, model, train size, and noise condition. Positive gains mean the listed model improves over `readout_shared_sym_qrc`.

| dataset_key   | dataset   |   K | noise_condition   |   train_size | baseline               | model                         |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   n_pairs |   p_wilcoxon |     p_holm |
|:--------------|:----------|----:|:------------------|-------------:|:-----------------------|:------------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|----------:|-------------:|-----------:|
| Burgers_K6    | Burgers   |   6 | exact             |           50 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |      0.00204117 |   0.00191866 |              0.05037 |   -0.00648 |     0.10703 |       0.65 |        20 |  0.105398    | 0.421593   |
| Burgers_K6    | Burgers   |   6 | exact             |           50 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |      0.00204117 |   0.00197729 |              0.01806 |   -0.05934 |     0.08247 |       0.6  |        20 |  0.294252    | 0.882757   |
| Burgers_K6    | Burgers   |   6 | exact             |           50 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |      0.00204117 |   0.00205664 |             -0.01655 |   -0.08377 |     0.03924 |       0.6  |        20 |  0.985435    | 1          |
| Burgers_K6    | Burgers   |   6 | exact             |           50 | readout_shared_sym_qrc | global_random_rich_shared_qrc |      0.00204117 |   0.00205122 |             -0.02486 |   -0.17798 |     0.08275 |       0.45 |        20 |  0.621513    | 1          |
| Burgers_K6    | Burgers   |   6 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |      0.00497897 |   0.00484039 |              0.00755 |   -0.11099 |     0.11623 |       0.45 |        20 |  0.701181    | 0.701181   |
| Burgers_K6    | Burgers   |   6 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |      0.00497897 |   0.00514854 |             -0.04823 |   -0.11954 |     0.03102 |       0.45 |        20 |  0.34881     | 0.69762    |
| Burgers_K6    | Burgers   |   6 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |      0.00497897 |   0.0052947  |             -0.07564 |   -0.16116 |     0.01504 |       0.3  |        20 |  0.132727    | 0.39818    |
| Burgers_K6    | Burgers   |   6 | exact             |          100 | readout_shared_sym_qrc | global_random_rich_shared_qrc |      0.00497897 |   0.00546358 |             -0.12423 |   -0.23507 |    -0.03568 |       0.35 |        20 |  0.044054    | 0.176216   |
| Burgers_K6    | Burgers   |   6 | exact             |          150 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |      0.00299883 |   0.00256688 |              0.133   |    0.07839 |     0.18974 |       0.8  |        20 |  0.000394821 | 0.00157928 |
| Burgers_K6    | Burgers   |   6 | exact             |          150 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |      0.00299883 |   0.0029495  |             -0.02656 |   -0.18331 |     0.10617 |       0.5  |        20 |  0.570597    | 0.570597   |
| Burgers_K6    | Burgers   |   6 | exact             |          150 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |      0.00299883 |   0.00272096 |              0.06766 |   -0.028   |     0.15625 |       0.7  |        20 |  0.0758514   | 0.227554   |
| Burgers_K6    | Burgers   |   6 | exact             |          150 | readout_shared_sym_qrc | global_random_rich_shared_qrc |      0.00299883 |   0.00277361 |              0.05012 |   -0.02434 |     0.13256 |       0.55 |        20 |  0.245487    | 0.490974   |
| Burgers_K6    | Burgers   |   6 | exact             |          200 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |      0.00215578 |   0.00197731 |              0.06094 |   -0.02024 |     0.13798 |       0.65 |        20 |  0.0695801   | 0.27832    |
| Burgers_K6    | Burgers   |   6 | exact             |          200 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |      0.00215578 |   0.00217522 |             -0.05538 |   -0.23608 |     0.09297 |       0.55 |        20 |  0.784126    | 1          |
| Burgers_K6    | Burgers   |   6 | exact             |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |      0.00215578 |   0.00226569 |             -0.08516 |   -0.2429  |     0.0428  |       0.5  |        20 |  0.647655    | 1          |
| Burgers_K6    | Burgers   |   6 | exact             |          200 | readout_shared_sym_qrc | global_random_rich_shared_qrc |      0.00215578 |   0.00215058 |             -0.01799 |   -0.13038 |     0.07986 |       0.65 |        20 |  0.756166    | 1          |
| Burgers_K6    | Burgers   |   6 | exact             |          250 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |      0.00202609 |   0.00195691 |              0.01397 |   -0.07408 |     0.08622 |       0.55 |        20 |  0.498009    | 1          |
| Burgers_K6    | Burgers   |   6 | exact             |          250 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |      0.00202609 |   0.00213025 |             -0.08549 |   -0.26209 |     0.05815 |       0.5  |        20 |  1           | 1          |
| Burgers_K6    | Burgers   |   6 | exact             |          250 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |      0.00202609 |   0.00231075 |             -0.16654 |   -0.29585 |    -0.04639 |       0.35 |        20 |  0.0758514   | 0.303406   |
| Burgers_K6    | Burgers   |   6 | exact             |          250 | readout_shared_sym_qrc | global_random_rich_shared_qrc |      0.00202609 |   0.00215031 |             -0.08824 |   -0.2389  |     0.03471 |       0.5  |        20 |  0.521673    | 1          |
| Burgers_K6    | Burgers   |   6 | exact             |          300 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |      0.0019897  |   0.00199693 |             -0.02438 |   -0.09971 |     0.05359 |       0.4  |        20 |  0.898317    | 1          |
| Burgers_K6    | Burgers   |   6 | exact             |          300 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |      0.0019897  |   0.00213425 |             -0.10387 |   -0.28332 |     0.03813 |       0.45 |        20 |  0.812355    | 1          |
| Burgers_K6    | Burgers   |   6 | exact             |          300 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |      0.0019897  |   0.00245421 |             -0.26904 |   -0.52252 |    -0.07513 |       0.35 |        20 |  0.044054    | 0.176216   |
| Burgers_K6    | Burgers   |   6 | exact             |          300 | readout_shared_sym_qrc | global_random_rich_shared_qrc |      0.0019897  |   0.00217779 |             -0.12879 |   -0.29948 |     0.02111 |       0.4  |        20 |  0.368277    | 1          |
| Burgers_K6    | Burgers   |   6 | exact             |          350 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |      0.00196414 |   0.0021127  |             -0.10634 |   -0.2399  |     0.0138  |       0.4  |        20 |  0.230513    | 0.691538   |
| Burgers_K6    | Burgers   |   6 | exact             |          350 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |      0.00196414 |   0.00212421 |             -0.11086 |   -0.28135 |     0.02556 |       0.55 |        20 |  0.674223    | 0.691538   |
| Burgers_K6    | Burgers   |   6 | exact             |          350 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc   |      0.00196414 |   0.00248186 |             -0.29395 |   -0.51841 |    -0.11706 |       0.35 |        20 |  0.0153122   | 0.0612488  |
| Burgers_K6    | Burgers   |   6 | exact             |          350 | readout_shared_sym_qrc | global_random_rich_shared_qrc |      0.00196414 |   0.00219528 |             -0.15895 |   -0.35676 |    -0.0041  |       0.4  |        20 |  0.230513    | 0.691538   |
| Burgers_K6    | Burgers   |   6 | exact             |          400 | readout_shared_sym_qrc | ham_cyclic_onebody_qrc        |      0.00191092 |   0.00204788 |             -0.10471 |   -0.26077 |     0.01789 |       0.4  |        20 |  0.34881     | 0.69762    |
| Burgers_K6    | Burgers   |   6 | exact             |          400 | readout_shared_sym_qrc | ham_cyclic_pairs_qrc          |      0.00191092 |   0.00203562 |             -0.09603 |   -0.26758 |     0.04714 |       0.6  |        20 |  0.756166    | 0.756166   |

## Files

- `cross_task_ho_trials.csv`: model-level trials before aggregation.
- `cross_task_ho_summary.csv`: model-level NRMSE summary.
- `cross_task_ho_paired_vs_shared.csv`: paired gains against the readout-shared baseline.
- `cross_task_ho_paired_vs_local.csv`: paired gains against the local-untied baseline.
- `cross_task_ho_ladder_summary.csv`: aggregate mechanism table.
- `cross_task_ho_ladder_detail.csv`: per-setting mechanism table.
- `cross_task_ho_ladder_wide.csv`: per-setting mechanism table with one row per dataset/train/noise setting.
