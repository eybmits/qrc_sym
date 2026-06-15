# Exp. 2 / Exp. 4 Matched Rerun Report

Purpose: make the ESN comparison and measurement-visible control consistent
with the realistic-K story. `K=6` is not used in the new paper-facing reruns.

## Main Verdict

- Exp. 2 fair ESN comparison: `KuramotoSivashinsky_K8`, 40 seeds, train sizes
  `10..100,150,200,300,400,600,800,1000,1200`, feature-matched ESN only.
  Result: all `18/18` train sizes have positive mean gain and positive 95% CI;
  `17/18` pass the strict robust-positive flag. The only non-robust cell is
  train `600`, where the mean gain remains positive but the win-rate is `60%`.
- Exp. 4 measurement-visible control: `Advection_K8`, 20 seeds, train sizes
  `100,200,400`, exact/1024/4096-shot feature noise, 5 fixed non-cyclic
  scrambles. Result: all `9/9` train/noise cells robust positive for aligned
  over scrambled assignment.
- Advection ESN stress audit: QRC wins strongly through train `100`, but larger
  ESNs solve linear advection almost exactly at train `150+`; this is retained
  as a useful boundary, not as the main fair ESN table.

## Fair ESN Definition

The paper-facing Exp. 2 table uses `esn_feature_matched`, matching the 61-feature
budget of the digital full-symmetry QRC comparison. Larger ESNs are treated only
as stress-audit baselines, because they intentionally exceed the matched
feature budget.

## Exp. 2: KS K=8 Full-Symmetry QRC vs Feature-Matched ESN

Output folder:
`exp2_qrc_vs_matched_esn_ks_k8_longtrain/`

| train | matched ESN NRMSE | full-sym QRC NRMSE | gain | 95% CI | win | robust |
|---:|---:|---:|---:|---:|---:|---|
| 10 | 0.0231 | 0.0216 | +6.77% | [+6.00%, +7.44%] | 97.5% | yes |
| 20 | 0.0223 | 0.0214 | +3.55% | [+2.35%, +4.72%] | 72.5% | yes |
| 30 | 0.0225 | 0.0214 | +4.56% | [+3.45%, +5.61%] | 85.0% | yes |
| 40 | 0.0226 | 0.0215 | +4.92% | [+3.99%, +5.85%] | 95.0% | yes |
| 50 | 0.0229 | 0.0215 | +5.99% | [+5.26%, +6.70%] | 97.5% | yes |
| 60 | 0.0246 | 0.0214 | +12.86% | [+11.94%, +13.91%] | 100% | yes |
| 70 | 0.0262 | 0.0214 | +18.37% | [+17.21%, +19.60%] | 100% | yes |
| 80 | 0.0248 | 0.0212 | +13.79% | [+11.64%, +16.13%] | 97.5% | yes |
| 90 | 0.0262 | 0.0212 | +17.78% | [+14.77%, +20.99%] | 100% | yes |
| 100 | 0.0269 | 0.0211 | +20.92% | [+18.90%, +23.12%] | 100% | yes |
| 150 | 0.0249 | 0.0211 | +14.49% | [+12.33%, +16.67%] | 100% | yes |
| 200 | 0.0232 | 0.0208 | +10.68% | [+9.58%, +11.89%] | 100% | yes |
| 300 | 0.0231 | 0.0204 | +11.79% | [+9.81%, +14.02%] | 100% | yes |
| 400 | 0.0227 | 0.0199 | +12.00% | [+9.43%, +14.80%] | 100% | yes |
| 600 | 0.0209 | 0.0202 | +3.19% | [+0.96%, +5.48%] | 60.0% | no |
| 800 | 0.0220 | 0.0201 | +8.85% | [+6.99%, +10.82%] | 100% | yes |
| 1000 | 0.0224 | 0.0199 | +11.23% | [+9.37%, +13.35%] | 100% | yes |
| 1200 | 0.0225 | 0.0198 | +12.02% | [+10.16%, +13.97%] | 100% | yes |

Coverage:

- `1440` trials = 1 dataset x 40 seeds x 18 train sizes x 2 models.
- Models: `full_symmetry_1111_qrc`, `esn_feature_matched`.
- Positive mean and positive CI: `18/18`.
- Strict robust positives: `17/18`.

## Exp. 4: Advection K=8 Aligned vs Scrambled Assignment

Output folder:
`exp4_measurement_visible_symmetry_advection_k8/`

Overall, paired over train sizes `100,200,400` and 20 seeds per noise condition:

| noise | n | scrambled mean NRMSE | aligned NRMSE | gain | 95% CI | robust |
|---|---:|---:|---:|---:|---:|---|
| exact | 60 | 0.0596 | 0.0019 | +96.82% | [+96.27%, +97.35%] | yes |
| shot1024 | 60 | 0.0606 | 0.0132 | +78.13% | [+76.81%, +79.34%] | yes |
| shot4096 | 60 | 0.0600 | 0.0084 | +86.01% | [+85.09%, +86.86%] | yes |

Train/noise cells:

| noise | train | n | gain | 95% CI | robust |
|---|---:|---:|---:|---:|---|
| exact | 100 | 20 | +97.04% | [+96.18%, +97.84%] | yes |
| exact | 200 | 20 | +96.73% | [+95.75%, +97.66%] | yes |
| exact | 400 | 20 | +96.70% | [+95.66%, +97.60%] | yes |
| shot1024 | 100 | 20 | +79.36% | [+77.30%, +81.05%] | yes |
| shot1024 | 200 | 20 | +77.55% | [+75.16%, +79.50%] | yes |
| shot1024 | 400 | 20 | +77.49% | [+75.03%, +79.51%] | yes |
| shot4096 | 100 | 20 | +86.87% | [+85.41%, +88.09%] | yes |
| shot4096 | 200 | 20 | +85.59% | [+83.86%, +87.03%] | yes |
| shot4096 | 400 | 20 | +85.55% | [+83.75%, +87.01%] | yes |

Coverage:

- `1260` trials = 20 seeds x 3 train sizes x 3 noise conditions x
  `(aligned + cyclic-shifted + 5 scrambles)`.
- Robust positives: `9/9` train/noise cells.

## Advection K=8 ESN Stress Audit

Output folder:
`exp2_qrc_vs_esn_advection_k8_longtrain/`

The full-symmetry QRC wins strongly through train `100` even against the best of
`feature_matched`, `strong_200`, `strong_500`, and `strong_1000`. At train
`150+`, the larger ESN solves the linear advection task almost exactly, so this
is not the best paper-facing matched comparison.

Stress-audit robust positives: `10/14` train sizes.

## Reproduction

Run:

```bash
experiments/final_reviewer_experiments/run_exp2_exp4_matched_reruns.sh
```
