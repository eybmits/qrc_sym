#!/usr/bin/env python3
"""Regenerate paper tables and build the short and extended PDF editions.

Figures are committed under ``paper/qai2026/gfx/`` and are regenerable from their
individual scripts (see ``README.md`` and
``experiments/paper_experiments/REPRODUCE.md``).
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PKG = ROOT / "experiments" / "paper_experiments"
PAPER = ROOT / "paper" / "qai2026"


def choose_python() -> str:
    candidates = [os.environ.get("PYTHON_BIN"), sys.executable]
    probe = "import numpy, scipy, pandas, matplotlib"
    for candidate in candidates:
        if not candidate:
            continue
        try:
            result = subprocess.run(
                [candidate, "-c", probe],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except OSError:
            continue
        if result.returncode == 0:
            return candidate
    raise RuntimeError(
        "Neither PYTHON_BIN nor the active Python has the core requirements. "
        "Install requirements.txt in the active environment or set PYTHON_BIN."
    )


def run(cmd: list[str], cwd: Path = ROOT) -> None:
    print(f"+ {' '.join(str(c) for c in cmd)}", flush=True)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(PKG)
    subprocess.run([str(c) for c in cmd], cwd=cwd, env=env, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--figures", action="store_true",
        help="also regenerate Figs. 2–5 and copy them into the paper (Fig. 2 runs a simulation)",
    )
    parser.add_argument(
        "--no-pdf", action="store_true",
        help="generate tables and any requested figures without building the manuscripts",
    )
    args = parser.parse_args()
    py = choose_python()
    if not args.no_pdf and shutil.which("latexmk") is None:
        parser.error("latexmk is required for PDFs; install a LaTeX distribution or use --no-pdf")

    if args.figures:
        for script in (
            "plot_equivariance_demo.py",
            "plot_publication_figures.py",
            "plot_weatherbench_dataefficiency.py",
            "sync_paper_figures.py",
        ):
            run([py, PKG / script])
    run([py, PKG / "make_paper_tables.py"])
    if args.no_pdf:
        print("done: tables regenerated" + (", Figs. 2–5 regenerated" if args.figures else ""))
        return
    # Build the primary six-page and extended eight-page manuscript pairs.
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
    for cache in sorted(ROOT.rglob("__pycache__"), reverse=True):
        if not {".git", ".venv", "venv", "env"}.intersection(cache.relative_to(ROOT).parts):
            shutil.rmtree(cache)
    print("done: tables regenerated, all four PDFs built, intermediates cleaned")


if __name__ == "__main__":
    main()
