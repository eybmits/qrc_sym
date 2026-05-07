# Reviewer-strengthening SymQRC experiments

Profile: `journal_scaling_20seeds`. This report was postprocessed after the completed 20-seed scaling run.

## Verdict tables

### Aggregated HamRich scaling verdict

Mean relative gain of `ham_cyclic_rich_context_qrc` over `readout_shared_sym_qrc`, aggregated over train sizes `100,200,400`.

| scaling_status | K | noise_condition | n_settings | n_pairs | mean_gain_vs_shared | min_gain_vs_shared | max_gain_vs_shared | mean_win_rate | settings_ci_positive |
|:--|---:|:--|---:|---:|---:|---:|---:|---:|---:|
| robust_scaling | 8 | exact | 3 | 20 | 0.03847 | 0.01898 | 0.06610 | 0.75000 | 2 |
| robust_scaling | 8 | gate_nominal | 3 | 20 | 0.02926 | 0.01821 | 0.04831 | 0.75000 | 2 |
| robust_scaling | 8 | gaussian64 | 3 | 20 | 0.03141 | 0.02138 | 0.05093 | 0.75000 | 2 |
| robust_scaling | 10 | exact | 3 | 20 | 0.10935 | 0.09656 | 0.12073 | 0.88333 | 3 |
| robust_scaling | 10 | gate_nominal | 3 | 20 | 0.08734 | 0.07876 | 0.09414 | 0.85000 | 3 |
| robust_scaling | 10 | gaussian64 | 3 | 20 | 0.09739 | 0.08894 | 0.10286 | 0.85000 | 3 |
| robust_scaling | 12 | exact | 3 | 20 | 0.09256 | 0.08620 | 0.10129 | 0.85000 | 3 |
| robust_scaling | 12 | gate_nominal | 3 | 20 | 0.07242 | 0.06819 | 0.07857 | 0.85000 | 3 |
| robust_scaling | 12 | gaussian64 | 3 | 20 | 0.08047 | 0.07698 | 0.08743 | 0.85000 | 3 |

### Scaling paired gains vs readout-shared

_Showing first 20 rows; see CSV for full table._

|   K | noise_condition   |   train_size | baseline               | model                       |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   n_pairs |   p_wilcoxon |   p_holm |
|----:|:------------------|-------------:|:-----------------------|:----------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|----------:|-------------:|---------:|
|   8 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26127 |      0.25327 |              0.03033 |    0.0108  |     0.05043 |       0.8  |        20 |      0.00639 |  0.01278 |
|   8 | exact             |          100 | readout_shared_sym_qrc | local_untied_qrc            |         0.26127 |      0.2601  |              0.00436 |   -0.00215 |     0.01228 |       0.25 |        20 |      0.59582 |  0.59582 |
|   8 | exact             |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.25818 |      0.25317 |              0.01898 |   -0.00058 |     0.03892 |       0.6  |        20 |      0.12309 |  0.12309 |
|   8 | exact             |          200 | readout_shared_sym_qrc | local_untied_qrc            |         0.25818 |      0.2592  |             -0.00398 |   -0.00694 |    -4e-05   |       0.2  |        20 |      0.01208 |  0.02416 |
|   8 | exact             |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.25574 |      0.2387  |              0.0661  |    0.0339  |     0.09893 |       0.85 |        20 |      0.00102 |  0.00203 |
|   8 | exact             |          400 | readout_shared_sym_qrc | local_untied_qrc            |         0.25574 |      0.25583 |             -0.00046 |   -0.0037  |     0.00305 |       0.5  |        20 |      0.84082 |  0.84082 |
|   8 | gate_nominal      |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26097 |      0.25535 |              0.02125 |    0.00441 |     0.04126 |       0.8  |        20 |      0.01923 |  0.03847 |
|   8 | gate_nominal      |          100 | readout_shared_sym_qrc | local_untied_qrc            |         0.26097 |      0.26027 |              0.00263 |   -0.00252 |     0.00861 |       0.25 |        20 |      0.47491 |  0.47491 |
|   8 | gate_nominal      |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.2595  |      0.25464 |              0.01821 |   -0.00185 |     0.03845 |       0.6  |        20 |      0.17685 |  0.35371 |
|   8 | gate_nominal      |          200 | readout_shared_sym_qrc | local_untied_qrc            |         0.2595  |      0.25912 |              0.00133 |   -0.00438 |     0.0086  |       0.3  |        20 |      0.17685 |  0.35371 |
|   8 | gate_nominal      |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.25648 |      0.24397 |              0.04831 |    0.02567 |     0.07193 |       0.85 |        20 |      0.00169 |  0.00338 |
|   8 | gate_nominal      |          400 | readout_shared_sym_qrc | local_untied_qrc            |         0.25648 |      0.25628 |              0.00069 |   -0.00267 |     0.00395 |       0.55 |        20 |      0.78413 |  0.78413 |
|   8 | gaussian64        |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26072 |      0.25493 |              0.02191 |    0.00384 |     0.04289 |       0.75 |        20 |      0.02664 |  0.05328 |
|   8 | gaussian64        |          100 | readout_shared_sym_qrc | local_untied_qrc            |         0.26072 |      0.2603  |              0.00153 |   -0.00477 |     0.00946 |       0.25 |        20 |      0.34881 |  0.34881 |
|   8 | gaussian64        |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.25922 |      0.25348 |              0.02138 |   -0.00103 |     0.04472 |       0.65 |        20 |      0.09731 |  0.12745 |
|   8 | gaussian64        |          200 | readout_shared_sym_qrc | local_untied_qrc            |         0.25922 |      0.2597  |             -0.00203 |   -0.00719 |     0.00496 |       0.25 |        20 |      0.06372 |  0.12745 |
|   8 | gaussian64        |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.25583 |      0.24266 |              0.05093 |    0.02524 |     0.08014 |       0.85 |        20 |      0.00121 |  0.00242 |
|   8 | gaussian64        |          400 | readout_shared_sym_qrc | local_untied_qrc            |         0.25583 |      0.2565  |             -0.00268 |   -0.006   |     0.00045 |       0.5  |        20 |      0.21617 |  0.21617 |
|  10 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22177 |      0.19995 |              0.09656 |    0.05991 |     0.13369 |       0.9  |        20 |      0.0001  |  0.0001  |
|  10 | exact             |          100 | readout_shared_sym_qrc | local_untied_qrc            |         0.22177 |      0.2371  |             -0.07014 |   -0.08295 |    -0.05842 |       0    |        20 |      0       |  0       |

### Scaling paired gains vs local-untied

_Showing first 20 rows; see CSV for full table._

|   K | noise_condition   |   train_size | baseline         | model                       |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   n_pairs |   p_wilcoxon |   p_holm |
|----:|:------------------|-------------:|:-----------------|:----------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|----------:|-------------:|---------:|
|   8 | exact             |          100 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.2601  |      0.25327 |              0.02589 |    0.00437 |     0.04651 |       0.85 |        20 |      0.01531 |  0.03062 |
|   8 | exact             |          100 | local_untied_qrc | readout_shared_sym_qrc      |         0.2601  |      0.26127 |             -0.00469 |   -0.01282 |     0.00206 |       0.75 |        20 |      0.59582 |  0.59582 |
|   8 | exact             |          200 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.2592  |      0.25317 |              0.02283 |    0.00261 |     0.04358 |       0.8  |        20 |      0.02148 |  0.02416 |
|   8 | exact             |          200 | local_untied_qrc | readout_shared_sym_qrc      |         0.2592  |      0.25818 |              0.00391 |   -3e-05   |     0.00688 |       0.8  |        20 |      0.01208 |  0.02416 |
|   8 | exact             |          400 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.25583 |      0.2387  |              0.06652 |    0.03462 |     0.09943 |       0.9  |        20 |      0.00071 |  0.00142 |
|   8 | exact             |          400 | local_untied_qrc | readout_shared_sym_qrc      |         0.25583 |      0.25574 |              0.0004  |   -0.00312 |     0.00364 |       0.5  |        20 |      0.84082 |  0.84082 |
|   8 | gate_nominal      |          100 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.26027 |      0.25535 |              0.01857 |    0.00035 |     0.03847 |       0.8  |        20 |      0.02958 |  0.05915 |
|   8 | gate_nominal      |          100 | local_untied_qrc | readout_shared_sym_qrc      |         0.26027 |      0.26097 |             -0.00282 |   -0.009   |     0.00245 |       0.75 |        20 |      0.47491 |  0.47491 |
|   8 | gate_nominal      |          200 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.25912 |      0.25464 |              0.01686 |   -0.00415 |     0.03614 |       0.75 |        20 |      0.09731 |  0.19461 |
|   8 | gate_nominal      |          200 | local_untied_qrc | readout_shared_sym_qrc      |         0.25912 |      0.2595  |             -0.00156 |   -0.00907 |     0.00434 |       0.7  |        20 |      0.17685 |  0.19461 |
|   8 | gate_nominal      |          400 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.25628 |      0.24397 |              0.04763 |    0.02456 |     0.07121 |       0.85 |        20 |      0.00143 |  0.00286 |
|   8 | gate_nominal      |          400 | local_untied_qrc | readout_shared_sym_qrc      |         0.25628 |      0.25648 |             -0.00075 |   -0.00401 |     0.00263 |       0.45 |        20 |      0.78413 |  0.78413 |
|   8 | gaussian64        |          100 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.2603  |      0.25493 |              0.02027 |    0.00127 |     0.0399  |       0.75 |        20 |      0.02958 |  0.05915 |
|   8 | gaussian64        |          100 | local_untied_qrc | readout_shared_sym_qrc      |         0.2603  |      0.26072 |             -0.00176 |   -0.01004 |     0.00472 |       0.75 |        20 |      0.34881 |  0.34881 |
|   8 | gaussian64        |          200 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.2597  |      0.25348 |              0.02342 |    0.00227 |     0.04568 |       0.75 |        20 |      0.03623 |  0.07247 |
|   8 | gaussian64        |          200 | local_untied_qrc | readout_shared_sym_qrc      |         0.2597  |      0.25922 |              0.00184 |   -0.00544 |     0.00708 |       0.75 |        20 |      0.06372 |  0.07247 |
|   8 | gaussian64        |          400 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.2565  |      0.24266 |              0.05352 |    0.02837 |     0.0827  |       0.85 |        20 |      0.00085 |  0.0017  |
|   8 | gaussian64        |          400 | local_untied_qrc | readout_shared_sym_qrc      |         0.2565  |      0.25583 |              0.00261 |   -0.00049 |     0.00592 |       0.5  |        20 |      0.21617 |  0.21617 |
|  10 | exact             |          100 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.2371  |      0.19995 |              0.15645 |    0.12889 |     0.18693 |       1    |        20 |      0       |  0       |
|  10 | exact             |          100 | local_untied_qrc | readout_shared_sym_qrc      |         0.2371  |      0.22177 |              0.06489 |    0.05503 |     0.07521 |       1    |        20 |      0       |  0       |

### Noise paired gains vs readout-shared

_Showing first 20 rows; see CSV for full table._

|   K | noise_condition   |   train_size | baseline               | model                       |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   n_pairs |   p_wilcoxon |   p_holm |
|----:|:------------------|-------------:|:-----------------------|:----------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|----------:|-------------:|---------:|
|   8 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26127 |      0.25327 |              0.03033 |    0.0108  |     0.05043 |       0.8  |        20 |      0.00639 |  0.01278 |
|   8 | exact             |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.25818 |      0.25317 |              0.01898 |   -0.00058 |     0.03892 |       0.6  |        20 |      0.12309 |  0.12309 |
|   8 | exact             |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.25574 |      0.2387  |              0.0661  |    0.0339  |     0.09893 |       0.85 |        20 |      0.00102 |  0.00203 |
|   8 | gate_nominal      |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26097 |      0.25535 |              0.02125 |    0.00441 |     0.04126 |       0.8  |        20 |      0.01923 |  0.03847 |
|   8 | gate_nominal      |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.2595  |      0.25464 |              0.01821 |   -0.00185 |     0.03845 |       0.6  |        20 |      0.17685 |  0.35371 |
|   8 | gate_nominal      |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.25648 |      0.24397 |              0.04831 |    0.02567 |     0.07193 |       0.85 |        20 |      0.00169 |  0.00338 |
|   8 | gaussian64        |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26072 |      0.25493 |              0.02191 |    0.00384 |     0.04289 |       0.75 |        20 |      0.02664 |  0.05328 |
|   8 | gaussian64        |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.25922 |      0.25348 |              0.02138 |   -0.00103 |     0.04472 |       0.65 |        20 |      0.09731 |  0.12745 |
|   8 | gaussian64        |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.25583 |      0.24266 |              0.05093 |    0.02524 |     0.08014 |       0.85 |        20 |      0.00121 |  0.00242 |
|  10 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22177 |      0.19995 |              0.09656 |    0.05991 |     0.13369 |       0.9  |        20 |      0.0001  |  0.0001  |
|  10 | exact             |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22027 |      0.1954  |              0.11076 |    0.067   |     0.15141 |       0.85 |        20 |      8e-05   |  8e-05   |
|  10 | exact             |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.21762 |      0.19084 |              0.12073 |    0.079   |     0.1637  |       0.9  |        20 |      4e-05   |  4e-05   |
|  10 | gate_nominal      |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22404 |      0.20608 |              0.07876 |    0.04654 |     0.1118  |       0.85 |        20 |      0.00021 |  0.00021 |
|  10 | gate_nominal      |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22259 |      0.20238 |              0.08912 |    0.05317 |     0.12493 |       0.85 |        20 |      0.00026 |  0.00026 |
|  10 | gate_nominal      |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22027 |      0.19912 |              0.09414 |    0.05776 |     0.13014 |       0.85 |        20 |      8e-05   |  8e-05   |
|  10 | gaussian64        |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22351 |      0.2033  |              0.08894 |    0.05504 |     0.12525 |       0.85 |        20 |      0.0001  |  0.0001  |
|  10 | gaussian64        |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.2226  |      0.19984 |              0.10036 |    0.06359 |     0.14037 |       0.85 |        20 |      8e-05   |  8e-05   |
|  10 | gaussian64        |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22032 |      0.19723 |              0.10286 |    0.05972 |     0.14401 |       0.85 |        20 |      0.00013 |  0.00013 |
|  12 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.23755 |      0.2168  |              0.0862  |    0.04637 |     0.12333 |       0.85 |        20 |      0.00059 |  0.00059 |
|  12 | exact             |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.23655 |      0.21492 |              0.0902  |    0.04924 |     0.13097 |       0.85 |        20 |      0.00048 |  0.00048 |

## Separate summary CSVs

- `journal_scaling_hamrich_summary.csv`: per-setting HamRich gains for the journal scaling run.
- `journal_scaling_hamrich_aggregate.csv`: aggregated HamRich scaling verdict by K and noise condition.
- `cross_dataset_evidence_classification.csv`: statistically strong vs directional vs negative-control dataset evidence.

## Figure list

- `noise_sensitivity.png`: gate-level effective noise vs Gaussian and exact settings.

## Claim boundary

The supported manuscript claim is a Hamiltonian-level equivariant quantum feature-map mechanism with explicit measurement resources. This package does not make a hardware-independent quantum-advantage claim.

## Paper insertion points

- `txt/5_Experimental-Setup.tex`: add the gate-level effective noise model and measurement grouping after the finite-shot paragraph.
- `txt/6_Evaluation.tex`: add the scaling/resource/noise tables after the current scaling and shot-budget subsections.
- `txt/7_Discussion.tex`: use the Hamiltonian-level quantum feature-map mechanism wording already patched in this release.

## Acceptance notes

- Journal scaling 20-seed profile uses K=8, K=10, and K=12 with 20 paired seeds each.
- Fixed random parameters are reported separately from trainable readout parameters.
