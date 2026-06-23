# qrc_exploiting_symmetry

Reproducibility package for the QRC symmetry-placement paper:

`Exploiting Symmetry in Quantum Reservoir Computing`

The repository contains the anonymous QAI-style manuscript, checked experiment
artifacts, figure renderers, generated tables, checksums, and validation scripts
needed to audit the paper from saved CSVs.

## Repository Layout

- `paper/qai2026/`: IEEE/QAI manuscript source, bibliography, paper figures, and built `main.pdf`.
- `experiments/paper_experiments/`: authoritative experiment package used by the paper.
- `experiments/final_reviewer_experiments/`: retained legacy audit material; not the active paper pipeline.
- `reproduce_all.py`: one-command rebuild of paper-facing figures, generated tables, checksums, validation, and PDF.

## Reproduce The Paper Package

Install dependencies with either `requirements.txt` or `environment.yml`, then run:

```bash
python3 reproduce_all.py
```

Expected validator output:

```text
package validation passed
```

The command regenerates paper-facing figures/tables from checked CSVs, syncs
figures into `paper/qai2026/gfx/`, rebuilds `paper/qai2026/main.pdf`, writes
checksums, and validates the artifact manifest.

## Manual Build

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

Detailed commands and artifact counts are in
`experiments/paper_experiments/REPRODUCE.md`.
