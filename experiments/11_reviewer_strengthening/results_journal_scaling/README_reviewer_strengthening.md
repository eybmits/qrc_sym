# Reviewer-strengthening SymQRC experiments

Profile: `journal_scaling`. Runtime: 205.7 seconds.

## Verdict tables

### Scaling paired gains vs readout-shared

_Showing first 20 rows; see CSV for full table._

|   K | noise_condition   |   train_size | baseline               | model                       |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   n_pairs |   p_wilcoxon |   p_holm |
|----:|:------------------|-------------:|:-----------------------|:----------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|----------:|-------------:|---------:|
|   8 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26148 |      0.25386 |              0.02928 |    0.00786 |     0.05425 |        0.8 |        10 |      0.03711 |  0.07422 |
|   8 | exact             |          100 | readout_shared_sym_qrc | local_untied_qrc            |         0.26148 |      0.26132 |              0.00056 |   -0.00639 |     0.01237 |        0.1 |        10 |      0.08398 |  0.08398 |
|   8 | exact             |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.2598  |      0.25408 |              0.0216  |   -0.00495 |     0.04617 |        0.6 |        10 |      0.19336 |  0.38672 |
|   8 | exact             |          200 | readout_shared_sym_qrc | local_untied_qrc            |         0.2598  |      0.26015 |             -0.00143 |   -0.00705 |     0.00543 |        0.4 |        10 |      0.49219 |  0.49219 |
|   8 | exact             |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.25712 |      0.24188 |              0.05873 |    0.01754 |     0.10915 |        0.8 |        10 |      0.03711 |  0.07422 |
|   8 | exact             |          400 | readout_shared_sym_qrc | local_untied_qrc            |         0.25712 |      0.25753 |             -0.0017  |   -0.00563 |     0.00348 |        0.4 |        10 |      0.49219 |  0.49219 |
|   8 | gate_nominal      |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26116 |      0.25578 |              0.02064 |    0.00556 |     0.03878 |        0.8 |        10 |      0.04883 |  0.09766 |
|   8 | gate_nominal      |          100 | readout_shared_sym_qrc | local_untied_qrc            |         0.26116 |      0.26132 |             -0.00062 |   -0.00611 |     0.00826 |        0.1 |        10 |      0.08398 |  0.09766 |
|   8 | gate_nominal      |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26062 |      0.25436 |              0.02399 |    0.00327 |     0.04868 |        0.7 |        10 |      0.10547 |  0.21094 |
|   8 | gate_nominal      |          200 | readout_shared_sym_qrc | local_untied_qrc            |         0.26062 |      0.26012 |              0.0019  |   -0.00592 |     0.01282 |        0.4 |        10 |      0.69531 |  0.69531 |
|   8 | gate_nominal      |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.2578  |      0.24609 |              0.04487 |    0.01029 |     0.08161 |        0.8 |        10 |      0.04883 |  0.09766 |
|   8 | gate_nominal      |          400 | readout_shared_sym_qrc | local_untied_qrc            |         0.2578  |      0.25774 |              8e-05   |   -0.00468 |     0.00439 |        0.5 |        10 |      0.92188 |  0.92188 |
|   8 | gaussian64        |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26164 |      0.25531 |              0.02425 |    0.00472 |     0.04552 |        0.7 |        10 |      0.13086 |  0.26172 |
|   8 | gaussian64        |          100 | readout_shared_sym_qrc | local_untied_qrc            |         0.26164 |      0.26124 |              0.00143 |   -0.00659 |     0.01422 |        0.2 |        10 |      0.43164 |  0.43164 |
|   8 | gaussian64        |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26015 |      0.2536  |              0.02471 |   -0.00518 |     0.05368 |        0.7 |        10 |      0.16016 |  0.32031 |
|   8 | gaussian64        |          200 | readout_shared_sym_qrc | local_untied_qrc            |         0.26015 |      0.2606  |             -0.00184 |   -0.00773 |     0.0049  |        0.4 |        10 |      0.49219 |  0.49219 |
|   8 | gaussian64        |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.25722 |      0.24472 |              0.04793 |    0.00773 |     0.09076 |        0.8 |        10 |      0.03711 |  0.07422 |
|   8 | gaussian64        |          400 | readout_shared_sym_qrc | local_untied_qrc            |         0.25722 |      0.25826 |             -0.00419 |   -0.00845 |     0.00061 |        0.4 |        10 |      0.23242 |  0.23242 |
|  10 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22219 |      0.20207 |              0.08825 |    0.03373 |     0.14941 |        0.9 |        10 |      0.01367 |  0.01367 |
|  10 | exact             |          100 | readout_shared_sym_qrc | local_untied_qrc            |         0.22219 |      0.2372  |             -0.06916 |   -0.09598 |    -0.05059 |        0   |        10 |      0.00195 |  0.00391 |

### Scaling paired gains vs local-untied

_Showing first 20 rows; see CSV for full table._

|   K | noise_condition   |   train_size | baseline         | model                       |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   n_pairs |   p_wilcoxon |   p_holm |
|----:|:------------------|-------------:|:-----------------|:----------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|----------:|-------------:|---------:|
|   8 | exact             |          100 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.26132 |      0.25386 |              0.02824 |    0.00032 |     0.05774 |        0.9 |        10 |      0.04883 |  0.09766 |
|   8 | exact             |          100 | local_untied_qrc | readout_shared_sym_qrc      |         0.26132 |      0.26148 |             -0.00087 |   -0.01324 |     0.00634 |        0.9 |        10 |      0.08398 |  0.09766 |
|   8 | exact             |          200 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.26015 |      0.25408 |              0.02288 |   -0.00351 |     0.04796 |        0.8 |        10 |      0.08398 |  0.16797 |
|   8 | exact             |          200 | local_untied_qrc | readout_shared_sym_qrc      |         0.26015 |      0.2598  |              0.00133 |   -0.00558 |     0.00696 |        0.6 |        10 |      0.49219 |  0.49219 |
|   8 | exact             |          400 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.25753 |      0.24188 |              0.06032 |    0.01992 |     0.11065 |        0.9 |        10 |      0.01953 |  0.03906 |
|   8 | exact             |          400 | local_untied_qrc | readout_shared_sym_qrc      |         0.25753 |      0.25712 |              0.00165 |   -0.00355 |     0.00556 |        0.6 |        10 |      0.49219 |  0.49219 |
|   8 | gate_nominal      |          100 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.26132 |      0.25578 |              0.02094 |   -9e-05   |     0.04287 |        0.9 |        10 |      0.04883 |  0.09766 |
|   8 | gate_nominal      |          100 | local_untied_qrc | readout_shared_sym_qrc      |         0.26132 |      0.26116 |              0.00046 |   -0.00869 |     0.00607 |        0.9 |        10 |      0.08398 |  0.09766 |
|   8 | gate_nominal      |          200 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.26012 |      0.25436 |              0.0217  |   -0.00482 |     0.05096 |        0.8 |        10 |      0.10547 |  0.21094 |
|   8 | gate_nominal      |          200 | local_untied_qrc | readout_shared_sym_qrc      |         0.26012 |      0.26062 |             -0.00213 |   -0.0134  |     0.00584 |        0.6 |        10 |      0.69531 |  0.69531 |
|   8 | gate_nominal      |          400 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.25774 |      0.24609 |              0.04479 |    0.01038 |     0.08189 |        0.8 |        10 |      0.04883 |  0.09766 |
|   8 | gate_nominal      |          400 | local_untied_qrc | readout_shared_sym_qrc      |         0.25774 |      0.2578  |             -0.00014 |   -0.00449 |     0.00463 |        0.5 |        10 |      0.92188 |  0.92188 |
|   8 | gaussian64        |          100 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.26124 |      0.25531 |              0.02241 |   -0.0038  |     0.0482  |        0.8 |        10 |      0.06445 |  0.12891 |
|   8 | gaussian64        |          100 | local_untied_qrc | readout_shared_sym_qrc      |         0.26124 |      0.26164 |             -0.00174 |   -0.01507 |     0.00653 |        0.8 |        10 |      0.43164 |  0.43164 |
|   8 | gaussian64        |          200 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.2606  |      0.2536  |              0.0263  |   -0.00487 |     0.05802 |        0.8 |        10 |      0.08398 |  0.16797 |
|   8 | gaussian64        |          200 | local_untied_qrc | readout_shared_sym_qrc      |         0.2606  |      0.26015 |              0.00173 |   -0.00508 |     0.00761 |        0.6 |        10 |      0.49219 |  0.49219 |
|   8 | gaussian64        |          400 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.25826 |      0.24472 |              0.05197 |    0.01304 |     0.09475 |        0.8 |        10 |      0.03711 |  0.07422 |
|   8 | gaussian64        |          400 | local_untied_qrc | readout_shared_sym_qrc      |         0.25826 |      0.25722 |              0.00412 |   -0.00065 |     0.00837 |        0.6 |        10 |      0.23242 |  0.23242 |
|  10 | exact             |          100 | local_untied_qrc | ham_cyclic_rich_context_qrc |         0.2372  |      0.20207 |              0.14811 |    0.10784 |     0.19895 |        1   |        10 |      0.00195 |  0.00391 |
|  10 | exact             |          100 | local_untied_qrc | readout_shared_sym_qrc      |         0.2372  |      0.22219 |              0.06363 |    0.04802 |     0.08566 |        1   |        10 |      0.00195 |  0.00391 |

### Noise paired gains vs readout-shared

_Showing first 20 rows; see CSV for full table._

|   K | noise_condition   |   train_size | baseline               | model                       |   mean_baseline |   mean_model |   mean_relative_gain |   ci95_low |   ci95_high |   win_rate |   n_pairs |   p_wilcoxon |   p_holm |
|----:|:------------------|-------------:|:-----------------------|:----------------------------|----------------:|-------------:|---------------------:|-----------:|------------:|-----------:|----------:|-------------:|---------:|
|   8 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26148 |      0.25386 |              0.02928 |    0.00786 |     0.05425 |       0.8  |        10 |      0.03711 |  0.07422 |
|   8 | exact             |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.2598  |      0.25408 |              0.0216  |   -0.00495 |     0.04617 |       0.6  |        10 |      0.19336 |  0.38672 |
|   8 | exact             |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.25712 |      0.24188 |              0.05873 |    0.01754 |     0.10915 |       0.8  |        10 |      0.03711 |  0.07422 |
|   8 | gate_nominal      |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26116 |      0.25578 |              0.02064 |    0.00556 |     0.03878 |       0.8  |        10 |      0.04883 |  0.09766 |
|   8 | gate_nominal      |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26062 |      0.25436 |              0.02399 |    0.00327 |     0.04868 |       0.7  |        10 |      0.10547 |  0.21094 |
|   8 | gate_nominal      |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.2578  |      0.24609 |              0.04487 |    0.01029 |     0.08161 |       0.8  |        10 |      0.04883 |  0.09766 |
|   8 | gaussian64        |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26164 |      0.25531 |              0.02425 |    0.00472 |     0.04552 |       0.7  |        10 |      0.13086 |  0.26172 |
|   8 | gaussian64        |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.26015 |      0.2536  |              0.02471 |   -0.00518 |     0.05368 |       0.7  |        10 |      0.16016 |  0.32031 |
|   8 | gaussian64        |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.25722 |      0.24472 |              0.04793 |    0.00773 |     0.09076 |       0.8  |        10 |      0.03711 |  0.07422 |
|  10 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22219 |      0.20207 |              0.08825 |    0.03373 |     0.14941 |       0.9  |        10 |      0.01367 |  0.01367 |
|  10 | exact             |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22099 |      0.19889 |              0.09749 |    0.03176 |     0.16478 |       0.8  |        10 |      0.01367 |  0.01367 |
|  10 | exact             |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.21856 |      0.19435 |              0.10816 |    0.04125 |     0.17955 |       0.9  |        10 |      0.00977 |  0.00977 |
|  10 | gate_nominal      |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22456 |      0.20756 |              0.07396 |    0.0226  |     0.12821 |       0.8  |        10 |      0.02734 |  0.02734 |
|  10 | gate_nominal      |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22328 |      0.20469 |              0.08137 |    0.02543 |     0.13823 |       0.8  |        10 |      0.02734 |  0.02734 |
|  10 | gate_nominal      |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.2212  |      0.20179 |              0.08552 |    0.02844 |     0.14945 |       0.8  |        10 |      0.01367 |  0.01367 |
|  10 | gaussian64        |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22408 |      0.20531 |              0.08194 |    0.02631 |     0.13589 |       0.8  |        10 |      0.01953 |  0.01953 |
|  10 | gaussian64        |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22308 |      0.20259 |              0.08975 |    0.02652 |     0.15513 |       0.8  |        10 |      0.01367 |  0.01367 |
|  10 | gaussian64        |          400 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.22121 |      0.20094 |              0.08951 |    0.02719 |     0.15347 |       0.8  |        10 |      0.01953 |  0.01953 |
|  12 | exact             |          100 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.23736 |      0.20701 |              0.1263  |    0.01255 |     0.2342  |       0.75 |         4 |      0.25    |  0.25    |
|  12 | exact             |          200 | readout_shared_sym_qrc | ham_cyclic_rich_context_qrc |         0.23542 |      0.20533 |              0.1262  |    0.00934 |     0.26017 |       0.75 |         4 |      0.25    |  0.25    |

## Separate summary CSVs

- `journal_scaling_hamrich_summary.csv`: per-setting HamRich gains for the journal scaling run.
- `journal_scaling_hamrich_aggregate.csv`: aggregated HamRich scaling verdict by K and noise condition.
- `cross_dataset_evidence_classification.csv`: statistically strong vs directional vs negative-control dataset evidence.

## Figure list

- `noise_sensitivity.png`: gate-level effective noise vs Gaussian and exact settings.

## Paper insertion points

- `txt/5_Experimental-Setup.tex`: add the gate-level effective noise model and measurement grouping after the finite-shot paragraph.
- `txt/6_Evaluation.tex`: add the scaling/resource/noise tables after the current scaling and shot-budget subsections.
- `txt/7_Discussion.tex`: use the Hamiltonian-level quantum feature-map mechanism wording already patched in this release.

## Acceptance notes

- Journal scaling profile uses K=8 with 10 seeds, K=10 with 10 seeds, and K=12 with 4 seeds as a larger-K directional diagnostic.
- Fixed random parameters are reported separately from trainable readout parameters.
