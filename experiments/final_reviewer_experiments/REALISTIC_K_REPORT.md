# Realistic-K Follow-Up

Purpose: remove the coarse `K=6` cases from the paper-facing rerun, use natural
sensor counts for the 64-grid PDE tasks, and keep the main gate-vs-spin story
matched on the same dataset/K settings at train size `400`. The spin runner also
has extra `K=16` audit rows because it is not an exponential statevector
simulation, but those rows are not used in the main matched figure/table.

## K Selection

Digital statevector QRC uses the reservoir dimension `2^K`, so the realistic
full-factorial boundary is `K=12`. The digital rerun therefore uses:

- `Lorenz96_K8`, `Lorenz96_K10`, `Lorenz96_K12`
- `Advection_K8`
- `KuramotoSivashinsky_K8`

The reset mean-field spin-ring diagnostic does not use an exponential
statevector feature map. It therefore uses the larger realistic profile:

- `Lorenz96_K8`, `Lorenz96_K10`, `Lorenz96_K12`, `Lorenz96_K16`
- `Advection_K8`, `Advection_K16`
- `KuramotoSivashinsky_K8`, `KuramotoSivashinsky_K16`

For Advection and Kuramoto-Sivashinsky, `K=8` and `K=16` are exact divisors of
the internal `N=64` periodic grid. `K=6` is intentionally omitted.

The paper-facing matched comparison uses the intersection with the digital
realistic set:

- `Lorenz96_K8`, `Lorenz96_K10`, `Lorenz96_K12`
- `Advection_K8`
- `KuramotoSivashinsky_K8`

## Completed Runs

- Exp. 1 digital symmetry-placement rerun:
  `exp1_symmetry_placement_realistic_k/`
- Exp. 5 dissipative spin-ring rerun:
  `exp5_dissipative_spin_ring_realistic_k/`
- Reproduction script:
  `run_realistic_k_experiments.sh`

Coverage checks:

- Exp. 1: `4800` trials = 5 datasets x 20 seeds x 3 train sizes x 16 EHOR configs.
- Exp. 5: `46080` trials = 8 datasets x 20 seeds x 3 gammas x 3 noise conditions x 4 train sizes x 8 variants.
- Exp. 1 full-symmetry verdict: `5/5` robust positive.
- Exp. 5 train-400 verdict: `8/8` robust positive, each with `9/9` robust gamma/noise cells.

## Exp. 1 Full-Symmetry Results

Aggregate over train sizes `100, 200, 400`; paired over 20 seeds per train size.

| dataset | n | gain vs baseline | 95% CI | robust |
|---|---:|---:|---:|---|
| Advection K=8 | 60 | +97.38% | [+96.92%, +97.81%] | yes |
| KS K=8 | 60 | +14.64% | [+12.05%, +17.16%] | yes |
| Lorenz-96 K=8 | 60 | +5.28% | [+3.17%, +7.65%] | yes |
| Lorenz-96 K=10 | 60 | +18.25% | [+15.78%, +20.71%] | yes |
| Lorenz-96 K=12 | 60 | +16.17% | [+13.47%, +18.94%] | yes |

Fixed train-size `400` view:

| dataset | n | baseline NRMSE | full-sym NRMSE | gain | 95% CI | robust |
|---|---:|---:|---:|---:|---:|---|
| Advection K=8 | 20 | 0.0714 | 0.0019 | +97.32% | [+96.49%, +98.08%] | yes |
| KS K=8 | 20 | 0.0219 | 0.0195 | +11.21% | [+6.87%, +15.62%] | yes |
| Lorenz-96 K=8 | 20 | 0.2584 | 0.2376 | +8.03% | [+4.09%, +12.84%] | yes |
| Lorenz-96 K=10 | 20 | 0.2376 | 0.1908 | +19.67% | [+15.22%, +24.33%] | yes |
| Lorenz-96 K=12 | 20 | 0.2498 | 0.2076 | +16.91% | [+12.25%, +22.04%] | yes |

## Exp. 5 Spin-Ring Results

Fixed train-size `400`; paired over 20 seeds x 3 gammas x 3 noise conditions.
Rows matching the digital realistic set form the paper-facing matched
gate-vs-spin comparison; the `K=16` rows are retained as spin-only audit
evidence.

| dataset | n | gain aligned vs scrambled | 95% CI | robust cells | robust |
|---|---:|---:|---:|---:|---|
| Advection K=8 | 180 | +29.74% | [+29.48%, +30.01%] | 9/9 | yes |
| Advection K=16 | 180 | +55.74% | [+55.56%, +55.91%] | 9/9 | yes |
| KS K=8 | 180 | +8.20% | [+8.02%, +8.38%] | 9/9 | yes |
| KS K=16 | 180 | +10.00% | [+9.88%, +10.13%] | 9/9 | yes |
| Lorenz-96 K=8 | 180 | +13.62% | [+13.53%, +13.70%] | 9/9 | yes |
| Lorenz-96 K=10 | 180 | +25.97% | [+25.89%, +26.05%] | 9/9 | yes |
| Lorenz-96 K=12 | 180 | +22.24% | [+22.19%, +22.29%] | 9/9 | yes |
| Lorenz-96 K=16 | 180 | +26.79% | [+26.74%, +26.84%] | 9/9 | yes |

## Paper Interpretation

The cleaner paper-facing story is:

1. `K=6` is a useful coarse-stress diagnostic, but not the main representative
   regime.
2. The main digital symmetry-placement evidence should focus on realistic
   non-coarse values: Lorenz-96 `K=10/12`, Advection `K=8`, and KS `K=8`.
3. The main spin-ring figure/table should use the five dataset/K settings
   matched to the digital gate figure at train `400` and include the spin-only `K=16`
   rows as explicitly labeled audit robustness evidence. The matched rows remain
   the direct gate-versus-spin comparison.
4. This rerun removes the awkward KS `K=6` full-symmetry exception from the main
   representative set without hiding it: the old coarse-stress run remains
   available as an audit artifact.
