#!/usr/bin/env python3
"""Write or verify checksums for committed scientific data artifacts."""

from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "ARTIFACT_CHECKSUMS.sha256"
EXPERIMENT_ROOT = ROOT / "experiments" / "paper_experiments"
FIGURE_ROOT = ROOT / "paper" / "qai2026" / "gfx"


def is_artifact(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    if "publication_figures" in relative.parts:
        return False
    if EXPERIMENT_ROOT in path.parents:
        return (
            path.suffix in {".csv", ".json", ".npz"}
            or path.name.endswith(".json.gz")
            or path.name.endswith(".jsonl.gz")
        )
    if FIGURE_ROOT in path.parents:
        return path.suffix == ".pdf"
    return False


def artifact_paths() -> list[Path] | None:
    if not (ROOT / ".git").exists() or not shutil.which("git"):
        return None
    result = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT,
        check=False,
        capture_output=True,
    )
    if result.returncode != 0:
        return None
    candidates = [
        ROOT / item.decode("utf-8")
        for item in result.stdout.split(b"\0")
        if item
    ]
    return sorted(path for path in candidates if path.is_file() and is_artifact(path))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def render_manifest(paths: list[Path]) -> str:
    lines = [f"{sha256(path)}  {path.relative_to(ROOT).as_posix()}" for path in paths]
    return "\n".join(lines) + "\n"


def verify_manifest_entries() -> int:
    """Verify recorded hashes without requiring Git metadata.

    This path keeps downloaded source archives independently auditable. In a
    Git checkout, the caller additionally compares the ledger with the full
    versioned artifact inventory so that newly added artifacts cannot be
    omitted accidentally.
    """

    seen: set[str] = set()
    count = 0
    for line_number, line in enumerate(
        MANIFEST.read_text(encoding="utf-8").splitlines(), start=1
    ):
        try:
            expected_hash, relative_name = line.split("  ", maxsplit=1)
        except ValueError:
            raise ValueError(f"malformed checksum line {line_number}") from None
        if (
            len(expected_hash) != 64
            or any(character not in "0123456789abcdef" for character in expected_hash)
        ):
            raise ValueError(f"invalid SHA-256 on line {line_number}")
        relative = Path(relative_name)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"unsafe artifact path on line {line_number}")
        normalized = relative.as_posix()
        if normalized in seen:
            raise ValueError(f"duplicate artifact path on line {line_number}")
        seen.add(normalized)
        path = ROOT / relative
        if not path.is_file():
            raise ValueError(f"missing artifact recorded on line {line_number}: {normalized}")
        if not is_artifact(path):
            raise ValueError(f"non-artifact path recorded on line {line_number}: {normalized}")
        if sha256(path) != expected_hash:
            raise ValueError(f"checksum mismatch for {normalized}")
        count += 1
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify the existing manifest instead of rewriting it",
    )
    args = parser.parse_args()

    if args.check:
        if not MANIFEST.exists():
            print(f"missing checksum manifest: {MANIFEST.relative_to(ROOT)}", file=sys.stderr)
            return 1
        try:
            count = verify_manifest_entries()
        except ValueError as error:
            print(error, file=sys.stderr)
            return 1
        paths = artifact_paths()
        if paths is not None:
            current = MANIFEST.read_text(encoding="utf-8")
            if current != render_manifest(paths):
                print(
                    "artifact checksum manifest is stale; run "
                    "python3 scripts/write_artifact_checksums.py",
                    file=sys.stderr,
                )
                return 1
        print(f"artifact checksums verified: {count} files")
        return 0

    paths = artifact_paths()
    if paths is None:
        print("writing the checksum manifest requires a Git checkout", file=sys.stderr)
        return 1
    MANIFEST.write_text(render_manifest(paths), encoding="utf-8")
    print(f"wrote {MANIFEST.relative_to(ROOT)} for {len(paths)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
