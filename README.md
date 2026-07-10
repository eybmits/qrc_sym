# Exploiting Symmetry in Quantum Reservoir Computing

Reproducibility package for the paper *Exploiting Symmetry in Quantum Reservoir
Computing*. It contains the manuscript source and both built PDFs, the figure-
and table-generating scripts, and the checked CSV summaries that back every
reported figure and number.

## Repository layout

- `paper/qai2026/` — manuscript source, bibliography, TikZ source, figures
  (`gfx/`), and the built PDFs: `main.pdf` (identified) and `main_anonymous.pdf`
  (double-blind).
- `experiments/paper_experiments/` — the figure/table scripts, the experiment
  runners, and the checked summary CSVs for each experiment.
- `reproduce_all.py` — regenerates the generated tables from the checked CSVs and
  rebuilds both PDFs.
- `requirements.txt` / `environment.yml` — Python dependencies.
- `CITATION.cff`, `LICENSE`.

## Reproduce

```bash
python3 -m pip install -r requirements.txt   # or: conda env create -f environment.yml
python3 reproduce_all.py                      # regenerates tables, builds both PDFs
```

The paper build needs a LaTeX installation with `latexmk`.

## Figure and table sources

Figures are committed under `paper/qai2026/gfx/`; each is regenerable by running
its script from `experiments/paper_experiments/` (outputs land in the gitignored
`publication_figures/`, then `sync_paper_figures.py` copies them into `gfx/`).

| Object | Source |
|---|---|
| Fig. 1 (pipeline) | `paper/qai2026/tikz/main_symmetry_pipeline.tex` → `gfx/main.pdf` |
| Fig. 2 (equivariance) | `plot_equivariance_demo.py` |
| Fig. 3 (E/H/O/R audit) | `plot_publication_figures.py` (`exp1_minimal_orbit_full_61/`) |
| Fig. 4 (O-budget control) | `plot_publication_figures.py` (`exp6_measurement_budget_control/`) |
| Fig. 5 (WeatherBench) | `plot_weatherbench_dataefficiency.py` (`exp7_weatherbench_realdata_stress/`) |
| Table III (E/H/O/R) | `make_paper_tables.py` → `paper/qai2026/txt/generated_exp1_ehor_summary.tex` |
| Readout controls (Sec. VI-A) | `run_exp8_readout_controls.py` → `exp8_readout_controls/` |
| Repository checks (Sec. VI-A) | `make_classical_ridge_control.py` (oracle reindexing + classical cyclic ridge) |
| WeatherBench CIs (Sec. VI-E) | `weatherbench_seed_bootstrap.py` (seed-cluster bootstrap) |

Detailed rerun commands and the per-experiment source map are in
`experiments/paper_experiments/REPRODUCE.md`.

## Reproducibility details

The paper defers exact details to this repository. Where to find them:
data indices and split conventions are fixed in `datasets.py` and each
experiment's `metadata.json`; encoding, reservoir, and the 61 observable
templates are defined in `ehor_factorial_features.py` (digital audit) and
`run_exp5_dissipative_spin_ring_validation.py` (dissipative ring); seed
pairing and derivations are documented in the runners (all randomness stems
from named integer seeds; the audit and the readout controls are
seed-paired, with anchors reproducing `exp1_trials.csv` exactly under the
audit's 100/80/160 split); statistical conventions (Wilcoxon,
Benjamini-Hochberg per experiment table, bootstrap seeds, win rates, both
gain estimators) are implemented in `statistics_utils.py` and
`weatherbench_seed_bootstrap.py`; software versions are pinned in
`requirements.txt` / `environment.yml`; archived hardware counts live in
the per-seed `exp4` directories.

## Data and hardware notes

- The IBM K=8 10-seed hardware validation (Advection, `ibm_marrakesh`) is checked
  in under `experiments/paper_experiments/exp4_measurement_visible_symmetry/`
  (per-seed raw counts, calibration, provenance, and the seed-level summary that
  gives the +31.8% gain). A live rerun needs IBM credentials and an available
  backend.
- The WeatherBench2/ERA5 stress test reads a large prepared NetCDF cache that is
  not committed; the checked sweep summaries are sufficient to rebuild Fig. 5.
- A few large raw trial files are regenerable from the runners and are kept out
  of the repository (see `.gitignore`).
- The package supports auditability of the reported results; it makes no
  hardware quantum-advantage claim.

## Citation and license

Cite the paper and repository via `CITATION.cff`. Code is released under the MIT
License (`LICENSE`); the manuscript text, figures, and checked experimental
outputs are provided for scientific reproducibility.
