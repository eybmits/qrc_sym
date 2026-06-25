from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd

import datasets as cross
import ehor_factorial_features as ehor
import qrc_experiment_utils as rev
from run_exp6_measurement_budget_control import apply_observable_scramble, make_scramble_plans


FEATURE_DIM = 61
DEFAULT_DATASET = "Lorenz96_K8"


def config_id(e: int, h: int, o: int, r: int) -> str:
    return f"{int(e)}{int(h)}{int(o)}{int(r)}"


def active_label(e: int, h: int, o: int, r: int) -> str:
    active = [name for flag, name in [(e, "E"), (h, "H"), (o, "O"), (r, "R")] if int(flag)]
    return "+".join(active) if active else "none"


def build_table(trials: pd.DataFrame) -> pd.DataFrame:
    trials = trials.copy()
    trials["EHOR"] = trials["EHOR"].astype(str).str.zfill(4)
    agg = (
        trials.groupby(["EHOR", "E", "H", "O", "R"], as_index=False)
        .agg(
            mean_nrmse=("nrmse", "mean"),
            std_nrmse=("nrmse", "std"),
            seeds=("seed", "nunique"),
            train_sizes=("train_size", "nunique"),
            paired_rows=("nrmse", "size"),
        )
    )
    baseline = float(agg.loc[agg["EHOR"] == "0000", "mean_nrmse"].iloc[0])
    rank_map = dict(zip(agg["EHOR"], agg["mean_nrmse"].rank(method="average", ascending=True)))
    rows = []
    for idx, (e, h, o, r, label) in enumerate(ehor.FACTORIAL_ORDER, start=1):
        cfg = config_id(e, h, o, r)
        row = agg[agg["EHOR"] == cfg].iloc[0]
        gain = (baseline - float(row["mean_nrmse"])) / max(abs(baseline), 1e-12)
        positive = np.nan if cfg == "0000" else float(gain > 0.0)
        rows.append(
            {
                "#": idx,
                "EHOR": cfg,
                "Active": active_label(e, h, o, r),
                "Measurement": "orbit-61" if o else "scrambled-61",
                "Feat./site": FEATURE_DIM,
                "Readout": "shared" if r else "site-wise",
                "NRMSE": float(row["mean_nrmse"]),
                "Gain vs 0000": "baseline" if cfg == "0000" else f"{100.0 * gain:+.2f}%",
                "gain": np.nan if cfg == "0000" else float(gain),
                "Pos.": "--" if cfg == "0000" else f"{int(positive)}/1",
                "Rank": float(rank_map[cfg]),
                "configuration": label,
                "paired_rows": int(row["paired_rows"]),
            }
        )
    return pd.DataFrame(rows)


def compute_trials(args: argparse.Namespace) -> tuple[pd.DataFrame, Dict[str, object]]:
    t0 = time.time()
    dataset_key = str(args.dataset)
    display, k, maker = cross.DATASETS[dataset_key]
    train_sizes = [int(v) for v in args.train_sizes]
    need = max(train_sizes) + int(args.n_val) + int(args.n_test)
    X_raw, Y_raw, data_meta = maker(need)
    X, Y, norm = cross.normalize_xy(X_raw[:need], Y_raw[:need], max(train_sizes))
    cfg_args = rev.make_base_args(k, train_sizes, int(args.n_val), int(args.n_test), int(args.batch_size))
    val = np.arange(max(train_sizes), max(train_sizes) + cfg_args.n_val)
    test = np.arange(max(train_sizes) + cfg_args.n_val, max(train_sizes) + cfg_args.n_val + cfg_args.n_test)
    alphas = np.logspace(cfg_args.alpha_min_exp, cfg_args.alpha_max_exp, cfg_args.n_alphas)
    rows: List[Dict[str, object]] = []
    scramble_plans: Dict[str, object] = {}

    for seed in range(int(args.n_seeds)):
        print(f"[fixed61-pilot] {dataset_key} seed {seed + 1}/{int(args.n_seeds)}", flush=True)
        feature_cache: Dict[Tuple[int, int], Tuple[np.ndarray, np.ndarray, int]] = {}
        for e, h in sorted({(e, h) for e, h, _o, _r, _label in ehor.FACTORIAL_ORDER}):
            qfm = ehor.DecoupledEHQFM(
                k,
                cfg_args.patch_offsets,
                depth=cfg_args.ham_depth,
                seed=seed + 10_000 * int(e) + 1_000 * int(h),
                encoding_tied=bool(e),
                hamiltonian_tied=bool(h),
                observable_orbits=True,
            )
            aligned = qfm.transform_site(X, batch_size=cfg_args.batch_size)
            if int(aligned.shape[-1]) != FEATURE_DIM:
                raise AssertionError(f"expected {FEATURE_DIM} features/site, got {aligned.shape[-1]}")
            plan_seed = int(args.scramble_seed) + 100_000 * int(seed) + 10_000 * int(e) + 1_000 * int(h) + int(k)
            plan = make_scramble_plans(k=k, feature_dim=FEATURE_DIM, n_scrambles=1, seed=plan_seed)[0]
            scrambled = apply_observable_scramble(aligned, plan)
            feature_cache[(int(e), int(h))] = (aligned, scrambled, ehor.fixed_random_param_count(qfm))
            scramble_plans[f"seed{seed}:E{e}H{h}"] = plan.tolist()

        for e, h, o, r, label in ehor.FACTORIAL_ORDER:
            aligned, scrambled, fixed_params = feature_cache[(int(e), int(h))]
            features = aligned if int(o) else scrambled
            readout_mode = "shared" if int(r) else "site-wise"
            readout_params = FEATURE_DIM if int(r) else FEATURE_DIM * int(k)
            for train_size in train_sizes:
                tr = np.arange(int(train_size))
                if int(r):
                    pred, alpha = rev.fit_shared_prediction(features, X, Y, tr, val, test, alphas)
                else:
                    pred, alpha = rev.fit_untied_prediction(features, X, Y, tr, val, test, alphas)
                rows.append(
                    {
                        "dataset_key": dataset_key,
                        "dataset": display,
                        "K": int(k),
                        "seed": int(seed),
                        "train_size": int(train_size),
                        "noise_condition": "exact",
                        "E": int(e),
                        "H": int(h),
                        "O": int(o),
                        "R": int(r),
                        "EHOR": config_id(e, h, o, r),
                        "config_id": config_id(e, h, o, r),
                        "configuration": label,
                        "measurement_assignment": "orbit" if int(o) else "scrambled",
                        "readout_mode": readout_mode,
                        "nrmse": float(rev.base.nrmse(pred, Y[test])),
                        "alpha": float(alpha),
                        "feature_dim": FEATURE_DIM,
                        "readout_params": int(readout_params),
                        "fixed_random_params": int(fixed_params),
                    }
                )

    metadata = {
        "description": (
            "Fixed-61 EHOR pilot. Every row uses the same 61-channel observable family; "
            "O=1 keeps cyclic orbit assignment, O=0 applies non-cyclic channel scrambling."
        ),
        "dataset": dataset_key,
        "display": display,
        "K": int(k),
        "n_seeds": int(args.n_seeds),
        "train_sizes": train_sizes,
        "n_val": int(args.n_val),
        "n_test": int(args.n_test),
        "feature_dim": FEATURE_DIM,
        "feature_count_includes_bias": True,
        "scramble_seed": int(args.scramble_seed),
        "elapsed_sec": time.time() - t0,
        "data_meta": data_meta,
        "normalization": norm,
        "scramble_plans": scramble_plans,
    }
    return pd.DataFrame(rows), metadata


def write_readme(out_dir: Path, metadata: Dict[str, object], table: pd.DataFrame) -> None:
    lines = [
        "# Fixed-61 EHOR pilot\n\n",
        "Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; ",
        "O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.\n\n",
        "## 16-row table\n\n",
        table[["EHOR", "Active", "Measurement", "Feat./site", "Readout", "NRMSE", "Gain vs 0000", "Pos.", "Rank"]]
        .round(6)
        .to_markdown(index=False),
        "\n\n## Metadata\n\n",
        f"- dataset: {metadata['dataset']} (K={metadata['K']})\n",
        f"- seeds: {metadata['n_seeds']}\n",
        f"- train sizes: {metadata['train_sizes']}\n",
        f"- validation/test: {metadata['n_val']}/{metadata['n_test']}\n",
        f"- elapsed seconds: {metadata['elapsed_sec']:.1f}\n",
    ]
    (out_dir / "README.md").write_text("".join(lines))


def run(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    trials, metadata = compute_trials(args)
    table = build_table(trials)
    trials.to_csv(out_dir / "fixed61_ehor_trials.csv", index=False)
    table.to_csv(out_dir / "fixed61_ehor_16row_table.csv", index=False)
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    write_readme(out_dir, metadata, table)
    print(table[["EHOR", "Active", "Measurement", "Feat./site", "Readout", "NRMSE", "Gain vs 0000", "Pos.", "Rank"]].round(6).to_markdown(index=False))
    print(f"[fixed61-pilot] wrote {out_dir}", flush=True)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Quick fixed-61 EHOR pilot on one digital dataset.")
    parser.add_argument("--out_dir", default=str(root / "exp1_fixed61_ehor_pilot"))
    parser.add_argument("--dataset", choices=sorted(cross.DATASETS.keys()), default=DEFAULT_DATASET)
    parser.add_argument("--n_seeds", type=int, default=1)
    parser.add_argument("--train_sizes", type=int, nargs="+", default=[100])
    parser.add_argument("--n_val", type=int, default=80)
    parser.add_argument("--n_test", type=int, default=160)
    parser.add_argument("--batch_size", type=int, default=180)
    parser.add_argument("--scramble_seed", type=int, default=20260624)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    run(parse_args(argv))


if __name__ == "__main__":
    main()
