# Cross-dataset 20-seed reviewer-strengthening results

All listed datasets use 20 paired reservoir seeds, train sizes `100,200,400`, and noise conditions `exact`, `gaussian64`, and `gate_nominal`.

## Verdict

| evidence        | dataset_key                | dataset                   |   K |   seeds |   settings |   mean_gain |   min_gain |   max_gain |   positive_settings |   settings_ci_positive |   mean_win_rate |   mean_baseline_nrmse |   mean_model_nrmse |
|:----------------|:---------------------------|:--------------------------|----:|--------:|-----------:|------------:|-----------:|-----------:|--------------------:|-----------------------:|----------------:|----------------------:|-------------------:|
| control_warning | MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 |      20 |          9 |     0.04484 |   -0.0114  |    0.15705 |                   5 |                      3 |         0.57778 |               0.13703 |            0.13093 |
| negativ/control | Burgers_K6                 | Burgers                   |   6 |      20 |          9 |    -0.10858 |   -0.31452 |    0.00554 |                   1 |                      0 |         0.48333 |               0.00303 |            0.003   |
| stark           | Advection_K6               | Advection                 |   6 |      20 |          9 |     0.41096 |    0.23773 |    0.6867  |                   9 |                      9 |         1       |               0.04697 |            0.02822 |
| stark           | CoupledMapLattice_K6       | Coupled Map Lattice       |   6 |      20 |          9 |     0.17033 |    0.1416  |    0.21521 |                   9 |                      9 |         0.86667 |               1.58149 |            1.29913 |
| stark           | KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 |      20 |          9 |     0.02778 |    0.00956 |    0.05085 |                   9 |                      7 |         0.67222 |               0.02137 |            0.02077 |
| stark           | Lorenz96_K6                | Lorenz-96                 |   6 |      20 |          9 |     0.12873 |    0.10367 |    0.16304 |                   9 |                      9 |         0.93333 |               0.26644 |            0.23187 |
| stark           | Lorenz96_K8                | Lorenz-96                 |   8 |      20 |          9 |     0.03304 |    0.01821 |    0.0661  |                   9 |                      6 |         0.75    |               0.25866 |            0.25002 |

## Mean gain by noise condition

| dataset_key                | dataset                   |   K | noise_condition   |   n_settings |   seeds |   mean_gain |   min_gain |   max_gain |   mean_win_rate |   settings_ci_positive |   positive_settings |
|:---------------------------|:--------------------------|----:|:------------------|-------------:|--------:|------------:|-----------:|-----------:|----------------:|-----------------------:|--------------------:|
| Advection_K6               | Advection                 |   6 | exact             |            3 |      20 |     0.68514 |    0.68412 |    0.6867  |         1       |                      3 |                   3 |
| Advection_K6               | Advection                 |   6 | gate_nominal      |            3 |      20 |     0.24628 |    0.23773 |    0.25317 |         1       |                      3 |                   3 |
| Advection_K6               | Advection                 |   6 | gaussian64        |            3 |      20 |     0.30146 |    0.2941  |    0.307   |         1       |                      3 |                   3 |
| Burgers_K6                 | Burgers                   |   6 | exact             |            3 |      20 |    -0.11551 |   -0.31452 |    0.00554 |         0.46667 |                      0 |                   1 |
| Burgers_K6                 | Burgers                   |   6 | gate_nominal      |            3 |      20 |    -0.10597 |   -0.23286 |   -0.02646 |         0.51667 |                      0 |                   0 |
| Burgers_K6                 | Burgers                   |   6 | gaussian64        |            3 |      20 |    -0.10426 |   -0.21131 |   -0.00454 |         0.46667 |                      0 |                   0 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 | exact             |            3 |      20 |     0.20911 |    0.20361 |    0.21521 |         0.9     |                      3 |                   3 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 | gate_nominal      |            3 |      20 |     0.14459 |    0.1416  |    0.14891 |         0.85    |                      3 |                   3 |
| CoupledMapLattice_K6       | Coupled Map Lattice       |   6 | gaussian64        |            3 |      20 |     0.15727 |    0.15476 |    0.16126 |         0.85    |                      3 |                   3 |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 | exact             |            3 |      20 |     0.03223 |    0.01349 |    0.05085 |         0.7     |                      2 |                   3 |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 | gate_nominal      |            3 |      20 |     0.02498 |    0.01711 |    0.03252 |         0.66667 |                      3 |                   3 |
| KuramotoSivashinsky_K8     | Kuramoto-Sivashinsky      |   8 | gaussian64        |            3 |      20 |     0.02612 |    0.00956 |    0.04077 |         0.65    |                      2 |                   3 |
| Lorenz96_K6                | Lorenz-96                 |   6 | exact             |            3 |      20 |     0.16082 |    0.15912 |    0.16304 |         0.93333 |                      3 |                   3 |
| Lorenz96_K6                | Lorenz-96                 |   6 | gate_nominal      |            3 |      20 |     0.10837 |    0.10367 |    0.11101 |         0.93333 |                      3 |                   3 |
| Lorenz96_K6                | Lorenz-96                 |   6 | gaussian64        |            3 |      20 |     0.117   |    0.11508 |    0.11823 |         0.93333 |                      3 |                   3 |
| Lorenz96_K8                | Lorenz-96                 |   8 | exact             |            3 |      20 |     0.03847 |    0.01898 |    0.0661  |         0.75    |                      2 |                   3 |
| Lorenz96_K8                | Lorenz-96                 |   8 | gate_nominal      |            3 |      20 |     0.02926 |    0.01821 |    0.04831 |         0.75    |                      2 |                   3 |
| Lorenz96_K8                | Lorenz-96                 |   8 | gaussian64        |            3 |      20 |     0.03141 |    0.02138 |    0.05093 |         0.75    |                      2 |                   3 |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 | exact             |            3 |      20 |     0.13962 |    0.11713 |    0.15705 |         0.93333 |                      3 |                   3 |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 | gate_nominal      |            3 |      20 |    -0.00854 |   -0.0114  |   -0.00459 |         0.4     |                      0 |                   0 |
| MackeyGlass_wrongCyclic_K8 | Mackey-Glass wrong cyclic |   8 | gaussian64        |            3 |      20 |     0.00344 |   -0.004   |    0.0097  |         0.4     |                      0 |                   2 |
