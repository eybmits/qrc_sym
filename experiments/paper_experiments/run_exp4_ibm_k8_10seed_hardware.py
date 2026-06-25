from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd

import statistics_utils as stats


ROOT = Path(__file__).resolve().parent
EXP4 = ROOT / "exp4_measurement_visible_symmetry"
RUNNER = ROOT / "run_exp4_ibm_measurement_visible_symmetry.py"
AGG_DIR = EXP4 / "hardware_ibm_advection_k8_10seed_train12_val6_test12_256"
LEGACY_SEED0_DIR = EXP4 / "hardware_ibm_advection_k8_train12_val6_test12_256"


def seed_dir(seed: int) -> Path:
    if int(seed) == 0:
        return LEGACY_SEED0_DIR
    return EXP4 / f"hardware_ibm_advection_k8_seed{int(seed)}_train12_val6_test12_256"


def common_args(seed: int, out_dir: Path, args: argparse.Namespace) -> list[str]:
    return [
        "--out_dir",
        str(out_dir),
        "--dataset",
        "Advection_K8",
        "--K",
        "8",
        "--seed",
        str(int(seed)),
        "--train_size",
        "12",
        "--n_val",
        "6",
        "--n_test",
        "12",
        "--batch_size",
        "30",
        "--shots",
        str(int(args.shots)),
        "--n_scrambles",
        "5",
        "--scramble_seed",
        "20260514",
        "--qrc_seed_offset",
        "11100",
        "--cyclic_shift",
        "1",
        "--ibm_account",
        str(args.ibm_account),
        "--backend",
        str(args.backend),
        "--optimization_level",
        "1",
        "--transpiler_seed",
        "20260514",
    ]


def run_cmd(cmd: Sequence[str]) -> None:
    print("[hardware-10seed]", " ".join(cmd), flush=True)
    subprocess.run(list(cmd), cwd=ROOT.parent.parent, check=True)


def run_seed(seed: int, args: argparse.Namespace) -> None:
    out_dir = seed_dir(seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    if (out_dir / "hardware_trials.csv").exists() and not args.force:
        print(f"[hardware-10seed] seed {seed}: already analyzed; skipping", flush=True)
        return
    if not (out_dir / "job_manifest.csv").exists() or args.force:
        run_cmd([sys.executable, str(RUNNER), "prepare", *common_args(seed, out_dir, args)])
        run_cmd([sys.executable, str(RUNNER), "submit", *common_args(seed, out_dir, args)])
    if not (out_dir / "counts.jsonl.gz").exists() or args.force:
        run_cmd(
            [
                sys.executable,
                str(RUNNER),
                "collect",
                "--wait",
                "--timeout_sec",
                str(float(args.timeout_sec)),
                "--poll_sec",
                str(float(args.poll_sec)),
                *common_args(seed, out_dir, args),
            ]
        )
    if not (out_dir / "hardware_trials.csv").exists() or args.force:
        run_cmd([sys.executable, str(RUNNER), "analyze", *common_args(seed, out_dir, args)])


def load_seed_rows(seeds: Sequence[int]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    paired_rows = []
    result_rows = []
    provenance_rows = []
    for seed in seeds:
        out_dir = seed_dir(seed)
        paired_path = out_dir / "aligned_vs_scrambled.csv"
        result_path = out_dir / "hardware_result_summary.csv"
        provenance_path = out_dir / "hardware_provenance_summary.csv"
        for path in [paired_path, result_path, provenance_path]:
            if not path.exists():
                raise FileNotFoundError(f"missing seed {seed} artifact: {path}")
        paired = pd.read_csv(paired_path)
        paired["seed"] = int(seed)
        paired["out_dir"] = str(out_dir.relative_to(ROOT))
        paired_rows.append(paired)
        result = pd.read_csv(result_path)
        result["seed"] = int(seed)
        result["out_dir"] = str(out_dir.relative_to(ROOT))
        result_rows.append(result)
        prov = pd.read_csv(provenance_path)
        prov["seed"] = int(seed)
        prov["out_dir"] = str(out_dir.relative_to(ROOT))
        provenance_rows.append(prov)
    return pd.concat(paired_rows, ignore_index=True), pd.concat(result_rows, ignore_index=True), pd.concat(provenance_rows, ignore_index=True)


def format_ci(lo: float, hi: float) -> str:
    return f"[{stats.format_pct(lo)}, {stats.format_pct(hi)}]"


def aggregate(seeds: Sequence[int]) -> None:
    AGG_DIR.mkdir(parents=True, exist_ok=True)
    paired, result, provenance = load_seed_rows(seeds)
    paired.to_csv(AGG_DIR / "hardware_seed_level_paired.csv", index=False)
    result.to_csv(AGG_DIR / "hardware_seed_result_summary.csv", index=False)
    provenance.to_csv(AGG_DIR / "hardware_seed_provenance_summary.csv", index=False)

    baseline = paired["baseline_mean_nrmse"].to_numpy(dtype=float)
    model = paired["model_mean_nrmse"].to_numpy(dtype=float)
    seed_stats = stats.paired_stats(baseline, model, seed=20260625, n_boot=10000)
    seed_summary = pd.DataFrame(
        [
            {
                "dataset_key": "Advection_K8",
                "K": 8,
                "seeds": int(len(seeds)),
                "seed_ids": ",".join(str(int(s)) for s in seeds),
                "shots": int(result["shots"].iloc[0]),
                "measurement_groups": int(result["measurement_groups"].iloc[0]),
                "circuits_per_seed": int(result["circuit_count"].iloc[0]),
                "jobs_total": int(result["job_count"].sum()),
                "circuits_total": int(result["circuit_count"].sum()),
                "shots_total": int((result["circuit_count"] * result["shots"]).sum()),
                "aligned_mean_nrmse": float(model.mean()),
                "scrambled_seed_mean_nrmse": float(baseline.mean()),
                **seed_stats,
            }
        ]
    )
    seed_summary = stats.add_q_values(seed_summary)
    seed_summary = stats.add_robust_flag(seed_summary, win_col="win_rate")
    seed_summary["gain_pct"] = seed_summary["relative_gain"].map(stats.format_pct)
    seed_summary["ci95_pct"] = seed_summary.apply(
        lambda row: format_ci(float(row["relative_ci95_low"]), float(row["relative_ci95_high"])),
        axis=1,
    )
    seed_summary["positive_seed_count"] = int((paired["relative_gain"] > 0).sum())
    seed_summary["positive_seed_rate"] = float((paired["relative_gain"] > 0).mean())
    seed_summary.to_csv(AGG_DIR / "hardware_10seed_summary.csv", index=False)

    budget_rows = []
    for _, row in result.iterrows():
        estimated_qpu_minutes = 0.4230769230769231 * float(row["shots"]) / 256.0 * float(row["circuit_count"]) / 330.0
        budget_rows.append(
            {
                "seed": int(row["seed"]),
                "circuits": int(row["circuit_count"]),
                "shots": int(row["shots"]),
                "total_shots": int(row["circuit_count"]) * int(row["shots"]),
                "jobs": int(row["job_count"]),
                "estimated_qpu_minutes": estimated_qpu_minutes,
            }
        )
    budget = pd.DataFrame(budget_rows)
    total = {
        "seed": "total",
        "circuits": int(budget["circuits"].sum()),
        "shots": "",
        "total_shots": int(budget["total_shots"].sum()),
        "jobs": int(budget["jobs"].sum()),
        "estimated_qpu_minutes": float(budget["estimated_qpu_minutes"].sum()),
    }
    budget = pd.concat([budget, pd.DataFrame([total])], ignore_index=True)
    budget.to_csv(AGG_DIR / "hardware_10seed_qpu_budget.csv", index=False)

    row = seed_summary.iloc[0]
    readme = [
        "# Exp. 4 IBM Hardware 10-Seed Validation\n\n",
        "This directory aggregates the fixed-budget IBM Advection K=8 hardware validation.\n\n",
        "## Protocol\n\n",
        "- Dataset: `Advection_K8`.\n",
        "- Seeds: `0..9`.\n",
        "- Split per seed: train `12`, validation `6`, test `12`.\n",
        f"- Shots per circuit: `{int(row['shots'])}`.\n",
        f"- Measurement groups: `{int(row['measurement_groups'])}`.\n",
        f"- Circuits per seed: `{int(row['circuits_per_seed'])}`.\n",
        "- Main comparison: aligned observable assignment vs the per-seed mean over five fixed non-cyclic scrambled assignments.\n",
        "- Statistical unit: seed-level gain, not individual scrambles.\n\n",
        "## Seed-level result\n\n",
        "| Metric | Value |\n",
        "|---|---:|\n",
        f"| aligned mean NRMSE | {float(row['aligned_mean_nrmse']):.6f} |\n",
        f"| scrambled mean NRMSE | {float(row['scrambled_seed_mean_nrmse']):.6f} |\n",
        f"| relative gain | {row['gain_pct']} |\n",
        f"| 95% bootstrap CI | {row['ci95_pct']} |\n",
        f"| positive seeds | {int(row['positive_seed_count'])}/{int(row['seeds'])} |\n",
        f"| Wilcoxon p | {float(row['p_wilcoxon']):.4g} |\n",
        f"| q value | {float(row['q_value']):.4g} |\n",
        f"| robust positive | {bool(row['robust_positive'])} |\n\n",
        "## Files\n\n",
        "- `hardware_seed_level_paired.csv`: one aligned-vs-scrambled paired result per seed.\n",
        "- `hardware_seed_result_summary.csv`: per-seed hardware summary rows.\n",
        "- `hardware_seed_provenance_summary.csv`: backend, transpilation, layout, and calibration provenance per seed.\n",
        "- `hardware_10seed_summary.csv`: seed-level aggregate statistics.\n",
        "- `hardware_10seed_qpu_budget.csv`: estimated QPU-minute accounting.\n\n",
    ]
    (AGG_DIR / "README.md").write_text("".join(readme))
    print(f"[hardware-10seed] aggregate written to {AGG_DIR}")
    print(seed_summary.to_string(index=False))
    print(budget.tail(1).to_string(index=False))


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run/aggregate the IBM K=8 Advection 10-seed hardware validation.")
    parser.add_argument("--seeds", default="0,1,2,3,4,5,6,7,8,9")
    parser.add_argument("--skip_run", action="store_true", help="Only aggregate already completed seed directories.")
    parser.add_argument("--force", action="store_true", help="Re-run phases even when artifacts already exist.")
    parser.add_argument("--ibm_account", default="default-ibm-quantum-platform")
    parser.add_argument("--backend", default="ibm_marrakesh")
    parser.add_argument("--shots", type=int, default=256)
    parser.add_argument("--timeout_sec", type=float, default=3600.0)
    parser.add_argument("--poll_sec", type=float, default=30.0)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    seeds = [int(s.strip()) for s in str(args.seeds).split(",") if s.strip()]
    if not args.skip_run:
        for seed in seeds:
            run_seed(seed, args)
    aggregate(seeds)


if __name__ == "__main__":
    main()
