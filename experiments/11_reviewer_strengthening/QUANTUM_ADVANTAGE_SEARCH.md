# Quantum-specific advantage search

This note records the post-control search for any bounded setting where
`ham_cyclic_rich_context_qrc` still beats a matched cyclic/equivariant classical
random-feature baseline.

## Baseline used

The hard control is the 61-feature cyclic/equivariant classical RF baseline in
`results_classical_equiv_rf_ablation_cross_task/`:

- same cyclic local patches as HamRich,
- same shared readout,
- same ridge grid,
- same train/validation/test protocol,
- same 61 readout features,
- tanh, random Fourier, and polynomial RF families,
- validation-selected RF candidates.

This is a stronger quantum-specificity control than the ESN baselines. The ESN
baselines test generic non-symmetric classical reservoir capacity. The RF
control tests whether the useful effect is explainable by classical
equivariant feature engineering.

## Existing cross-task result

Under the frozen paper-split cross-task protocol (`train_size=100,200,400`,
20 seeds), HamRich beats the strongest fixed-family classical RF only on one
statistically meaningful cell:

| Dataset | K | Train | Classical control | HamRich NRMSE | RF NRMSE | Mean abs. gain | Ham win rate | Wilcoxon p |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Burgers | 6 | 200 | RFF-61 | 0.002031 | 0.003400 | +0.001369 | 0.80 | 0.00639 |

The same frozen protocol has a weaker Burgers train=400 signal in mean NRMSE,
but it is not robust under paired testing against the strongest fixed-family RF:

| Dataset | K | Train | Classical control | HamRich NRMSE | RF NRMSE | Mean abs. gain | Ham win rate | Wilcoxon p |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Burgers | 6 | 400 | RFF-61 | 0.002405 | 0.003669 | +0.001264 | 0.65 | 0.09731 |

Against the validation-selected `classical_equiv_rf_best_61` row, Burgers
train=200 and train=400 both look strongly positive. However, for a conservative
reviewer-facing claim we should compare against the actually strongest fixed RF
family on the split, which is RFF-61 for these cells.

## Fine Burgers sweep

I ran an additional exploratory Burgers-only sweep with train sizes
`50,100,150,200,250,300,350,400,500`, 20 seeds, exact features, and the same
classical RF control. This sweep changes the common validation/test window to
start after the largest training size, so it is a sensitivity check rather than
the same frozen paper protocol.

Result: the positive Burgers signal is not stable as a broad training-size
window. No fine-sweep setting has a robust positive paired advantage over the
actual best classical RF family.

| Train | Best RF family | HamRich NRMSE | RF NRMSE | Mean abs. gain | 95% CI abs. gain | Ham win rate | Wilcoxon p |
|---:|---|---:|---:|---:|---|---:|---:|
| 50 | tanh-61 | 0.002057 | 0.002132 | +0.000075 | [-0.000099, 0.000261] | 0.55 | 0.54588 |
| 150 | RFF-61 | 0.002721 | 0.002777 | +0.000056 | [-0.000324, 0.000449] | 0.45 | 0.92728 |
| 500 | RFF-61 | 0.002198 | 0.002723 | +0.000525 | [-0.000072, 0.001150] | 0.55 | 0.31179 |

Several intermediate sizes are negative for HamRich.

## Verdict

There is a limited candidate for a quantum-specific feature-map advantage:

> On the frozen paper-split Burgers K=6 task at train size 200, HamRich beats
> the strongest matched 61-feature cyclic/equivariant classical RF family
> (RFF-61) with 20 paired seeds.

This is not strong enough for a broad claim. It is a narrow, protocol-dependent
cell and should be treated as a candidate or appendix observation unless it is
replicated under additional splits, horizons, or Burgers parameter settings.

Recommended wording:

> A targeted classical equivariant RF control rules out a broad
> quantum-specific advantage claim. The only surviving positive cell is a
> narrow Burgers K=6, train=200 setting, where HamRich outperforms the strongest
> fixed 61-feature RF family under the frozen paper split. We treat this as a
> bounded candidate for a quantum feature-map effect, not as a general advantage.

## Files

- `results_classical_equiv_rf_ablation_cross_task/hamrich_vs_actual_best_classical_rf_paired.csv`
- `results_classical_equiv_rf_ablation_cross_task/burgers_hamrich_quantum_candidate_stats.csv`
- `results_burgers_quantum_candidate/cross_task_ho_trials.csv`
- `results_burgers_quantum_candidate_rf/classical_equiv_rf_key_table.csv`
- `results_burgers_quantum_candidate_rf/burgers_fine_hamrich_vs_actual_best_rf_paired.csv`
