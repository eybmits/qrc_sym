# Exploiting Symmetry in Quantum Reservoir Computing

Code, saved results, and paper sources for **Exploiting Symmetry in Quantum
Reservoir Computing** (2026), accepted at [IEEE QAI 2026](https://attend.ieee.org/qai-2026/).

[![Reproduction checks](https://github.com/eybmits/qrc-symmetry/actions/workflows/validate.yml/badge.svg)](https://github.com/eybmits/qrc-symmetry/actions/workflows/validate.yml)

[Paper on arXiv](https://arxiv.org/abs/2607.01187) ·
[Six-page PDF](paper/qai2026/main_6page.pdf) ·
[Extended PDF](paper/qai2026/main.pdf) ·
[Detailed reproduction guide](experiments/paper_experiments/REPRODUCE.md)

A prediction problem can have a symmetry: for example, shifting every sensor
around a ring should shift the prediction in the same way. This project keeps
that symmetry through the input encoding, quantum reservoir, measurements, and
classical readout. It studies when this helps learning, using simulations,
archived IBM hardware measurements, and a fixed subset of real weather data.
The results are comparisons within the tested QRC designs; they do not establish
quantum advantage or a general weather-forecasting advantage.

## Start here

You can check the saved results and run one small paper experiment on your own
computer. This needs Python 3.13 and the packages below. It does not need a
quantum computer, an IBM account, a weather-data download, or LaTeX.

```bash
git clone https://github.com/eybmits/qrc-symmetry.git
cd qrc-symmetry
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/check_reproduction.py
```

On Windows, activate with `.venv\Scripts\activate` in Command Prompt. The Python
commands also work in a Conda environment; see [environment.yml](environment.yml).
The shell helpers for the large experiment sweeps need Bash (for example, WSL).

The check recomputes the 16-row factorial summary, the paper table, the IBM
10-seed statistics, and the WeatherBench confidence intervals from saved data.
It then simulates Advection K=8, seed 0, with the paper's 100/80/160
train/validation/test split and compares all 16 configurations with the saved
paper rows. Success ends with `Reproduction checks passed`. Allow a few minutes;
this is a regression check of one paper seed, not the complete experimental sweep.
Use `--cached-only` to skip the simulation. Both modes leave the checked results
unchanged.

## Choose what to reproduce

| Goal | Command from the repository root | What it does |
|---|---|---|
| Check numbers and run one paper seed | `python scripts/check_reproduction.py` | Recompute saved summaries and check one exact paper experiment. |
| Check the archive and PDFs | `python scripts/validate_handoff.py` | Verify hashes, result anchors, source syntax, PDF metadata, and 6/8-page counts. Requires Poppler. |
| Rebuild all four paper PDFs | `python reproduce_all.py` | Regenerate the table and compile the paper using the saved figure PDFs. Requires LaTeX and `latexmk`. |
| Regenerate Figs. 2–5 and all paper PDFs | `python reproduce_all.py --figures` | Also run the plotting scripts and the Fig. 2 simulation. |
| Regenerate Figs. 2–5 without paper compilation | `python reproduce_all.py --figures --no-pdf` | Create plots and the table; no manuscript LaTeX build. |
| Rerun the complete experiments | See [REPRODUCE.md](experiments/paper_experiments/REPRODUCE.md) | Larger simulations; weather input and live hardware have separate requirements. |

The PDF and figure rebuild commands overwrite their generated files. Use a
separate clone if you want to compare with the original release. Generated PDF
bytes may vary with fonts, plotting libraries, LaTeX versions, and timestamps.
The checksum ledger records the **shipped artifacts**, not a promise that every
rebuild produces identical PDF bytes. Do not refresh it just to hide a mismatch.

For Ubuntu/Debian, the paper and PDF-check tools can be installed with:

```bash
sudo apt-get install latexmk poppler-utils texlive-fonts-recommended \
  texlive-latex-extra texlive-pictures texlive-publishers
```

On macOS, use a full TeX distribution such as MacTeX and install Poppler
(`brew install poppler`). The recorded reference build used Python 3.13.2,
TeX Live 2025, pdfTeX 1.40.27, and latexmk 4.86a. Core Python package versions
are pinned in [requirements.txt](requirements.txt).

## Find the evidence behind the paper

E/H/O/R names four choices: **E** ties the input encoding across sensors;
**H** ties the reservoir parameters; **O** keeps measurements in a consistent
cyclic order; **R** shares the readout across sensors. `1111` enables all four;
`0000` is the untied baseline. All factorial configurations use 61 features per
sensor, including the bias.

The paths below are under [experiments/paper_experiments](experiments/paper_experiments/).

| Paper result or object | Saved input | How to check or regenerate it |
|---|---|---|
| Factorial audit, Fig. 3, extended Table III; 40.1% mean gain for `1111` | `exp1_minimal_orbit_full_61/exp1_trials.csv` and `minimal_orbit_ehor_summary.csv` | `scripts/check_reproduction.py` recomputes the summary; `plot_publication_figures.py` and `make_paper_tables.py` generate the figure/table. |
| Equivariance demonstration, Fig. 2 | Deterministic Advection setup in `plot_equivariance_demo.py` | Run that script; it simulates the reservoir. |
| Equal measurement-budget control, extended Fig. 4 | `exp6_measurement_budget_control/exp6_budget_curve.csv` | `plot_publication_figures.py` |
| IBM Advection K=8; 31.8% relative gain | Per-seed `exp4_measurement_visible_symmetry/hardware_ibm_advection_k8*/` records and `hardware_ibm_advection_k8_10seed_train12_val6_test12_256/hardware_10seed_summary.csv` | `scripts/check_reproduction.py` recomputes the 10-seed aggregate. Raw counts and calibration records are included. |
| WeatherBench, extended Fig. 5; 5.608% full-sweep mean gain | `exp7_weatherbench_realdata_stress/dataefficiency/datasweep_paired.csv` | `plot_weatherbench_dataefficiency.py`; the quick check recomputes the seed-cluster confidence intervals. |
| Readout and classical controls | `exp8_readout_controls/` | [Control guide](experiments/paper_experiments/exp8_readout_controls/README.md) |
| Dissipative spin-ring support | `exp5_dissipative_spin_ring_realistic_k/` | [Spin-ring guide](experiments/paper_experiments/exp5_dissipative_spin_ring_realistic_k/README.md) |

The 40.1% factorial endpoint, 31.8% hardware comparison, and 5.608% weather result
use different experiments and baselines. They should not be interpreted as one
common effect size. Weather confidence intervals resample whole reservoir seeds;
they describe reservoir variation on the fixed data window, not uncertainty over
years or climates. The conservative weather subset has a separate 3.621% result.

## Repository map

- [paper/qai2026](paper/qai2026/) — LaTeX sources and built PDFs. `main_6page.pdf`
  is the concise paper; `main.pdf` is the extended edition. Historical anonymous
  copies are retained alongside them. Figure 1 is a TikZ diagram under `tikz/`.
- [experiments/paper_experiments](experiments/paper_experiments/) — models,
  datasets, experiment scripts, saved results, and per-experiment notes.
- [scripts/check_reproduction.py](scripts/check_reproduction.py) — numerical checks
  and a paper-seed simulation.
- [scripts/validate_handoff.py](scripts/validate_handoff.py) and
  [ARTIFACT_CHECKSUMS.sha256](ARTIFACT_CHECKSUMS.sha256) — integrity and packaging checks.
- [HANDOFF.md](HANDOFF.md) — validation record and maintenance notes.
- [Makefile](Makefile) — optional shortcuts; run `make` to list them.

## Data and hardware requirements

Saved results are included for offline analysis. The exact WeatherBench2/ERA5
NetCDF subset is not included; [the preparation guide](experiments/paper_experiments/exp7_weatherbench_realdata_stress/README.md)
explains its public source, selection, and checksum. Install
[requirements-weather.txt](requirements-weather.txt) only for that rerun.
Some large simulation trial files are excluded but can be regenerated.

Archived IBM results can be analyzed without credentials. A **new hardware run**
is a separate, explicit operation requiring
[requirements-hardware.txt](requirements-hardware.txt), an IBM account, an
available backend, and QPU resources. Hardware noise and calibration change, so a
new run need not match archived measurements. The quickstart and CI submit no
hardware jobs.

## Cite and reuse

Please cite [the paper](https://arxiv.org/abs/2607.01187).
[CITATION.cff](CITATION.cff) contains the authors and machine-readable citation.

```bibtex
@article{baumann2026symmetryqrc,
  title = {Exploiting Symmetry in Quantum Reservoir Computing},
  author = {Baumann, Markus and Poppel, Michael and Gabor, Thomas and Zorn, Maximilian
            and Linnhoff-Popien, Claudia and Stein, Jonas},
  year = {2026},
  eprint = {2607.01187},
  archivePrefix = {arXiv},
  doi = {10.48550/arXiv.2607.01187}
}
```

Software is covered by the existing [MIT License](LICENSE). The manuscript,
figures, and experimental outputs are provided for scientific reproducibility;
third-party data and venue materials retain their applicable terms.
