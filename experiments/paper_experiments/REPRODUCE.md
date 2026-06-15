# Reproduction

Run commands from the repository root.

## Validate Saved Results

```bash
python3 experiments/paper_experiments/plot_prediction_traces.py
python3 experiments/paper_experiments/plot_publication_figures.py
python3 experiments/paper_experiments/sync_paper_figures.py
python3 experiments/paper_experiments/validate_package.py
```

Expected output:

```text
package validation passed
```

## Build The Paper

```bash
cd paper/v3_final/symqrc_paper_v3
pdflatex main
bibtex main
pdflatex main
pdflatex main
```

## Re-run Experiments

```bash
PYTHON_BIN=python3 bash experiments/paper_experiments/run_all_final_experiments.sh
PYTHON_BIN=python3 bash experiments/paper_experiments/run_realistic_k_experiments.sh
python3 experiments/paper_experiments/run_exp5_dissipative_spin_ring_validation.py
```

Optional IBM hardware pilot:

```bash
python3 experiments/paper_experiments/run_exp4_ibm_measurement_visible_symmetry.py prepare
python3 experiments/paper_experiments/run_exp4_ibm_measurement_visible_symmetry.py submit
python3 experiments/paper_experiments/run_exp4_ibm_measurement_visible_symmetry.py collect --wait
python3 experiments/paper_experiments/run_exp4_ibm_measurement_visible_symmetry.py analyze
```

## Checked Counts

| Experiment | Rows |
|---|---:|
| Exp. 1 factorial | 11520 |
| Exp. 1 realistic-K | 4800 |
| Exp. 2 low-data QRC/ESN | 16800 |
| Exp. 2 matched KS K=8 | 1440 |
| Exp. 3 quantum/RF | 194400 |
| Exp. 4 simulated measurement control | 1080 |
| Exp. 5 spin-ring validation | 69120 |
| Exp. 5 realistic-K | 46080 |
