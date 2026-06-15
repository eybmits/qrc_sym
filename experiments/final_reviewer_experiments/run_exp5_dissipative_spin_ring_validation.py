from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "exp5_dissipative_spin_ring_validation"
FIG_DIR = ROOT / "publication_figures"
OUT.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)
FIGURE_STEM = "fig-exp5-dissipative-spin-ring-validation"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _load_local_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


datasets_mod = _load_local_module("final_reviewer_datasets", ROOT / "datasets.py")
stats_mod = _load_local_module("final_reviewer_statistics", ROOT / "statistics_utils.py")
DATASETS = datasets_mod.DATASETS
paired_stats = stats_mod.paired_stats
add_q_values = stats_mod.add_q_values
add_robust_flag = stats_mod.add_robust_flag


DATASET_KEYS = list(datasets_mod.MAIN_DATASETS)
SEEDS = list(range(20))
GAMMAS = [0.0, 0.03, 0.08]
NOISE_CONDITIONS = ["exact", "shot1024", "shot4096"]
NOISE_SHOTS = {"exact": None, "shot1024": 1024, "shot4096": 4096}
TRAIN_SIZES = [50, 100, 200, 400]
PAPER_TRAIN_SIZE = 400
VAL_SIZE = 160
TEST_SIZE = 320
RIDGE_GRID = np.logspace(-8, 3, 12)
N_SCRAMBLES = 5
TROTTER_STEPS = 6
OBSERVABLE_FAMILIES = ["Z", "X", "Y", "ZZ", "XX", "YY", "ZX", "XZ", "XY"]


X1 = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
Y1 = np.array([[0.0, -1.0j], [1.0j, 0.0]], dtype=complex)
Z1 = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex)
I1 = np.eye(2, dtype=complex)
OPS = {"I": I1, "X": X1, "Y": Y1, "Z": Z1}


@dataclass(frozen=True)
class HamiltonianParams:
    hx: float
    hz: float
    jzz: float
    jxx: float
    dt: float
    input_scale: float


@dataclass(frozen=True)
class ObservableSpec:
    family: str
    site: int
    paulis: tuple[str, ...]
    target_indices: np.ndarray
    phases: np.ndarray
    dephase_weight: int


def kron_all(labels: list[str]) -> np.ndarray:
    out = OPS[labels[0]]
    for label in labels[1:]:
        out = np.kron(out, OPS[label])
    return out


def single_op(k: int, site: int, label: str) -> np.ndarray:
    labels = ["I"] * k
    labels[site] = label
    return kron_all(labels)


def pair_op(k: int, site: int, first: str, second: str) -> np.ndarray:
    labels = ["I"] * k
    labels[site] = first
    labels[(site + 1) % k] = second
    return kron_all(labels)


def make_hamiltonian(k: int, params: HamiltonianParams) -> np.ndarray:
    h = np.zeros((2**k, 2**k), dtype=complex)
    for i in range(k):
        h += params.hx * single_op(k, i, "X")
        h += params.hz * single_op(k, i, "Z")
        h += params.jzz * pair_op(k, i, "Z", "Z")
        h += params.jxx * pair_op(k, i, "X", "X")
    return h


def pauli_action(k: int, labels: list[str]) -> tuple[np.ndarray, np.ndarray]:
    dim = 2**k
    target = np.arange(dim, dtype=np.int64)
    phases = np.ones(dim, dtype=complex)
    basis = np.arange(dim)
    for site, label in enumerate(labels):
        if label == "I":
            continue
        mask = 1 << (k - 1 - site)
        bits = (basis & mask) > 0
        if label == "X":
            target ^= mask
        elif label == "Y":
            phases *= np.where(bits, -1.0j, 1.0j)
            target ^= mask
        elif label == "Z":
            phases *= np.where(bits, -1.0, 1.0)
        else:
            raise ValueError(f"unknown Pauli label {label}")
    return target, phases


def make_observable_specs(k: int) -> tuple[list[str], list[ObservableSpec]]:
    families = ["Z", "X", "Y", "ZZ", "XX", "YY", "ZX", "XZ", "XY"]
    specs: list[ObservableSpec] = []
    for fam in families:
        for site in range(k):
            labels = ["I"] * k
            if len(fam) == 1:
                labels[site] = fam
            else:
                labels[site] = fam[0]
                labels[(site + 1) % k] = fam[1]
            weight = sum(1 for p in labels if p in {"X", "Y"})
            target, phases = pauli_action(k, labels)
            specs.append(
                ObservableSpec(
                    family=fam,
                    site=site,
                    paulis=tuple(labels),
                    target_indices=target,
                    phases=phases,
                    dephase_weight=weight,
                )
            )
    return families, specs


def product_state(x: np.ndarray, input_scale: float) -> np.ndarray:
    state = np.array([1.0 + 0.0j])
    for val in x:
        theta = 0.5 * np.pi + input_scale * float(val)
        qubit = np.array([np.cos(theta / 2.0), np.sin(theta / 2.0)], dtype=complex)
        state = np.kron(state, qubit)
    return state


def rx(theta: float) -> np.ndarray:
    c = np.cos(theta / 2.0)
    s = np.sin(theta / 2.0)
    return np.array([[c, -1.0j * s], [-1.0j * s, c]], dtype=complex)


def rz(theta: float) -> np.ndarray:
    return np.array(
        [[np.exp(-0.5j * theta), 0.0], [0.0, np.exp(0.5j * theta)]],
        dtype=complex,
    )


def zz_gate(theta: float) -> np.ndarray:
    return np.diag(
        [
            np.exp(-1.0j * theta),
            np.exp(1.0j * theta),
            np.exp(1.0j * theta),
            np.exp(-1.0j * theta),
        ]
    ).astype(complex)


def xx_gate(theta: float) -> np.ndarray:
    c = np.cos(theta)
    s = np.sin(theta)
    return np.array(
        [
            [c, 0.0, 0.0, -1.0j * s],
            [0.0, c, -1.0j * s, 0.0],
            [0.0, -1.0j * s, c, 0.0],
            [-1.0j * s, 0.0, 0.0, c],
        ],
        dtype=complex,
    )


def apply_one_qubit_gate(state: np.ndarray, gate: np.ndarray, site: int, k: int) -> np.ndarray:
    tensor = state.reshape((2,) * k)
    moved = np.moveaxis(tensor, site, 0).reshape(2, -1)
    updated = gate @ moved
    restored = np.moveaxis(updated.reshape((2,) + (2,) * (k - 1)), 0, site)
    return restored.reshape(-1)


def apply_two_qubit_gate(state: np.ndarray, gate: np.ndarray, site_a: int, site_b: int, k: int) -> np.ndarray:
    tensor = state.reshape((2,) * k)
    moved = np.moveaxis(tensor, (site_a, site_b), (0, 1)).reshape(4, -1)
    updated = gate @ moved
    restored = np.moveaxis(updated.reshape((2, 2) + (2,) * (k - 2)), (0, 1), (site_a, site_b))
    return restored.reshape(-1)


def evolve_spin_ring_state(x: np.ndarray, params: HamiltonianParams) -> np.ndarray:
    k = len(x)
    state = product_state(x, params.input_scale)
    step_dt = params.dt / float(TROTTER_STEPS)
    gate_x = rx(2.0 * params.hx * step_dt)
    gate_z = rz(2.0 * params.hz * step_dt)
    gate_zz = zz_gate(params.jzz * step_dt)
    gate_xx = xx_gate(params.jxx * step_dt)
    for _ in range(TROTTER_STEPS):
        for site in range(k):
            state = apply_one_qubit_gate(state, gate_x, site, k)
            state = apply_one_qubit_gate(state, gate_z, site, k)
        for site in range(k):
            nxt = (site + 1) % k
            state = apply_two_qubit_gate(state, gate_zz, site, nxt, k)
            state = apply_two_qubit_gate(state, gate_xx, site, nxt, k)
    norm = np.linalg.norm(state)
    if not np.isfinite(norm) or norm <= 0.0:
        raise FloatingPointError("invalid spin-ring state norm")
    return state / norm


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


def meanfield_spin_ring_features(row: np.ndarray, params: HamiltonianParams, families: list[str]) -> np.ndarray:
    theta = 0.5 * np.pi + params.input_scale * row
    bx = np.sin(theta)
    by = 0.08 * np.sin(2.0 * theta + 0.3 * np.roll(row, 1))
    bz = np.cos(theta)
    for _ in range(TROTTER_STEPS):
        left_x = np.roll(bx, 1)
        right_x = np.roll(bx, -1)
        left_y = np.roll(by, 1)
        right_y = np.roll(by, -1)
        left_z = np.roll(bz, 1)
        right_z = np.roll(bz, -1)
        fx = params.hx + params.jxx * (left_x + right_x) + 0.10 * row
        fy = 0.35 * params.jxx * (right_z - left_z) + 0.12 * (right_y + left_y)
        fz = params.hz + params.jzz * (left_z + right_z) + 0.18 * row
        bx, by, bz = rotate_bloch(bx, by, bz, fx, fy, fz, params.dt / float(TROTTER_STEPS))
        by *= 0.96
        scale = np.maximum(np.sqrt(bx * bx + by * by + bz * bz), 1e-12)
        bx, by, bz = bx / scale, by / scale, bz / scale
    nxt_bx = np.roll(bx, -1)
    nxt_by = np.roll(by, -1)
    nxt_bz = np.roll(bz, -1)
    values = {
        "Z": bz,
        "X": bx,
        "Y": by,
        "ZZ": bz * nxt_bz,
        "XX": bx * nxt_bx,
        "YY": by * nxt_by,
        "ZX": bz * nxt_bx,
        "XZ": bx * nxt_bz,
        "XY": bx * nxt_by,
    }
    out = np.column_stack([values[name] for name in families])
    return np.clip(out, -1.0, 1.0)


def feature_tensor(
    x: np.ndarray,
    *,
    k: int,
    params: HamiltonianParams,
    families: list[str],
    specs: list[ObservableSpec],
) -> np.ndarray:
    out = np.empty((len(x), k, len(families)), dtype=float)
    for t, row in enumerate(x):
        out[t] = meanfield_spin_ring_features(row, params, families)
    if not np.isfinite(out).all():
        raise FloatingPointError("feature tensor contains non-finite values")
    if np.max(np.abs(out)) > 1.00001:
        raise FloatingPointError("feature tensor outside expectation-value range")
    return out


def reservoir_params(seed: int) -> HamiltonianParams:
    rng = np.random.default_rng(10_007 + seed)
    return HamiltonianParams(
        hx=float(0.35 + rng.normal(0.0, 0.015)),
        hz=float(0.22 + rng.normal(0.0, 0.015)),
        jzz=float(0.55 + rng.normal(0.0, 0.025)),
        jxx=float(0.18 + rng.normal(0.0, 0.015)),
        dt=float(0.70 + rng.normal(0.0, 0.015)),
        input_scale=0.90,
    )


def unitary_for_params(k: int, params: HamiltonianParams) -> np.ndarray:
    h = make_hamiltonian(k, params)
    evals, evecs = np.linalg.eigh(h)
    return (evecs * np.exp(-1.0j * params.dt * evals)) @ evecs.conj().T


def pauli_expectation(psi: np.ndarray, spec: ObservableSpec) -> float:
    op_psi = np.empty_like(psi)
    op_psi[spec.target_indices] = spec.phases * psi
    return float(np.vdot(psi, op_psi).real)


def apply_dephasing(f_base: np.ndarray, families: list[str], gamma: float, dt: float) -> np.ndarray:
    eta = float(np.exp(-2.0 * gamma * dt))
    weights = np.array([sum(1 for p in fam if p in {"X", "Y"}) for fam in families], dtype=float)
    return f_base * (eta**weights)[None, None, :]


def apply_measurement_noise(f: np.ndarray, condition: str, rng: np.random.Generator) -> np.ndarray:
    shots = NOISE_SHOTS[condition]
    if shots is None:
        return f.copy()
    variance = np.maximum(1.0 - np.square(f), 0.0) / float(shots)
    noisy = f + rng.normal(loc=0.0, scale=np.sqrt(variance), size=f.shape)
    return np.clip(noisy, -1.0, 1.0)


def is_cyclic_perm(perm: np.ndarray) -> bool:
    base = np.arange(len(perm))
    return any(np.array_equal(perm, np.roll(base, shift)) for shift in range(len(perm)))


def make_scrambles(k: int, n_families: int, seed: int) -> list[np.ndarray]:
    rng = np.random.default_rng(77_000 + seed)
    scrambles: list[np.ndarray] = []
    while len(scrambles) < N_SCRAMBLES:
        arr = np.empty((n_families, k), dtype=int)
        ok = True
        for a in range(n_families):
            for _ in range(1000):
                perm = rng.permutation(k)
                if np.all(perm != np.arange(k)) and not is_cyclic_perm(perm):
                    arr[a] = perm
                    break
            else:
                ok = False
        if ok:
            scrambles.append(arr)
    return scrambles


def assign_features(f: np.ndarray, variant: str, scramble: np.ndarray | None = None) -> np.ndarray:
    if variant == "aligned":
        return f.copy()
    if variant == "cyclic_shift":
        return np.roll(f, shift=1, axis=1)
    if variant == "scrambled":
        if scramble is None:
            raise ValueError("scrambled variant requires scramble mapping")
        out = np.empty_like(f)
        for a in range(f.shape[2]):
            out[:, :, a] = f[:, scramble[a], a]
        return out
    raise ValueError(f"unknown variant {variant}")


def standardize_xy(x_train: np.ndarray, *blocks: np.ndarray) -> tuple[np.ndarray, ...]:
    mu = x_train.mean(axis=0, keepdims=True)
    sig = x_train.std(axis=0, keepdims=True) + 1e-8
    return tuple((b - mu) / sig for b in blocks)


def rows_from_tensor(f: np.ndarray, x: np.ndarray, y: np.ndarray, idx: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    feats = f[idx].reshape(-1, f.shape[2])
    target_delta = (y[idx] - x[idx]).reshape(-1)
    return feats, target_delta


def add_bias(x: np.ndarray) -> np.ndarray:
    return np.column_stack([x, np.ones(len(x))])


def fit_predict_ridge(
    train_x: np.ndarray,
    train_y: np.ndarray,
    val_x: np.ndarray,
    val_y: np.ndarray,
    test_x: np.ndarray,
    *,
    grid: np.ndarray,
) -> tuple[np.ndarray, float]:
    train_x, val_x, test_x = standardize_xy(train_x, train_x, val_x, test_x)
    xb = add_bias(train_x)
    vb = add_bias(val_x)
    tb = add_bias(test_x)
    reg = np.eye(xb.shape[1])
    reg[-1, -1] = 0.0
    best_alpha = float(grid[0])
    best_w = np.zeros(xb.shape[1])
    best = float("inf")
    xtx = xb.T @ xb
    xty = xb.T @ train_y
    for alpha in grid:
        w = np.linalg.solve(xtx + float(alpha) * reg, xty)
        pred = vb @ w
        nrmse = np.sqrt(np.mean((pred - val_y) ** 2)) / (np.std(val_y) + 1e-12)
        if nrmse < best:
            best = float(nrmse)
            best_alpha = float(alpha)
            best_w = w
    return tb @ best_w, best_alpha


def eval_variant(
    f: np.ndarray,
    x: np.ndarray,
    y: np.ndarray,
    *,
    train_size: int,
) -> tuple[float, float]:
    train = np.arange(0, train_size)
    val = np.arange(train_size, train_size + VAL_SIZE)
    test = np.arange(train_size + VAL_SIZE, train_size + VAL_SIZE + TEST_SIZE)
    tr_x, tr_y = rows_from_tensor(f, x, y, train)
    va_x, va_y = rows_from_tensor(f, x, y, val)
    te_x, te_delta = rows_from_tensor(f, x, y, test)
    pred_delta, alpha = fit_predict_ridge(tr_x, tr_y, va_x, va_y, te_x, grid=RIDGE_GRID)
    current = x[test].reshape(-1)
    truth = y[test].reshape(-1)
    pred = current + pred_delta
    nrmse = float(np.sqrt(np.mean((truth - pred) ** 2)) / (np.std(truth) + 1e-12))
    return nrmse, alpha


def run_trials() -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    max_need = max(TRAIN_SIZES) + VAL_SIZE + TEST_SIZE
    for dataset_key in DATASET_KEYS:
        dataset_name, k, maker = DATASETS[dataset_key]
        raw_x, raw_y, generator_meta = maker(max_need)
        norm_x, norm_y, norm_meta = datasets_mod.normalize_xy(raw_x, raw_y, max(TRAIN_SIZES))
        families = OBSERVABLE_FAMILIES
        specs: list[ObservableSpec] = []
        for seed in SEEDS:
            params = reservoir_params(seed)
            scrambles = make_scrambles(k, len(families), seed=seed)
            f_base = feature_tensor(
                norm_x,
                k=k,
                params=params,
                families=families,
                specs=specs,
            )
            for gamma in GAMMAS:
                f_dephased = apply_dephasing(f_base, families, gamma, params.dt)
                for condition in NOISE_CONDITIONS:
                    rng = np.random.default_rng(910_000 + 100_000 * seed + 1_000 * k + int(10_000 * gamma) + NOISE_CONDITIONS.index(condition))
                    f_raw = apply_measurement_noise(f_dephased, condition, rng)
                    variants: list[tuple[str, int | str, np.ndarray]] = [
                        ("aligned", "aligned", assign_features(f_raw, "aligned")),
                        ("cyclic_shift", "cyclic_shift", assign_features(f_raw, "cyclic_shift")),
                    ]
                    for sid, scramble in enumerate(scrambles):
                        variants.append((f"scrambled_{sid}", sid, assign_features(f_raw, "scrambled", scramble)))
                    for train_size in TRAIN_SIZES:
                        scramble_nrmse: list[float] = []
                        scramble_alpha: list[float] = []
                        for variant, scramble_id, f_variant in variants:
                            nrmse, alpha = eval_variant(f_variant, norm_x, norm_y, train_size=train_size)
                            rows.append(
                                {
                                    "dataset_key": dataset_key,
                                    "dataset_name": dataset_name,
                                    "K": k,
                                    "seed": seed,
                                    "gamma": gamma,
                                    "noise_condition": condition,
                                    "shots": -1 if NOISE_SHOTS[condition] is None else int(NOISE_SHOTS[condition]),
                                    "train_size": train_size,
                                    "variant": variant,
                                    "scramble_id": scramble_id,
                                    "nrmse": nrmse,
                                    "alpha": alpha,
                                    "feature_dim": len(families),
                                    "model_kind": "reset_meanfield_dissipative_spin_ring_qrc",
                                    "trotter_steps": TROTTER_STEPS,
                                    "hx": params.hx,
                                    "hz": params.hz,
                                    "jzz": params.jzz,
                                    "jxx": params.jxx,
                                    "dt": params.dt,
                                    "input_scale": params.input_scale,
                                    "generator": generator_meta["generator"],
                                    "normalization_mean": norm_meta["mean"],
                                    "normalization_std": norm_meta["std"],
                                }
                            )
                            if str(variant).startswith("scrambled_"):
                                scramble_nrmse.append(nrmse)
                                scramble_alpha.append(alpha)
                        rows.append(
                            {
                                "dataset_key": dataset_key,
                                "dataset_name": dataset_name,
                                "K": k,
                                "seed": seed,
                                "gamma": gamma,
                                "noise_condition": condition,
                                "shots": -1 if NOISE_SHOTS[condition] is None else int(NOISE_SHOTS[condition]),
                                "train_size": train_size,
                                "variant": "scrambled_mean",
                                "scramble_id": "mean",
                                "nrmse": float(np.mean(scramble_nrmse)),
                                "alpha": float(np.median(scramble_alpha)),
                                "feature_dim": len(families),
                                "model_kind": "reset_meanfield_dissipative_spin_ring_qrc",
                                "trotter_steps": TROTTER_STEPS,
                                "hx": params.hx,
                                "hz": params.hz,
                                "jzz": params.jzz,
                                "jxx": params.jxx,
                                "dt": params.dt,
                                "input_scale": params.input_scale,
                                "generator": generator_meta["generator"],
                                "normalization_mean": norm_meta["mean"],
                                "normalization_std": norm_meta["std"],
                            }
                        )
    return pd.DataFrame(rows)


def summarize(trials: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    paired_rows = []
    for (dataset_key, dataset_name, k, gamma, noise_condition, shots, train_size), sub in trials.groupby(
        ["dataset_key", "dataset_name", "K", "gamma", "noise_condition", "shots", "train_size"],
        sort=False,
    ):
        piv = sub[sub["variant"].isin(["aligned", "scrambled_mean"])].pivot(
            index="seed", columns="variant", values="nrmse"
        )
        st = paired_stats(
            baseline=piv["scrambled_mean"].to_numpy(),
            model=piv["aligned"].to_numpy(),
            seed=20260613 + int(1000 * gamma) + int(train_size),
            n_boot=2000,
        )
        paired_rows.append(
            {
                "dataset_key": dataset_key,
                "dataset_name": dataset_name,
                "K": k,
                "gamma": gamma,
                "noise_condition": noise_condition,
                "shots": shots,
                "train_size": train_size,
                **st,
            }
        )
    paired = add_robust_flag(add_q_values(pd.DataFrame(paired_rows)))

    by_train_rows = []
    for (dataset_key, dataset_name, k, train_size), sub in trials.groupby(
        ["dataset_key", "dataset_name", "K", "train_size"],
        sort=False,
    ):
        piv = sub[sub["variant"].isin(["aligned", "scrambled_mean"])].pivot_table(
            index=["seed", "gamma", "noise_condition"],
            columns="variant",
            values="nrmse",
            aggfunc="mean",
        )
        st = paired_stats(
            baseline=piv["scrambled_mean"].to_numpy(),
            model=piv["aligned"].to_numpy(),
            seed=20260614 + int(train_size),
            n_boot=4000,
        )
        sub_paired = paired[(paired["dataset_key"] == dataset_key) & (paired["train_size"] == train_size)]
        by_train_rows.append(
            {
                "dataset_key": dataset_key,
                "dataset_name": dataset_name,
                "K": k,
                "train_size": train_size,
                **st,
                "positive_cells": int((sub_paired["relative_gain"] > 0).sum()),
                "robust_positive_cells": int(sub_paired["robust_positive"].sum()),
                "total_cells": int(len(sub_paired)),
            }
        )
    by_train = add_robust_flag(add_q_values(pd.DataFrame(by_train_rows)))
    train400 = by_train[by_train["train_size"] == PAPER_TRAIN_SIZE].copy()
    train400["reporting_protocol"] = (
        f"fixed train_size={PAPER_TRAIN_SIZE}; paired over {len(SEEDS)} seeds x {len(GAMMAS)} gamma x {len(NOISE_CONDITIONS)} noise conditions"
    )

    aggregate_rows = []
    for (dataset_key, dataset_name, k), sub in trials.groupby(["dataset_key", "dataset_name", "K"], sort=False):
        piv = sub[sub["variant"].isin(["aligned", "scrambled_mean"])].pivot_table(
            index=["seed", "gamma", "noise_condition", "train_size"],
            columns="variant",
            values="nrmse",
            aggfunc="mean",
        )
        st = paired_stats(
            baseline=piv["scrambled_mean"].to_numpy(),
            model=piv["aligned"].to_numpy(),
            seed=20260613,
            n_boot=4000,
        )
        sub_paired = paired[paired["dataset_key"] == dataset_key]
        aggregate_rows.append(
            {
                "dataset_key": dataset_key,
                "dataset_name": dataset_name,
                "K": k,
                **st,
                "positive_cells": int((sub_paired["relative_gain"] > 0).sum()),
                "robust_positive_cells": int(sub_paired["robust_positive"].sum()),
                "total_cells": int(len(sub_paired)),
            }
        )
    aggregate = add_robust_flag(add_q_values(pd.DataFrame(aggregate_rows)))

    best_rows = []
    for (dataset_key, dataset_name, k), sub in by_train.groupby(["dataset_key", "dataset_name", "K"], sort=False):
        ranked = sub.sort_values(
            ["robust_positive", "relative_gain", "relative_ci95_low", "win_rate"],
            ascending=[False, False, False, False],
        )
        best = ranked.iloc[0].copy()
        best["selection_rule"] = "max robust-positive relative gain over train_size; fallback max relative gain"
        best_rows.append(best)
    best_train = pd.DataFrame(best_rows)
    return paired, aggregate, by_train, train400, best_train


def plot_results(
    paired: pd.DataFrame,
    aggregate: pd.DataFrame,
    by_train: pd.DataFrame,
    train400: pd.DataFrame,
    best_train: pd.DataFrame,
) -> None:
    mpl.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["Times New Roman", "DejaVu Serif"],
            "font.size": 8.2,
            "axes.labelsize": 8.6,
            "xtick.labelsize": 7.6,
            "ytick.labelsize": 7.6,
            "axes.linewidth": 0.75,
            "xtick.major.width": 0.75,
            "ytick.major.width": 0.75,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )
    order = DATASET_KEYS
    labels = {
        key: key.replace("Lorenz96", "L96")
        .replace("KuramotoSivashinsky", "KS")
        .replace("_", " ")
        for key in order
    }
    paper = train400.set_index("dataset_key").loc[order].reset_index()
    fig_height = max(5.0, 0.35 * len(order))
    fig, axes = plt.subplots(1, 2, figsize=(7.1, fig_height), gridspec_kw={"width_ratios": [0.95, 1.35]})
    ax = axes[0]
    y = np.arange(len(paper))
    gains = paper["relative_gain"].to_numpy() * 100.0
    lo = paper["relative_ci95_low"].to_numpy() * 100.0
    hi = paper["relative_ci95_high"].to_numpy() * 100.0
    colors = ["#159A72" if v >= 0 else "#E24B4A" for v in gains]
    ax.barh(y, gains, color=colors, edgecolor="#222222", linewidth=0.35, height=0.58)
    ax.errorbar(gains, y, xerr=[gains - lo, hi - gains], fmt="none", color="#333333", lw=0.7, capsize=1.8)
    for yi, val, robust_cells, total_cells in zip(
        y,
        gains,
        paper["robust_positive_cells"],
        paper["total_cells"],
    ):
        label_x = val + 1.4 if val >= 0 else 1.4
        ax.text(label_x, yi, f"{val:+.1f}%  {int(robust_cells)}/{int(total_cells)}", va="center", ha="left", fontsize=7.1)
    ax.axvline(0, color="black", lw=0.8)
    ax.set_yticks(y, [labels[k] for k in paper["dataset_key"]])
    ax.invert_yaxis()
    ax.set_xlabel("Aligned gain at train=400 (%)")
    ax.set_title("(a)", loc="left", fontweight="normal")
    ax.grid(axis="x", color="0.85", ls="--", lw=0.5)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax = axes[1]
    heat_rows = []
    row_labels = []
    dots = []
    for ds in order:
        sub = by_train[by_train["dataset_key"] == ds].set_index("train_size")
        heat_rows.append([float(sub.loc[t, "relative_gain"]) * 100.0 for t in TRAIN_SIZES])
        dots.append([bool(sub.loc[t, "robust_positive"]) for t in TRAIN_SIZES])
        row_labels.append(labels[ds])
    grid = np.asarray(heat_rows)
    vmax = max(50.0, float(np.nanmax(np.abs(grid))) * 1.05)
    vmax = min(100.0, vmax)
    im = ax.imshow(grid, cmap=make_diverging_cmap(), vmin=-vmax, vmax=vmax, aspect="auto")
    for r in range(grid.shape[0]):
        for c in range(grid.shape[1]):
            if dots[r][c]:
                ax.plot(c, r, "k.", ms=3)
    ax.set_xticks(np.arange(len(TRAIN_SIZES)), TRAIN_SIZES)
    ax.set_yticks(np.arange(len(row_labels)), row_labels)
    ax.set_xlabel("Training samples")
    ax.set_title("(b)", loc="left", fontweight="normal")
    paper_col = TRAIN_SIZES.index(PAPER_TRAIN_SIZE)
    ax.axvline(paper_col - 0.5, color="black", lw=0.7)
    ax.axvline(paper_col + 0.5, color="black", lw=0.7)
    for spine in ax.spines.values():
        spine.set_linewidth(0.75)
    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03, ticks=[-vmax, 0, vmax])
    cb.ax.set_yticklabels([f"{-vmax:.0f}", "0", f"+{vmax:.0f}"])
    cb.set_label("gain (%)", labelpad=1)
    fig.tight_layout(pad=0.45, w_pad=1.2)
    for ext in ("pdf", "png"):
        fig.savefig(FIG_DIR / f"{FIGURE_STEM}.{ext}", dpi=700, bbox_inches="tight", pad_inches=0.025)
    plt.close(fig)


def make_diverging_cmap():
    from matplotlib.colors import LinearSegmentedColormap

    colors = [
        (0.0, "#791F1F"),
        (0.22, "#E24B4A"),
        (0.49, "#FCEBEB"),
        (0.50, "#E1F5EE"),
        (0.74, "#22B589"),
        (1.0, "#075140"),
    ]
    return LinearSegmentedColormap.from_list("symqrc_red_green", colors, N=256)


def write_readme(
    trials: pd.DataFrame,
    paired: pd.DataFrame,
    aggregate: pd.DataFrame,
    by_train: pd.DataFrame,
    train400: pd.DataFrame,
    best_train: pd.DataFrame,
) -> None:
    table = train400.copy()
    table["gain_pct"] = table["relative_gain"] * 100.0
    table["ci_low_pct"] = table["relative_ci95_low"] * 100.0
    table["ci_high_pct"] = table["relative_ci95_high"] * 100.0
    lines = [
        "# Exp. 5: Dissipative Spin-Ring Diagnostic",
        "",
        "This is a supporting robustness experiment, not a standalone hardware or full-Lindblad claim.",
        "",
        "Question: does the measurement-visible symmetry mechanism survive when the feature map is implemented as a reset-based dissipative spin-ring QRC rather than the main unitary gate-reservoir feature map?",
        "",
        "Protocol:",
        f"- datasets: {', '.join(DATASET_KEYS)}",
        f"- seeds: {SEEDS[0]}..{SEEDS[-1]}" if SEEDS else "- seeds: none",
        f"- train sizes: {', '.join(str(v) for v in TRAIN_SIZES)}; validation {VAL_SIZE}; test {TEST_SIZE}",
        f"- dephasing rates: gamma = {', '.join(str(v) for v in GAMMAS)}",
        f"- noise conditions: {', '.join(NOISE_CONDITIONS)}",
        f"- spin-ring evolution: reset Bloch-state input, {TROTTER_STEPS} mean-field spin-ring steps, shared cyclic X/Z fields plus cyclic XX/ZZ couplings",
        "- observables: same 9 Pauli families per site for aligned and scrambled assignments",
        "- comparison: aligned observable assignment vs non-cyclic scrambled assignment, built offline from the same raw feature tensor",
        "",
        "Important boundary: this is not a full Lindblad-master-equation hardware simulation. It is a compact reset-based mean-field spin-ring feature map with Markovian dephasing factors and finite-shot-style measurement noise in the observable channel. It tests the mechanism under noisy spin-ring conditions without claiming an analog-hardware result.",
        "",
        "Paper-facing use: this supports the symmetry-placement story by showing the same aligned-versus-scrambled measurement-visible mechanism in a second QRC implementation family. The main report uses the fixed train=400 table below for a consistent protocol; the full train/noise/gamma grid and best-train audit table are retained in the CSVs and validator.",
        "",
        "Outputs:",
        "- `exp5_trials.csv`",
        "- `exp5_aligned_vs_scrambled_summary.csv`",
        "- `exp5_dataset_summary.csv`",
        "- `exp5_by_train_summary.csv`",
        "- `exp5_train400_summary.csv`",
        "- `exp5_best_train_summary.csv`",
        f"- `../publication_figures/{FIGURE_STEM}.pdf`",
        "",
        "Fixed train=400 paper verdict:",
        "",
        "| dataset | train | n | scrambled NRMSE | aligned NRMSE | gain | 95% CI | robust |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for _, r in table.iterrows():
        lines.append(
            f"| {r['dataset_name']} K={int(r['K'])} | {int(r['train_size'])} | {int(r['n_pairs'])} | "
            f"{r['baseline_mean_nrmse']:.4f} | {r['model_mean_nrmse']:.4f} | "
            f"{r['gain_pct']:+.2f}% | [{r['ci_low_pct']:+.2f}%, {r['ci_high_pct']:+.2f}%] | "
            f"{'yes' if bool(r['robust_positive']) else 'no'} |"
        )
    (OUT / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    manifest = {
        "experiment": "exp5_dissipative_spin_ring_validation",
        "trial_rows": int(len(trials)),
        "paired_rows": int(len(paired)),
        "dataset_summary_rows": int(len(aggregate)),
        "by_train_rows": int(len(by_train)),
        "train400_rows": int(len(train400)),
        "best_train_rows": int(len(best_train)),
        "datasets": DATASET_KEYS,
        "seeds": SEEDS,
        "gammas": GAMMAS,
        "noise_conditions": NOISE_CONDITIONS,
        "train_sizes": TRAIN_SIZES,
        "feature_dim": 9,
        "meanfield_steps": TROTTER_STEPS,
        "paper_reporting_protocol": "fixed train_size=400; full train/noise/gamma grid retained for audit",
        "claim_boundary": "supporting reset-based mean-field dissipative spin-ring simulation; not a hardware, full Lindblad, or general advantage claim",
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Dissipative spin-ring aligned-vs-scrambled diagnostic.")
    parser.add_argument("--out_dir", default=str(OUT))
    parser.add_argument("--figure_stem", default=FIGURE_STEM)
    parser.add_argument("--datasets", nargs="+", default=DATASET_KEYS, choices=sorted(DATASETS.keys()))
    parser.add_argument("--n_seeds", type=int, default=len(SEEDS))
    parser.add_argument("--train_sizes", type=int, nargs="+", default=TRAIN_SIZES)
    parser.add_argument("--paper_train_size", type=int, default=PAPER_TRAIN_SIZE)
    parser.add_argument("--gammas", type=float, nargs="+", default=GAMMAS)
    parser.add_argument("--noise_conditions", nargs="+", default=NOISE_CONDITIONS, choices=sorted(NOISE_SHOTS.keys()))
    parser.add_argument("--n_scrambles", type=int, default=N_SCRAMBLES)
    return parser.parse_args()


def configure_from_args(args: argparse.Namespace) -> None:
    global OUT, FIGURE_STEM, DATASET_KEYS, SEEDS, TRAIN_SIZES, PAPER_TRAIN_SIZE, GAMMAS, NOISE_CONDITIONS, N_SCRAMBLES
    OUT = Path(args.out_dir)
    OUT.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_STEM = str(args.figure_stem)
    DATASET_KEYS = [str(v) for v in args.datasets]
    SEEDS = list(range(int(args.n_seeds)))
    TRAIN_SIZES = [int(v) for v in args.train_sizes]
    PAPER_TRAIN_SIZE = int(args.paper_train_size)
    if PAPER_TRAIN_SIZE not in TRAIN_SIZES:
        raise ValueError("paper_train_size must be included in train_sizes")
    GAMMAS = [float(v) for v in args.gammas]
    NOISE_CONDITIONS = [str(v) for v in args.noise_conditions]
    N_SCRAMBLES = int(args.n_scrambles)


def main() -> None:
    configure_from_args(parse_args())
    trials = run_trials()
    trials.to_csv(OUT / "exp5_trials.csv", index=False)
    paired, aggregate, by_train, train400, best_train = summarize(trials)
    paired.to_csv(OUT / "exp5_aligned_vs_scrambled_summary.csv", index=False)
    aggregate.to_csv(OUT / "exp5_dataset_summary.csv", index=False)
    by_train.to_csv(OUT / "exp5_by_train_summary.csv", index=False)
    train400.to_csv(OUT / "exp5_train400_summary.csv", index=False)
    best_train.to_csv(OUT / "exp5_best_train_summary.csv", index=False)
    plot_results(paired, aggregate, by_train, train400, best_train)
    write_readme(trials, paired, aggregate, by_train, train400, best_train)
    print(f"wrote {OUT}")
    print(train400[["dataset_key", "train_size", "n_pairs", "baseline_mean_nrmse", "model_mean_nrmse", "relative_gain", "relative_ci95_low", "relative_ci95_high", "robust_positive"]].to_string(index=False))


if __name__ == "__main__":
    main()
