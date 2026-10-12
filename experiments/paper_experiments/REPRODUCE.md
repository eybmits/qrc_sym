# Reproduction

Run all commands from the repository root unless stated otherwise.

## Environment

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
# or:
conda env create -f environment.yml
conda activate qrc-symmetry-placement
```

The core file is sufficient for rebuilding the checked paper artifacts. Install
`requirements-weather.txt` for WeatherBench data reruns and
`requirements-hardware.txt` for live IBM execution. All three files use exact
versions from the verified environments.

The paper build additionally requires a LaTeX installation with `latexmk`.
PDF inspection needs Poppler (`pdfinfo` and `pdftotext`). Installation examples
are in the root [README](../../README.md).

## First check: saved numbers and one paper seed

```bash
python scripts/check_reproduction.py
```

This leaves the released scientific artifacts unchanged. It rebuilds the full
16-row factorial summary from `exp1_trials.csv`, checks the generated LaTeX table,
recomputes the IBM 10-seed statistics from the archived seed pairs, and recomputes
both WeatherBench estimates and seed-cluster confidence intervals. It then
simulates the paper's Advection K=8 seed 0 with the original 100/80/160 split and
checks all 16 configurations. It requires no LaTeX, network access, or hardware.
Use `--cached-only` to omit the simulation. A successful run ends with
`Reproduction checks passed`. This bounded check does not rerun the full study.

Numerical comparisons of saved summaries use relative tolerance `1e-10` and
absolute tolerance `1e-12`; the simulated paper rows use `1e-7` and `1e-10` to
allow small floating-point differences across BLAS/platforms. The tolerances
measure numerical agreement, not statistical significance.

## One-command rebuild

```bash
python3 reproduce_all.py
```

This regenerates the checked LaTeX tables from the summary CSVs and builds all
four manuscript PDFs: the primary six-page pair (`main_6page.pdf` and
`main_6page_anonymous.pdf`) and the extended eight-page pair (`main.pdf` and
`main_anonymous.pdf`).

This default uses the saved figure PDFs. To regenerate Figs. 2–5 first:

```bash
python reproduce_all.py --figures
python scripts/validate_handoff.py --pdf-only
```

For tables and plots without manuscript compilation, use
`python reproduce_all.py --figures --no-pdf`. These commands overwrite generated
files; a separate clone is useful for comparison. Figure 1 is the separately
compiled TikZ diagram described below.

Run `python scripts/validate_handoff.py` on the original release to check the
checksum ledger as well as the PDFs. After regenerating figures, PDF hashes may
differ with metadata, fonts, or toolchain versions. `--pdf-only` checks the four
rebuilt manuscripts without comparing figure hashes. It does not replace the
original artifact-integrity check or the numerical check.

## Paper-facing source map

| Manuscript object | Reproduction source |
|---|---|
| Fig. 1 (pipeline) | `paper/qai2026/tikz/main_symmetry_pipeline.tex` → `paper/qai2026/gfx/main.pdf` |
| Fig. 2 (equivariance) | `plot_equivariance_demo.py` |
| Fig. 3 (E/H/O/R audit) | `plot_publication_figures.py` from `exp1_minimal_orbit_full_61/` |
| Fig. 4 (O-budget control) | `plot_publication_figures.py` from `exp6_measurement_budget_control/` |
| Fig. 5 (WeatherBench) | `plot_weatherbench_dataefficiency.py` from `exp7_weatherbench_realdata_stress/` |
| Table III (E/H/O/R) | `make_paper_tables.py` from `exp1_minimal_orbit_full_61/minimal_orbit_ehor_summary.csv` |
| Spin-ring gains | `exp5_dissipative_spin_ring_realistic_k/` summary CSVs |
| IBM hardware row | `exp4_measurement_visible_symmetry/hardware_ibm_advection_k8_10seed_train12_val6_test12_256/hardware_10seed_summary.csv` |

## Regenerate figures

From `experiments/paper_experiments/` (outputs land in the gitignored
`publication_figures/`; `sync_paper_figures.py` then copies them into
`paper/qai2026/gfx/`):

```bash
python3 plot_equivariance_demo.py            # Fig. 2 (runs the reservoir; a few minutes)
python3 plot_publication_figures.py          # Fig. 3 and Fig. 4
python3 plot_weatherbench_dataefficiency.py  # Fig. 5
python3 sync_paper_figures.py
```

For Fig. 1, compile the standalone TikZ source (requires `quantikz`), then copy
it to the path used by the manuscripts. From the repository root:

```bash
cd paper/qai2026/tikz
latexmk -pdf -interaction=nonstopmode -halt-on-error main_symmetry_pipeline.tex
cp main_symmetry_pipeline.pdf ../gfx/main.pdf
latexmk -c main_symmetry_pipeline.tex
cd ../../..
```

The plotted figures use the checked CSVs; Fig. 2 generates its deterministic
Advection data and reservoir features. The bootstrap summary JSON regenerated
by the weather plot should agree numerically with the shipped summary.

## IBM hardware validation

Re-derive the K=8 10-seed aggregate from the checked per-seed outputs (no hardware
needed):

```bash
python3 experiments/paper_experiments/run_exp4_ibm_k8_10seed_hardware.py --skip_run
```

This rewrites the aggregate CSVs and README. For a numerical check that preserves
those files, use `python scripts/check_reproduction.py --cached-only` instead.

A live hardware run needs IBM credentials, an available backend, and QPU
resources. It can submit jobs and is not part of the quickstart or CI:

```bash
python3 -m pip install -r requirements-hardware.txt
python3 experiments/paper_experiments/run_exp4_ibm_k8_10seed_hardware.py \
  --ibm_account default-ibm-quantum-platform \
  --backend ibm_marrakesh
```

The canonical wrapper prepares, submits, collects, analyzes, and aggregates
seeds 0 through 9. Use `--skip_run` only to rebuild the aggregate from the
archived per-seed outputs without submitting hardware jobs.

## Re-run experiments from scratch

The summary CSVs are committed for audit. Regenerating them from scratch is heavy
compute; the exact invocations used for the paper live in the runner scripts:

The full experiment wrappers can overwrite their target result folders. In
particular, `run_all_final_experiments.sh` resumes an existing audit by default.
For an independent digital rerun, use a new output directory and disable resume:

```bash
python experiments/paper_experiments/run_exp1_minimal_orbit_audit.py \
  --out_dir tmp/independent-digital-audit \
  --datasets Lorenz96_K8 Lorenz96_K10 Lorenz96_K12 \
    Advection_K8 Advection_K10 Advection_K12 \
    KuramotoSivashinsky_K8 KuramotoSivashinsky_K10 KuramotoSivashinsky_K12 \
  --n_seeds 100 --train_sizes 100 --n_val 80 --n_test 160 \
  --batch_size 180 --no_resume
```

The archived metadata records about 13,611 seconds for this digital sweep on the
original machine; that is a provenance value, not a runtime guarantee for a new
computer. The spin-ring and measurement-budget sweeps use larger grids. The
one-seed quick check above is the recommended first step.

Runner map:

- `run_all_final_experiments.sh` — the digital E/H/O/R audit.
- `run_exp8_readout_controls.py` — dense-readout and rotation-augmentation
  controls, seed-paired with the audit (anchors reproduce `exp1_trials.csv`
  exactly under the audit's 100/80/160 split).
- `weatherbench_seed_bootstrap.py` — seed-cluster bootstrap behind the
  WeatherBench confidence intervals (seeds are the independent unit).
- `make_classical_ridge_control.py` — repository checks cited in the
  evaluation: oracle reindexing (asserts inverse-scrambled features equal
  aligned features exactly) and the shared cyclic ridge on raw patches
  (writes `exp8_readout_controls/classical_cyclic_ridge.csv`).
- `make_span_basis_control.py` — span-versus-basis check: a seeded
  orthogonal recombination of the sensor slots preserves the measured span
  (and, exactly, the dense readout) while collapsing the shared readout
  (writes `exp8_readout_controls/span_basis_control.csv`).
- `run_realistic_k_experiments.sh` — the realistic-K spin-ring and O-budget runs.
- `prepare_weatherbench2_subset.py` — reconstructs the exact public
  WeatherBench2/ERA5 NetCDF subset and verifies its recorded SHA256. Install
  `requirements-weather.txt` first.
- `run_weatherbench_realdata_spin61.py` — the full WeatherBench2 stress test.
  Its defaults reproduce the 100-seed sweep over training sizes 10, 15, 20,
  30, 40, 60, and 80. The exact preparation and run commands are in
  `exp7_weatherbench_realdata_stress/README.md`.
