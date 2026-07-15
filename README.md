# Exploiting Symmetry in Quantum Reservoir Computing

Reproducibility package for the paper *Exploiting Symmetry in Quantum Reservoir
Computing*. The primary artifact is a concise six-page paper that retains the
core architecture, theorem, Figs. 1 to 3, factorial audit, practical controls,
hardware evidence, design implications, and limitations. An eight-page edition
preserves the extended evaluation, resource accounting, and tables. The
repository also contains the figure- and table-generating scripts and checked
scientific artifacts behind the reported figures and numerical results.

## Manuscript editions

| Edition | Identified PDF | Double-blind PDF | Purpose |
|---|---|---|---|
| Primary six-page paper | `paper/qai2026/main_6page.pdf` | `paper/qai2026/main_6page_anonymous.pdf` | Clear submission-focused account with Figs. 1--3 and no tables. |
| Extended eight-page paper | `paper/qai2026/main.pdf` | `paper/qai2026/main_anonymous.pdf` | Full evaluation, additional figures, and tables. |

Both six-page papers include Appendix A. The identified edition links to the
GitHub repository, while the double-blind edition links to its anonymous
4open.science mirror. The anonymous PDFs omit author-identifying links.

## Repository layout

- `paper/qai2026/` — manuscript sources, bibliography, TikZ source, figures
  (`gfx/`), and the four built PDFs listed above. The concise edition uses
  `main_6page*.tex` and `txt6/`; the extended edition uses `main*.tex` and
  `txt/`.
- `experiments/paper_experiments/` — the figure/table scripts, the experiment
  runners, and the checked summary CSVs for each experiment.
- `reproduce_all.py` — regenerates the generated tables from the checked CSVs and
  rebuilds all four PDFs.
- `scripts/validate_handoff.py` and `ARTIFACT_CHECKSUMS.sha256` — verify the
  archive structure, portability, headline-result anchors, PDF metadata,
  anonymity, and byte-level integrity of checked scientific artifacts.
- `Makefile` — short setup, reproduction, validation, checksum, and cleanup
  targets. Run `make` to list them.
- `HANDOFF.md` — current manuscript state, cross-computer setup, verification,
  and submission guidance.
- `ANONYMOUS_REVIEW.md` — safe preparation of a dedicated double-blind mirror
  without identified binary PDFs.
- `requirements.txt` / `environment.yml` — exact core paper-build environment.
- `requirements-weather.txt` and `requirements-hardware.txt` — pinned optional
  environments for raw-data and live-hardware reruns.
- `CITATION.cff`, `LICENSE`.

## Reproduce

```bash
python3 -m pip install -r requirements.txt   # or: conda env create -f environment.yml
python3 reproduce_all.py                      # regenerates tables, builds all four PDFs
python3 scripts/validate_handoff.py           # verifies the complete handoff
```

The paper build needs a LaTeX installation with `latexmk`.

The command above reproduces the manuscript artifacts from the checked summary
data. Optional experiment reruns use separate pinned environments:

```bash
python3 -m pip install -r requirements-weather.txt  # WeatherBench NetCDF rerun
python3 -m pip install -r requirements-hardware.txt # live IBM rerun
```

## Figure and table sources

Figures are committed under `paper/qai2026/gfx/`; each is regenerable by running
its script from `experiments/paper_experiments/` (outputs land in the gitignored
`publication_figures/`, then `sync_paper_figures.py` copies them into `gfx/`).
The primary six-page paper uses Figs. 1--3; the remaining objects belong to the
extended edition.

| Object | Source |
|---|---|
| Fig. 1 (pipeline) | `paper/qai2026/tikz/main_symmetry_pipeline.tex` → `gfx/main.pdf` |
| Fig. 2 (equivariance) | `plot_equivariance_demo.py` |
| Fig. 3 (E/H/O/R audit) | `plot_publication_figures.py` (`exp1_minimal_orbit_full_61/`) |
| Fig. 4 (O-budget control) | `plot_publication_figures.py` (`exp6_measurement_budget_control/`) |
| Fig. 5 (WeatherBench) | `plot_weatherbench_dataefficiency.py` (`exp7_weatherbench_realdata_stress/`) |
| Table III (E/H/O/R) | `make_paper_tables.py` → `paper/qai2026/txt/generated_exp1_ehor_summary.tex` |
| Readout controls (Sec. VI-A) | `run_exp8_readout_controls.py` → `exp8_readout_controls/` |
| Repository checks (Sec. VI-A) | `make_classical_ridge_control.py`, `make_span_basis_control.py` |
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
`weatherbench_seed_bootstrap.py`; exact core and optional software environments
are recorded in the three requirements files and `environment.yml`; archived
hardware counts live in the per-seed `exp4` directories.

## Data and hardware notes

- The IBM K=8 10-seed hardware validation (Advection, `ibm_marrakesh`) is checked
  in under `experiments/paper_experiments/exp4_measurement_visible_symmetry/`
  (per-seed raw counts, calibration, provenance, and the seed-level summary that
  gives the +31.8% gain). A live rerun needs IBM credentials and an available
  backend.
- The WeatherBench2/ERA5 stress test reads a prepared NetCDF cache that is not
  committed. `prepare_weatherbench2_subset.py` reconstructs the exact public
  subset and verifies its recorded SHA256. The checked sweep summaries remain
  sufficient to rebuild Fig. 5 and audit the reported statistics without the
  external cache.
- A few large raw trial files are regenerable from the runners and are kept out
  of the repository (see `.gitignore`).
- The package supports auditability of the reported results; it makes no
  hardware quantum-advantage claim.

## Citation and license

Cite the paper and repository via `CITATION.cff`. The software code is released
under the MIT License (`LICENSE`). The manuscript, figures, and checked
experimental outputs are included for scientific review and reproducibility.
Their inclusion does not override venue policies or licenses attached to
third-party source data.
