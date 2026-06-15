# QRC Symmetry Placement

Reproducibility package for the paper:

`Measurement-Visible Symmetry Placement in Quantum Reservoir Computing`

## Contents

- `paper/v3_final/symqrc_paper_v3/`: LaTeX manuscript, bibliography, figures, and built PDF.
- `experiments/paper_experiments/`: experiment code, checked result tables, figure scripts, and validator.

## Reproduce

```bash
pip install -r requirements.txt
python3 experiments/paper_experiments/plot_prediction_traces.py
python3 experiments/paper_experiments/plot_publication_figures.py
python3 experiments/paper_experiments/sync_paper_figures.py
python3 experiments/paper_experiments/validate_package.py
```

Build the paper:

```bash
cd paper/v3_final/symqrc_paper_v3
pdflatex main
bibtex main
pdflatex main
pdflatex main
```

Expected validator output:

```text
package validation passed
```

Detailed commands are in `experiments/paper_experiments/REPRODUCE.md`.
