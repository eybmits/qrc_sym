# Stronger ESN low-data stress test

Lorenz-96 K=6, exact features, 20 seeds, train sizes 10-100. This stress test adds larger non-symmetric ESNs with 500 and 1000 recurrent states.

## Key table

|   train_size |   hamrich_nrmse |   esn_feature_matched_nrmse |   esn_strong_200_nrmse |   esn_strong_500_nrmse |   esn_strong_1000_nrmse | best_esn_label   | hamrich_gain_vs_best_esn   |
|-------------:|----------------:|----------------------------:|-----------------------:|-----------------------:|------------------------:|:-----------------|:---------------------------|
|           10 |           0.268 |                       0.327 |                  0.323 |                  0.289 |                   0.289 | ESN-500          | +7.2%                      |
|           20 |           0.262 |                       0.281 |                  0.286 |                  0.278 |                   0.275 | ESN-1000         | +4.5%                      |
|           30 |           0.255 |                       0.27  |                  0.266 |                  0.271 |                   0.264 | ESN-1000         | +3.5%                      |
|           40 |           0.242 |                       0.261 |                  0.27  |                  0.263 |                   0.258 | ESN-1000         | +6.2%                      |
|           50 |           0.235 |                       0.268 |                  0.279 |                  0.265 |                   0.264 | ESN-1000         | +10.9%                     |
|           60 |           0.231 |                       0.255 |                  0.269 |                  0.255 |                   0.25  | ESN-1000         | +7.7%                      |
|           70 |           0.227 |                       0.234 |                  0.198 |                  0.18  |                   0.179 | ESN-1000         | -26.8%                     |
|           80 |           0.226 |                       0.212 |                  0.184 |                  0.168 |                   0.167 | ESN-1000         | -35.0%                     |
|           90 |           0.225 |                       0.196 |                  0.169 |                  0.157 |                   0.156 | ESN-1000         | -43.6%                     |
|          100 |           0.224 |                       0.183 |                  0.148 |                  0.135 |                   0.132 | ESN-1000         | -69.5%                     |

## Verdict

- HamRich remains better than every tested non-symmetric ESN for train sizes 10-60.
- The previous feature-matched ESN result remains: HamRich beats ESN-FM for train sizes 10-70.
- Very large ESNs with 500/1000 states overtake at train=70 and above.
- Therefore the stronger claim is a symmetry-enabled ultra-low-data window, not dominance against arbitrarily large classical reservoirs.

## Files

- `lowdata_train10_100_stronger_esn_key_table.csv`
- `lowdata_train10_100_stronger_esn_ablation_summary.csv`
- `lowdata_train10_100_stronger_esn_nrmse.png`
- `lowdata_train10_100_stronger_esn_gains.png`
