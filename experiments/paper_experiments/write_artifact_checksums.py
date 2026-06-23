from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "ARTIFACT_CHECKSUMS.sha256"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    manifest = pd.read_csv(ROOT / "ARTIFACT_MANIFEST.csv")
    rows: list[tuple[str, str]] = []
    for rel in manifest["path"].astype(str):
        path = (ROOT / rel).resolve()
        if path == OUT.resolve() or not path.exists() or path.is_dir():
            continue
        rows.append((sha256(path), rel))
    rows.sort(key=lambda item: item[1])
    OUT.write_text("".join(f"{digest}  {rel}\n" for digest, rel in rows), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} with {len(rows)} checksums")


if __name__ == "__main__":
    main()
