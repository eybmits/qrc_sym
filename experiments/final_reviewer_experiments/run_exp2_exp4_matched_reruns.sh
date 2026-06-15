#!/usr/bin/env bash
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

ROOT="experiments/final_reviewer_experiments"
PYTHON="${PYTHON_BIN:-/Users/superposition/miniconda3/bin/python}"

# Paper-facing fair ESN comparison:
# feature_matched gives the ESN the matched 61-feature budget used by the
# digital full-symmetry QRC comparison.
"$PYTHON" "$ROOT/run_exp2_low_data_qrc_vs_esn.py" \
  --out_dir "$ROOT/exp2_qrc_vs_matched_esn_ks_k8_longtrain" \
  --datasets KuramotoSivashinsky_K8 \
  --n_seeds 40 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 150 200 300 400 600 800 1000 1200 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180 \
  --profiles feature_matched \
  --grid quick

# Stress audit: the same long-train protocol on the easiest mechanistic task,
# including stronger ESNs. This is not the main fair table because large ESNs
# solve linear advection almost exactly at high train sizes.
"$PYTHON" "$ROOT/run_exp2_low_data_qrc_vs_esn.py" \
  --out_dir "$ROOT/exp2_qrc_vs_esn_advection_k8_longtrain" \
  --datasets Advection_K8 \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 150 200 300 400 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180 \
  --profiles feature_matched strong_200 strong_500 strong_1000 \
  --grid quick

# Measurement-visible symmetry rerun on the realistic K=8 advection task.
"$PYTHON" "$ROOT/run_exp4_measurement_visible_symmetry.py" \
  --out_dir "$ROOT/exp4_measurement_visible_symmetry_advection_k8" \
  --dataset Advection_K8 \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180 \
  --noise_conditions exact shot1024 shot4096 \
  --n_scrambles 5
