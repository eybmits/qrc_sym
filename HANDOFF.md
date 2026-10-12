# Reproducibility and maintenance notes

This is the public research package for *Exploiting Symmetry in Quantum
Reservoir Computing*, accepted at IEEE QAI 2026. Start with the
[README](README.md) for setup and use
[REPRODUCE.md](experiments/paper_experiments/REPRODUCE.md) for the experiment map.

## Included paper editions

| File under `paper/qai2026/` | Pages | Role |
|---|---:|---|
| `main_6page.pdf` | 6 | Concise, identified paper; Figs. 1–3 and Appendix A. |
| `main.pdf` | 8 | Extended, identified paper; additional figures and tables. |
| `main_6page_anonymous.pdf` | 6 | Historical anonymous edition. |
| `main_anonymous.pdf` | 8 | Historical anonymous extended edition. |

The public entry point is [arXiv:2607.01187](https://arxiv.org/abs/2607.01187).
The repository PDFs are named manuscript editions, not a claim that their bytes
match the current arXiv download or the eventual publisher version. The anonymous
mirror instructions in [ANONYMOUS_REVIEW.md](ANONYMOUS_REVIEW.md) are retained as
historical maintenance documentation; the public release uses this identified
repository.

## Checks to run after a change

In an activated Python 3.13 environment with `requirements.txt` installed:

```bash
python scripts/check_reproduction.py
python scripts/validate_handoff.py
python reproduce_all.py
python scripts/validate_handoff.py
git diff --check
```

`check_reproduction.py` independently recomputes summaries from saved trial/seed
records, then runs the exact Advection K=8 seed-0 factorial experiment. It checks
all 16 configurations against the archived rows. This bounded simulation checks
the model/data/readout path; it is not a rerun of all 100 seeds and nine settings.
`--cached-only` omits that simulation.

`validate_handoff.py` checks syntax, artifact readability, SHA-256 integrity,
portable paths, headline anchors, and metadata/page counts of all four PDFs. It
needs Poppler (`pdfinfo` and `pdftotext`). It does not prove the scientific claims
or test every experiment runner.

`reproduce_all.py` rebuilds the table and all four manuscripts using saved
figures. Add `--figures` to regenerate Figs. 2–5, including the Fig. 2 simulation.
This overwrites generated files, so run a figure rebuild in a disposable clone
when comparing with the release. `--no-pdf` skips manuscript compilation.

The checksum ledger describes the released scientific data and figure files.
A regenerated figure can have different PDF metadata, fonts, or serialization
without a changed numerical result. Compare the data and rendered figure before
intentionally updating a scientific artifact. Never refresh checksums solely to
make a failing check pass.

## Validation boundary

The public-readiness check records and CI cover the pinned core Python stack,
cached numerical recomputation, one exact paper-seed simulation, figure
regeneration, and compilation of the four manuscript editions. The reference
manuscript build uses Python 3.13.2, TeX Live 2025, pdfTeX 1.40.27, and latexmk
4.86a. CI uses Python 3.13 on Ubuntu; PDF bytes need not match across TeX versions.

The complete simulation sweeps, a new WeatherBench raw-data download/full sweep,
and new IBM hardware jobs are separate operations and are not part of ordinary
validation. The prepared WeatherBench cache is external, with reconstruction
instructions and its exact hash recorded in the dataset guide. IBM raw counts,
calibration, and seed-level results are archived. A new QPU run has different
calibration/noise and may use a different available backend.

Local release check on 2026-10-13 (Python 3.13.2, pinned core packages): all
numerical reproduction checks passed, including the 16 simulated seed-0 rows.
The original package passed all 40 handoff checks and all 268 artifact hashes.
In a separate copy, Figs. 2–5 regenerated and all four manuscripts compiled;
the rebuilt PDFs passed 19 PDF checks. The standalone Fig. 1 TikZ source also
compiled. The rebuilt six-page paper was rendered and visually compared with
the original; layout and figures were intact. The release keeps the original
paper PDFs and scientific artifacts unchanged.
A source-only copy also passed all 40 checks before and after the default PDF
rebuild, including with Git absent from `PATH` during validation.

## Maintainer checklist

1. Keep original data, seeds, and paper files unchanged during documentation fixes.
2. Run the checks above after code or numerical changes; inspect any changed
   scientific outputs before updating their checksum ledger.
3. Keep README paths and figure/table mappings synchronized with the scripts.
4. Check a fresh Git clone and a source archive when changing setup or paths.
5. Check the resulting GitHub Actions run after pushing; a local pass is not a
   remote CI result.

The code license remains in [LICENSE](LICENSE), and citation metadata remains in
[CITATION.cff](CITATION.cff). Dataset terms and publisher permissions are separate
from the software license.
