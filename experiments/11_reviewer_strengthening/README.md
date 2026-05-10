# Final reviewer-strengthening experiments

This directory is the cleaned final evidence package for the reviewer-facing
SymQRC results. It intentionally contains only the three final experiment lines
and the scripts needed to reproduce or re-render them. Older scout, pilot, and
legacy result folders were removed to avoid competing sources of truth.

## Final experiment map

| Experiment | Question | Final folder | Main evidence |
|---|---|---|---|
| 1 | Where should cyclic symmetry be placed in QRC? | `experiment_1_cross_dataset_ehor_factorial/` | Full `2^4` E/H/O/R factorial across 7 dataset/K settings, 20 seeds, train `100/200/400`. |
| 2 | Is full-symmetry QRC sample-efficient against ESNs in low data? | `experiment_2_lorenz96_k6_lowdata_fullsym_vs_esn/` | Lorenz-96 `K=6`, 20 seeds, train `10..100`, ESN feature-matched through ESN-5000. |
| 3 | Is there a bounded quantum feature-map gain under matched cyclic RF controls? | `experiment_3_lorenz96_k6_h_train_quantum_featuremap_vs_best_rf/` | Lorenz-96 `K=6`, 20 seeds, horizon/train grid, matched cyclic RF baseline. |

## Experiment 1: symmetry-placement factorial

Claim: symmetry placement is strongest when encoding, Hamiltonian, observable
orbits, and readout are aligned jointly. The observable layer is the largest
single interface, while full EHOR symmetry is the best end-to-end configuration
in every saved dataset/K setting.

Run:

```bash
python3 experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial.py \
  --out_dir experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial \
  --datasets Lorenz96_K6 Lorenz96_K8 Lorenz96_K10 Lorenz96_K12 CoupledMapLattice_K6 Advection_K6 KuramotoSivashinsky_K8 \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180

python3 experiments/11_reviewer_strengthening/plot_experiment_1_cross_dataset_ehor.py \
  --trials experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial/experiment_1_cross_dataset_ehor_factorial_trials.csv \
  --plot_dir experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial/plots_completed \
  --train_sizes 100 200 400 \
  --min_seeds 20
```

Key files:

- `experiment_1_cross_dataset_ehor_factorial/experiment_1_cross_dataset_ehor_factorial_trials.csv`
- `experiment_1_cross_dataset_ehor_factorial/experiment_1_cross_dataset_ehor_factorial_main_table_formatted.csv`
- `experiment_1_cross_dataset_ehor_factorial/experiment_1_cross_dataset_ehor_factorial_compact_summary_formatted.csv`
- `experiment_1_cross_dataset_ehor_factorial/plots_completed/experiment_1_completed_ehor_gain_barplots.png`

## Experiment 2: low-data QRC vs ESN

Claim: in the low-data Lorenz-96 `K=6` regime, full-symmetry QRC beats the
best ESN in the tested grid through train size `60`. This is a bounded
sample-efficiency claim, not a broad ESN dominance claim.

Source runs:

```bash
python3 experiments/11_reviewer_strengthening/cross_task_ho_ablation_experiments.py \
  --out_dir /tmp/symqrc_exp2_qrc \
  --datasets Lorenz96_K6 \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 \
  --noise_conditions exact \
  --no_reuse_base_trials

python3 experiments/11_reviewer_strengthening/esn_lorenz96_baseline.py \
  --out_dir /tmp/symqrc_exp2_esn \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 \
  --profiles feature_matched strong_200 strong_500 strong_1000 strong_2000 strong_5000 \
  --grid quick \
  --plot_train_size 100
```

Re-render saved final tables/plots from the stored paired trials:

```bash
python3 experiments/11_reviewer_strengthening/summarize_esn5000_stress.py \
  --out_dir experiments/11_reviewer_strengthening/experiment_2_lorenz96_k6_lowdata_fullsym_vs_esn
```

Key files:

- `experiment_2_lorenz96_k6_lowdata_fullsym_vs_esn/experiment_2_lowdata_fullsym_vs_all_esn_table.csv`
- `experiment_2_lorenz96_k6_lowdata_fullsym_vs_esn/experiment_2_lowdata_fullsym_vs_esn_key_table.csv`
- `experiment_2_lorenz96_k6_lowdata_fullsym_vs_esn/experiment_2_lowdata_fullsym_vs_esn_paired_trials.csv`

## Experiment 3: quantum feature-map gain

Claim: under matched cyclic classical random-feature controls, Lorenz-96 `K=6`
shows a localized quantum feature-map gain, especially around mid-horizon
train size `50`. This is a bounded feature-map result, not a general quantum
advantage claim.

Run:

```bash
python3 experiments/11_reviewer_strengthening/lorenz_quantum_grid_vs_rf_search.py \
  --out_dir experiments/11_reviewer_strengthening/experiment_3_lorenz96_k6_h_train_quantum_featuremap_vs_best_rf \
  --K 6 \
  --horizons 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 \
  --train_sizes 10 20 50 100 200 400 800 1000 1200 \
  --n_seeds 20 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 80 \
  --depths 1 2 3 \
  --enc_scales 0.5 1.0 1.5 2.0 \
  --ham_scales 0.5 1.0 1.5 \
  --quantum_reps 1 \
  --rf_scales 0.5 1.0 2.0 4.0 \
  --rf_reps 3
```

Key files:

- `experiment_3_lorenz96_k6_h_train_quantum_featuremap_vs_best_rf/experiment_3_k6_h_train_quantum_vs_best_rf_20seed_long.csv`
- `experiment_3_lorenz96_k6_h_train_quantum_featuremap_vs_best_rf/experiment_3_k6_h_train_gain_percent_wide.csv`
- `experiment_3_lorenz96_k6_h_train_quantum_featuremap_vs_best_rf/experiment_3_k6_robust_positive_cells.csv`
- `experiment_3_lorenz96_k6_h_train_quantum_featuremap_vs_best_rf/experiment_3_k6_h_train_gain_heatmap_20seed.png`

## Validation

Use this after edits:

```bash
python3 -m compileall -q experiments/11_reviewer_strengthening

python3 - <<'PY'
import pandas as pd
from pathlib import Path

root = Path("experiments/11_reviewer_strengthening")
exp1 = pd.read_csv(root / "experiment_1_cross_dataset_ehor_factorial" / "experiment_1_cross_dataset_ehor_factorial_trials.csv")
assert len(exp1) == 7 * 20 * 3 * 16
assert exp1["dataset_key"].nunique() == 7
assert exp1["seed"].nunique() == 20
assert exp1["train_size"].nunique() == 3
assert exp1["config_id"].astype(str).str.zfill(4).nunique() == 16

exp2 = pd.read_csv(root / "experiment_2_lorenz96_k6_lowdata_fullsym_vs_esn" / "experiment_2_lowdata_fullsym_vs_esn_key_table.csv")
assert exp2["train_size"].tolist() == list(range(10, 101, 10))
assert {"esn5000_nrmse", "best_esn", "gain_vs_best_esn_pct"}.issubset(exp2.columns)

exp3 = pd.read_csv(root / "experiment_3_lorenz96_k6_h_train_quantum_featuremap_vs_best_rf" / "experiment_3_k6_h_train_quantum_vs_best_rf_20seed_long.csv")
assert exp3["n_pairs"].min() == 20
assert (root / "experiment_1_cross_dataset_ehor_factorial" / "plots_completed" / "experiment_1_completed_ehor_gain_barplots.png").exists()
assert (root / "experiment_3_lorenz96_k6_h_train_quantum_featuremap_vs_best_rf" / "experiment_3_k6_h_train_gain_heatmap_20seed.png").exists()
print("reviewer package checks passed")
PY
```

## Claim boundary

The cleaned package supports two separate claims. First, symmetry-aware QRC is
best understood as a joint placement problem across dynamics, observables, and
readout. Second, a bounded Lorenz-96 `K=6` regime shows a controlled quantum
feature-map gain against matched cyclic RF baselines. It does not claim general
quantum advantage.
