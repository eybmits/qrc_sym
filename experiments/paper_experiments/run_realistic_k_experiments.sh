#!/usr/bin/env bash
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

ROOT="experiments/paper_experiments"
PYTHON="${PYTHON_BIN:-python3}"

# Digital statevector QRC profile.
DIGITAL_DATASETS=(
  Lorenz96_K8
  Lorenz96_K10
  Lorenz96_K12
  Advection_K8
  KuramotoSivashinsky_K8
)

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

# Mean-field spin-ring profile.
SPIN_DATASETS=(
  Lorenz96_K8
  Lorenz96_K10
  Lorenz96_K12
  Lorenz96_K16
  Advection_K8
  Advection_K16
  KuramotoSivashinsky_K8
  KuramotoSivashinsky_K16
)

"$PYTHON" "$ROOT/run_exp1_minimal_orbit_audit.py" \
  --out_dir "$ROOT/exp1_minimal_orbit_full" \
  --datasets "${PAPER_DIGITAL_DATASETS[@]}" \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180

"$PYTHON" "$ROOT/run_exp1_symmetry_placement.py" \
  --out_dir "$ROOT/exp1_symmetry_placement_realistic_k" \
  --datasets "${DIGITAL_DATASETS[@]}" \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180

"$PYTHON" "$ROOT/add_exp1_statistics.py" \
  --out_dir "$ROOT/exp1_symmetry_placement_realistic_k"

"$PYTHON" "$ROOT/run_exp5_dissipative_spin_ring_validation.py" \
  --out_dir "$ROOT/exp5_dissipative_spin_ring_realistic_k" \
  --datasets "${SPIN_DATASETS[@]}" \
  --n_seeds 20 \
  --train_sizes 50 100 200 400 \
  --paper_train_size 400 \
  --gammas 0 0.03 0.08 \
  --noise_conditions exact shot1024 shot4096 \
  --n_scrambles 5

"$PYTHON" "$ROOT/run_exp6_measurement_budget_control.py" \
  --out_dir "$ROOT/exp6_measurement_budget_control" \
  --datasets "${PAPER_DIGITAL_DATASETS[@]}" \
  --budget_datasets "${PAPER_DIGITAL_DATASETS[@]}" \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --feature_budgets 4 8 16 32 61 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180 \
  --n_scrambles 5

"$PYTHON" "$ROOT/plot_publication_figures.py"
"$PYTHON" "$ROOT/sync_paper_figures.py"
