#!/usr/bin/env python3
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent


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
        result = subprocess.run([str(candidate), "-c", probe], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if result.returncode == 0:
            return candidate
    raise RuntimeError("No Python with required packages found. Install requirements.txt or set PYTHON_BIN.")


PY = choose_python()


def run(cmd: list[str], cwd: Path = ROOT) -> None:
    print(f"+ {' '.join(cmd)}", flush=True)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "experiments" / "paper_experiments")
    subprocess.run(cmd, cwd=cwd, env=env, check=True)


def main() -> None:
    scripts = [
        "plot_prediction_traces.py",
        "plot_publication_figures.py",
        "sync_paper_figures.py",
        "make_paper_tables.py",
    ]
    for script in scripts:
        run([str(PY), str(ROOT / "experiments" / "paper_experiments" / script)])
    paper = ROOT / "paper" / "qai2026"
    run(["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", "main.tex"], cwd=paper)
    run([str(PY), str(ROOT / "experiments" / "paper_experiments" / "write_artifact_checksums.py")])
    run([str(PY), str(ROOT / "experiments" / "paper_experiments" / "validate_package.py")])


if __name__ == "__main__":
    main()
