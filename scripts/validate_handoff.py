#!/usr/bin/env python3
"""Validate the scientific handoff without rerunning expensive experiments."""

from __future__ import annotations

import argparse
import ast
import csv
import gzip
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper" / "qai2026"
EXPERIMENTS = ROOT / "experiments" / "paper_experiments"

PDF_EXPECTATIONS = {
    "main_6page.pdf": (6, False),
    "main_6page_anonymous.pdf": (6, True),
    "main.pdf": (8, False),
    "main_anonymous.pdf": (8, True),
}

PAPER_SOURCES = (
    "main_6page.tex",
    "main_6page_anonymous.tex",
    "main.tex",
    "main_anonymous.tex",
)

ANONYMITY_MARKERS = (
    "markus baumann",
    "michael poppel",
    "thomas gabor",
    "maximilian zorn",
    "claudia linnhoff-popien",
    "jonas stein",
    "github.com/eybmits",
    "@campus.lmu.de",
    "@ifi.lmu.de",
    "qar-lab",
    "lmu munich",
    "university of exeter",
)

REQUIRED_PATHS = (
    ".github/workflows/validate.yml",
    "Makefile",
    "README.md",
    "HANDOFF.md",
    "ANONYMOUS_REVIEW.md",
    "CITATION.cff",
    "LICENSE",
    "requirements.txt",
    "requirements-weather.txt",
    "requirements-hardware.txt",
    "environment.yml",
    "reproduce_all.py",
    "scripts/check_reproduction.py",
    "ARTIFACT_CHECKSUMS.sha256",
    "experiments/paper_experiments/REPRODUCE.md",
    "experiments/paper_experiments/prepare_weatherbench2_subset.py",
    "experiments/paper_experiments/exp7_weatherbench_realdata_stress/"
    "dataefficiency/datasweep_seed_cluster_summary.json",
    "experiments/paper_experiments/exp1_minimal_orbit_full_61/scramble_plans.json.gz",
    "paper/qai2026/main_6page.tex",
    "paper/qai2026/main_6page_anonymous.tex",
    "paper/qai2026/main.tex",
    "paper/qai2026/main_anonymous.tex",
)


class Validator:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.checks = 0

    def ok(self, condition: bool, message: str) -> None:
        self.checks += 1
        if condition:
            print(f"ok  {message}")
        else:
            self.errors.append(message)
            print(f"ERR {message}")

    def run(self, pdf_only: bool = False) -> int:
        if not pdf_only:
            self.check_required_paths()
            self.check_source_syntax()
            self.check_structured_artifacts()
            self.check_portability_and_hygiene()
            self.check_link_style()
            self.check_claim_anchors()
            self.check_checksums()
        self.check_pdfs()

        if self.errors:
            print(f"\nvalidation failed: {len(self.errors)} of {self.checks} checks")
            for error in self.errors:
                print(f"- {error}")
            return 1
        label = "PDF" if pdf_only else "scientific handoff"
        print(f"\n{label} validation passed: {self.checks} checks")
        return 0

    def check_required_paths(self) -> None:
        missing = [path for path in REQUIRED_PATHS if not (ROOT / path).is_file()]
        self.ok(not missing, "required handoff files are present")
        if missing:
            self.errors.extend(f"missing required file: {path}" for path in missing)

    def check_source_syntax(self) -> None:
        failures: list[str] = []
        for path in sorted(ROOT.rglob("*.py")):
            if any(part in {".git", ".venv", "venv"} for part in path.parts):
                continue
            try:
                ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            except (SyntaxError, UnicodeDecodeError) as exc:
                failures.append(f"{path.relative_to(ROOT)}: {exc}")
        self.ok(not failures, "Python sources parse successfully")
        self.errors.extend(f"Python syntax error: {failure}" for failure in failures)

    def check_structured_artifacts(self) -> None:
        json_failures: list[str] = []
        for path in sorted(EXPERIMENTS.rglob("*.json")):
            try:
                json.loads(path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                json_failures.append(f"{path.relative_to(ROOT)}: {exc}")
        self.ok(not json_failures, "JSON artifacts parse successfully")
        self.errors.extend(f"invalid JSON: {failure}" for failure in json_failures)

        csv_failures: list[str] = []
        for path in sorted(EXPERIMENTS.rglob("*.csv")):
            try:
                with path.open(newline="", encoding="utf-8") as handle:
                    rows = csv.reader(handle)
                    header = next(rows, None)
                if not header:
                    csv_failures.append(f"{path.relative_to(ROOT)}: missing header")
            except (OSError, UnicodeDecodeError, csv.Error) as exc:
                csv_failures.append(f"{path.relative_to(ROOT)}: {exc}")
        self.ok(not csv_failures, "CSV artifacts have readable headers")
        self.errors.extend(f"invalid CSV: {failure}" for failure in csv_failures)

        archive_failures: list[str] = []
        unsafe_object_arrays: list[str] = []
        for path in sorted(EXPERIMENTS.rglob("*.npz")):
            try:
                with zipfile.ZipFile(path) as archive:
                    bad_member = archive.testzip()
                    for member in archive.namelist():
                        header = archive.read(member)[:512]
                        if re.search(rb"'descr':\s*'[|<>=]O", header):
                            unsafe_object_arrays.append(
                                f"{path.relative_to(ROOT)}:{member}"
                            )
                if bad_member:
                    archive_failures.append(
                        f"{path.relative_to(ROOT)}: corrupt member {bad_member}"
                    )
            except (OSError, zipfile.BadZipFile) as exc:
                archive_failures.append(f"{path.relative_to(ROOT)}: {exc}")
        self.ok(not archive_failures, "NPZ hardware artifacts pass archive checks")
        self.errors.extend(f"invalid NPZ: {failure}" for failure in archive_failures)
        self.ok(not unsafe_object_arrays, "NPZ artifacts contain no pickle-dependent object arrays")
        self.errors.extend(
            f"pickle-dependent NPZ member: {failure}" for failure in unsafe_object_arrays
        )

        gzip_failures: list[str] = []
        for path in sorted(EXPERIMENTS.rglob("*.jsonl.gz")):
            try:
                with gzip.open(path, "rt", encoding="utf-8") as handle:
                    for line_number, line in enumerate(handle, start=1):
                        if line.strip():
                            json.loads(line)
            except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                gzip_failures.append(f"{path.relative_to(ROOT)}: {exc}")
        self.ok(not gzip_failures, "compressed JSONL hardware counts parse successfully")
        self.errors.extend(f"invalid JSONL.GZ: {failure}" for failure in gzip_failures)

        compressed_json_failures: list[str] = []
        for path in sorted(EXPERIMENTS.rglob("*.json.gz")):
            if path.name.endswith(".jsonl.gz"):
                continue
            try:
                with gzip.open(path, "rt", encoding="utf-8") as handle:
                    json.load(handle)
            except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                compressed_json_failures.append(f"{path.relative_to(ROOT)}: {exc}")
        self.ok(not compressed_json_failures, "compressed JSON artifacts parse successfully")
        self.errors.extend(
            f"invalid JSON.GZ: {failure}" for failure in compressed_json_failures
        )

    def tracked_files(self) -> list[Path]:
        if (ROOT / ".git").exists() and shutil.which("git"):
            result = subprocess.run(
                ["git", "ls-files", "-z"],
                cwd=ROOT,
                check=False,
                capture_output=True,
            )
            if result.returncode == 0:
                return [ROOT / item.decode() for item in result.stdout.split(b"\0") if item]
        # A source archive has no .git directory. Scanning the extracted tree
        # preserves the same portability checks for ZIP and tar handoffs.
        return sorted(
            path
            for path in ROOT.rglob("*")
            if path.is_file() and ".git" not in path.relative_to(ROOT).parts
        )

    def check_portability_and_hygiene(self) -> None:
        tracked = self.tracked_files()
        junk_patterns = (
            re.compile(r"(^|/)\.DS_Store$"),
            re.compile(r"(^|/)__pycache__(/|$)"),
            re.compile(r"\.(aux|blg|fdb_latexmk|fls|log|out|pyc|synctex\.gz)$"),
            re.compile(r"^tmp/"),
        )
        tracked_junk = [
            path.relative_to(ROOT).as_posix()
            for path in tracked
            if any(pattern.search(path.relative_to(ROOT).as_posix()) for pattern in junk_patterns)
        ]
        self.ok(not tracked_junk, "no generated build clutter is tracked")
        self.errors.extend(f"tracked generated file: {path}" for path in tracked_junk)

        oversized = [
            path.relative_to(ROOT).as_posix()
            for path in tracked
            if path.is_file() and path.stat().st_size > 8_000_000
        ]
        self.ok(not oversized, "every tracked file is within the anonymous mirror 8 MB limit")
        self.errors.extend(f"tracked file exceeds 8 MB: {path}" for path in oversized)

        text_suffixes = {
            ".bib",
            ".cff",
            ".csv",
            ".json",
            ".md",
            ".py",
            ".sh",
            ".tex",
            ".txt",
            ".yaml",
            ".yml",
        }
        machine_paths: list[str] = []
        path_patterns = (
            re.compile(r"/Users/[^/\s]+/"),
            re.compile(r"/home/[^/\s]+/"),
            re.compile(r"[A-Za-z]:\\Users\\"),
        )
        for path in tracked:
            if path.resolve() == Path(__file__).resolve():
                continue
            if path.suffix.lower() not in text_suffixes:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if any(pattern.search(text) for pattern in path_patterns):
                machine_paths.append(path.relative_to(ROOT).as_posix())
        self.ok(not machine_paths, "tracked text contains no machine-specific absolute paths")
        self.errors.extend(f"absolute local path in: {path}" for path in machine_paths)

    def check_link_style(self) -> None:
        required_markers = (
            r"\definecolor{PaperLinkBlue}{HTML}{0057FF}",
            r"\definecolor{NeonRefGreen}{HTML}{39FF14}",
            "colorlinks=true",
            "linkcolor=PaperLinkBlue",
            "urlcolor=PaperLinkBlue",
            "citecolor=NeonRefGreen",
        )
        failures: list[str] = []
        for name in PAPER_SOURCES:
            text = (PAPER / name).read_text(encoding="utf-8")
            if "hidelinks" in text or any(marker not in text for marker in required_markers):
                failures.append(name)
        self.ok(
            not failures,
            "all manuscript editions retain blue links and neon-green citations",
        )
        self.errors.extend(f"incorrect manuscript link style: {name}" for name in failures)

    @staticmethod
    def read_rows(relative_path: str) -> list[dict[str, str]]:
        with (ROOT / relative_path).open(newline="", encoding="utf-8") as handle:
            return list(csv.DictReader(handle))

    def check_claim_anchors(self) -> None:
        ehor_rows = self.read_rows(
            "experiments/paper_experiments/exp1_minimal_orbit_full_61/"
            "minimal_orbit_ehor_summary.csv"
        )
        full = next((row for row in ehor_rows if row["EHOR"] == "1111"), None)
        self.ok(
            full is not None and 0.400 <= float(full["mean_gain"]) <= 0.402,
            "factorial endpoint artifact retains the reported 40.1 percent gain",
        )

        hardware_rows = self.read_rows(
            "experiments/paper_experiments/exp4_measurement_visible_symmetry/"
            "hardware_ibm_advection_k8_10seed_train12_val6_test12_256/"
            "hardware_10seed_summary.csv"
        )
        hardware_gain = float(hardware_rows[0]["relative_gain"]) if hardware_rows else -1.0
        self.ok(
            0.317 <= hardware_gain <= 0.319,
            "IBM summary artifact retains the reported 31.8 percent gain",
        )

        weather_rows = self.read_rows(
            "experiments/paper_experiments/exp7_weatherbench_realdata_stress/"
            "weatherbench_z500_ring_spin61_summary.csv"
        )
        weather_all = next((row for row in weather_rows if row["train_size"] == "-1"), None)
        self.ok(
            weather_all is not None
            and 0.0361 <= float(weather_all["mean_gain"]) <= 0.0363
            and 0.0357 <= float(weather_all["ci95_low"]) <= 0.0359
            and 0.0365 <= float(weather_all["ci95_high"]) <= 0.0367,
            "WeatherBench conservative subset summary retains its seed-cluster estimate",
        )

        weather_sweep = self.read_rows(
            "experiments/paper_experiments/exp7_weatherbench_realdata_stress/"
            "dataefficiency/datasweep_paired.csv"
        )
        aligned = [row for row in weather_sweep if row["config"].zfill(4) == "1111"]
        seeds = {int(row["seed"]) for row in aligned}
        latitudes = {float(row["actual_lat"]) for row in aligned}
        train_sizes = {int(row["train_size"]) for row in aligned}
        cells = {
            (int(row["seed"]), float(row["actual_lat"]), int(row["train_size"]))
            for row in aligned
        }
        gains_by_seed: dict[int, list[float]] = {}
        for row in aligned:
            gains_by_seed.setdefault(int(row["seed"]), []).append(float(row["gain"]))
        seed_means = [sum(values) / len(values) for values in gains_by_seed.values()]
        full_mean = sum(seed_means) / len(seed_means) if seed_means else float("nan")
        balanced = all(len(values) == 35 for values in gains_by_seed.values())
        self.ok(
            len(aligned) == 3500
            and len(cells) == 3500
            and seeds == set(range(100))
            and len(latitudes) == 5
            and train_sizes == {10, 15, 20, 30, 40, 60, 80}
            and balanced,
            "WeatherBench full sweep has the documented balanced 100-seed design",
        )
        self.ok(
            abs(full_mean - 0.05608) < 0.00002 and all(value > 0.0 for value in seed_means),
            "WeatherBench full sweep retains the 5.608 percent gain and 100 positive seed clusters",
        )

        weather_stats = json.loads(
            (
                EXPERIMENTS
                / "exp7_weatherbench_realdata_stress"
                / "dataefficiency"
                / "datasweep_seed_cluster_summary.json"
            ).read_text(encoding="utf-8")
        )
        full_stats = weather_stats.get("full_sweep", {})
        bootstrap = weather_stats.get("bootstrap", {})
        self.ok(
            bootstrap.get("cluster") == "reservoir seed"
            and bootstrap.get("independent_clusters") == 100
            and abs(float(full_stats.get("ci95_low_percent", -1.0)) - 5.5656) < 0.002
            and abs(float(full_stats.get("ci95_high_percent", -1.0)) - 5.6508) < 0.002,
            "WeatherBench machine-readable summary retains the seed-cluster confidence interval",
        )

        weather_metadata = json.loads(
            (
                EXPERIMENTS
                / "exp7_weatherbench_realdata_stress"
                / "metadata.json"
            ).read_text(encoding="utf-8")
        )
        expected_cache_sha = (
            "1885148589e452f199fc4fbc53c3e7fd9fc4d8065342f6e0c0219c65701b5e5c"
        )
        self.ok(
            weather_metadata.get("prepared_nc_sha256") == expected_cache_sha
            and weather_metadata.get("prepared_nc_matches_archived_cache") is True
            and weather_metadata.get("confidence_interval", {}).get("method")
            == "two-sided percentile bootstrap of complete reservoir-seed clusters",
            "WeatherBench metadata records the exact external cache and clustered uncertainty",
        )

        exp1_dir = EXPERIMENTS / "exp1_minimal_orbit_full_61"
        metadata = json.loads((exp1_dir / "metadata.json").read_text(encoding="utf-8"))
        plans_path = exp1_dir / str(metadata.get("scramble_plans_file", ""))
        try:
            with gzip.open(plans_path, "rt", encoding="utf-8") as handle:
                plans = json.load(handle)
        except (OSError, json.JSONDecodeError):
            plans = {}
        self.ok(
            metadata.get("scramble_plan_count") == 3600 and len(plans) == 3600,
            "Exp. 1 retains all 3600 compressed deterministic scramble plans",
        )

    def check_checksums(self) -> None:
        result = subprocess.run(
            [sys.executable, ROOT / "scripts" / "write_artifact_checksums.py", "--check"],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        self.ok(result.returncode == 0, "scientific artifact checksums match the ledger")
        if result.returncode != 0:
            detail = (result.stderr or result.stdout).strip()
            if detail:
                self.errors.append(detail)

    @staticmethod
    def pdf_info(path: Path) -> dict[str, str]:
        result = subprocess.run(
            ["pdfinfo", path],
            check=True,
            text=True,
            capture_output=True,
        )
        info: dict[str, str] = {}
        for line in result.stdout.splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                info[key.strip()] = value.strip()
        return info

    @staticmethod
    def pdf_text(path: Path) -> str:
        result = subprocess.run(
            ["pdftotext", path, "-"],
            check=True,
            text=True,
            capture_output=True,
        )
        return result.stdout

    def check_pdfs(self) -> None:
        tools_available = shutil.which("pdfinfo") and shutil.which("pdftotext")
        self.ok(bool(tools_available), "Poppler PDF inspection tools are available")
        if not tools_available:
            return

        for name, (expected_pages, anonymous) in PDF_EXPECTATIONS.items():
            path = PAPER / name
            if not path.is_file():
                self.ok(False, f"{name} exists")
                continue
            info = self.pdf_info(path)
            text = self.pdf_text(path)
            compact = "".join(text.lower().split())
            self.ok(
                info.get("Title") == "Exploiting Symmetry in Quantum Reservoir Computing",
                f"{name} has the correct title metadata",
            )
            self.ok(
                int(info.get("Pages", "0")) == expected_pages,
                f"{name} has {expected_pages} pages",
            )
            if anonymous:
                author = info.get("Author", "").lower()
                leaks = [marker for marker in ANONYMITY_MARKERS if marker in text.lower()]
                self.ok(author == "anonymous authors", f"{name} has anonymous author metadata")
                self.ok(not leaks, f"{name} contains no identifying text markers")
                self.ok(
                    "https://anonymous.4open.science/r/qrc-symmetry-3883/" in compact,
                    f"{name} contains the anonymous artifact link",
                )
            else:
                self.ok(
                    "markus baumann" in info.get("Author", "").lower(),
                    f"{name} has identified author metadata",
                )
                self.ok(
                    "https://github.com/eybmits/qrc-symmetry" in compact,
                    f"{name} contains the identified repository link",
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf-only", action="store_true",
                        help="inspect rebuilt PDFs without comparing shipped figure checksums")
    args = parser.parse_args()
    raise SystemExit(Validator().run(pdf_only=args.pdf_only))
