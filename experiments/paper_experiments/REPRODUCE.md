# Reproduction

Run all commands from the repository root unless stated otherwise.

## Environment

Install Python dependencies with either:

```bash
python3 -m pip install -r requirements.txt
```

or:

```bash
conda env create -f environment.yml
conda activate qrc-symmetry-placement
```

The paper build additionally requires a LaTeX installation with `latexmk`.

## One-command Reproduction

```bash
python3 reproduce_all.py
```

This regenerates paper-facing figures and tables from checked CSVs, syncs
figures into `paper/qai2026/gfx/`, builds `paper/qai2026/main.pdf`, writes
artifact checksums, and validates the package.

Expected validator output:

```text
package validation passed
```

## Manual Reproduction

```bash
python3 experiments/paper_experiments/plot_prediction_traces.py
python3 experiments/paper_experiments/plot_publication_figures.py
python3 experiments/paper_experiments/sync_paper_figures.py
python3 experiments/paper_experiments/make_paper_tables.py
python3 experiments/paper_experiments/write_artifact_checksums.py
python3 experiments/paper_experiments/validate_package.py

cd paper/qai2026
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

## Paper-facing Source Map

| Manuscript object | Reproduction source |
|---|---|
| Fig. 1 | `paper/qai2026/tikz/main_symmetry_pipeline.tex` |
| Fig. 2 | `plot_publication_figures.py` from `exp1_minimal_orbit_full_61/` CSVs |
| Fig. 3 | `plot_prediction_traces.py` and trace summary CSVs |
| Fig. 4 | `plot_publication_figures.py` from Exp. 6 O-budget CSVs |
| Table III | `make_paper_tables.py` from `exp1_minimal_orbit_full_61/minimal_orbit_ehor_summary.csv` |
| Table IV | IBM hardware K=8 validation summary CSVs |
| Table V | Exp. 5 realistic-K spin-ring train-400 CSV |
| Checksum ledger | `write_artifact_checksums.py` from `ARTIFACT_MANIFEST.csv` |

## Re-run Experiments

The checked CSVs are committed for audit. To rerun the experiment generators:

```bash
python3 experiments/paper_experiments/run_exp1_fixed61_ehor_pilot.py \
  --out_dir experiments/paper_experiments/exp1_fixed61_ehor_pilot_l96_k8_seed20_t100 \
  --dataset Lorenz96_K8 --n_seeds 20 --train_sizes 100 --n_val 80 --n_test 160
PYTHON_BIN=python3 bash experiments/paper_experiments/run_all_final_experiments.sh
PYTHON_BIN=python3 bash experiments/paper_experiments/run_realistic_k_experiments.sh
python3 experiments/paper_experiments/run_exp5_dissipative_spin_ring_validation.py
python3 experiments/paper_experiments/run_exp6_measurement_budget_control.py
python3 experiments/paper_experiments/run_weatherbench_realdata_spin61.py \
  --prepared_nc /path/to/weatherbench2/prepared.nc \
  --out_dir experiments/paper_experiments/exp7_weatherbench_realdata_stress
```

The WeatherBench2 command requires an external prepared ERA5 NetCDF cache; the
cache itself is not committed.

Optional IBM hardware validation:

```bash
python3 experiments/paper_experiments/run_exp4_ibm_measurement_visible_symmetry.py prepare
python3 experiments/paper_experiments/run_exp4_ibm_measurement_visible_symmetry.py submit
python3 experiments/paper_experiments/run_exp4_ibm_measurement_visible_symmetry.py collect --wait
python3 experiments/paper_experiments/run_exp4_ibm_measurement_visible_symmetry.py analyze
```

Recorded K=8 IBM hardware 10-seed validation:

```bash
python3 experiments/paper_experiments/run_exp4_ibm_k8_10seed_hardware.py
```

## Checked Counts

| Experiment | Rows |
|---|---:|
| Exp. 1 fixed-budget 61-feature | 2880 |
| Exp. 1 legacy rich-O factorial | 11520 |
| Exp. 1 legacy realistic-K | 4800 |
| Exp. 2 low-data QRC/ESN | 16800 |
| Exp. 2 matched KS K=8 | 2160 |
| Exp. 3 quantum/RF | 194400 |
| Exp. 4 simulated measurement control | 1080 |
| Exp. 4 IBM hardware K=8 validation | 10 seed rows / 3300 circuits |
| Exp. 5 spin-ring validation | 69120 |
| Exp. 5 realistic-K | 46080 |
| Exp. 6 O-budget trials | 3780 |
| Exp. 7 WeatherBench trials | 600 |
