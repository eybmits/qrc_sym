"""Copy selected publication PDFs into the paper graphics directory."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
PUBLICATION_FIGURES = ROOT / "publication_figures"
PAPER_GFX = REPO / "paper" / "qai2026" / "gfx"

SELECTED_PDFS = [
    "fig-ring-equivariance.pdf",
    "fig-exp1-realistic-k-composite.pdf",
    "fig-exp6-measurement-budget-control.pdf",
    "fig-exp7-dataefficiency.pdf",
]


def _copy_selected(src_root: Path, dst_root: Path, names: list[str]) -> None:
    PAPER_GFX.mkdir(parents=True, exist_ok=True)
    for name in names:
        src = src_root / name
        dst = PAPER_GFX / name
        if not src.exists():
            raise FileNotFoundError(f"missing source figure: {src}")
        if src.stat().st_size == 0:
            raise ValueError(f"empty source figure: {src}")
        shutil.copyfile(src, dst)
        print(f"copied {src.relative_to(REPO)} -> {dst.relative_to(REPO)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Copy selected publication figures into the paper gfx directory.")
    args = parser.parse_args()
    _copy_selected(PUBLICATION_FIGURES, PAPER_GFX, SELECTED_PDFS)


if __name__ == "__main__":
    main()
