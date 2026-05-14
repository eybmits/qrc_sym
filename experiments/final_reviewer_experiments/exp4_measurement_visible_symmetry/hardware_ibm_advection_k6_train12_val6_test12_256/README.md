# Experiment 4 IBM hardware pilot: measurement-visible symmetry

Current stage: `analyzed`.

This folder is the real-hardware companion to the simulated Exp. 4 control. It executes one symmetric Full-QRC circuit family and measures the same Pauli-orbit pool once. The aligned, cyclic-shifted, and scrambled models are built offline from the same hardware counts and therefore share qubits, circuits, shots, Pauli strings, transpilation, and hardware noise.

## Scope

- Dataset: `Advection_K6`.
- Qubits / sites: `K=6`.
- Split: train `12`, validation `6`, test `12`.
- Shots per circuit: `256`.
- Measurement groups: `13`.
- Circuits submitted: `390`.
- IBM backend: `ibm_marrakesh`.
- IBM account label: `default-ibm-quantum-platform`.

## Hardware result

| Assignment | Test NRMSE |
|---|---:|
| aligned | 0.073874 |
| cyclic shifted | 0.058208 |
| non-cyclic scrambled mean | 0.091768 |

Main paired comparison over the five fixed non-cyclic scrambles:

| Comparison | Relative gain | 95% CI | win rate | p | q | robust positive |
|---|---:|---:|---:|---:|---:|---|
| aligned vs scrambled | +17.30% | [+5.44%, +29.16%] | 0.80 | 0.125 | 0.125 | False |

Cyclic-shift sanity control: aligned vs cyclic-shifted relative gain is -26.92%. Cyclic shifts preserve the cyclic structure, so this is not expected to behave like the non-cyclic scrambled negative control.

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
python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py prepare --out_dir experiments/final_reviewer_experiments/exp4_measurement_visible_symmetry/hardware_ibm_advection_k6_train12_val6_test12_256 --dataset Advection_K6 --K 6 --seed 0 --train_size 12 --n_val 6 --n_test 12 --batch_size 30 --shots 256 --n_scrambles 5 --cyclic_shift 1 --ibm_account default-ibm-quantum-platform --backend ibm_marrakesh
python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py submit --out_dir experiments/final_reviewer_experiments/exp4_measurement_visible_symmetry/hardware_ibm_advection_k6_train12_val6_test12_256 --dataset Advection_K6 --K 6 --seed 0 --train_size 12 --n_val 6 --n_test 12 --batch_size 30 --shots 256 --n_scrambles 5 --cyclic_shift 1 --ibm_account default-ibm-quantum-platform --backend ibm_marrakesh
python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py collect --wait --out_dir experiments/final_reviewer_experiments/exp4_measurement_visible_symmetry/hardware_ibm_advection_k6_train12_val6_test12_256 --dataset Advection_K6 --K 6 --seed 0 --train_size 12 --n_val 6 --n_test 12 --batch_size 30 --shots 256 --n_scrambles 5 --cyclic_shift 1 --ibm_account default-ibm-quantum-platform --backend ibm_marrakesh
python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py analyze --out_dir experiments/final_reviewer_experiments/exp4_measurement_visible_symmetry/hardware_ibm_advection_k6_train12_val6_test12_256 --dataset Advection_K6 --K 6 --seed 0 --train_size 12 --n_val 6 --n_test 12 --batch_size 30 --shots 256 --n_scrambles 5 --cyclic_shift 1 --ibm_account default-ibm-quantum-platform --backend ibm_marrakesh
```

## Claim boundary

This is a mechanistic hardware validation of measurement-visible symmetry, not a hardware quantum-advantage claim. A performance gap between aligned and scrambled assignments cannot be attributed to feature count, measured Pauli pool, circuit depth, shot count, or hardware noise because those are identical by construction.
