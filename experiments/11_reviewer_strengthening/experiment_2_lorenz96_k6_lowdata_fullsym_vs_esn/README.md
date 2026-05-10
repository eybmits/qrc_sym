# Experiment 2: Low-data full-symmetry QRC versus ESN baselines

## Question and claim

Question: does the full-symmetry `1111` QRC from Experiment 1 give a low-data
sample-efficiency advantage against classical ESN reservoirs?

Claim: on Lorenz-96 `K=6`, full-symmetry QRC beats the best ESN in the tested
grid through train size `60`, including ESNs up to 5000 recurrent states. For
train sizes `70` and above, larger ESNs overtake. This is a bounded low-data
sample-efficiency claim, not a broad ESN dominance claim.

## Exact commands

Source QRC run:

```bash
python3 experiments/11_reviewer_strengthening/cross_task_ho_ablation_experiments.py \
  --out_dir /tmp/symqrc_exp2_qrc \
  --datasets Lorenz96_K6 \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 \
  --noise_conditions exact \
  --no_reuse_base_trials
```

Source ESN run:

```bash
python3 experiments/11_reviewer_strengthening/esn_lorenz96_baseline.py \
  --out_dir /tmp/symqrc_exp2_esn \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 \
  --profiles feature_matched strong_200 strong_500 strong_1000 strong_2000 strong_5000 \
  --grid quick \
  --plot_train_size 100
```

Re-render the saved final tables and plots from the paired trial file:

```bash
python3 experiments/11_reviewer_strengthening/summarize_esn5000_stress.py \
  --out_dir experiments/11_reviewer_strengthening/experiment_2_lorenz96_k6_lowdata_fullsym_vs_esn
```

## Protocol

- Dataset: Lorenz-96.
- System size: `K=6`.
- Forecast horizon: `h=1`.
- QRC model: full symmetry `1111` from the E/H/O/R factorial design.
- Seeds: `20`.
- Train sizes: `10, 20, ..., 100`.
- Noise condition: `exact`.
- ESN baselines: feature-matched ESN, ESN-200, ESN-500, ESN-1000, ESN-2000, ESN-5000.
- Positive gain means full-symmetry QRC has lower NRMSE than the compared ESN.

## Compact verdict

| train | full symmetry | best ESN | gain vs best ESN |
|---:|---:|---:|---:|
| 10 | 0.2652 | 0.2888 | +8.17% |
| 20 | 0.2583 | 0.2745 | +5.90% |
| 30 | 0.2518 | 0.2625 | +4.09% |
| 40 | 0.2443 | 0.2582 | +5.38% |
| 50 | 0.2365 | 0.2641 | +10.44% |
| 60 | 0.2336 | 0.2443 | +4.36% |
| 70 | 0.2291 | 0.1757 | -30.56% |
| 80 | 0.2272 | 0.1639 | -38.69% |
| 90 | 0.2259 | 0.1533 | -47.46% |
| 100 | 0.2256 | 0.1292 | -74.56% |

## Produced files

- `experiment_2_lowdata_fullsym_vs_all_esn_table.csv`: all ESN NRMSEs and best-ESN gain.
- `experiment_2_lowdata_fullsym_vs_esn_key_table.csv`: compact table for manuscript use.
- `experiment_2_lowdata_fullsym_vs_esn_wide.csv`: wide table with gain and win-rate columns.
- `experiment_2_lowdata_fullsym_vs_esn_long.csv`: one row per QRC-vs-ESN comparison.
- `experiment_2_lowdata_fullsym_vs_esn_paired_trials.csv`: paired seed-level QRC-vs-ESN rows.
- `experiment_2_lowdata_ehor_factorial_trials_source.csv`: source low-data E/H/O/R QRC trials.
- `experiment_2_lowdata_fullsym_vs_esn_nrmse.png`: NRMSE plot regenerated from paired trials.
- `experiment_2_lowdata_fullsym_vs_best_esn_gain.png`: gain plot regenerated from paired trials.

## Limitation

The ESN comparison tests low-data sample efficiency under the tested ESN grid.
It is not a proof that QRC dominates all classical recurrent models.
