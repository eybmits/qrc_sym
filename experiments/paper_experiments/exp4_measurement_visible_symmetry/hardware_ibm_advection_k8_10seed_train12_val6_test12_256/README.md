# Exp. 4 IBM Hardware 10-Seed Validation

This directory aggregates the fixed-budget IBM Advection K=8 hardware validation.

## Protocol

- Dataset: `Advection_K8`.
- Seeds: `0..9`.
- Split per seed: train `12`, validation `6`, test `12`.
- Shots per circuit: `256`.
- Measurement groups: `11`.
- Circuits per seed: `330`.
- Main comparison: aligned observable assignment vs the per-seed mean over five fixed non-cyclic scrambled assignments.
- Statistical unit: seed-level gain, not individual scrambles.

## Seed-level result

| Metric | Value |
|---|---:|
| aligned mean NRMSE | 0.056929 |
| scrambled mean NRMSE | 0.084397 |
| relative gain | +31.81% |
| 95% bootstrap CI | [+22.06%, +41.92%] |
| positive seeds | 10/10 |
| Wilcoxon p | 0.001953 |
| q value | 0.001953 |
| robust positive | True |

## Files

- `hardware_seed_level_paired.csv`: one aligned-vs-scrambled paired result per seed.
- `hardware_seed_result_summary.csv`: per-seed hardware summary rows.
- `hardware_seed_provenance_summary.csv`: backend, transpilation, layout, and calibration provenance per seed.
- `hardware_10seed_summary.csv`: seed-level aggregate statistics.
- `hardware_10seed_qpu_budget.csv`: estimated QPU-minute accounting.
