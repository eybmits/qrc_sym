from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Callable, Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd

import qrc_experiment_utils as rev


def normalize_xy(X: np.ndarray, Y: np.ndarray, n_train: int) -> Tuple[np.ndarray, np.ndarray, Dict[str, float]]:
    mean = float(X[:n_train].mean())
    std = float(X[:n_train].std() + 1e-12)
    return (X - mean) / std, (Y - mean) / std, {"mean": mean, "std": std}


def make_l96(K: int, need: int, seed: int = 123) -> Tuple[np.ndarray, np.ndarray, Dict[str, object]]:
    raw = rev.base.integrate_l96(K, steps=need + 5, dt=0.01, F=8.0, seed=seed, sample_stride=5, burn_in=1500)
    return raw[:-1][:need], raw[1:][:need], {"generator": "Lorenz-96 F=8, RK4, cyclic Zn symmetry"}


def random_fourier_ic(x: np.ndarray, rng: np.random.Generator, max_mode: int = 5, amp: float = 1.0) -> np.ndarray:
    u = np.zeros_like(x)
    for k in range(1, max_mode + 1):
        scale = amp / (k ** 1.2)
        u += rng.normal(scale=scale) * np.sin(k * x)
        u += rng.normal(scale=scale) * np.cos(k * x)
    u = u / (np.max(np.abs(u)) + 1e-12)
    return rng.uniform(0.6, 1.4) * u + rng.normal(scale=0.05)


def make_advection(K: int, need: int, seed: int = 123, nx: int = 64, c: float = 1.0, dt: float = 0.04) -> Tuple[np.ndarray, np.ndarray, Dict[str, object]]:
    rng = np.random.default_rng(seed)
    x = np.linspace(0, 2 * np.pi, nx, endpoint=False)
    u = random_fourier_ic(x, rng, max_mode=8)
    k = np.fft.fftfreq(nx, d=1.0 / nx)
    uh = np.fft.fft(u)
    phase = np.exp(-1j * k * c * dt)
    sensors = np.linspace(0, nx, K, endpoint=False, dtype=int)
    out = []
    for _ in range(need + 5):
        uh *= phase
        out.append(np.fft.ifft(uh).real[sensors].copy())
    raw = np.asarray(out)
    return raw[:-1][:need], raw[1:][:need], {"generator": "Periodic linear advection sensor ring"}


def burgers_rhs(u: np.ndarray, k: np.ndarray, nu: float) -> np.ndarray:
    uh = np.fft.fft(u)
    ux = np.fft.ifft(1j * k * uh).real
    uxx = np.fft.ifft(-(k ** 2) * uh).real
    return -u * ux + nu * uxx


def integrate_burgers(nx: int, n_samples: int, dt: float = 0.002, stride: int = 10, nu: float = 0.025, seed: int = 123) -> np.ndarray:
    rng = np.random.default_rng(seed)
    x = np.linspace(0, 2 * np.pi, nx, endpoint=False)
    k = np.fft.fftfreq(nx, d=1.0 / nx)
    u = random_fourier_ic(x, rng)
    out = []
    for step in range(n_samples * stride):
        k1 = burgers_rhs(u, k, nu)
        k2 = burgers_rhs(u + 0.5 * dt * k1, k, nu)
        k3 = burgers_rhs(u + 0.5 * dt * k2, k, nu)
        k4 = burgers_rhs(u + dt * k3, k, nu)
        u = u + dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6.0
        uh = np.fft.fft(u)
        cut = nx // 3
        uh[cut:-cut] = 0
        u = np.fft.ifft(uh).real
        if step % stride == 0:
            out.append(u.copy())
    return np.asarray(out)


def make_burgers(K: int, need: int, seed: int = 123) -> Tuple[np.ndarray, np.ndarray, Dict[str, object]]:
    nx = 64
    raw = integrate_burgers(nx=nx, n_samples=need + 5, seed=seed)
    sensor_idx = np.linspace(0, nx, K, endpoint=False, dtype=int)
    sensors = raw[:, sensor_idx]
    return sensors[:-1][:need], sensors[1:][:need], {"generator": "Periodic 1D Burgers sensor ring"}


def make_cml(K: int, need: int, seed: int = 123, a: float = 1.8, eps: float = 0.2, burn: int = 1000) -> Tuple[np.ndarray, np.ndarray, Dict[str, object]]:
    rng = np.random.default_rng(seed)
    x = rng.uniform(-0.5, 0.5, size=K)
    out = []
    for t in range(burn + need + 5):
        f = 1 - a * x * x
        x = (1 - eps) * f + 0.5 * eps * (np.roll(f, 1) + np.roll(f, -1))
        x = np.clip(x, -1.5, 1.5)
        if t >= burn:
            out.append(x.copy())
    raw = np.asarray(out)
    return raw[:-1][:need], raw[1:][:need], {"generator": "Periodic logistic coupled-map lattice"}


def simulate_ks(N: int, L: float, dt: float, steps: int, burn_in: int, seed: int, K_sensors: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    x = L * np.arange(N) / N
    u = np.cos(x * (2 * np.pi / L)) * (1 + np.sin(x * (2 * np.pi / L))) + 0.05 * rng.normal(size=N)
    v = np.fft.fft(u)
    k = (2 * np.pi / L) * np.fft.fftfreq(N, d=1.0 / N)
    Lk = k ** 2 - k ** 4
    E = np.exp(dt * Lk)
    E2 = np.exp(dt * Lk / 2)
    M = 32
    r = np.exp(1j * np.pi * (np.arange(1, M + 1) - 0.5) / M)
    LR = dt * Lk[:, None] + r[None, :]
    Q = dt * np.real(np.mean((np.exp(LR / 2) - 1) / LR, axis=1))
    f1 = dt * np.real(np.mean((-4 - LR + np.exp(LR) * (4 - 3 * LR + LR ** 2)) / LR ** 3, axis=1))
    f2 = dt * np.real(np.mean((2 + LR + np.exp(LR) * (-2 + LR)) / LR ** 3, axis=1))
    f3 = dt * np.real(np.mean((-4 - 3 * LR - LR ** 2 + np.exp(LR) * (4 - LR)) / LR ** 3, axis=1))
    g = -0.5j * k
    sensors = np.linspace(0, N, K_sensors, endpoint=False, dtype=int)
    out = []
    for n in range(burn_in + steps):
        Nv = g * np.fft.fft(np.real(np.fft.ifft(v)) ** 2)
        a = E2 * v + Q * Nv
        Na = g * np.fft.fft(np.real(np.fft.ifft(a)) ** 2)
        b = E2 * v + Q * Na
        Nb = g * np.fft.fft(np.real(np.fft.ifft(b)) ** 2)
        c = E2 * a + Q * (2 * Nb - Nv)
        Nc = g * np.fft.fft(np.real(np.fft.ifft(c)) ** 2)
        v = E * v + Nv * f1 + 2 * (Na + Nb) * f2 + Nc * f3
        if n >= burn_in:
            out.append(np.real(np.fft.ifft(v))[sensors].copy())
    return np.asarray(out)


def make_ks(K: int, need: int, seed: int = 123) -> Tuple[np.ndarray, np.ndarray, Dict[str, object]]:
    raw = simulate_ks(N=64, L=22.0, dt=0.10, steps=need + 5, burn_in=900, seed=seed, K_sensors=K)
    if not np.isfinite(raw).all():
        raise FloatingPointError("Kuramoto-Sivashinsky generator produced non-finite values")
    return raw[:-1][:need], raw[1:][:need], {"generator": "Kuramoto-Sivashinsky periodic sensors, ETDRK4 dt=0.10"}


def generate_mackey_glass(length: int, tau: int = 17, beta: float = 0.2, gamma: float = 0.1, n: int = 10, dt: float = 1.0, seed: int = 123, burn: int = 200) -> np.ndarray:
    rng = np.random.default_rng(seed)
    xs = list(1.2 + 0.05 * rng.normal(size=tau + 1))
    for _ in range(length + burn):
        x = xs[-1]
        xtau = xs[-tau]
        dx = beta * xtau / (1 + xtau ** n) - gamma * x
        xs.append(x + dt * dx)
    return np.asarray(xs[burn : burn + length])


def make_mackey_glass_delay(K: int, need: int, seed: int = 123) -> Tuple[np.ndarray, np.ndarray, Dict[str, object]]:
    horizon = 1
    s = generate_mackey_glass(need + K + horizon + 20, seed=seed)
    X, Y = [], []
    for t in range(K, K + need):
        X.append(s[t - K : t][::-1])
        Y.append(s[t - K + horizon : t + horizon][::-1])
    return np.asarray(X), np.asarray(Y), {"generator": "Mackey-Glass delay embedding; wrong cyclic negative control"}


DATASETS: Dict[str, Tuple[str, int, Callable[[int], Tuple[np.ndarray, np.ndarray, Dict[str, object]]]]] = {
    "Lorenz96_K6": ("Lorenz-96", 6, lambda need: make_l96(6, need)),
    "Lorenz96_K8": ("Lorenz-96", 8, lambda need: make_l96(8, need)),
    "Lorenz96_K10": ("Lorenz-96", 10, lambda need: make_l96(10, need)),
    "Lorenz96_K12": ("Lorenz-96", 12, lambda need: make_l96(12, need)),
    "Lorenz96_K16": ("Lorenz-96", 16, lambda need: make_l96(16, need)),
    "CoupledMapLattice_K6": ("Coupled Map Lattice", 6, lambda need: make_cml(6, need)),
    "Advection_K6": ("Advection", 6, lambda need: make_advection(6, need)),
    "Advection_K8": ("Advection", 8, lambda need: make_advection(8, need)),
    "Advection_K10": ("Advection", 10, lambda need: make_advection(10, need)),
    "Advection_K12": ("Advection", 12, lambda need: make_advection(12, need)),
    "Advection_K16": ("Advection", 16, lambda need: make_advection(16, need)),
    "Burgers_K6": ("Burgers", 6, lambda need: make_burgers(6, need)),
    "KuramotoSivashinsky_K6": ("Kuramoto-Sivashinsky", 6, lambda need: make_ks(6, need)),
    "KuramotoSivashinsky_K8": ("Kuramoto-Sivashinsky", 8, lambda need: make_ks(8, need)),
    "KuramotoSivashinsky_K10": ("Kuramoto-Sivashinsky", 10, lambda need: make_ks(10, need)),
    "KuramotoSivashinsky_K12": ("Kuramoto-Sivashinsky", 12, lambda need: make_ks(12, need)),
    "KuramotoSivashinsky_K16": ("Kuramoto-Sivashinsky", 16, lambda need: make_ks(16, need)),
    "MackeyGlass_wrongCyclic_K8": ("Mackey-Glass wrong cyclic", 8, lambda need: make_mackey_glass_delay(8, need)),
}


MAIN_DATASETS = [
    "Lorenz96_K6",
    "Lorenz96_K8",
    "Lorenz96_K10",
    "Lorenz96_K12",
    "Advection_K6",
    "Advection_K8",
    "Advection_K10",
    "Advection_K12",
    "KuramotoSivashinsky_K6",
    "KuramotoSivashinsky_K8",
    "KuramotoSivashinsky_K10",
    "KuramotoSivashinsky_K12",
]


DIGITAL_REALISTIC_DATASETS = [
    "Lorenz96_K8",
    "Lorenz96_K10",
    "Lorenz96_K12",
    "Advection_K8",
    "KuramotoSivashinsky_K8",
]


PAPER_DIGITAL_DATASETS = [
    "Lorenz96_K8",
    "Lorenz96_K10",
    "Lorenz96_K12",
    "Advection_K8",
    "Advection_K10",
    "Advection_K12",
    "KuramotoSivashinsky_K8",
    "KuramotoSivashinsky_K10",
    "KuramotoSivashinsky_K12",
]


SPIN_REALISTIC_DATASETS = [
    "Lorenz96_K8",
    "Lorenz96_K10",
    "Lorenz96_K12",
    "Lorenz96_K16",
    "Advection_K8",
    "Advection_K16",
    "KuramotoSivashinsky_K8",
    "KuramotoSivashinsky_K16",
]


def evidence_class(dataset_key: str, mean_gain: float, positive_settings: int, settings_ci_positive: int, settings: int) -> str:
    if "MackeyGlass" in dataset_key:
        if positive_settings <= settings // 2 or mean_gain <= 0.01:
            return "negativ/control"
        return "control_warning"
    if mean_gain > 0 and positive_settings == settings and settings_ci_positive >= max(1, settings // 2):
        return "stark"
    if mean_gain > 0 and positive_settings >= max(1, settings // 2):
        return "directional"
    return "negativ/control"


def run_cross_dataset(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    dataset_keys = args.datasets or list(DATASETS.keys())
    train_sizes = [int(v) for v in args.train_sizes]
    n_val = int(args.n_val)
    n_test = int(args.n_test)
    need = max(train_sizes) + n_val + n_test
    t0 = time.time()
    rows: List[Dict[str, object]] = []
    metadata: Dict[str, object] = {
        "n_seeds": int(args.n_seeds),
        "train_sizes": train_sizes,
        "n_val": n_val,
        "n_test": n_test,
        "noise_conditions": rev.NOISE_CONDITIONS,
        "datasets": {},
    }

    for dataset_key in dataset_keys:
        display_name, K, maker = DATASETS[dataset_key]
        print(f"[cross20] {dataset_key} K={K}", flush=True)
        X_raw, Y_raw, meta = maker(need)
        X, Y, norm = normalize_xy(X_raw[:need], Y_raw[:need], max(train_sizes))
        meta.update(norm)
        metadata["datasets"][dataset_key] = {"display_name": display_name, "K": K, **meta}
        cfg_args = rev.make_base_args(K, train_sizes, n_val, n_test, int(args.batch_size))
        val = np.arange(max(train_sizes), max(train_sizes) + n_val)
        test = np.arange(max(train_sizes) + n_val, max(train_sizes) + n_val + n_test)
        alphas = np.logspace(cfg_args.alpha_min_exp, cfg_args.alpha_max_exp, cfg_args.n_alphas)
        patches = rev.base.make_local_patches(X, cfg_args.patch_offsets)
        resource = rev.resource_estimate(K, "rich_context")

        for seed in range(int(args.n_seeds)):
            print(f"[cross20] {dataset_key} seed {seed + 1}/{args.n_seeds}", flush=True)
            local_qfm = rev.base.LocalPatchQFM(patches.shape[-1], cfg_args.local_qubits, cfg_args.local_depth, seed=seed)
            F_local_exact = local_qfm.transform(patches.reshape(-1, patches.shape[-1])).reshape(len(X), K, -1)
            local_labels = rev.local_group_labels(local_qfm)
            local_fixed_params = rev.fixed_random_param_count(local_qfm)

            ham_qfm = rev.base.CyclicHamiltonianQFM(K, cfg_args.patch_offsets, cfg_args.ham_depth, seed=seed + 3000, mode="cyclic", obs_set="rich_context")
            F_ham_exact = ham_qfm.transform_site(X, batch_size=cfg_args.batch_size)
            ham_labels = rev.feature_group_labels(ham_qfm)
            ham_fixed_params = rev.fixed_random_param_count(ham_qfm)

            for condition in rev.NOISE_CONDITIONS:
                rng = np.random.default_rng(cfg_args.noise_seed_base + 100_000 * seed + 1_000 * K + rev.CONDITION_SEED_OFFSETS[condition])
                F_local = rev.apply_noise(F_local_exact, local_labels, condition, rng, resource)
                F_ham = rev.apply_noise(F_ham_exact, ham_labels, condition, rng, resource)
                for train_size in train_sizes:
                    tr = np.arange(train_size)
                    model_inputs = [
                        ("local_untied_qrc", F_local, "untied", local_fixed_params, F_local.shape[-1] * K),
                        ("readout_shared_sym_qrc", F_local, "shared", local_fixed_params, F_local.shape[-1]),
                        ("ham_cyclic_rich_context_qrc", F_ham, "shared", ham_fixed_params, F_ham.shape[-1]),
                    ]
                    for model, F, mode, fixed_params, readout_params in model_inputs:
                        if mode == "untied":
                            pred, alpha = rev.fit_untied_prediction(F, X, Y, tr, val, test, alphas)
                        else:
                            pred, alpha = rev.fit_shared_prediction(F, X, Y, tr, val, test, alphas)
                        rows.append(
                            {
                                "dataset_key": dataset_key,
                                "dataset": display_name,
                                "K": K,
                                "seed": seed,
                                "train_size": train_size,
                                "noise_condition": condition,
                                "model": model,
                                "nrmse": rev.base.nrmse(pred, Y[test]),
                                "alpha": alpha,
                                "feature_dim": F.shape[-1],
                                "readout_params": readout_params,
                                "fixed_random_params": fixed_params,
                                "measurement_groups": resource["measurement_groups"] if model.startswith("ham_") else 0,
                                "depth_native_rzz": resource["depth_native_rzz"] if model.startswith("ham_") else 0,
                                "depth_cnot_decomposed": resource["depth_cnot_decomposed"] if model.startswith("ham_") else 0,
                            }
                        )

    trials = pd.DataFrame(rows)
    trials.to_csv(out_dir / "cross_dataset_20seed_trials.csv", index=False)
    summary = rev.aggregate_trials(trials, ["dataset_key", "dataset", "K", "noise_condition", "train_size"])
    summary.to_csv(out_dir / "cross_dataset_20seed_summary.csv", index=False)
    paired_shared = rev.paired_table(trials, "readout_shared_sym_qrc", ["dataset_key", "dataset", "K", "noise_condition", "train_size"])
    paired_shared.to_csv(out_dir / "cross_dataset_20seed_paired_vs_shared.csv", index=False)

    ham = paired_shared[paired_shared["model"] == "ham_cyclic_rich_context_qrc"].copy()
    detail = ham[
        [
            "dataset_key",
            "dataset",
            "K",
            "noise_condition",
            "train_size",
            "mean_baseline",
            "mean_model",
            "mean_relative_gain",
            "ci95_low",
            "ci95_high",
            "win_rate",
            "n_pairs",
            "p_wilcoxon",
            "p_holm",
        ]
    ].sort_values(["dataset_key", "train_size", "noise_condition"])
    detail.to_csv(out_dir / "cross_dataset_20seed_hamrich_detail.csv", index=False)

    by_noise = (
        ham.groupby(["dataset_key", "dataset", "K", "noise_condition"])
        .agg(
            n_settings=("train_size", "count"),
            seeds=("n_pairs", "max"),
            mean_gain=("mean_relative_gain", "mean"),
            min_gain=("mean_relative_gain", "min"),
            max_gain=("mean_relative_gain", "max"),
            mean_win_rate=("win_rate", "mean"),
            settings_ci_positive=("ci95_low", lambda x: int(np.sum(np.asarray(x) > 0))),
            positive_settings=("mean_relative_gain", lambda x: int(np.sum(np.asarray(x) > 0))),
        )
        .reset_index()
    )
    by_noise.to_csv(out_dir / "cross_dataset_20seed_by_noise.csv", index=False)

    verdict_rows = []
    for (dataset_key, dataset, K), group in ham.groupby(["dataset_key", "dataset", "K"]):
        settings = int(len(group))
        positive_settings = int(np.sum(group["mean_relative_gain"].to_numpy() > 0))
        settings_ci_positive = int(np.sum(group["ci95_low"].to_numpy() > 0))
        mean_gain = float(group["mean_relative_gain"].mean())
        verdict_rows.append(
            {
                "evidence": evidence_class(dataset_key, mean_gain, positive_settings, settings_ci_positive, settings),
                "dataset_key": dataset_key,
                "dataset": dataset,
                "K": int(K),
                "seeds": int(group["n_pairs"].max()),
                "settings": settings,
                "mean_gain": mean_gain,
                "min_gain": float(group["mean_relative_gain"].min()),
                "max_gain": float(group["mean_relative_gain"].max()),
                "positive_settings": positive_settings,
                "settings_ci_positive": settings_ci_positive,
                "mean_win_rate": float(group["win_rate"].mean()),
                "mean_baseline_nrmse": float(group["mean_baseline"].mean()),
                "mean_model_nrmse": float(group["mean_model"].mean()),
            }
        )
    verdict = pd.DataFrame(verdict_rows).sort_values(["evidence", "dataset_key"])
    verdict.to_csv(out_dir / "cross_dataset_20seed_verdict.csv", index=False)

    metadata["runtime_seconds"] = time.time() - t0
    with open(out_dir / "metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)

    with open(out_dir / "README_cross_dataset_20seeds.md", "w") as f:
        f.write("# Cross-dataset 20-seed results\n\n")
        f.write("All listed datasets use 20 paired reservoir seeds, train sizes `100,200,400`, and noise conditions `exact`, `gaussian64`, and `gate_nominal`.\n\n")
        f.write("## Verdict\n\n")
        f.write(verdict.round(5).to_markdown(index=False))
        f.write("\n\n## Mean gain by noise condition\n\n")
        f.write(by_noise.round(5).to_markdown(index=False))
        f.write("\n")
    print(f"Wrote {out_dir}")
    print(verdict.round(5).to_string(index=False))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out_dir", default=str(Path(__file__).resolve().parent / "aux_cross_dataset_20seed_results"))
    parser.add_argument("--n_seeds", type=int, default=20)
    parser.add_argument("--train_sizes", type=int, nargs="+", default=[100, 200, 400])
    parser.add_argument("--n_val", type=int, default=220)
    parser.add_argument("--n_test", type=int, default=420)
    parser.add_argument("--batch_size", type=int, default=240)
    parser.add_argument("--datasets", nargs="*", choices=sorted(DATASETS.keys()))
    return parser.parse_args()


if __name__ == "__main__":
    run_cross_dataset(parse_args())
