# Lorenz-96 low-data train-size ablation

Sweep: K=6, exact features, 20 paired seeds, train sizes 10 to 100 in steps of 10. Positive gains mean lower NRMSE.

## Key table

|   train_size |   normal_qrc_nrmse |   hamrich_nrmse |   esn_feature_matched_nrmse |   esn_strong_200_nrmse | best_model_label   | hamrich_gain_vs_normal_qrc   | hamrich_gain_vs_feature_matched_esn   |
|-------------:|-------------------:|----------------:|----------------------------:|-----------------------:|:-------------------|:-----------------------------|:--------------------------------------|
|           10 |              0.337 |           0.268 |                       0.327 |                  0.323 | HamRich            | +20.60%                      | +18.09%                               |
|           20 |              0.298 |           0.262 |                       0.281 |                  0.286 | HamRich            | +11.97%                      | +6.69%                                |
|           30 |              0.297 |           0.255 |                       0.27  |                  0.266 | HamRich            | +14.16%                      | +5.49%                                |
|           40 |              0.294 |           0.242 |                       0.261 |                  0.27  | HamRich            | +17.66%                      | +7.03%                                |
|           50 |              0.293 |           0.235 |                       0.268 |                  0.279 | HamRich            | +19.78%                      | +12.24%                               |
|           60 |              0.29  |           0.231 |                       0.255 |                  0.269 | HamRich            | +20.17%                      | +9.37%                                |
|           70 |              0.289 |           0.227 |                       0.234 |                  0.198 | ESN strong-200     | +21.44%                      | +2.96%                                |
|           80 |              0.287 |           0.226 |                       0.212 |                  0.184 | ESN strong-200     | +21.43%                      | -6.54%                                |
|           90 |              0.287 |           0.225 |                       0.196 |                  0.169 | ESN strong-200     | +21.65%                      | -14.84%                               |
|          100 |              0.286 |           0.224 |                       0.183 |                  0.148 | ESN strong-200     | +21.66%                      | -22.37%                               |

## Verdict

- HamRich beats the normal local QRC at every training size from 10 to 100.
- HamRich also beats the feature-matched ESN from train=10 through train=70.
- The feature-matched ESN overtakes HamRich at train=80 and above.
- The larger strong-200 ESN overtakes HamRich from train=70 onward, but is not feature/readout-parameter matched.

## Files

- `lowdata_train10_100_ablation_summary.csv`
- `lowdata_train10_100_key_table.csv`
- `lowdata_train10_100_ablation_nrmse.png`
- `lowdata_train10_100_gains.png`
