# Exp. 5: Dissipative Spin-Ring Diagnostic

This is a supporting robustness experiment, not a standalone hardware or full-Lindblad claim.

Question: does the measurement-visible symmetry mechanism survive when the feature map is implemented as a reset-based dissipative spin-ring QRC rather than the main unitary gate-reservoir feature map?

Protocol:
- datasets: Advection, Lorenz-96, and Kuramoto-Sivashinsky at K=6, 8, 10, and 12
- seeds: 0..19
- train sizes: 50, 100, 200, 400; validation 160; test 320
- dephasing rates: gamma = 0, 0.03, 0.08
- noise conditions: exact, shot1024, shot4096
- spin-ring evolution: reset Bloch-state input, 6 mean-field spin-ring steps, shared cyclic X/Z fields plus cyclic XX/ZZ couplings
- observables: same 9 Pauli families per site for aligned and scrambled assignments
- comparison: aligned observable assignment vs non-cyclic scrambled assignment, built offline from the same raw feature tensor

Important boundary: this is not a full Lindblad-master-equation hardware simulation. It is a compact reset-based mean-field spin-ring feature map with Markovian dephasing factors and finite-shot-style measurement noise in the observable channel. It tests the mechanism under noisy spin-ring conditions without claiming an analog-hardware result.

Paper-facing use: this supports the symmetry-placement story by showing the same aligned-versus-scrambled measurement-visible mechanism in a second QRC implementation family. The main report uses the fixed train=400 table below for a consistent protocol; the full train/noise/gamma grid and best-train audit table are retained in the CSVs and validator.

Outputs:
- `exp5_trials.csv`
- `exp5_aligned_vs_scrambled_summary.csv`
- `exp5_dataset_summary.csv`
- `exp5_by_train_summary.csv`
- `exp5_train400_summary.csv`
- `exp5_best_train_summary.csv`
- `../publication_figures/fig-exp5-dissipative-spin-ring-validation.pdf`

Fixed train=400 paper verdict:

| dataset | train | n | scrambled NRMSE | aligned NRMSE | gain | 95% CI | robust |
|---|---:|---:|---:|---:|---:|---:|---|
| Lorenz-96 K=6 | 400 | 180 | 0.2720 | 0.2171 | +20.16% | [+20.03%, +20.29%] | yes |
| Lorenz-96 K=8 | 400 | 180 | 0.2522 | 0.2178 | +13.62% | [+13.53%, +13.70%] | yes |
| Lorenz-96 K=10 | 400 | 180 | 0.2390 | 0.1769 | +25.97% | [+25.89%, +26.05%] | yes |
| Lorenz-96 K=12 | 400 | 180 | 0.2547 | 0.1981 | +22.24% | [+22.19%, +22.29%] | yes |
| Advection K=6 | 400 | 180 | 0.0714 | 0.0444 | +37.77% | [+37.51%, +38.02%] | yes |
| Advection K=8 | 400 | 180 | 0.0743 | 0.0522 | +29.74% | [+29.48%, +30.01%] | yes |
| Advection K=10 | 400 | 180 | 0.0755 | 0.0612 | +18.94% | [+18.84%, +19.03%] | yes |
| Advection K=12 | 400 | 180 | 0.0753 | 0.0557 | +26.06% | [+25.96%, +26.16%] | yes |
| Kuramoto-Sivashinsky K=6 | 400 | 180 | 0.0203 | 0.0192 | +5.20% | [+4.93%, +5.47%] | yes |
| Kuramoto-Sivashinsky K=8 | 400 | 180 | 0.0251 | 0.0230 | +8.20% | [+8.02%, +8.38%] | yes |
| Kuramoto-Sivashinsky K=10 | 400 | 180 | 0.0229 | 0.0219 | +4.53% | [+4.37%, +4.71%] | yes |
| Kuramoto-Sivashinsky K=12 | 400 | 180 | 0.0233 | 0.0213 | +8.52% | [+8.39%, +8.64%] | yes |
