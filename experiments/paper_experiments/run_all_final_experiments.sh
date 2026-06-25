#!/usr/bin/env bash
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

ROOT="experiments/paper_experiments"
PYTHON="${PYTHON_BIN:-python3}"
DATASETS=(
  Lorenz96_K6
  Lorenz96_K8
  Lorenz96_K10
  Lorenz96_K12
  Advection_K6
  Advection_K8
  Advection_K10
  Advection_K12
  KuramotoSivashinsky_K6
  KuramotoSivashinsky_K8
  KuramotoSivashinsky_K10
  KuramotoSivashinsky_K12
)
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
HORIZONS=(
  1 2 3 4 5 6 7 8 9 10
  11 12 13 14 15 16 17 18 19 20
  21 22 23 24 25 26 27 28 29 30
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
  --out_dir "$ROOT/exp1_symmetry_placement_factorial" \
  --datasets "${DATASETS[@]}" \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180

"$PYTHON" "$ROOT/add_exp1_statistics.py" \
  --out_dir "$ROOT/exp1_symmetry_placement_factorial"

"$PYTHON" "$ROOT/run_exp2_low_data_qrc_vs_esn.py" \
  --out_dir "$ROOT/exp2_low_data_qrc_vs_esn" \
  --datasets "${DATASETS[@]}" \
  --n_seeds 20 \
  --train_sizes 10 20 30 40 50 60 70 80 90 100 \
  --profiles feature_matched strong_200 strong_500 strong_1000 strong_2000 strong_5000 \
  --grid quick \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180

"$PYTHON" "$ROOT/run_exp3_quantum_feature_map.py" \
  --out_dir "$ROOT/exp3_quantum_feature_map_vs_cyclic_rf" \
  --datasets "${DATASETS[@]}" \
  --n_seeds 20 \
  --horizons "${HORIZONS[@]}" \
  --train_sizes 10 20 50 100 200 400 800 1000 1200 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 80 \
  --depths 1 2 3 \
  --enc_scales 0.5 1.0 1.5 2.0 \
  --ham_scales 0.5 1.0 1.5 \
  --quantum_reps 1 \
  --rf_scales 0.5 1.0 2.0 4.0 \
  --rf_reps 3

"$PYTHON" "$ROOT/run_exp4_measurement_visible_symmetry.py" \
  --out_dir "$ROOT/exp4_measurement_visible_symmetry" \
  --dataset Advection_K6 \
  --n_seeds 20 \
  --train_sizes 100 200 400 \
  --n_val 220 \
  --n_test 420 \
  --batch_size 180 \
  --noise_conditions exact shot1024 shot4096 \
  --n_scrambles 5

"$PYTHON" "$ROOT/run_exp5_dissipative_spin_ring_validation.py"
"$PYTHON" "$ROOT/plot_prediction_traces.py"
"$PYTHON" "$ROOT/plot_publication_figures.py"
"$PYTHON" "$ROOT/sync_paper_figures.py"
"$PYTHON" -m compileall -q "$ROOT"
"$PYTHON" "$ROOT/validate_package.py"
