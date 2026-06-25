# Exp. 4 Hardware Pilot

Stage: `analyzed`.

## Scope

- Dataset: `Advection_K8`.
- Qubits / sites: `K=8`.
- Split: train `12`, validation `6`, test `12`.
- Shots per circuit: `256`.
- Measurement groups: `11`.
- Circuits submitted: `330`.
- IBM backend: `ibm_marrakesh`.
- IBM account label: `default-ibm-quantum-platform`.

## Hardware result

| Assignment | Test NRMSE |
|---|---:|
| aligned | 0.053629 |
| cyclic shifted | 0.070506 |
| non-cyclic scrambled mean | 0.075249 |

Main paired comparison over the five fixed non-cyclic scrambles:

| Comparison | Relative gain | 95% CI | win rate | p | q | robust positive |
|---|---:|---:|---:|---:|---:|---|
| aligned vs scrambled | +28.08% | [+22.62%, +33.67%] | 1.00 | 0.0625 | 0.0625 | False |

Cyclic-shifted relative gain: +23.94%.

## Hardware provenance saved

- `hardware_preflight.json`: IBM account label, backend choice, max shots/circuits, and circuit budget.
- `backend_metadata.json`: backend configuration snapshot and coupling map at submit time.
- `backend_calibration_snapshot.json`: selected qubits, T1/T2/frequency/readout error, and available two-qubit gate errors for used couplers.
- `transpilation_metadata.json`: optimization level, transpiler seed, depth, gate counts, used physical qubits/edges, and layout representation.
- `job_manifest.csv`: job ids, chunk boundaries, shots, backend, submit/check/complete timestamps.
- `measurement_plan.json`, `observable_feature_map.csv`, `circuit_manifest.csv`: Pauli strings, groups, feature tensor mapping, and circuit-to-sample/group mapping.
- `counts.jsonl.gz`: raw sampler counts, one JSON record per circuit.
- `raw_expectations.npz`, `feature_tensors.npz`: expectation tensor and aligned/cyclic/scrambled feature tensors.

No IBM token or credential file is written by this runner.

## Commands

```bash
python3 experiments/paper_experiments/run_exp4_ibm_measurement_visible_symmetry.py prepare --out_dir experiments/paper_experiments/exp4_measurement_visible_symmetry/hardware_ibm_advection_k8_seed6_train12_val6_test12_256 --dataset Advection_K8 --K 8 --seed 0 --train_size 12 --n_val 6 --n_test 12 --batch_size 30 --shots 256 --n_scrambles 5 --cyclic_shift 1 --ibm_account default-ibm-quantum-platform --backend ibm_marrakesh
python3 experiments/paper_experiments/run_exp4_ibm_measurement_visible_symmetry.py submit --out_dir experiments/paper_experiments/exp4_measurement_visible_symmetry/hardware_ibm_advection_k8_seed6_train12_val6_test12_256 --dataset Advection_K8 --K 8 --seed 0 --train_size 12 --n_val 6 --n_test 12 --batch_size 30 --shots 256 --n_scrambles 5 --cyclic_shift 1 --ibm_account default-ibm-quantum-platform --backend ibm_marrakesh
python3 experiments/paper_experiments/run_exp4_ibm_measurement_visible_symmetry.py collect --wait --out_dir experiments/paper_experiments/exp4_measurement_visible_symmetry/hardware_ibm_advection_k8_seed6_train12_val6_test12_256 --dataset Advection_K8 --K 8 --seed 0 --train_size 12 --n_val 6 --n_test 12 --batch_size 30 --shots 256 --n_scrambles 5 --cyclic_shift 1 --ibm_account default-ibm-quantum-platform --backend ibm_marrakesh
python3 experiments/paper_experiments/run_exp4_ibm_measurement_visible_symmetry.py analyze --out_dir experiments/paper_experiments/exp4_measurement_visible_symmetry/hardware_ibm_advection_k8_seed6_train12_val6_test12_256 --dataset Advection_K8 --K 8 --seed 0 --train_size 12 --n_val 6 --n_test 12 --batch_size 30 --shots 256 --n_scrambles 5 --cyclic_shift 1 --ibm_account default-ibm-quantum-platform --backend ibm_marrakesh
```
