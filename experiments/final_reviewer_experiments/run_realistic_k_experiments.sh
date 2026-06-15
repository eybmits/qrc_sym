#!/usr/bin/env bash
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

ROOT="experiments/final_reviewer_experiments"
PYTHON="${PYTHON_BIN:-/Users/superposition/miniconda3/bin/python}"

# Digital statevector QRC profile: no K=6; stops at the validated
# full-factorial statevector boundary.
DIGITAL_DATASETS=(
  Lorenz96_K8
  Lorenz96_K10
  Lorenz96_K12
  Advection_K8
  KuramotoSivashinsky_K8
)

# Mean-field spin-ring profile: no K=6; includes the K=16 audit rows because the
# implementation is not an exponential statevector simulation.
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
  --figure_stem fig-exp5-dissipative-spin-ring-realistic-k \
  --datasets "${SPIN_DATASETS[@]}" \
  --n_seeds 20 \
  --train_sizes 50 100 200 400 \
  --paper_train_size 400 \
  --gammas 0 0.03 0.08 \
  --noise_conditions exact shot1024 shot4096 \
  --n_scrambles 5
