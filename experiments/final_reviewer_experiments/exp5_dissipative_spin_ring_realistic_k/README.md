# Exp. 5: Dissipative Spin-Ring Diagnostic

This is a supporting robustness experiment, not a standalone hardware or full-Lindblad claim.

Question: does the measurement-visible symmetry mechanism survive when the feature map is implemented as a reset-based dissipative spin-ring QRC rather than the main unitary gate-reservoir feature map?

Protocol:
- datasets: Lorenz96_K8, Lorenz96_K10, Lorenz96_K12, Lorenz96_K16, Advection_K8, Advection_K16, KuramotoSivashinsky_K8, KuramotoSivashinsky_K16
- seeds: 0..19
- train sizes: 50, 100, 200, 400; validation 160; test 320
- dephasing rates: gamma = 0.0, 0.03, 0.08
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
- `../publication_figures/fig-exp5-dissipative-spin-ring-realistic-k.pdf`

Fixed train=400 paper verdict:

| dataset | train | n | scrambled NRMSE | aligned NRMSE | gain | 95% CI | robust |
|---|---:|---:|---:|---:|---:|---:|---|
| Lorenz-96 K=8 | 400 | 180 | 0.2522 | 0.2178 | +13.62% | [+13.53%, +13.70%] | yes |
| Lorenz-96 K=10 | 400 | 180 | 0.2390 | 0.1769 | +25.97% | [+25.89%, +26.05%] | yes |
| Lorenz-96 K=12 | 400 | 180 | 0.2547 | 0.1981 | +22.24% | [+22.19%, +22.29%] | yes |
| Lorenz-96 K=16 | 400 | 180 | 0.2512 | 0.1839 | +26.79% | [+26.74%, +26.84%] | yes |
| Advection K=8 | 400 | 180 | 0.0743 | 0.0522 | +29.74% | [+29.48%, +30.01%] | yes |
| Advection K=16 | 400 | 180 | 0.0759 | 0.0336 | +55.74% | [+55.56%, +55.91%] | yes |
| Kuramoto-Sivashinsky K=8 | 400 | 180 | 0.0251 | 0.0230 | +8.20% | [+8.02%, +8.38%] | yes |
| Kuramoto-Sivashinsky K=16 | 400 | 180 | 0.0231 | 0.0208 | +10.00% | [+9.88%, +10.13%] | yes |
