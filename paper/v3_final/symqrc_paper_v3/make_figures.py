#!/usr/bin/env python3
"""Validate the final manuscript figure assets.

The paper now uses the three externally supplied compact PDF plots in ``gfx/``.
This helper intentionally does not regenerate the previous draft figures; it
checks that the current manuscript assets are present and, when ``pdftocairo`` is
available, writes optional PNG previews next to them for quick inspection.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GFX = ROOT / "gfx"
REQUIRED = ["fig-exp1.pdf", "fig-exp2.pdf", "fig-exp3.pdf"]

missing = [name for name in REQUIRED if not (GFX / name).exists()]
if missing:
    raise SystemExit("Missing required figure PDFs in gfx/: " + ", ".join(missing))

pdftocairo = shutil.which("pdftocairo")
if pdftocairo:
    for name in REQUIRED:
        src = GFX / name
        out_base = GFX / Path(name).stem
        subprocess.run([pdftocairo, "-png", "-singlefile", "-r", "220", str(src), str(out_base)], check=True)
    print("Figure PDFs validated; PNG previews refreshed in gfx/.")
else:
    print("Figure PDFs validated. pdftocairo not available, so PNG previews were not generated.")
