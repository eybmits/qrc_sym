# Experiment 4: Measurement-visible symmetry test

This experiment tests measurement-visible symmetry in two stages: a simulated
hardware-style control and a completed IBM hardware pilot. It does not compare
a symmetric circuit to a non-symmetric circuit. Instead, it runs one symmetric
Hamiltonian QRC feature map, measures or simulates the same Pauli-orbit feature
pool once, and compares offline assignments of those measured features to the
shared site-wise readout.

## Question / claim boundary

Does the Pauli-orbit feature pool help because its symmetry-compatible site assignment is visible to the readout? The aligned and scrambled models use identical circuits, qubits, feature count, measurement budget, shot condition, validation/test split, and ridge grid. The only changed object is the assignment of measured expectation values to site-wise feature channels.

## Protocol

- Dataset: `Advection_K6` (Advection K=6).
- Seeds: 20 paired reservoir seeds.
- Train sizes: 100, 200, 400.
- Validation/test: 220/420.
- Noise conditions: exact, shot1024, shot4096.
- Scrambled controls: 5 fixed non-cyclic derangements per non-bias feature channel.
- Aligned model: `E=1,H=1,O=1,R=1` full-symmetry assignment.
- Scrambled model: same measured feature tensor, but every non-bias observable channel is assigned through a fixed non-cyclic site derangement before shared readout training.
- Statistics: paired bootstrap 95% CI, Wilcoxon signed-rank p-value, BH q-value, win-rate, and paired Cohen dz. Positive gain means aligned has lower NRMSE than the scrambled control.

## Overall paired aligned-vs-scrambled-mean result

| dataset_key   | dataset   |   K | noise_condition   |   shots | baseline_model                           | model                             |   n_pairs |   baseline_mean_nrmse |   model_mean_nrmse |   baseline_std_nrmse |   model_std_nrmse |   abs_gain |   abs_gain_se |   abs_ci95_low |   abs_ci95_high |   relative_gain |   relative_gain_se |   relative_ci95_low |   relative_ci95_high |   win_rate |   p_wilcoxon |   cohen_dz |     q_value | robust_positive   | gain_pct   | ci95_pct           |
|:--------------|:----------|----:|:------------------|--------:|:-----------------------------------------|:----------------------------------|----------:|----------------------:|-------------------:|---------------------:|------------------:|-----------:|--------------:|---------------:|----------------:|----------------:|-------------------:|--------------------:|---------------------:|-----------:|-------------:|-----------:|------------:|:------------------|:-----------|:-------------------|
| Advection_K6  | Advection |   6 | exact             |      -1 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0489954 |          0.0123463 |           0.00544684 |        0.00193744 |  0.0366491 |   0.00061621  |      0.0354115 |       0.0378776 |        0.747113 |         0.00426392 |            0.739109 |             0.755269 |          1 |  1.62956e-11 |    7.67819 | 1.62956e-11 | True              | +74.71%    | [+73.91%, +75.53%] |
| Advection_K6  | Advection |   6 | shot1024          |    1024 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0509537 |          0.0177272 |           0.00465201 |        0.00222496 |  0.0332265 |   0.000573614 |      0.0320439 |       0.0343495 |        0.650477 |         0.00588052 |            0.639048 |             0.661694 |          1 |  1.62956e-11 |    7.47807 | 1.62956e-11 | True              | +65.05%    | [+63.90%, +66.17%] |
| Advection_K6  | Advection |   6 | shot4096          |    4096 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0497224 |          0.0149159 |           0.00507827 |        0.00192542 |  0.0348065 |   0.000600167 |      0.0335906 |       0.0359738 |        0.698441 |         0.00493897 |            0.688957 |             0.707927 |          1 |  1.62956e-11 |    7.48709 | 1.62956e-11 | True              | +69.84%    | [+68.90%, +70.79%] |

## By-train paired result

| dataset_key   | dataset   |   K | noise_condition   |   shots |   train_size | baseline_model                           | model                             |   n_pairs |   baseline_mean_nrmse |   model_mean_nrmse |   baseline_std_nrmse |   model_std_nrmse |   abs_gain |   abs_gain_se |   abs_ci95_low |   abs_ci95_high |   relative_gain |   relative_gain_se |   relative_ci95_low |   relative_ci95_high |   win_rate |   p_wilcoxon |   cohen_dz |     q_value | robust_positive   | gain_pct   | ci95_pct           |
|:--------------|:----------|----:|:------------------|--------:|-------------:|:-----------------------------------------|:----------------------------------|----------:|----------------------:|-------------------:|---------------------:|------------------:|-----------:|--------------:|---------------:|----------------:|----------------:|-------------------:|--------------------:|---------------------:|-----------:|-------------:|-----------:|------------:|:------------------|:-----------|:-------------------|
| Advection_K6  | Advection |   6 | exact             |      -1 |          100 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        20 |             0.0545844 |          0.0124224 |           0.00331398 |        0.00199547 |  0.042162  |   0.000594077 |      0.0410113 |       0.0432353 |        0.772809 |         0.00650733 |            0.760974 |             0.784408 |          1 |  1.90735e-06 |   15.8695  | 1.90735e-06 | True              | +77.28%    | [+76.10%, +78.44%] |
| Advection_K6  | Advection |   6 | exact             |      -1 |          200 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        20 |             0.0464675 |          0.0123628 |           0.00399894 |        0.0019579  |  0.0341048 |   0.000629467 |      0.0328416 |       0.0353017 |        0.734606 |         0.00609608 |            0.722707 |             0.745821 |          1 |  1.90735e-06 |   12.1151  | 1.90735e-06 | True              | +73.46%    | [+72.27%, +74.58%] |
| Advection_K6  | Advection |   6 | exact             |      -1 |          400 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        20 |             0.0459342 |          0.0122538 |           0.00396002 |        0.00195588 |  0.0336804 |   0.000619711 |      0.0324366 |       0.0348611 |        0.733923 |         0.00614186 |            0.721955 |             0.74543  |          1 |  1.90735e-06 |   12.1527  | 1.90735e-06 | True              | +73.39%    | [+72.20%, +74.54%] |
| Advection_K6  | Advection |   6 | shot1024          |    1024 |          100 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        20 |             0.0556384 |          0.0179368 |           0.00301727 |        0.00226078 |  0.0377015 |   0.000698669 |      0.0362938 |       0.0389136 |        0.677309 |         0.00887379 |            0.660954 |             0.693821 |          1 |  1.90735e-06 |   12.0663  | 1.90735e-06 | True              | +67.73%    | [+66.10%, +69.38%] |
| Advection_K6  | Advection |   6 | shot1024          |    1024 |          200 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        20 |             0.0489087 |          0.0177165 |           0.00342477 |        0.00225113 |  0.0311923 |   0.000706947 |      0.0297807 |       0.0324618 |        0.637334 |         0.0095934  |            0.618533 |             0.654473 |          1 |  1.90735e-06 |    9.86609 | 1.90735e-06 | True              | +63.73%    | [+61.85%, +65.45%] |
| Advection_K6  | Advection |   6 | shot1024          |    1024 |          400 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        20 |             0.048314  |          0.0175282 |           0.00339573 |        0.00225957 |  0.0307858 |   0.000701419 |      0.0293559 |       0.0320873 |        0.636789 |         0.0097223  |            0.61874  |             0.654762 |          1 |  1.90735e-06 |    9.81428 | 1.90735e-06 | True              | +63.68%    | [+61.87%, +65.48%] |
| Advection_K6  | Advection |   6 | shot4096          |    4096 |          100 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        20 |             0.0548907 |          0.0150795 |           0.00320521 |        0.00198161 |  0.0398111 |   0.000661588 |      0.0385111 |       0.0409649 |        0.725152 |         0.00733699 |            0.711744 |             0.738835 |          1 |  1.90735e-06 |   13.4556  | 1.90735e-06 | True              | +72.52%    | [+71.17%, +73.88%] |
| Advection_K6  | Advection |   6 | shot4096          |    4096 |          200 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        20 |             0.0474215 |          0.0149124 |           0.00371822 |        0.00193422 |  0.0325091 |   0.000687185 |      0.0311236 |       0.0337741 |        0.685301 |         0.00759641 |            0.671191 |             0.698722 |          1 |  1.90735e-06 |   10.5783  | 1.90735e-06 | True              | +68.53%    | [+67.12%, +69.87%] |
| Advection_K6  | Advection |   6 | shot4096          |    4096 |          400 | scrambled_mean_observable_assignment_qrc | aligned_observable_assignment_qrc |        20 |             0.046855  |          0.0147558 |           0.00369309 |        0.00194648 |  0.0320992 |   0.000681081 |      0.0307465 |       0.0333985 |        0.684869 |         0.00770534 |            0.670214 |             0.699144 |          1 |  1.90735e-06 |   10.5385  | 1.90735e-06 | True              | +68.49%    | [+67.02%, +69.91%] |

## Per-scramble diagnostic

| dataset_key   | dataset   |   K | noise_condition   |   shots |   scramble_id | baseline_model                      | model                             |   n_pairs |   baseline_mean_nrmse |   model_mean_nrmse |   baseline_std_nrmse |   model_std_nrmse |   abs_gain |   abs_gain_se |   abs_ci95_low |   abs_ci95_high |   relative_gain |   relative_gain_se |   relative_ci95_low |   relative_ci95_high |   win_rate |   p_wilcoxon |   cohen_dz |     q_value | robust_positive   | gain_pct   |
|:--------------|:----------|----:|:------------------|--------:|--------------:|:------------------------------------|:----------------------------------|----------:|----------------------:|-------------------:|---------------------:|------------------:|-----------:|--------------:|---------------:|----------------:|----------------:|-------------------:|--------------------:|---------------------:|-----------:|-------------:|-----------:|------------:|:------------------|:-----------|
| Advection_K6  | Advection |   6 | exact             |      -1 |             0 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0469841 |          0.0123463 |           0.00595664 |        0.00193744 |  0.0346378 |   0.000700487 |      0.0331372 |       0.0360571 |        0.735153 |         0.00508645 |            0.725806 |             0.744863 |          1 |  1.62956e-11 |    6.38372 | 1.62956e-11 | True              | +73.52%    |
| Advection_K6  | Advection |   6 | exact             |      -1 |             1 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0486805 |          0.0123463 |           0.00579178 |        0.00193744 |  0.0363342 |   0.000676724 |      0.0350571 |       0.0376885 |        0.744865 |         0.00466601 |            0.735729 |             0.754003 |          1 |  1.62956e-11 |    6.93152 | 1.62956e-11 | True              | +74.49%    |
| Advection_K6  | Advection |   6 | exact             |      -1 |             2 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0485216 |          0.0123463 |           0.00683514 |        0.00193744 |  0.0361753 |   0.000799796 |      0.0346064 |       0.0377245 |        0.743112 |         0.00491122 |            0.733264 |             0.75215  |          1 |  1.62956e-11 |    5.83925 | 1.62956e-11 | True              | +74.31%    |
| Advection_K6  | Advection |   6 | exact             |      -1 |             3 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0523306 |          0.0123463 |           0.00631127 |        0.00193744 |  0.0399843 |   0.000772003 |      0.0385949 |       0.0414867 |        0.762151 |         0.00486355 |            0.753174 |             0.771273 |          1 |  1.62956e-11 |    6.68643 | 1.62956e-11 | True              | +76.22%    |
| Advection_K6  | Advection |   6 | exact             |      -1 |             4 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0484602 |          0.0123463 |           0.00628768 |        0.00193744 |  0.0361139 |   0.000702714 |      0.0348193 |       0.0374558 |        0.743885 |         0.00418798 |            0.735557 |             0.752369 |          1 |  1.62956e-11 |    6.63468 | 1.62956e-11 | True              | +74.39%    |
| Advection_K6  | Advection |   6 | shot1024          |    1024 |             0 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0491925 |          0.0177272 |           0.00528221 |        0.00222496 |  0.0314654 |   0.000677665 |      0.0300313 |       0.0328509 |        0.636488 |         0.00692363 |            0.623528 |             0.650041 |          1 |  1.62956e-11 |    5.99435 | 1.62956e-11 | True              | +63.65%    |
| Advection_K6  | Advection |   6 | shot1024          |    1024 |             1 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0507781 |          0.0177272 |           0.00503405 |        0.00222496 |  0.033051  |   0.000621177 |      0.0318444 |       0.0342864 |        0.648834 |         0.00605371 |            0.637114 |             0.660162 |          1 |  1.62956e-11 |    6.86899 | 1.62956e-11 | True              | +64.88%    |
| Advection_K6  | Advection |   6 | shot1024          |    1024 |             2 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0504071 |          0.0177272 |           0.00631131 |        0.00222496 |  0.03268   |   0.000788989 |      0.0311371 |       0.0342379 |        0.64422  |         0.0071219  |            0.630102 |             0.657688 |          1 |  1.62956e-11 |    5.34731 | 1.62956e-11 | True              | +64.42%    |
| Advection_K6  | Advection |   6 | shot1024          |    1024 |             3 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0541805 |          0.0177272 |           0.00561897 |        0.00222496 |  0.0364534 |   0.000754539 |      0.0350282 |       0.0379332 |        0.669705 |         0.00679088 |            0.656667 |             0.681946 |          1 |  1.62956e-11 |    6.23707 | 1.62956e-11 | True              | +66.97%    |
| Advection_K6  | Advection |   6 | shot1024          |    1024 |             4 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0502102 |          0.0177272 |           0.00550197 |        0.00222496 |  0.032483  |   0.000621945 |      0.0313242 |       0.0336633 |        0.645215 |         0.00536502 |            0.634805 |             0.655445 |          1 |  1.62956e-11 |    6.74263 | 1.62956e-11 | True              | +64.52%    |
| Advection_K6  | Advection |   6 | shot4096          |    4096 |             0 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0477982 |          0.0149159 |           0.00559778 |        0.00192542 |  0.0328823 |   0.000686138 |      0.0314378 |       0.0342976 |        0.685079 |         0.00580055 |            0.674189 |             0.696556 |          1 |  1.62956e-11 |    6.18693 | 1.62956e-11 | True              | +68.51%    |
| Advection_K6  | Advection |   6 | shot4096          |    4096 |             1 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.049487  |          0.0149159 |           0.0054732  |        0.00192542 |  0.0345711 |   0.000655658 |      0.0333118 |       0.0358606 |        0.696507 |         0.00519407 |            0.686341 |             0.70639  |          1 |  1.62956e-11 |    6.80706 | 1.62956e-11 | True              | +69.65%    |
| Advection_K6  | Advection |   6 | shot4096          |    4096 |             2 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0492058 |          0.0149159 |           0.00649284 |        0.00192542 |  0.0342899 |   0.000785024 |      0.0327303 |       0.0358479 |        0.693373 |         0.00585613 |            0.68159  |             0.704217 |          1 |  1.62956e-11 |    5.63907 | 1.62956e-11 | True              | +69.34%    |
| Advection_K6  | Advection |   6 | shot4096          |    4096 |             3 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.0530381 |          0.0149159 |           0.00606904 |        0.00192542 |  0.0381222 |   0.000781876 |      0.0367218 |       0.0396257 |        0.715791 |         0.0058413  |            0.704582 |             0.726599 |          1 |  1.62956e-11 |    6.29454 | 1.62956e-11 | True              | +71.58%    |
| Advection_K6  | Advection |   6 | shot4096          |    4096 |             4 | scrambled_observable_assignment_qrc | aligned_observable_assignment_qrc |        60 |             0.049083  |          0.0149159 |           0.00597013 |        0.00192542 |  0.034167  |   0.000675074 |      0.0329164 |       0.0354776 |        0.694194 |         0.00464808 |            0.684934 |             0.703201 |          1 |  1.62956e-11 |    6.53402 | 1.62956e-11 | True              | +69.42%    |

## Files

- `exp4_trials.csv`: aligned and per-derangement scrambled trials.
- `exp4_scrambled_mean_trials.csv`: aligned rows plus the mean over fixed scrambled assignments for each paired seed/split/noise cell.
- `exp4_paired_aligned_vs_scrambled_mean.csv`: main paired statistical table.
- `exp4_by_train_statistics.csv`: train-size-resolved paired statistical table.
- `exp4_per_scramble_statistics.csv`: diagnostic table for each fixed derangement.
- `plots/exp4_aligned_vs_scrambled_by_train.{pdf,png}`.
- `metadata.json`.

## Completed IBM hardware pilot

The folder `hardware_ibm_advection_k6_train12_val6_test12_256/` contains the
completed real-hardware pilot of the same measurement-visible symmetry control.
It uses the same conceptual comparison as the simulation: one symmetric
Full-QRC circuit family is measured once, and aligned, cyclic-shifted, and
non-cyclic scrambled feature assignments are built offline from the same raw
counts.

Hardware scope:

- Backend: `ibm_marrakesh`.
- Account label saved in provenance: `default-ibm-quantum-platform`.
- Dataset: `Advection_K6`.
- Split: train `12`, validation `6`, test `12`.
- Shots: `256`.
- Measurement groups: `13`.
- Submitted circuits: `390`.
- Runtime jobs: `2`, both `DONE`.

Hardware result:

| Assignment | Test NRMSE |
|---|---:|
| aligned | 0.073874 |
| cyclic shifted | 0.058208 |
| non-cyclic scrambled mean | 0.091768 |

The aligned assignment improves over the mean non-cyclic scrambled assignment
by `+17.30%` NRMSE, with a five-scramble diagnostic CI of `[+5.44%, +29.16%]`.
This is a mechanistic hardware validation: all assignments use the same
hardware counts, same shots, same measured Pauli pool, same circuit depth, same
qubits, same transpilation, same split, and same ridge grid. It is not a
hardware quantum-advantage claim.

Hardware files:

- `hardware_result_summary.csv`: compact result table.
- `hardware_provenance_summary.csv`: compact provenance table.
- `hardware_trials.csv`, `aligned_vs_scrambled.csv`,
  `aligned_vs_cyclic_shifted.csv`, `per_scramble.csv`: analysis outputs.
- `counts.jsonl.gz`: raw IBM Sampler counts.
- `raw_expectations.npz`, `feature_tensors.npz`: reconstructed expectation and
  feature tensors.
- `measurement_plan.json`, `observable_feature_map.csv`,
  `circuit_manifest.csv`: measurement and feature-index mapping.
- `backend_metadata.json`, `backend_calibration_snapshot.json`,
  `transpilation_metadata.json`, `job_manifest.csv`: full hardware provenance.
- `plots/hardware_aligned_vs_scrambled.{pdf,png}` and
  `plots/hardware_timeseries_site2.{pdf,png}`: hardware figures.
