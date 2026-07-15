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
python3 scripts/validate_handoff.py
```

This core environment rebuilds the checked paper artifacts. Install
`requirements-weather.txt` only for WeatherBench NetCDF reruns and
`requirements-hardware.txt` only for live IBM runs.

The repository is currently private. Authenticate with the GitHub account that
has access before cloning. Do not change visibility during double-blind review.

## Verification

`python3 reproduce_all.py` regenerates the checked LaTeX tables and builds all
four PDFs. `python3 scripts/validate_handoff.py` then checks source syntax,
structured data, portability, artifact checksums, result anchors, page counts,
PDF metadata, links, and anonymity. The equivalent short workflow is
`make reproduce validate`. A successful run produces the following page counts.

The reference handoff build uses Python 3.13.2 with the exact package versions
in `requirements.txt`, together with TeX Live 2025, pdfTeX 1.40.27, and
latexmk 4.86a. Newer compatible environments may also work, but the pinned
reference environment is the reproducible baseline.

- `main_6page.pdf` and `main_6page_anonymous.pdf` have 6 pages.
- `main.pdf` and `main_anonymous.pdf` have 8 pages.

The detailed experiment rerun map is in
`experiments/paper_experiments/REPRODUCE.md`. Some live hardware and large-data
reruns require external credentials or caches. In particular, the repository
does not distribute the prepared WeatherBench NetCDF. The checked summaries are
sufficient to rebuild and audit the committed paper artifacts without those
external resources. For a raw-data rerun,
`experiments/paper_experiments/prepare_weatherbench2_subset.py` reconstructs and
checks the exact public WeatherBench2 subset.

## Submission and release

- Use `main_6page_anonymous.pdf` for double-blind submission.
- Use `main_6page.pdf` for an identified camera-ready or public release.
- Follow `ANONYMOUS_REVIEW.md` when refreshing the double-blind repository
  mirror. Never expose the identified binary PDFs through that mirror.
- External check on 2026-07-16: the anonymous URL returned `401 not_connected`.
  Reconnect the source repository in Anonymous GitHub, configure the identified
  PDFs as excluded binary files, and verify the result in a signed-out browser
  before submission.
- Before making the repository public, confirm that double-blind review has
  ended and that the venue permits the repository link.
- Citation metadata is in `CITATION.cff`. `LICENSE` applies to the software
  code. Manuscript and third-party-data reuse remains subject to the relevant
  venue and upstream terms.
