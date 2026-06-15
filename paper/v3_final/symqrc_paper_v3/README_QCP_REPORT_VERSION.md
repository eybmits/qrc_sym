# SymQRC manuscript package

This package contains the manuscript **"Measurement-Visible Symmetry Placement in Quantum Reservoir Computing"** in an IEEEtran/QCP-style LaTeX structure.

The source is organized as follows: `main.tex` contains the document shell, section inputs are stored in `txt/`, figure assets are stored in `gfx/`, TikZ snippets are stored in `tikz/`, and references are stored in `references.bib`. The main text is internally aligned to the final experimental scope: three simulation experiments over three cyclic dataset families---Lorenz--96, periodic advection, and Kuramoto--Sivashinsky---with `K = 6, 8, 10, 12` variants.

Compile locally with:

```bash
pdflatex main
bibtex main
pdflatex main
pdflatex main
```

The final figure PDFs referenced by the manuscript are:

- `gfx/fig-exp1.pdf`
- `gfx/fig-exp2.pdf`
- `gfx/fig-exp3.pdf`
- `gfx/fig-timeseries.pdf`
- `gfx/main.pdf`

The helper `make_figures.py` validates that the externally supplied compact figure PDFs are present and can optionally refresh PNG previews when `pdftocairo` is available.
