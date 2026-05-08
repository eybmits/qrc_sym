# Final reviewer-strengthening results

This file is the compact source-of-truth summary for the reviewer-strengthening
package. The current final result directory is:

`experiments/11_reviewer_strengthening/results_journal_scaling_20seeds/`

## Manuscript-level claim

The supported claim is an architecture/mechanism claim:

> Hamiltonian-level cyclic QRC improves over readout-level cyclic sharing when
> the quantum feature map is paired with expressive covariant Pauli-observable
> orbits and invariant context measurements.

This is not a hardware-independent quantum-advantage claim. The result is framed
as a structured equivariant quantum random-feature mechanism with explicit
measurement and resource accounting.

## Final 20-seed Lorenz-96 scaling result

The final scaling profile uses `K=8`, `K=10`, and `K=12`, with 20 paired
reservoir seeds for each K, train sizes `100,200,400`, and noise conditions
`exact`, `gaussian64`, and `gate_nominal`.

Mean relative gain of `ham_cyclic_rich_context_qrc` over
`readout_shared_sym_qrc`, aggregated over train sizes:

| K | exact | gaussian64 | gate_nominal | mean win rate | CI-positive settings |
|---:|---:|---:|---:|---:|---:|
| 8 | 3.85% | 3.14% | 2.93% | 75.0% | 2/3, 2/3, 2/3 |
| 10 | 10.94% | 9.74% | 8.73% | 85.0%-88.3% | 3/3, 3/3, 3/3 |
| 12 | 9.26% | 8.05% | 7.24% | 85.0% | 3/3, 3/3, 3/3 |

CSV:

- `results_journal_scaling_20seeds/journal_scaling_hamrich_aggregate.csv`
- `results_journal_scaling_20seeds/journal_scaling_hamrich_summary.csv`

## Noise interpretation

The gain remains positive under all saved noise conditions:

- `exact`: noiseless expectation values.
- `gaussian64`: Gaussian finite-shot surrogate at 64 shots.
- `gate_nominal`: gate-level effective model with depolarizing factors,
  amplitude/phase damping surrogates, readout confusion, and optional
  nearest-neighbor crosstalk.

The gate-level model weakens the effect, but does not remove it. The aggregate
gain range over K and noise is 2.9%-10.9%.

CSV/figure:

- `results_journal_scaling_20seeds/noise_trials.csv`
- `results_journal_scaling_20seeds/noise_paired_vs_shared.csv`
- `results_journal_scaling_20seeds/noise_sensitivity.png`

## Measurement grouping and resources

For the rich-context observable set, the feature dimension stays fixed at 61.
The Pauli-basis grouping and depth estimates are:

| K | feature_dim | measurement_groups | native RZZ depth | CNOT depth | 1q gates | native 2q gates | readouts |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 61 | 13 | 22 | 42 | 72 | 24 | 78 |
| 8 | 61 | 11 | 20 | 36 | 96 | 32 | 88 |
| 10 | 61 | 13 | 22 | 42 | 120 | 40 | 130 |
| 12 | 61 | 11 | 20 | 36 | 144 | 48 | 132 |

Files:

- `results_journal_scaling_20seeds/measurement_groups.json`
- `results_journal_scaling_20seeds/resource_estimates.csv`
- `results_journal_scaling_20seeds/resource_report.md`

## Cross-dataset 20-seed evidence

The upgraded cross-dataset table uses the same 20 paired seeds, train sizes
`100,200,400`, and noise conditions `exact`, `gaussian64`, and `gate_nominal`
for every listed dataset. It replaces the older mixed-seed cross-dataset table
for reviewer-facing claims.

| Evidence | Dataset | K | Seeds | Mean gain |
|---|---|---:|---:|---:|
| stark | Lorenz-96 | 6 | 20 | +12.87% |
| stark | Lorenz-96 | 8 | 20 | +3.30% |
| stark | Coupled Map Lattice | 6 | 20 | +17.03% |
| stark | Advection | 6 | 20 | +41.10% |
| negativ/control | Burgers | 6 | 20 | -10.86% |
| stark | Kuramoto-Sivashinsky | 8 | 20 | +2.78% |
| control_warning | Mackey-Glass wrong cyclic | 8 | 20 | +4.48% |

Interpretation notes:

- Burgers is no longer a positive cross-dataset support point under the longer
  20-seed/noise protocol for the `HamRich` over `readout_shared` comparison.
- Mackey-Glass is a valid wrong-symmetry control only when judged against the
  non-shared local baseline. The apparent `HamRich` gain over
  `readout_shared` is a gain over a bad shared baseline, not a symmetry-support
  result.

CSV:

- `results_cross_dataset_20seeds/cross_dataset_20seed_verdict.csv`
- `results_cross_dataset_20seeds/cross_dataset_20seed_by_noise.csv`
- `results_cross_dataset_20seeds/cross_dataset_20seed_hamrich_detail.csv`
- `results_journal_scaling_20seeds/cross_dataset_evidence_classification.csv`
  keeps the older mixed-seed table only for provenance.

## Symmetry isolation table

The final control table separates three effects:

- `readout_shared_sym_qrc` vs `local_untied_qrc`: readout-level symmetry/data
  pooling against a non-shared local baseline.
- `ham_cyclic_rich_context_qrc` vs `readout_shared_sym_qrc`: Hamiltonian-level
  and rich-observable contribution beyond readout-only sharing.
- `ham_cyclic_rich_context_qrc` vs `local_untied_qrc`: full symmetry stack
  against the non-shared local baseline.

| Dataset | K | Seeds | readout vs local | HamRich vs readout | HamRich vs local | Interpretation |
|---|---:|---:|---:|---:|---:|---|
| Lorenz-96 | 6 | 20 | +4.14% (9/9) | +12.87% (9/9) | +16.52% (9/9) | clean symmetry-stack support |
| Lorenz-96 | 8 | 20 | -0.03% (4/9) | +3.30% (9/9) | +3.28% (9/9) | clean symmetry-stack support |
| Coupled Map Lattice | 6 | 20 | +7.74% (9/9) | +17.03% (9/9) | +23.45% (9/9) | clean symmetry-stack support |
| Advection | 6 | 20 | +6.65% (4/9) | +41.10% (9/9) | +45.37% (9/9) | clean symmetry-stack support |
| Burgers | 6 | 20 | +87.25% (9/9) | -10.86% (1/9) | +86.95% (9/9) | readout symmetry helps, HamRich does not add over shared |
| Kuramoto-Sivashinsky | 8 | 20 | +10.62% (9/9) | +2.78% (9/9) | +13.23% (9/9) | clean symmetry-stack support |
| Mackey-Glass wrong cyclic | 8 | 20 | -74.98% (0/9) | +4.48% (5/9) | -65.90% (0/9) | wrong-symmetry control: local_untied wins; apparent HamRich gain is only vs bad shared baseline |

Files:

- `results_cross_dataset_20seeds/README_symmetry_isolation.md`
- `results_cross_dataset_20seeds/cross_dataset_20seed_symmetry_isolation_summary.csv`
- `results_cross_dataset_20seeds/cross_dataset_20seed_symmetry_isolation_table.csv`
- `results_cross_dataset_20seeds/cross_dataset_20seed_symmetry_isolation_long.csv`

## Cross-task Hamiltonian/Observable ladder

The final H/O ladder rerun uses the same 20 paired seeds, train sizes
`100,200,400`, and exact/Gaussian/gate-level noise conditions for every
cross-dataset task. It adds `ham_cyclic_onebody_qrc`,
`ham_cyclic_pairs_qrc`, and `global_random_rich_shared_qrc` to the final
cross-dataset trials. This tests whether the HamRich gain over readout sharing
is supported by the expected observable ladder and by a random-global control
with matched rich feature/readout count.

| Dataset | K | Seeds | Shared vs Local | Ham one-body vs Shared | Ham pairs vs Shared | HamRich vs Shared | Random-rich vs Shared | HamRich vs Local |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lorenz-96 | 6 | 20 | +4.14% (9/9) | -6.59% (0/9) | +4.70% (9/9) | +12.87% (9/9) | -4.75% (0/9) | +16.52% (9/9) |
| Lorenz-96 | 8 | 20 | -0.03% (4/9) | -0.76% (1/9) | +2.63% (9/9) | +3.30% (9/9) | -0.88% (0/9) | +3.28% (9/9) |
| Coupled Map Lattice | 6 | 20 | +7.74% (9/9) | -11.94% (0/9) | +4.42% (9/9) | +17.03% (9/9) | -15.33% (0/9) | +23.45% (9/9) |
| Advection | 6 | 20 | +6.65% (4/9) | -59.19% (0/9) | -15.31% (0/9) | +41.10% (9/9) | -44.76% (0/9) | +45.37% (9/9) |
| Burgers | 6 | 20 | +87.25% (9/9) | -2.25% (3/9) | +0.51% (7/9) | -10.86% (1/9) | -21.40% (0/9) | +86.95% (9/9) |
| Kuramoto-Sivashinsky | 8 | 20 | +10.62% (9/9) | -0.90% (2/9) | +0.26% (6/9) | +2.78% (9/9) | -2.07% (0/9) | +13.23% (9/9) |
| Mackey-Glass wrong cyclic | 8 | 20 | -74.98% (0/9) | -11.31% (0/9) | -9.50% (0/9) | +4.48% (5/9) | +14.89% (9/9) | -65.90% (0/9) |

Interpretation:

- The H/O ladder supports the mechanism on Lorenz-96, coupled map lattice,
  advection, and Kuramoto-Sivashinsky: one-body Hamiltonian features are weak,
  richer orbit measurements improve the model, and random-rich shared controls
  do not explain the HamRich gains.
- Burgers is a readout/data-pooling result, not a HamRich support point.
- Mackey-Glass remains the wrong-symmetry control: random-rich can beat the bad
  shared cyclic baseline, but the symmetry stack loses strongly against
  `local_untied_qrc`.

Files:

- `results_cross_task_ho_ablation_20seeds/README_cross_task_ho_ablation.md`
- `results_cross_task_ho_ablation_20seeds/cross_task_ho_ladder_summary.csv`
- `results_cross_task_ho_ablation_20seeds/cross_task_ho_ladder_wide.csv`
- `results_cross_task_ho_ablation_20seeds/cross_task_ho_ladder_detail.csv`
- `results_cross_task_ho_ablation_20seeds/cross_task_ho_trials.csv`

## Reproducibility commands

Smoke test:

```bash
python3 experiments/11_reviewer_strengthening/reviewer_strengthening_experiments.py \
  --profile smoke \
  --out_dir /tmp/symqrc_reviewer_smoke
```

Final 20-seed scaling profile:

```bash
python3 experiments/11_reviewer_strengthening/reviewer_strengthening_experiments.py \
  --profile journal_scaling_20seeds \
  --skip_hxo \
  --out_dir experiments/11_reviewer_strengthening/results_journal_scaling_20seeds
```

Final 20-seed cross-dataset profile:

```bash
python3 experiments/11_reviewer_strengthening/cross_dataset_20seed_experiments.py \
  --out_dir experiments/11_reviewer_strengthening/results_cross_dataset_20seeds \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_val 220 \
  --n_test 420
```

Regenerate symmetry isolation tables from the saved cross-dataset trials:

```bash
python3 experiments/11_reviewer_strengthening/symmetry_isolation_tables.py \
  --out_dir experiments/11_reviewer_strengthening/results_cross_dataset_20seeds
```

Final cross-task H/O ladder:

```bash
python3 experiments/11_reviewer_strengthening/cross_task_ho_ablation_experiments.py \
  --out_dir experiments/11_reviewer_strengthening/results_cross_task_ho_ablation_20seeds \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_val 220 \
  --n_test 420 \
  --noise_conditions exact gaussian64 gate_nominal \
  --reuse_base_trials
```

Checks:

```bash
python3 -m compileall -q experiments/11_reviewer_strengthening
python3 experiments/11_reviewer_strengthening/reviewer_strengthening_experiments.py \
  --check_only \
  --out_dir experiments/11_reviewer_strengthening/results_journal_scaling_20seeds
```

## Manuscript insertion status

Updated in this release:

- `paper/v3_final/symqrc_paper_v3/txt/0_Abstract.tex`
- `paper/v3_final/symqrc_paper_v3/txt/1_Introduction.tex`
- `paper/v3_final/symqrc_paper_v3/txt/5_Experimental-Setup.tex`
- `paper/v3_final/symqrc_paper_v3/txt/6_Evaluation.tex`
- `paper/v3_final/symqrc_paper_v3/txt/7_Discussion.tex`
- `paper/v3_final/symqrc_paper_v3/txt/8_Conclusion.tex`
