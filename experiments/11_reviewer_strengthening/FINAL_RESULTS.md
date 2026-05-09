# Final reviewer-strengthening results

This file is the compact source-of-truth summary for the reviewer-strengthening
package. The current final result directory is:

`experiments/11_reviewer_strengthening/results_journal_scaling_20seeds/`

## Manuscript-level claim

The supported claim is an architecture/mechanism claim:

> Hamiltonian-level cyclic QRC improves over readout-level cyclic sharing when
> the quantum feature map is paired with expressive covariant Pauli-observable
> orbits and invariant context measurements.

The new low-data ESN comparison sharpens this claim:

> Normal local QRC does not access the low-data regime; the symmetry-aligned
> HamRich reservoir creates it. On Lorenz-96 K=6, HamRich beats a
> feature-count-matched classical ESN for 10-70 training samples, while the ESN
> overtakes once more data are available.

This is not a hardware-independent quantum-advantage claim. The result is framed
as a structured equivariant quantum random-feature mechanism with a
symmetry-enabled low-data sample-efficiency window, explicit measurement
accounting, and explicit classical ESN controls.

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

## Low-data ESN comparison

The low-data sweep is saved in `results_lowdata_train10_100/`. It uses
Lorenz-96 K=6, exact features, 20 seeds, and train sizes
`10,20,30,40,50,60,70,80,90,100`. The feature-matched ESN has 61 readout
features, matching `ham_cyclic_rich_context_qrc`. The strongest stress test
adds non-matched ESNs with 200, 500, 1000, 2000, and 5000 recurrent states.

| Train | HamRich | ESN matched | Best ESN <=5000 | Best ESN | HamRich vs best ESN |
|---:|---:|---:|---:|---|---:|
| 10 | 0.268 | 0.327 | 0.289 | ESN-500 | +7.2% |
| 20 | 0.262 | 0.281 | 0.275 | ESN-1000 | +4.5% |
| 30 | 0.255 | 0.270 | 0.263 | ESN-2000 | +2.9% |
| 40 | 0.242 | 0.261 | 0.258 | ESN-1000 | +6.2% |
| 50 | 0.235 | 0.268 | 0.264 | ESN-1000 | +10.9% |
| 60 | 0.231 | 0.255 | 0.244 | ESN-5000 | +5.4% |
| 70 | 0.227 | 0.234 | 0.176 | ESN-5000 | -29.2% |
| 80 | 0.226 | 0.212 | 0.164 | ESN-5000 | -37.7% |
| 90 | 0.225 | 0.196 | 0.153 | ESN-5000 | -46.4% |
| 100 | 0.224 | 0.183 | 0.129 | ESN-2000 | -73.6% |

Interpretation:

- `local_untied_qrc` is worse than the feature-matched ESN throughout the
  low-data sweep.
- `ham_cyclic_rich_context_qrc` beats the feature-matched ESN for train sizes
  10 through 70.
- Against overparameterized non-symmetric ESNs up to 5000 states, HamRich
  remains best for train sizes 10 through 60.
- Classical ESNs overtake decisively once more data are available; this bounds
  the claim to an ultra-low-data sample-efficiency window.

Files:

- `results_lowdata_train10_100/README_lowdata_train10_100.md`
- `results_lowdata_train10_100/README_esn5000_stress_test.md`
- `results_lowdata_train10_100/lowdata_train10_100_key_table.csv`
- `results_lowdata_train10_100/lowdata_train10_100_ablation_summary.csv`
- `results_lowdata_train10_100/lowdata_train10_100_ablation_nrmse.png`
- `results_lowdata_train10_100/lowdata_train10_100_gains.png`
- `results_lowdata_train10_100/lowdata_train10_100_esn5000_key_table.csv`
- `results_lowdata_train10_100/lowdata_train10_100_esn5000_ablation_summary.csv`
- `results_lowdata_train10_100/lowdata_train10_100_esn5000_combined_trials.csv`
- `results_lowdata_train10_100/lowdata_train10_100_esn5000_nrmse.png`
- `results_lowdata_train10_100/lowdata_train10_100_esn5000_gains.png`
- `results_lowdata_train10_100/lorenz96_esn_vs_qrc_summary.csv`
- `results_lowdata_train10_100/lorenz96_esn_vs_qrc_paired.csv`

## Classical equivariant random-feature control

The stronger classical control is saved in
`results_classical_equiv_rf_ablation_lowdata/` and
`results_classical_equiv_rf_ablation_cross_task/`. It uses cyclic local
patches, shared readout, the same ridge grid, the same train/validation/test
protocol, and 61 readout features. Each classical map has 48 site-local random
nonlinear features plus 12 invariant context features formed by orbit-averaging
shared local random features. Families tested: tanh random features, random
Fourier features, and random polynomial features; the strongest row selects the
best family/scale/repetition by validation.

This control changes the claim boundary. The earlier ESN comparison remains
true, but it is not enough to support a quantum-specific low-data advantage.
Against the stronger equivariant RF control, HamRich loses every Lorenz-96
low-data split and 19 of 21 cross-task paper splits. The only positive cells
are Burgers at train sizes 200 and 400. Therefore the reviewer objection is
substantive: the performance gain is better explained as symmetry-aware
equivariant feature engineering unless a future quantum feature map beats this
classical control.

Low-data Lorenz-96 K=6:

| Train | HamRich | Best classical equiv. RF | HamRich vs RF |
|---:|---:|---:|---:|
| 10 | 0.268 | 0.108 | -146.9% |
| 20 | 0.262 | 0.088 | -198.0% |
| 30 | 0.255 | 0.071 | -257.4% |
| 40 | 0.242 | 0.058 | -320.6% |
| 50 | 0.235 | 0.049 | -375.6% |
| 60 | 0.231 | 0.048 | -378.8% |
| 70 | 0.227 | 0.046 | -395.1% |
| 80 | 0.226 | 0.045 | -400.9% |
| 90 | 0.225 | 0.044 | -407.1% |
| 100 | 0.224 | 0.044 | -405.8% |

Cross-task paper splits:

| Dataset | K | Train sizes where HamRich beats best RF |
|---|---:|---|
| Lorenz-96 | 6 | none |
| Lorenz-96 | 8 | none |
| Coupled Map Lattice | 6 | none |
| Advection | 6 | none |
| Burgers | 6 | 200, 400 |
| Kuramoto-Sivashinsky | 8 | none |
| Mackey-Glass wrong cyclic | 8 | none |

Files:

- `results_classical_equiv_rf_ablation_lowdata/README_classical_equiv_rf_ablation.md`
- `results_classical_equiv_rf_ablation_lowdata/classical_equiv_rf_key_table.csv`
- `results_classical_equiv_rf_ablation_lowdata/classical_equiv_rf_summary.csv`
- `results_classical_equiv_rf_ablation_lowdata/classical_equiv_rf_paired_vs_hamrich.csv`
- `results_classical_equiv_rf_ablation_lowdata/classical_equiv_rf_nrmse.png`
- `results_classical_equiv_rf_ablation_cross_task/README_classical_equiv_rf_ablation.md`
- `results_classical_equiv_rf_ablation_cross_task/classical_equiv_rf_key_table.csv`
- `results_classical_equiv_rf_ablation_cross_task/classical_equiv_rf_summary.csv`
- `results_classical_equiv_rf_ablation_cross_task/classical_equiv_rf_paired_vs_hamrich.csv`
- `results_classical_equiv_rf_ablation_cross_task/classical_equiv_rf_hamrich_vs_best_rf_gain.png`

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

Low-data ESN comparison:

```bash
python3 experiments/11_reviewer_strengthening/cross_task_ho_ablation_experiments.py \
  --out_dir experiments/11_reviewer_strengthening/results_lowdata_train10_100 \
  --datasets Lorenz96_K6 \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 \
  --noise_conditions exact \
  --no_reuse_base_trials

python3 experiments/11_reviewer_strengthening/esn_lorenz96_baseline.py \
  --out_dir experiments/11_reviewer_strengthening/results_lowdata_train10_100 \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 \
  --profiles feature_matched strong_200 \
  --grid quick \
  --plot_train_size 100

python3 experiments/11_reviewer_strengthening/esn_lorenz96_baseline.py \
  --out_dir experiments/11_reviewer_strengthening/results_lowdata_esn5000_stress \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 \
  --profiles strong_2000 strong_5000 \
  --grid quick \
  --plot_train_size 100

python3 experiments/11_reviewer_strengthening/summarize_esn5000_stress.py
```

Classical equivariant RF control:

```bash
python3 experiments/11_reviewer_strengthening/classical_equivariant_rf_ablation.py \
  --out_dir experiments/11_reviewer_strengthening/results_classical_equiv_rf_ablation_lowdata \
  --datasets Lorenz96_K6 \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 \
  --n_reps 3 \
  --scales 0.5 1.0 2.0 4.0 \
  --qrc_trials_path experiments/11_reviewer_strengthening/results_lowdata_train10_100/cross_task_ho_trials.csv

python3 experiments/11_reviewer_strengthening/classical_equivariant_rf_ablation.py \
  --out_dir experiments/11_reviewer_strengthening/results_classical_equiv_rf_ablation_cross_task \
  --datasets Lorenz96_K6 Lorenz96_K8 CoupledMapLattice_K6 Advection_K6 Burgers_K6 KuramotoSivashinsky_K8 MackeyGlass_wrongCyclic_K8 \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_reps 3 \
  --scales 0.5 1.0 2.0 4.0 \
  --qrc_trials_path experiments/11_reviewer_strengthening/results_cross_task_ho_ablation_20seeds/cross_task_ho_trials.csv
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
