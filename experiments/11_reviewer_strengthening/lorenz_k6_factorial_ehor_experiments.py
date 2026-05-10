from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd

import cross_dataset_20seed_experiments as cross
import reviewer_strengthening_experiments as rev


FACTORIAL_ORDER: List[Tuple[int, int, int, int, str]] = [
    (0, 0, 0, 0, "Baseline (all untied)"),
    (1, 0, 0, 0, "encoding tied only"),
    (0, 1, 0, 0, "Hamiltonian tied only"),
    (0, 0, 1, 0, "observable orbits only"),
    (0, 0, 0, 1, "readout shared only"),
    (1, 1, 0, 0, "E+H"),
    (1, 0, 1, 0, "E+O"),
    (1, 0, 0, 1, "E+R"),
    (0, 1, 1, 0, "H+O"),
    (0, 1, 0, 1, "H+R"),
    (0, 0, 1, 1, "O+R"),
    (1, 1, 1, 0, "E+H+O"),
    (1, 1, 0, 1, "E+H+R"),
    (1, 0, 1, 1, "E+O+R"),
    (0, 1, 1, 1, "H+O+R"),
    (1, 1, 1, 1, "Full symmetry"),
]


class DecoupledEHQFM:
    def __init__(
        self,
        K: int,
        offsets: Sequence[int],
        depth: int = 2,
        seed: int = 0,
        encoding_tied: bool = False,
        hamiltonian_tied: bool = False,
        observable_orbits: bool = False,
    ):
        self.K = int(K)
        self.n = int(K)
        self.offsets = tuple(int(o) for o in offsets)
        self.depth = int(depth)
        self.encoding_tied = bool(encoding_tied)
        self.hamiltonian_tied = bool(hamiltonian_tied)
        self.observable_orbits = bool(observable_orbits)
        self.ops = rev.base.Ops(self.K)
        rng = np.random.default_rng(seed)

        n_enc = 1 if self.encoding_tied else self.K
        n_h = 1 if self.hamiltonian_tied else self.K
        self.Wy = rng.normal(scale=0.55, size=(self.depth, n_enc, len(self.offsets)))
        self.Wz = rng.normal(scale=0.55, size=(self.depth, n_enc, len(self.offsets)))
        self.Wx = rng.normal(scale=0.22, size=(self.depth, n_enc, len(self.offsets)))
        self.by = rng.uniform(-np.pi, np.pi, size=(self.depth, n_enc))
        self.bz = rng.uniform(-np.pi, np.pi, size=(self.depth, n_enc))
        self.bx = rng.uniform(-0.45, 0.45, size=(self.depth, n_enc))
        self.hx = rng.uniform(-0.50, 0.50, size=(self.depth, n_h))
        self.hy = rng.uniform(-0.35, 0.35, size=(self.depth, n_h))
        self.hz = rng.uniform(-0.35, 0.35, size=(self.depth, n_h))
        self.J1 = rng.uniform(-0.95, 0.95, size=(self.depth, n_h))
        self.J2 = rng.uniform(-0.55, 0.55, size=(self.depth, n_h))

        self.site_obs, self.ctx_groups = self._make_observables()
        self.feature_dim = 1 + len(self.site_obs[0]) + len(self.ctx_groups)

    def s(self, i: int, off: int) -> int:
        return (i + off) % self.K

    def _make_site_obs(self, i: int):
        obs = []
        if not self.observable_orbits:
            for p in "ZXY":
                obs.append(self.ops.obs(f"{p}0_site{i}", {self.s(i, 0): p}, f"basic_{p}"))
            return obs

        for off in [0, -1, 1, -2, 2]:
            q = self.s(i, off)
            for p in "ZXY":
                obs.append(self.ops.obs(f"{p}{off:+d}_site{i}", {q: p}, f"one_{off:+d}_{p}"))
        for off in [1, -1, 2, -2]:
            for p in "ZXY":
                obs.append(self.ops.obs(f"{p}0{p}{off:+d}_site{i}", {self.s(i, 0): p, self.s(i, off): p}, f"pair_{p}_{off:+d}"))
        for off in [1, -1, 2, -2]:
            for p, q in [("Z", "X"), ("X", "Z"), ("Z", "Y"), ("Y", "Z")]:
                obs.append(self.ops.obs(f"{p}0{q}{off:+d}_site{i}", {self.s(i, 0): p, self.s(i, off): q}, f"mixed_{p}{q}_{off:+d}"))
        three_blocks = [
            ((-1, 0, 1), [("Z", "Z", "Z"), ("X", "X", "X"), ("Y", "Y", "Y"), ("Z", "X", "Z")]),
            ((-2, -1, 0), [("Z", "Z", "Z"), ("Z", "Y", "Z")]),
            ((0, 1, 2), [("Z", "Z", "Z"), ("X", "Z", "X")]),
        ]
        for offs, patterns in three_blocks:
            qs = [self.s(i, off) for off in offs]
            for pat in patterns:
                obs.append(
                    self.ops.obs(
                        "".join(f"{p}{off:+d}" for p, off in zip(pat, offs)) + f"_site{i}",
                        {qs[0]: pat[0], qs[1]: pat[1], qs[2]: pat[2]},
                        "three",
                    )
                )
        return obs

    def _make_observables(self):
        site_obs = [self._make_site_obs(i) for i in range(self.K)]
        ctx_groups = []
        if self.observable_orbits:
            for p in "ZXY":
                ctx_groups.append([self.ops.obs(f"mean_{p}{q}", {q: p}, f"ctx_{p}") for q in range(self.K)])
            for r in [1, 2]:
                for p in "ZXY":
                    ctx_groups.append(
                        [
                            self.ops.obs(f"mean_{p}{q}{p}{(q + r) % self.K}", {q: p, (q + r) % self.K: p}, f"ctx_{p}{p}_r{r}")
                            for q in range(self.K)
                        ]
                    )
        return site_obs, ctx_groups

    def transform_site(self, X: np.ndarray, batch_size: int = 180) -> np.ndarray:
        patches = rev.base.make_local_patches(X, self.offsets)
        outs = []
        for start in range(0, len(X), batch_size):
            P = patches[start : start + batch_size]
            B = len(P)
            state = np.zeros((B, self.ops.dim), dtype=complex)
            state[:, 0] = 1.0
            for q in range(self.K):
                state = self.ops.ry(state, q, np.full(B, np.pi / 2))
            for d in range(self.depth):
                for q in range(self.K):
                    idx = 0 if self.encoding_tied else q
                    patch = P[:, q, :]
                    state = self.ops.ry(state, q, patch @ self.Wy[d, idx] + self.by[d, idx])
                    state = self.ops.rz(state, q, patch @ self.Wz[d, idx] + self.bz[d, idx])
                    state = self.ops.rx(state, q, patch @ self.Wx[d, idx] + self.bx[d, idx])
                for q in range(self.K):
                    h = 0 if self.hamiltonian_tied else q
                    state = self.ops.rx(state, q, np.full(B, self.hx[d, h]))
                    state = self.ops.ry(state, q, np.full(B, self.hy[d, h]))
                    state = self.ops.rz(state, q, np.full(B, self.hz[d, h]))
                for q in range(self.K):
                    h = 0 if self.hamiltonian_tied else q
                    state = self.ops.rzz(state, q, (q + 1) % self.K, self.J1[d, h])
                for q in range(self.K):
                    h = 0 if self.hamiltonian_tied else q
                    state = self.ops.rzz(state, q, (q + 2) % self.K, self.J2[d, h])

            n_site = len(self.site_obs[0])
            n_ctx = len(self.ctx_groups)
            F = np.empty((B, self.K, 1 + n_site + n_ctx), dtype=float)
            F[:, :, 0] = 1.0
            for i in range(self.K):
                for j, obs in enumerate(self.site_obs[i], start=1):
                    F[:, i, j] = self.ops.expect(state, obs)
            for c, group in enumerate(self.ctx_groups):
                vals = np.vstack([self.ops.expect(state, obs) for obs in group]).T.mean(axis=1)
                F[:, :, 1 + n_site + c] = vals[:, None]
            outs.append(np.clip(F, -1.0, 1.0))
        return np.vstack(outs)


def config_id(E: int, H: int, O: int, R: int) -> str:
    return f"{E}{H}{O}{R}"


def fixed_random_param_count(obj: object) -> int:
    return rev.fixed_random_param_count(obj)


def paired_gain_table(trials: pd.DataFrame, baseline_config: str = "0000") -> pd.DataFrame:
    key_cols = ["seed", "train_size", "noise_condition"]
    base = trials[trials["config_id"] == baseline_config][key_cols + ["nrmse"]].rename(columns={"nrmse": "baseline_nrmse"})
    rows = []
    for cfg, group in trials.groupby("config_id"):
        model = group[key_cols + ["nrmse"]].rename(columns={"nrmse": "model_nrmse"})
        merged = base.merge(model, on=key_cols)
        rel = (merged["baseline_nrmse"] - merged["model_nrmse"]) / merged["baseline_nrmse"].abs()
        rows.append(
            {
                "config_id": cfg,
                "mean_baseline_nrmse": float(merged["baseline_nrmse"].mean()),
                "mean_model_nrmse": float(merged["model_nrmse"].mean()),
                "gain_vs_baseline": float(rel.mean()),
                "win_rate_vs_baseline": float(np.mean(rel > 0)),
                "paired_rows": int(len(merged)),
            }
        )
    return pd.DataFrame(rows)


def build_tables(trials: pd.DataFrame, out_dir: Path) -> Tuple[pd.DataFrame, pd.DataFrame]:
    paired = paired_gain_table(trials)
    agg = trials.groupby("config_id").agg(
        mean_nrmse=("nrmse", "mean"),
        std_nrmse=("nrmse", "std"),
        seeds=("seed", "nunique"),
        settings=("train_size", "nunique"),
        feature_dim=("feature_dim", "mean"),
        readout_params=("readout_params", "mean"),
        fixed_random_params=("fixed_random_params", "mean"),
    ).reset_index()
    rows = []
    for idx, (E, H, O, R, label) in enumerate(FACTORIAL_ORDER, start=1):
        cfg = config_id(E, H, O, R)
        a = agg[agg["config_id"] == cfg].iloc[0]
        p = paired[paired["config_id"] == cfg].iloc[0]
        gain = float(p["gain_vs_baseline"])
        rows.append(
            {
                "#": idx,
                "E": E,
                "H": H,
                "O": O,
                "R": R,
                "configuration": label,
                "mean_nrmse": float(a["mean_nrmse"]),
                "std_nrmse": float(a["std_nrmse"]),
                "gain_vs_baseline": np.nan if cfg == "0000" else gain,
                "gain_vs_baseline_pct": "baseline" if cfg == "0000" else f"{100.0 * gain:+.2f}%",
                "win_rate_vs_baseline": np.nan if cfg == "0000" else float(p["win_rate_vs_baseline"]),
                "feature_dim": int(round(float(a["feature_dim"]))),
                "readout_params": int(round(float(a["readout_params"]))),
                "fixed_random_params": int(round(float(a["fixed_random_params"]))),
                "seeds": int(a["seeds"]),
                "train_sizes": int(a["settings"]),
            }
        )
    table = pd.DataFrame(rows)
    table.to_csv(out_dir / "lorenz_k6_factorial_ehor_table.csv", index=False)
    paired.to_csv(out_dir / "lorenz_k6_factorial_ehor_paired_vs_baseline.csv", index=False)

    per_rows = []
    for (train_size, condition), group in trials.groupby(["train_size", "noise_condition"]):
        paired_group = paired_gain_table(group)
        agg_group = group.groupby("config_id").agg(mean_nrmse=("nrmse", "mean"), seeds=("seed", "nunique")).reset_index()
        for idx, (E, H, O, R, label) in enumerate(FACTORIAL_ORDER, start=1):
            cfg = config_id(E, H, O, R)
            a = agg_group[agg_group["config_id"] == cfg].iloc[0]
            p = paired_group[paired_group["config_id"] == cfg].iloc[0]
            gain = float(p["gain_vs_baseline"])
            per_rows.append(
                {
                    "train_size": int(train_size),
                    "noise_condition": condition,
                    "#": idx,
                    "E": E,
                    "H": H,
                    "O": O,
                    "R": R,
                    "configuration": label,
                    "mean_nrmse": float(a["mean_nrmse"]),
                    "gain_vs_baseline": np.nan if cfg == "0000" else gain,
                    "gain_vs_baseline_pct": "baseline" if cfg == "0000" else f"{100.0 * gain:+.2f}%",
                    "win_rate_vs_baseline": np.nan if cfg == "0000" else float(p["win_rate_vs_baseline"]),
                    "seeds": int(a["seeds"]),
                }
            )
    by_train = pd.DataFrame(per_rows)
    by_train.to_csv(out_dir / "lorenz_k6_factorial_ehor_by_train.csv", index=False)
    return table, by_train


def write_report(out_dir: Path, table: pd.DataFrame, by_train: pd.DataFrame, metadata: Dict[str, object]) -> None:
    lines = [
        "# Lorenz-96 K=6 full E/H/O/R factorial table\n\n",
        "This is a full 2^4 symmetry-placement table with four binary factors: ",
        "`E` shared/cyclic encoding weights, `H` cyclic Hamiltonian couplings, ",
        "`O` rich Pauli observable orbits, and `R` shared cyclic readout. ",
        "The baseline `0000` is fully untied: site-dependent encoding, site-dependent Hamiltonian couplings, basic one-body observables, and untied readout.\n\n",
        f"Settings: K={metadata['K']}, seeds={metadata['n_seeds']}, train sizes={metadata['train_sizes']}, noise={metadata['noise_conditions']}.\n\n",
        "## Aggregate table\n\n",
        "| # | E | H | O | R | Configuration | NRMSE | Gain vs baseline | Win rate | Features | Readout params |\n",
        "|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|\n",
    ]
    for _, row in table.iterrows():
        win = "-" if pd.isna(row["win_rate_vs_baseline"]) else f"{float(row['win_rate_vs_baseline']):.2f}"
        lines.append(
            f"| {int(row['#'])} | {int(row['E'])} | {int(row['H'])} | {int(row['O'])} | {int(row['R'])} | "
            f"{row['configuration']} | {float(row['mean_nrmse']):.4f} | {row['gain_vs_baseline_pct']} | "
            f"{win} | {int(row['feature_dim'])} | {int(row['readout_params'])} |\n"
        )
    lines.extend(
        [
            "\n## Files\n\n",
            "- `lorenz_k6_factorial_ehor_trials.csv`: all seed/train/config trials.\n",
            "- `lorenz_k6_factorial_ehor_table.csv`: aggregate 2^4 factorial table.\n",
            "- `lorenz_k6_factorial_ehor_by_train.csv`: same table split by train size.\n",
            "- `lorenz_k6_factorial_ehor_paired_vs_baseline.csv`: paired gains against `0000`.\n",
        ]
    )
    (out_dir / "README_lorenz_k6_factorial_ehor.md").write_text("".join(lines))


def run(args: argparse.Namespace) -> None:
    t0 = time.time()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    train_sizes = [int(v) for v in args.train_sizes]
    noise_conditions = ["exact"]
    display_name, K, maker = cross.DATASETS["Lorenz96_K6"]
    need = max(train_sizes) + int(args.n_val) + int(args.n_test)
    X_raw, Y_raw, _ = maker(need)
    X, Y, _ = cross.normalize_xy(X_raw[:need], Y_raw[:need], max(train_sizes))
    cfg_args = rev.make_base_args(K, train_sizes, int(args.n_val), int(args.n_test), int(args.batch_size))
    val = np.arange(max(train_sizes), max(train_sizes) + cfg_args.n_val)
    test = np.arange(max(train_sizes) + cfg_args.n_val, max(train_sizes) + cfg_args.n_val + cfg_args.n_test)
    alphas = np.logspace(cfg_args.alpha_min_exp, cfg_args.alpha_max_exp, cfg_args.n_alphas)
    rows: List[Dict[str, object]] = []

    for seed in range(int(args.n_seeds)):
        print(f"[factorial] Lorenz96_K6 seed {seed + 1}/{args.n_seeds}", flush=True)
        feature_cache: Dict[Tuple[int, int, int], Tuple[np.ndarray, int, int]] = {}
        for E in [0, 1]:
            for H in [0, 1]:
                for O in [0, 1]:
                    qfm = DecoupledEHQFM(
                        K,
                        cfg_args.patch_offsets,
                        depth=cfg_args.ham_depth,
                        seed=seed + 10_000 * E + 1_000 * H + 100 * O,
                        encoding_tied=bool(E),
                        hamiltonian_tied=bool(H),
                        observable_orbits=bool(O),
                    )
                    F = qfm.transform_site(X, batch_size=cfg_args.batch_size)
                    feature_cache[(E, H, O)] = (F, F.shape[-1], fixed_random_param_count(qfm))

        for E, H, O, R, label in FACTORIAL_ORDER:
            F, feature_dim, fixed_params = feature_cache[(E, H, O)]
            readout_mode = "shared" if R else "untied"
            readout_params = feature_dim if R else feature_dim * K
            for train_size in train_sizes:
                tr = np.arange(train_size)
                if R:
                    pred, alpha = rev.fit_shared_prediction(F, X, Y, tr, val, test, alphas)
                else:
                    pred, alpha = rev.fit_untied_prediction(F, X, Y, tr, val, test, alphas)
                rows.append(
                    {
                        "dataset_key": "Lorenz96_K6",
                        "dataset": display_name,
                        "K": K,
                        "seed": seed,
                        "train_size": train_size,
                        "noise_condition": "exact",
                        "E": E,
                        "H": H,
                        "O": O,
                        "R": R,
                        "config_id": config_id(E, H, O, R),
                        "configuration": label,
                        "readout_mode": readout_mode,
                        "nrmse": rev.base.nrmse(pred, Y[test]),
                        "alpha": alpha,
                        "feature_dim": feature_dim,
                        "readout_params": readout_params,
                        "fixed_random_params": fixed_params,
                    }
                )

    trials = pd.DataFrame(rows)
    trials.to_csv(out_dir / "lorenz_k6_factorial_ehor_trials.csv", index=False)
    table, by_train = build_tables(trials, out_dir)
    metadata = {
        "dataset": "Lorenz96_K6",
        "K": K,
        "n_seeds": int(args.n_seeds),
        "train_sizes": train_sizes,
        "noise_conditions": noise_conditions,
        "n_val": int(args.n_val),
        "n_test": int(args.n_test),
        "batch_size": int(args.batch_size),
        "elapsed_sec": time.time() - t0,
    }
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    write_report(out_dir, table, by_train, metadata)
    print(f"[factorial] wrote results to {out_dir}", flush=True)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--out_dir",
        default=str(Path(__file__).resolve().parent / "results_lorenz_k6_factorial_ehor"),
    )
    parser.add_argument("--n_seeds", type=int, default=20)
    parser.add_argument("--train_sizes", type=int, nargs="+", default=[100, 200, 400])
    parser.add_argument("--n_val", type=int, default=220)
    parser.add_argument("--n_test", type=int, default=420)
    parser.add_argument("--batch_size", type=int, default=180)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    run(parse_args(argv))


if __name__ == "__main__":
    main()
