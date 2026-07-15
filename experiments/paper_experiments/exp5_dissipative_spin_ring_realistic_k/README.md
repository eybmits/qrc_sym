# Exp. 5

Dissipative spin-ring support experiment.

## Scope

- datasets: Lorenz96_K8, Lorenz96_K10, Lorenz96_K12, Advection_K8, Advection_K10, Advection_K12, KuramotoSivashinsky_K8, KuramotoSivashinsky_K10, KuramotoSivashinsky_K12, Lorenz96_K16, Advection_K16, KuramotoSivashinsky_K16
- seeds: 0..99
- train sizes: 50, 100, 200, 400; validation 160; test 320
- dephasing rates: gamma = 0.0, 0.03, 0.08
- noise conditions: exact, shot1024, shot4096
- spin-ring evolution: reset Bloch-state input, 6 mean-field spin-ring steps, shared cyclic X/Z fields plus cyclic XX/ZZ couplings
- observables: same 9 Pauli families per site for aligned and scrambled assignments
- comparison: aligned observable assignment vs non-cyclic scrambled assignment, built offline from the same raw feature tensor

## Outputs

- `exp5_trials.csv` is the large regenerable trial table. It is intentionally
  excluded from the repository and is recreated by
  `run_exp5_dissipative_spin_ring_validation.py`.
- `exp5_aligned_vs_scrambled_summary.csv`
- `exp5_dataset_summary.csv`
- `exp5_by_train_summary.csv`
- `exp5_train400_summary.csv`
- `exp5_best_train_summary.csv`

## Train 400 Summary

| dataset | train | n | scrambled NRMSE | aligned NRMSE | gain | 95% CI | robust |
|---|---:|---:|---:|---:|---:|---:|---|
| Lorenz-96 K=8 | 400 | 900 | 0.2518 | 0.2179 | +13.46% | [+13.43%, +13.50%] | yes |
| Lorenz-96 K=10 | 400 | 900 | 0.2387 | 0.1769 | +25.87% | [+25.84%, +25.91%] | yes |
| Lorenz-96 K=12 | 400 | 900 | 0.2546 | 0.1982 | +22.16% | [+22.13%, +22.19%] | yes |
| Advection K=8 | 400 | 900 | 0.0744 | 0.0520 | +30.03% | [+29.91%, +30.15%] | yes |
| Advection K=10 | 400 | 900 | 0.0753 | 0.0611 | +18.83% | [+18.78%, +18.89%] | yes |
| Advection K=12 | 400 | 900 | 0.0753 | 0.0556 | +26.09% | [+26.04%, +26.14%] | yes |
| Kuramoto-Sivashinsky K=8 | 400 | 900 | 0.0251 | 0.0230 | +8.06% | [+7.98%, +8.14%] | yes |
| Kuramoto-Sivashinsky K=10 | 400 | 900 | 0.0229 | 0.0219 | +4.43% | [+4.36%, +4.50%] | yes |
| Kuramoto-Sivashinsky K=12 | 400 | 900 | 0.0233 | 0.0213 | +8.46% | [+8.40%, +8.51%] | yes |
| Lorenz-96 K=16 | 400 | 900 | 0.2513 | 0.1840 | +26.80% | [+26.77%, +26.82%] | yes |
| Advection K=16 | 400 | 900 | 0.0759 | 0.0336 | +55.77% | [+55.69%, +55.84%] | yes |
| Kuramoto-Sivashinsky K=16 | 400 | 900 | 0.0230 | 0.0208 | +9.82% | [+9.77%, +9.87%] | yes |
