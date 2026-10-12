#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../.."

ROOT="experiments/paper_experiments"
PYTHON="${PYTHON_BIN:-python3}"

# Full paper digital grid used for train-400 reporting and Exp. 6.
PAPER_DIGITAL_DATASETS=(
  Lorenz96_K8
  Lorenz96_K10
  Lorenz96_K12
  Advection_K8
  Advection_K10
  Advection_K12
  KuramotoSivashinsky_K8
  KuramotoSivashinsky_K10
  KuramotoSivashinsky_K12
)

# Mean-field spin-ring profile: the nine main settings plus three K=16 diagnostics.
SPIN_DATASETS=(
  Lorenz96_K8
  Lorenz96_K10
  Lorenz96_K12
  Lorenz96_K16
  Advection_K8
  Advection_K10
  Advection_K12
  Advection_K16
  KuramotoSivashinsky_K8
  KuramotoSivashinsky_K10
  KuramotoSivashinsky_K12
  KuramotoSivashinsky_K16
)

"$PYTHON" "$ROOT/run_exp5_dissipative_spin_ring_validation.py" \
  --out_dir "$ROOT/exp5_dissipative_spin_ring_realistic_k" \
  --datasets "${SPIN_DATASETS[@]}" \
  --n_seeds 100 \
  --train_sizes 50 100 200 400 \
  --paper_train_size 400 \
  --gammas 0 0.03 0.08 \
  --noise_conditions exact shot1024 shot4096 \
  --n_scrambles 5

"$PYTHON" "$ROOT/run_exp6_measurement_budget_control.py" \
  --out_dir "$ROOT/exp6_measurement_budget_control" \
  --datasets "${PAPER_DIGITAL_DATASETS[@]}" \
  --budget_datasets "${PAPER_DIGITAL_DATASETS[@]}" \
  --n_seeds 100 \
  --train_sizes 100 200 400 \
  --feature_budgets 4 8 16 32 61 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180 \
  --n_scrambles 5

"$PYTHON" "$ROOT/plot_publication_figures.py"
"$PYTHON" "$ROOT/sync_paper_figures.py"
