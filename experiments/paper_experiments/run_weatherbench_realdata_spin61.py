from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import qrc_experiment_utils as rev
from prepare_weatherbench2_subset import (
    EXPECTED_SHA256 as PREPARED_NC_EXPECTED_SHA256,
    SOURCE_URL as WEATHERBENCH2_SOURCE_URL,
    TIME_END as PREPARED_TIME_END,
    TIME_START as PREPARED_TIME_START,
    sha256_file,
)
from weatherbench_statistics import seed_cluster_bootstrap


FEATURE_DIM = 61
K = 8
TARGET_LONS = np.arange(0.0, 360.0, 45.0)
ONE_OFFSETS = [0, -1, 1, -2, 2]
PAIR_OFFSETS = [1, -1, 2, -2]
MIXED_PAIRS = [("Z", "X"), ("X", "Z"), ("Z", "Y"), ("Y", "Z")]
THREE_BLOCKS = [
    ((-1, 0, 1), [("Z", "Z", "Z"), ("X", "X", "X"), ("Y", "Y", "Y"), ("Z", "X", "Z")]),
    ((-2, -1, 0), [("Z", "Z", "Z"), ("Z", "Y", "Z")]),
    ((0, 1, 2), [("Z", "Z", "Z"), ("X", "Z", "X")]),
]
BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SEED = 20260710


def default_prepared_nc() -> Path:
    env = Path(sys.argv[0]).resolve()
    if "WEATHERBENCH_PREPARED_NC" in __import__("os").environ:
        return Path(__import__("os").environ["WEATHERBENCH_PREPARED_NC"]).expanduser()
    candidates = [
        ROOT.parents[1] / "qrc_weather" / "data" / "cache" / "weatherbench2_real_smoke" / "prepared.nc",
        ROOT.parents[2] / "qrc_weather" / "data" / "cache" / "weatherbench2_real_smoke" / "prepared.nc",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return env.parent / "prepared.nc"


def cyclic_distance(i: int, j: int, k: int) -> int:
    d = abs(i - j) % k
    return min(d, k - d)


def is_cyclic_shift(perm: np.ndarray) -> bool:
    delta = (perm - np.arange(len(perm))) % len(perm)
    return bool(np.all(delta == delta[0]))


def sample_noncyclic_derangement(rng: np.random.Generator, k: int) -> np.ndarray:
    for _ in range(10000):
        perm = rng.permutation(k)
        if np.all(perm != np.arange(k)) and not is_cyclic_shift(perm):
            return perm.astype(int)
    raise RuntimeError(f"could not sample non-cyclic derangement for K={k}")


def make_scramble_plans(
    *,
    k: int,
    feature_dim: int,
    n_scrambles: int,
    seed: int,
) -> list[np.ndarray]:
    rng = np.random.default_rng(seed)
    plans: list[np.ndarray] = []
    identity = np.arange(k, dtype=int)
    for _ in range(int(n_scrambles)):
        plan = np.empty((feature_dim, k), dtype=int)
        plan[0] = identity
        for d in range(1, feature_dim):
            plan[d] = sample_noncyclic_derangement(rng, k)
        plans.append(plan)
    return plans


def apply_observable_scramble(features: np.ndarray, plan: np.ndarray) -> np.ndarray:
    out = features.copy()
    for d in range(1, features.shape[-1]):
        out[:, :, d] = features[:, plan[d], d]
    return out


def rotate_bloch(
    bx: np.ndarray,
    by: np.ndarray,
    bz: np.ndarray,
    fx: np.ndarray,
    fy: np.ndarray,
    fz: np.ndarray,
    dt: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    norm = np.sqrt(fx * fx + fy * fy + fz * fz) + 1e-12
    ux = fx / norm
    uy = fy / norm
    uz = fz / norm
    angle = 2.0 * dt * norm
    c = np.cos(angle)
    s = np.sin(angle)
    dot = ux * bx + uy * by + uz * bz
    cross_x = uy * bz - uz * by
    cross_y = uz * bx - ux * bz
    cross_z = ux * by - uy * bx
    nbx = bx * c + cross_x * s + ux * dot * (1.0 - c)
    nby = by * c + cross_y * s + uy * dot * (1.0 - c)
    nbz = bz * c + cross_z * s + uz * dot * (1.0 - c)
    scale = np.maximum(np.sqrt(nbx * nbx + nby * nby + nbz * nbz), 1e-12)
    return nbx / scale, nby / scale, nbz / scale


class RingSpin61:
    """Mean-field cyclic spin-ring reservoir with a fixed 61-channel readout budget."""

    def __init__(
        self,
        *,
        k: int,
        seed: int,
        encoding_tied: bool,
        hamiltonian_tied: bool,
        trotter_steps: int,
        gamma: float,
    ):
        self.k = int(k)
        self.trotter_steps = int(trotter_steps)
        self.gamma = float(gamma)
        rng = np.random.default_rng(220000 + int(seed))
        n_e = 1 if encoding_tied else self.k
        n_h = 1 if hamiltonian_tied else self.k
        self.input_scale = 0.90 + rng.normal(0.0, 0.045, n_e)
        self.input_bias = rng.normal(0.0, 0.040, n_e)
        self.hx = 0.35 + rng.normal(0.0, 0.035, n_h)
        self.hz = 0.22 + rng.normal(0.0, 0.035, n_h)
        self.jzz = 0.55 + rng.normal(0.0, 0.050, n_h)
        self.jxx = 0.18 + rng.normal(0.0, 0.030, n_h)
        self.dt = float(0.70 + rng.normal(0.0, 0.015))

    def _site_params(self, arr: np.ndarray) -> np.ndarray:
        if len(arr) == 1:
            return np.full(self.k, float(arr[0]))
        return arr.copy()

    def transform(self, x: np.ndarray) -> np.ndarray:
        t_len, k = x.shape
        if k != self.k:
            raise ValueError(f"expected K={self.k}, got {k}")

        input_scale = self._site_params(self.input_scale)
        input_bias = self._site_params(self.input_bias)
        hx = self._site_params(self.hx)
        hz = self._site_params(self.hz)
        jzz = self._site_params(self.jzz)
        jxx = self._site_params(self.jxx)
        eta = np.exp(-2.0 * self.gamma * self.dt / float(self.trotter_steps))
        out = np.empty((t_len, k, FEATURE_DIM), dtype=float)

        for t, row in enumerate(x):
            theta = 0.5 * np.pi + input_scale * row + input_bias
            bx = np.sin(theta)
            by = 0.08 * np.sin(2.0 * theta + 0.3 * np.roll(row, 1))
            bz = np.cos(theta)
            for _ in range(self.trotter_steps):
                left_x, right_x = np.roll(bx, 1), np.roll(bx, -1)
                left_y, right_y = np.roll(by, 1), np.roll(by, -1)
                left_z, right_z = np.roll(bz, 1), np.roll(bz, -1)
                jxx_left, jxx_right = np.roll(jxx, 1), jxx
                jzz_left, jzz_right = np.roll(jzz, 1), jzz
                fx = hx + jxx_left * left_x + jxx_right * right_x + 0.10 * input_scale * row
                fy = 0.35 * (jxx_right * right_z - jxx_left * left_z) + 0.12 * (right_y + left_y)
                fz = hz + jzz_left * left_z + jzz_right * right_z + 0.18 * input_scale * row
                bx, by, bz = rotate_bloch(
                    bx,
                    by,
                    bz,
                    fx,
                    fy,
                    fz,
                    self.dt / float(self.trotter_steps),
                )
                bx *= eta
                by *= 0.96 * eta
                scale = np.maximum(np.sqrt(bx * bx + by * by + bz * bz), 1e-12)
                bx, by, bz = bx / scale, by / scale, bz / scale

            values = {"X": bx, "Y": by, "Z": bz}
            features = np.empty((k, FEATURE_DIM), dtype=float)
            features[:, 0] = 1.0
            col = 1
            for off in ONE_OFFSETS:
                for p in "ZXY":
                    features[:, col] = np.roll(values[p], -off)
                    col += 1
            for off in PAIR_OFFSETS:
                for p in "ZXY":
                    features[:, col] = values[p] * np.roll(values[p], -off)
                    col += 1
            for off in PAIR_OFFSETS:
                for p, q in MIXED_PAIRS:
                    features[:, col] = values[p] * np.roll(values[q], -off)
                    col += 1
            for offsets, patterns in THREE_BLOCKS:
                for pattern in patterns:
                    v = np.ones(k)
                    for p, off in zip(pattern, offsets):
                        v *= np.roll(values[p], -off)
                    features[:, col] = v
                    col += 1
            for p in "ZXY":
                features[:, col] = values[p].mean()
                col += 1
            for r in [1, 2]:
                for p in "ZXY":
                    features[:, col] = (values[p] * np.roll(values[p], -r)).mean()
                    col += 1
            if col != FEATURE_DIM:
                raise AssertionError(f"feature construction ended at {col}, expected {FEATURE_DIM}")
            out[t] = features
        return np.clip(out, -1.0, 1.0)


def prepare_ring(
    ds: xr.Dataset,
    *,
    variable: str,
    train_size: int,
    target_lat: float,
    horizon_steps: int,
    n_val: int,
    n_test: int,
) -> tuple[float, np.ndarray, np.ndarray]:
    da = (
        ds[variable]
        .sel(latitude=target_lat, method="nearest")
        .sel(longitude=TARGET_LONS, method="nearest")
    )
    actual_lat = float(da.latitude.values)
    raw = da.transpose("time", "longitude").values.astype(float)
    need = int(train_size) + int(n_val) + int(n_test)
    x_raw = raw[:-horizon_steps][:need]
    y_raw = raw[horizon_steps:][:need]
    mean = float(x_raw[:train_size].mean())
    std = float(x_raw[:train_size].std() + 1e-12)
    return actual_lat, (x_raw - mean) / std, (y_raw - mean) / std


def fit_prediction(
    features: np.ndarray,
    x: np.ndarray,
    y: np.ndarray,
    *,
    train_size: int,
    n_val: int,
    n_test: int,
    shared_readout: bool,
    alphas: np.ndarray,
) -> tuple[float, float]:
    train_index = np.arange(int(train_size))
    val_index = np.arange(int(train_size), int(train_size) + int(n_val))
    test_index = np.arange(int(train_size) + int(n_val), int(train_size) + int(n_val) + int(n_test))
    if shared_readout:
        pred, alpha = rev.fit_shared_prediction(features, x, y, train_index, val_index, test_index, alphas)
    else:
        pred, alpha = rev.fit_untied_prediction(features, x, y, train_index, val_index, test_index, alphas)
    return float(rev.base.nrmse(pred, y[test_index])), float(alpha)


def summarize(paired: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    full = paired[paired["config"] == "1111"].copy()
    rows = []
    for train_size, group in full.groupby("train_size"):
        vals = group["gain"].to_numpy()
        _, lo, hi, _ = seed_cluster_bootstrap(
            group,
            np.random.default_rng(BOOTSTRAP_SEED + 1000 + int(train_size)),
            n_boot=BOOTSTRAP_RESAMPLES,
        )
        rows.append(
            {
                "train_size": int(train_size),
                "baseline_nrmse": float(group["baseline_nrmse"].mean()),
                "full_nrmse": float(group["nrmse"].mean()),
                "mean_gain": float(vals.mean()),
                "median_gain": float(np.median(vals)),
                "ci95_low": lo,
                "ci95_high": hi,
                "win_rate": float(np.mean(vals > 0.0)),
                "beats_persistence": float(group["beats_persistence"].mean()),
                "paired_rows": int(len(group)),
            }
        )
    vals = full["gain"].to_numpy()
    _, lo, hi, _ = seed_cluster_bootstrap(
        full,
        np.random.default_rng(BOOTSTRAP_SEED),
        n_boot=BOOTSTRAP_RESAMPLES,
    )
    rows.append(
        {
            "train_size": -1,
            "baseline_nrmse": float(full["baseline_nrmse"].mean()),
            "full_nrmse": float(full["nrmse"].mean()),
            "mean_gain": float(vals.mean()),
            "median_gain": float(np.median(vals)),
            "ci95_low": lo,
            "ci95_high": hi,
            "win_rate": float(np.mean(vals > 0.0)),
            "beats_persistence": float(full["beats_persistence"].mean()),
            "paired_rows": int(len(full)),
        }
    )
    by_train = pd.DataFrame(rows)

    by_lat = (
        full.groupby(["train_size", "actual_lat"], as_index=False)
        .agg(
            baseline_nrmse=("baseline_nrmse", "mean"),
            full_nrmse=("nrmse", "mean"),
            mean_gain=("gain", "mean"),
            median_gain=("gain", "median"),
            win_rate=("gain", lambda s: float(np.mean(np.asarray(s) > 0.0))),
            paired_rows=("gain", "size"),
        )
        .sort_values(["train_size", "actual_lat"])
    )
    return by_train, by_lat


def parse_float_list(values: Iterable[str]) -> list[float]:
    return [float(v) for v in values]


def run(args: argparse.Namespace) -> None:
    t0 = time.time()
    prepared_nc = Path(args.prepared_nc).expanduser()
    if not prepared_nc.exists():
        raise FileNotFoundError(
            f"WeatherBench prepared NetCDF not found: {prepared_nc}. "
            "Pass --prepared_nc or set WEATHERBENCH_PREPARED_NC."
        )

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    train_sizes = [int(v) for v in args.train_sizes]
    latitudes = parse_float_list(args.latitudes)
    alphas = np.logspace(float(args.alpha_min_exp), float(args.alpha_max_exp), int(args.n_alphas))
    plans = make_scramble_plans(
        k=K,
        feature_dim=FEATURE_DIM,
        n_scrambles=int(args.n_scrambles),
        seed=int(args.scramble_seed),
    )
    ds = xr.open_dataset(prepared_nc)

    prepared_nc_sha256 = sha256_file(prepared_nc)
    metadata = {
        "experiment": "weatherbench_z500_ring_spin61_equal61_0000_vs_1111",
        "prepared_nc": "<external WeatherBench2 prepared NetCDF supplied at run time>",
        "prepared_nc_filename": prepared_nc.name,
        "prepared_nc_sha256": prepared_nc_sha256,
        "prepared_nc_expected_sha256": PREPARED_NC_EXPECTED_SHA256,
        "prepared_nc_matches_archived_cache": prepared_nc_sha256
        == PREPARED_NC_EXPECTED_SHA256,
        "weatherbench2_source": WEATHERBENCH2_SOURCE_URL,
        "prepared_time_start": PREPARED_TIME_START,
        "prepared_time_end": PREPARED_TIME_END,
        "variable": str(args.variable),
        "K": K,
        "target_longitudes": TARGET_LONS.tolist(),
        "target_latitudes": latitudes,
        "train_sizes": train_sizes,
        "n_val": int(args.n_val),
        "n_test": int(args.n_test),
        "horizon_steps": int(args.horizon_steps),
        "horizon_hours": int(args.horizon_steps) * 6,
        "n_seeds": int(args.n_seeds),
        "seed_offset_1111": 11000,
        "feature_dim": FEATURE_DIM,
        "n_scrambles_for_0000": int(args.n_scrambles),
        "scramble_seed": int(args.scramble_seed),
        "ridge_alphas": [float(v) for v in alphas],
        "reservoir": "mean-field dissipative cyclic spin ring",
        "comparison": "0000 scrambled/untied versus 1111 tied/aligned/shared",
        "confidence_interval": {
            "method": "two-sided percentile bootstrap of complete reservoir-seed clusters",
            "resamples": BOOTSTRAP_RESAMPLES,
            "numpy_seed": BOOTSTRAP_SEED,
        },
    }

    rows: list[dict[str, object]] = []
    for train_size in train_sizes:
        for target_lat in latitudes:
            actual_lat, x, y = prepare_ring(
                ds,
                variable=str(args.variable),
                train_size=train_size,
                target_lat=target_lat,
                horizon_steps=int(args.horizon_steps),
                n_val=int(args.n_val),
                n_test=int(args.n_test),
            )
            test_index = np.arange(train_size + int(args.n_val), train_size + int(args.n_val) + int(args.n_test))
            persistence = float(rev.base.nrmse(x[test_index], y[test_index]))
            print(
                f"train={train_size:3d} lat={actual_lat:+07.4f} persistence={persistence:.6f}",
                flush=True,
            )
            for seed in range(int(args.n_seeds)):
                baseline_reservoir = RingSpin61(
                    k=K,
                    seed=seed,
                    encoding_tied=False,
                    hamiltonian_tied=False,
                    trotter_steps=int(args.trotter_steps),
                    gamma=float(args.gamma),
                )
                baseline_features = baseline_reservoir.transform(x)
                baseline_vals = [
                    fit_prediction(
                        apply_observable_scramble(baseline_features, plan),
                        x,
                        y,
                        train_size=train_size,
                        n_val=int(args.n_val),
                        n_test=int(args.n_test),
                        shared_readout=False,
                        alphas=alphas,
                    )
                    for plan in plans
                ]
                nrmse_0000 = float(np.mean([v[0] for v in baseline_vals]))
                alpha_0000 = float(np.median([v[1] for v in baseline_vals]))

                full_reservoir = RingSpin61(
                    k=K,
                    seed=seed + 11000,
                    encoding_tied=True,
                    hamiltonian_tied=True,
                    trotter_steps=int(args.trotter_steps),
                    gamma=float(args.gamma),
                )
                full_features = full_reservoir.transform(x)
                nrmse_1111, alpha_1111 = fit_prediction(
                    full_features,
                    x,
                    y,
                    train_size=train_size,
                    n_val=int(args.n_val),
                    n_test=int(args.n_test),
                    shared_readout=True,
                    alphas=alphas,
                )

                for config, nrmse, alpha in [
                    ("0000", nrmse_0000, alpha_0000),
                    ("1111", nrmse_1111, alpha_1111),
                ]:
                    rows.append(
                        {
                            "dataset": "WeatherBench2_z500_longitude_ring",
                            "variable": str(args.variable),
                            "train_size": int(train_size),
                            "actual_lat": float(actual_lat),
                            "seed": int(seed),
                            "config": config,
                            "nrmse": float(nrmse),
                            "alpha": float(alpha),
                            "feature_dim": FEATURE_DIM,
                            "persistence_nrmse": persistence,
                            "beats_persistence": bool(nrmse < persistence),
                        }
                    )

    trials = pd.DataFrame(rows)
    trials_path = out_dir / "weatherbench_z500_ring_spin61_trials.csv"
    trials.to_csv(trials_path, index=False)
    base = trials[trials["config"] == "0000"][
        ["train_size", "actual_lat", "seed", "nrmse"]
    ].rename(columns={"nrmse": "baseline_nrmse"})
    paired = trials.merge(base, on=["train_size", "actual_lat", "seed"])
    paired["gain"] = (paired["baseline_nrmse"] - paired["nrmse"]) / paired["baseline_nrmse"].abs()
    paired_path = out_dir / "weatherbench_z500_ring_spin61_paired.csv"
    paired.to_csv(paired_path, index=False)

    by_train, by_lat = summarize(paired)
    summary_path = out_dir / "weatherbench_z500_ring_spin61_summary.csv"
    by_lat_path = out_dir / "weatherbench_z500_ring_spin61_by_lat_train.csv"
    by_train.to_csv(summary_path, index=False)
    by_lat.to_csv(by_lat_path, index=False)
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")

    print("\nSUMMARY_1111_VS_0000")
    for _, row in by_train.iterrows():
        label = "all" if int(row["train_size"]) < 0 else f"train={int(row['train_size']):3d}"
        print(
            f"{label} gain={row['mean_gain']:+.4f} "
            f"ci=[{row['ci95_low']:+.4f},{row['ci95_high']:+.4f}] "
            f"win={row['win_rate']:.2f} full={row['full_nrmse']:.4f} "
            f"base={row['baseline_nrmse']:.4f} n={int(row['paired_rows'])}",
            flush=True,
        )
    print(f"wrote {trials_path}")
    print(f"wrote {paired_path}")
    print(f"wrote {summary_path}")
    print(f"elapsed_sec {time.time() - t0:.2f}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "WeatherBench2 z500 real-data longitude-ring stress test for "
            "full symmetry placement in a 61-feature spin-ring reservoir."
        )
    )
    parser.add_argument("--prepared_nc", default=str(default_prepared_nc()))
    parser.add_argument("--out_dir", default=str(ROOT / "exp7_weatherbench_realdata_stress"))
    parser.add_argument("--variable", default="z500")
    parser.add_argument(
        "--train_sizes",
        nargs="+",
        type=int,
        default=[10, 15, 20, 30, 40, 60, 80],
    )
    parser.add_argument("--latitudes", nargs="+", default=["-42.0", "-19.0", "19.0", "42.0", "59.0"])
    parser.add_argument("--n_val", type=int, default=80)
    parser.add_argument("--n_test", type=int, default=240)
    parser.add_argument("--horizon_steps", type=int, default=4)
    parser.add_argument("--n_seeds", type=int, default=100)
    parser.add_argument("--n_scrambles", type=int, default=3)
    parser.add_argument("--scramble_seed", type=int, default=20260628)
    parser.add_argument("--trotter_steps", type=int, default=6)
    parser.add_argument("--gamma", type=float, default=0.03)
    parser.add_argument("--alpha_min_exp", type=float, default=-8)
    parser.add_argument("--alpha_max_exp", type=float, default=4)
    parser.add_argument("--n_alphas", type=int, default=12)
    return parser.parse_args()


if __name__ == "__main__":
    run(parse_args())
