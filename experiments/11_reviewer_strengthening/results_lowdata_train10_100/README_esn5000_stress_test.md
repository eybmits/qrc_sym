# ESN-5000 low-data stress test

This table combines the previous feature-matched/ESN-200/ESN-500/ESN-1000 sweep with the new ESN-2000 and ESN-5000 stress sweep. All rows use Lorenz-96 K=6, exact features, 20 seeds, and the train sizes 10-100.

HamRich is better than the best ESN up to 5000 states for train sizes: [10, 20, 30, 40, 50, 60]. The best ESN is better for train sizes: [70, 80, 90, 100].

## Key Table

|   train_size |   hamrich_nrmse |   esn_feature_matched_nrmse |   esn_strong_200_nrmse |   esn_strong_500_nrmse |   esn_strong_1000_nrmse |   esn_strong_2000_nrmse |   esn_strong_5000_nrmse | best_esn_label   |   best_esn_nrmse |   hamrich_gain_vs_best_esn | hamrich_better_than_best_esn   |
|-------------:|----------------:|----------------------------:|-----------------------:|-----------------------:|------------------------:|------------------------:|------------------------:|:-----------------|-----------------:|---------------------------:|:-------------------------------|
|           10 |        0.267901 |                    0.327054 |               0.322933 |               0.288818 |                0.289340 |                0.294506 |                0.312868 | ESN-500          |         0.288818 |                   0.072426 | True                           |
|           20 |        0.262110 |                    0.280888 |               0.286118 |               0.278232 |                0.274534 |                0.274817 |                0.289840 | ESN-1000         |         0.274534 |                   0.045257 | True                           |
|           30 |        0.254950 |                    0.269764 |               0.266237 |               0.271187 |                0.264196 |                0.262531 |                0.275298 | ESN-2000         |         0.262531 |                   0.028879 | True                           |
|           40 |        0.242335 |                    0.260672 |               0.270241 |               0.262764 |                0.258231 |                0.262963 |                0.289420 | ESN-1000         |         0.258231 |                   0.061560 | True                           |
|           50 |        0.235379 |                    0.268201 |               0.278531 |               0.265432 |                0.264116 |                0.272030 |                0.297359 | ESN-1000         |         0.264116 |                   0.108807 | True                           |
|           60 |        0.231223 |                    0.255139 |               0.268673 |               0.255141 |                0.250487 |                0.247336 |                0.244343 | ESN-5000         |         0.244343 |                   0.053694 | True                           |
|           70 |        0.226927 |                    0.233851 |               0.197646 |               0.180197 |                0.179006 |                0.176812 |                0.175669 | ESN-5000         |         0.175669 |                  -0.291789 | False                          |
|           80 |        0.225785 |                    0.211929 |               0.183797 |               0.168307 |                0.167270 |                0.165490 |                0.163935 | ESN-5000         |         0.163935 |                  -0.377283 | False                          |
|           90 |        0.224511 |                    0.195503 |               0.169147 |               0.157337 |                0.156367 |                0.153429 |                0.153345 | ESN-5000         |         0.153345 |                  -0.464091 | False                          |
|          100 |        0.224177 |                    0.183195 |               0.148303 |               0.134710 |                0.132287 |                0.129159 |                0.129649 | ESN-2000         |         0.129159 |                  -0.735661 | False                          |

## Files

- `lowdata_train10_100_esn5000_key_table.csv`
- `lowdata_train10_100_esn5000_ablation_summary.csv`
- `lowdata_train10_100_esn5000_combined_trials.csv`
- `lowdata_train10_100_esn5000_nrmse.png`
- `lowdata_train10_100_esn5000_gains.png`
