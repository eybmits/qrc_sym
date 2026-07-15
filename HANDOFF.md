# Project handoff

This repository is ready to continue on another computer and to package for
submission. The active work is on `main`.

## Current manuscript state

- The primary paper is the six-page edition at
  `paper/qai2026/main_6page.pdf`.
- The double-blind submission file is
  `paper/qai2026/main_6page_anonymous.pdf`.
- The extended eight-page edition remains available as `main.pdf` and
  `main_anonymous.pdf` in the same directory.
- The short paper retains Figs. 1 to 3. Figs. 2 and 3 use the full two-column
  width.
- Results distinguish the 40.1 percent factorial endpoint from the matched
  practical controls and include the practical design implications section.
- Both short papers contain the same reproducibility appendix. The named paper
  links to GitHub, while the anonymous paper links to the anonymous
  4open.science mirror and contains no author-identifying repository link.

## Continue on another computer

```bash
git clone https://github.com/eybmits/qrc-symmetry.git
cd qrc-symmetry
python3 -m pip install -r requirements.txt
python3 reproduce_all.py
```

The repository is currently private. Authenticate with the GitHub account that
has access before cloning. Do not change visibility during double-blind review.

## Verification

`python3 reproduce_all.py` is the canonical verification command. It
regenerates the checked LaTeX tables and builds all four PDFs. A successful run
produces the following page counts.

- `main_6page.pdf` and `main_6page_anonymous.pdf` have 6 pages.
- `main.pdf` and `main_anonymous.pdf` have 8 pages.

The detailed experiment rerun map is in
`experiments/paper_experiments/REPRODUCE.md`. Some live hardware and large-data
reruns require external credentials or caches, while the checked summaries are
sufficient to rebuild the committed paper artifacts.

## Submission and release

- Use `main_6page_anonymous.pdf` for double-blind submission.
- Use `main_6page.pdf` for an identified camera-ready or public release.
- Before making the repository public, confirm that double-blind review has
  ended and that the venue permits the repository link.
- Citation metadata and licensing are in `CITATION.cff` and `LICENSE`.
