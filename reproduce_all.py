#!/usr/bin/env python3
"""Regenerate paper tables and build the short and extended PDF editions.

Figures are committed under ``paper/qai2026/gfx/`` and are regenerable from their
individual scripts (see ``README.md`` and
``experiments/paper_experiments/REPRODUCE.md``).
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PKG = ROOT / "experiments" / "paper_experiments"
PAPER = ROOT / "paper" / "qai2026"


def choose_python() -> Path:
    candidates = []
    if os.environ.get("PYTHON_BIN"):
        candidates.append(Path(os.environ["PYTHON_BIN"]))
    candidates.extend(
        [
            ROOT / ".venv" / "bin" / "python",
            Path.home() / "miniconda3" / "bin" / "python",
            Path(sys.executable),
        ]
    )
    probe = "import numpy, scipy, pandas, matplotlib, sklearn"
    for candidate in candidates:
        if not candidate.exists():
            continue
        result = subprocess.run(
            [str(candidate), "-c", probe],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if result.returncode == 0:
            return candidate
    raise RuntimeError(
        "No Python with required packages found. Install requirements.txt or set PYTHON_BIN."
    )


PY = choose_python()


def run(cmd: list[str], cwd: Path = ROOT) -> None:
    print(f"+ {' '.join(str(c) for c in cmd)}", flush=True)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(PKG)
    subprocess.run([str(c) for c in cmd], cwd=cwd, env=env, check=True)


def main() -> None:
    # 1. Regenerate the checked LaTeX tables from the CSV summaries.
    run([PY, PKG / "make_paper_tables.py"])
    # 2. Build the primary six-page and extended eight-page manuscript pairs.
    manuscripts = (
        "main_6page.tex",
        "main_6page_anonymous.tex",
        "main.tex",
        "main_anonymous.tex",
    )
    for tex in manuscripts:
        run(
            ["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", tex],
            cwd=PAPER,
        )
    # 3. Keep the checkout tidy while preserving the four built PDFs.
    for tex in manuscripts:
        run(["latexmk", "-c", tex], cwd=PAPER)
    for bbl in PAPER.glob("*.bbl"):
        bbl.unlink()
    print("done: tables regenerated, all four PDFs built, intermediates cleaned")


if __name__ == "__main__":
    main()
