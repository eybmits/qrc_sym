"""Copy selected publication PDFs into the paper graphics directory."""

from __future__ import annotations

import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
PUBLICATION_FIGURES = ROOT / "publication_figures"
PAPER_GFX = REPO / "paper" / "v3_final" / "symqrc_paper_v3" / "gfx"

SELECTED_PDFS = [
    "fig-timeseries.pdf",
    "fig-exp1-realistic-k-composite.pdf",
    "fig-exp2-realistic-k-matched-esn.pdf",
    "fig-exp3-lorenz96-k10-composite.pdf",
    "fig-exp5-dissipative-spin-ring-realistic-k.pdf",
]


def main() -> None:
    PAPER_GFX.mkdir(parents=True, exist_ok=True)
    for name in SELECTED_PDFS:
        src = PUBLICATION_FIGURES / name
        dst = PAPER_GFX / name
        if not src.exists():
            raise FileNotFoundError(f"missing source figure: {src}")
        if src.stat().st_size == 0:
            raise ValueError(f"empty source figure: {src}")
        shutil.copyfile(src, dst)
        print(f"copied {src.relative_to(REPO)} -> {dst.relative_to(REPO)}")


if __name__ == "__main__":
    main()
