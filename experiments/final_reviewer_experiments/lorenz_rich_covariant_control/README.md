# Lorenz Rich Covariance Control

This folder contains the focused Lorenz-96 control requested as:

| model | feature dim. | measurement layer | role |
|---|---:|---|---|
| Rich covariant | 61 | current orbit-complete Pauli measurement layer | main model |
| Rich non-covariant | 61 | same measured feature tensor with fixed non-cyclic site derangements | matched control |

The comparison is deliberately stricter than a normal `O=1` versus `O=0`
ablation. Both models use the same symmetric Hamiltonian QRC feature map, the
same rich Pauli-orbit observable pool, the same feature count, the same shared
ridge readout, and the same train/validation/test protocol. The non-covariant
control is built offline by scrambling the site assignment of every non-bias
observable channel with fixed non-cyclic derangements. Therefore, the changed
object is not feature richness, Pauli weight, locality, circuit family, or
readout capacity; it is whether the rich observable channels are visible to the
shared readout in a cyclic orbit-compatible order.

Primary paper-facing files:

- `lorenz_rich_covariant_vs_noncovariant.csv`: compact paper table with
  overall and train-size-resolved paired results.
- `lorenz_rich_covariant_model_summary.csv`: model-level NRMSE summary,
  including the cyclic-shift sanity control.
- `exp4_trials.csv`: full per-seed/per-train/per-scramble trial table.
- `scramble_plans.json`: fixed derangements used for the non-covariant control.

Important sanity point: the cyclic-shift assignment is not a negative control.
It preserves the cyclic group action, so it should remain close to the aligned
assignment. The non-cyclic scrambled assignment is the actual non-covariant
control.

# Experiment 4: Simulated measurement-visible symmetry test

This experiment prepares the proposed hardware control in simulation. It does not compare a symmetric circuit to a non-symmetric circuit. Instead, it runs one symmetric Hamiltonian QRC feature map, applies the same simulated measurement noise to the same Pauli-orbit feature pool, and compares two offline assignments of those measured features to the shared site-wise readout.

## Question / claim boundary

Does the Pauli-orbit feature pool help because its symmetry-compatible site assignment is visible to the readout? The aligned and scrambled models use identical circuits, qubits, feature count, measurement budget, shot condition, validation/test split, and ridge grid. The only changed object is the assignment of measured expectation values to site-wise feature channels.

## Protocol

- Dataset: `Lorenz96_K6` (Lorenz-96 K=6).
- Seeds: 20 paired reservoir seeds.
- Train sizes: 100, 200, 400.
- Validation/test: 220/420.
- Noise conditions: exact.
- Scrambled controls: 5 fixed non-cyclic derangements per non-bias feature channel.
- Cyclic-shift sanity control: fixed shift `1`. This preserves cyclic structure and should be much closer to aligned than non-cyclic scrambles.
- Aligned model: `E=1,H=1,O=1,R=1` full-symmetry assignment.
- Cyclic-shifted model: same feature tensor shifted by a global cyclic site offset before shared readout training.
- Scrambled model: same measured feature tensor, but every non-bias observable channel is assigned through a fixed non-cyclic site derangement before shared readout training.
- Statistics: paired bootstrap 95% CI, Wilcoxon signed-rank p-value, BH q-value, win-rate, and paired Cohen dz. Positive gain means aligned has lower NRMSE than the scrambled control.

## Overall paired aligned-vs-scrambled-mean result

| dataset_key   | dataset   |   K | noise_condition   |   shots | baseline_model                           | model                             |   n_pairs |   baseline_mean_nrmse |   model_mean_nrmse |   baseline_std_nrmse |   model_std_nrmse |   abs_gain |   abs_gain_se |   abs_ci95_low |   abs_ci95_high |   relative_gain |   relative_gain_se |   relative_ci95_low |   relative_ci95_high |   win_rate |   p_wilcoxon |   cohen_dz |     q_value | robust_positive   | gain_pct   | ci95_pct           |
|:--------------|:----------|----:|:------------------|--------:|:-----------------------------------------|:----------------------------------|----------:|----------------------:|-------------------:|---------------------:|------------------:|-----------:|--------------:|---------------:|----------------:|----------------:|-------------------:|--------------------:|---------------------:|-----------:|-------------:|-----------:|------------:|:------------------|:-----------|:-------------------|
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |      -1 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |              0.270173 |           0.225724 |            0.0145616 |         0.0302876 |  0.0444489 |    0.00242281 |      0.0398764 |       0.0490293 |        0.167573 |          0.0100171 |            0.148992 |             0.186742 |          1 |  1.62956e-11 |    2.36846 | 1.62956e-11 | True              | +16.76%    | [+14.90%, +18.67%] |

## By-train paired result

| dataset_key   | dataset   |   K | noise_condition   |   shots |   train_size | baseline_model                           | model                             |   n_pairs |   baseline_mean_nrmse |   model_mean_nrmse |   baseline_std_nrmse |   model_std_nrmse |   abs_gain |   abs_gain_se |   abs_ci95_low |   abs_ci95_high |   relative_gain |   relative_gain_se |   relative_ci95_low |   relative_ci95_high |   win_rate |   p_wilcoxon |   cohen_dz |     q_value | robust_positive   | gain_pct   | ci95_pct           |
|:--------------|:----------|----:|:------------------|--------:|-------------:|:-----------------------------------------|:----------------------------------|----------:|----------------------:|-------------------:|---------------------:|------------------:|-----------:|--------------:|---------------:|----------------:|----------------:|-------------------:|--------------------:|---------------------:|-----------:|-------------:|-----------:|------------:|:------------------|:-----------|:-------------------|
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |      -1 |          100 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        20 |              0.27334  |           0.225769 |            0.013172  |         0.0304099 |  0.0475714 |    0.00443032 |      0.039311  |       0.0560254 |        0.17688  |          0.017981  |            0.145248 |             0.212687 |          1 |  1.90735e-06 |    2.40102 | 1.90735e-06 | True              | +17.69%    | [+14.52%, +21.27%] |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |      -1 |          200 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        20 |              0.269449 |           0.225031 |            0.0150455 |         0.0309682 |  0.0444183 |    0.00416203 |      0.0367388 |       0.052731  |        0.16808  |          0.0174466 |            0.13619  |             0.200482 |          1 |  1.90735e-06 |    2.38639 | 1.90735e-06 | True              | +16.81%    | [+13.62%, +20.05%] |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |      -1 |          400 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        20 |              0.26773  |           0.226373 |            0.01553   |         0.0310456 |  0.0413569 |    0.00408868 |      0.0338905 |       0.0490108 |        0.157759 |          0.017246  |            0.126649 |             0.189844 |          1 |  1.90735e-06 |    2.26178 | 1.90735e-06 | True              | +15.78%    | [+12.66%, +18.98%] |

## Overall paired aligned-vs-cyclic-shifted result

| dataset_key   | dataset   |   K | noise_condition   |   shots | baseline_model                           | model                             |   n_pairs |   baseline_mean_nrmse |   model_mean_nrmse |   baseline_std_nrmse |   model_std_nrmse |    abs_gain |   abs_gain_se |   abs_ci95_low |   abs_ci95_high |   relative_gain |   relative_gain_se |   relative_ci95_low |   relative_ci95_high |   win_rate |   p_wilcoxon |   cohen_dz |   q_value | robust_positive   | gain_pct   | ci95_pct         |
|:--------------|:----------|----:|:------------------|--------:|:-----------------------------------------|:----------------------------------|----------:|----------------------:|-------------------:|---------------------:|------------------:|------------:|--------------:|---------------:|----------------:|----------------:|-------------------:|--------------------:|---------------------:|-----------:|-------------:|-----------:|----------:|:------------------|:-----------|:-----------------|
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |      -1 | cyclic_shifted_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |                0.2233 |           0.225724 |            0.0314565 |         0.0302876 | -0.00242374 |   0.000896228 |    -0.00410435 |    -0.000712931 |       -0.012826 |         0.00463092 |          -0.0220253 |          -0.00357726 |        0.4 |    0.0113287 |  -0.349134 | 0.0113287 | False             | -1.28%     | [-2.20%, -0.36%] |

## By-train paired aligned-vs-cyclic-shifted result

| dataset_key   | dataset   |   K | noise_condition   |   shots |   train_size | baseline_model                           | model                             |   n_pairs |   baseline_mean_nrmse |   model_mean_nrmse |   baseline_std_nrmse |   model_std_nrmse |    abs_gain |   abs_gain_se |   abs_ci95_low |   abs_ci95_high |   relative_gain |   relative_gain_se |   relative_ci95_low |   relative_ci95_high |   win_rate |   p_wilcoxon |   cohen_dz |   q_value | robust_positive   | gain_pct   | ci95_pct         |
|:--------------|:----------|----:|:------------------|--------:|-------------:|:-----------------------------------------|:----------------------------------|----------:|----------------------:|-------------------:|---------------------:|------------------:|------------:|--------------:|---------------:|----------------:|----------------:|-------------------:|--------------------:|---------------------:|-----------:|-------------:|-----------:|----------:|:------------------|:-----------|:-----------------|
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |      -1 |          100 | cyclic_shifted_observable_assignment_qrc | aligned_observable_assignment_qrc |        20 |              0.223427 |           0.225769 |            0.0315701 |         0.0304099 | -0.00234154 |    0.00156634 |    -0.00536353 |     0.000590392 |      -0.0123489 |         0.00784889 |          -0.0283627 |           0.00248244 |        0.4 |     0.123093 |  -0.334271 |  0.189348 | False             | -1.23%     | [-2.84%, +0.25%] |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |      -1 |          200 | cyclic_shifted_observable_assignment_qrc | aligned_observable_assignment_qrc |        20 |              0.22259  |           0.225031 |            0.0320174 |         0.0309682 | -0.00244138 |    0.00147197 |    -0.00515032 |     0.000284147 |      -0.0128127 |         0.00782832 |          -0.0283793 |           0.00123052 |        0.4 |     0.153646 |  -0.37087  |  0.189348 | False             | -1.28%     | [-2.84%, +0.12%] |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |      -1 |          400 | cyclic_shifted_observable_assignment_qrc | aligned_observable_assignment_qrc |        20 |              0.223885 |           0.226373 |            0.0324037 |         0.0310456 | -0.00248831 |    0.00169173 |    -0.00575093 |     0.000713171 |      -0.0133165 |         0.0087675  |          -0.0300225 |           0.0021899  |        0.4 |     0.189348 |  -0.328896 |  0.189348 | False             | -1.33%     | [-3.00%, +0.22%] |

## Per-scramble diagnostic

| dataset_key   | dataset   |   K | noise_condition   |   shots |   scramble_id | baseline_model                      | model                             |   n_pairs |   baseline_mean_nrmse |   model_mean_nrmse |   baseline_std_nrmse |   model_std_nrmse |   abs_gain |   abs_gain_se |   abs_ci95_low |   abs_ci95_high |   relative_gain |   relative_gain_se |   relative_ci95_low |   relative_ci95_high |   win_rate |   p_wilcoxon |   cohen_dz |     q_value | robust_positive   | gain_pct   |
|:--------------|:----------|----:|:------------------|--------:|--------------:|:------------------------------------|:----------------------------------|----------:|----------------------:|-------------------:|---------------------:|------------------:|-----------:|--------------:|---------------:|----------------:|----------------:|-------------------:|--------------------:|---------------------:|-----------:|-------------:|-----------:|------------:|:------------------|:-----------|
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |      -1 |             0 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |              0.266405 |           0.225724 |            0.0186938 |         0.0302876 |  0.0406805 |    0.00210702 |      0.0366657 |       0.044667  |        0.155776 |         0.00887069 |            0.139499 |             0.172441 |          1 |  1.62956e-11 |    2.49254 | 1.62956e-11 | True              | +15.58%    |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |      -1 |             1 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |              0.27121  |           0.225724 |            0.0150546 |         0.0302876 |  0.0454862 |    0.00258206 |      0.0404937 |       0.0506415 |        0.170346 |         0.0103639  |            0.149516 |             0.190478 |          1 |  1.62956e-11 |    2.27425 | 1.62956e-11 | True              | +17.03%    |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |      -1 |             2 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |              0.269234 |           0.225724 |            0.0132939 |         0.0302876 |  0.0435103 |    0.00261548 |      0.0388479 |       0.0489119 |        0.164424 |         0.0106371  |            0.144165 |             0.184725 |          1 |  1.62956e-11 |    2.14766 | 1.62956e-11 | True              | +16.44%    |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |      -1 |             3 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |              0.274705 |           0.225724 |            0.0122728 |         0.0302876 |  0.0489813 |    0.00266056 |      0.0437902 |       0.0541712 |        0.181029 |         0.0107151  |            0.160553 |             0.202673 |          1 |  1.62956e-11 |    2.37674 | 1.62956e-11 | True              | +18.10%    |
| Lorenz96_K6   | Lorenz-96 |   6 | exact             |      -1 |             4 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |              0.26931  |           0.225724 |            0.0160604 |         0.0302876 |  0.0435861 |    0.00245166 |      0.0389072 |       0.0485141 |        0.164651 |         0.0100119  |            0.146027 |             0.18528  |          1 |  1.62956e-11 |    2.29516 | 1.62956e-11 | True              | +16.47%    |

## Files

- `exp4_trials.csv`: aligned and per-derangement scrambled trials.
- `exp4_scrambled_mean_trials.csv`: aligned rows plus the mean over fixed scrambled assignments for each paired seed/split/noise cell.
- `exp4_paired_aligned_vs_scrambled_mean.csv`: main paired statistical table.
- `exp4_paired_aligned_vs_cyclic_shifted.csv`: paired sanity-control table.
- `exp4_by_train_statistics.csv`: train-size-resolved paired statistical table.
- `exp4_by_train_cyclic_shifted_statistics.csv`: train-size-resolved cyclic-shift sanity table.
- `exp4_per_scramble_statistics.csv`: diagnostic table for each fixed derangement.
- `plots/exp4_aligned_vs_scrambled_by_train.{pdf,png}`.
- `metadata.json`.
