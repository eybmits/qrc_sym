#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../.."

ROOT="experiments/paper_experiments"
PYTHON="${PYTHON_BIN:-python3}"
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

"$PYTHON" "$ROOT/run_exp1_minimal_orbit_audit.py" \
  --out_dir "$ROOT/exp1_minimal_orbit_full_61" \
  --datasets "${PAPER_DIGITAL_DATASETS[@]}" \
  --n_seeds 100 \
  --train_sizes 100 \
  --n_val 80 \
  --n_test 160 \
  --batch_size 180

"$PYTHON" "$ROOT/add_exp1_statistics.py" \
  --out_dir "$ROOT/exp1_minimal_orbit_full_61"

"$PYTHON" "$ROOT/plot_publication_figures.py"
"$PYTHON" "$ROOT/sync_paper_figures.py"
"$PYTHON" -m compileall -q "$ROOT"
