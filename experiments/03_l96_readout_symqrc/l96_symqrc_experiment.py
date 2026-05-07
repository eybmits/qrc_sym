"""
Lorenz-96 cyclic-symmetry QRC experiment.

Goal
----
Test whether a cyclic-equivariant / symmetry-tied QRC readout beats ordinary QRC
on a QRC-relevant chaotic forecasting benchmark without inventing a custom task.

Dataset
-------
Standard Lorenz-96 with cyclic boundary conditions:
    dx_i/dt = (x_{i+1} - x_{i-2}) x_{i-1} - x_i + F
This dynamics is equivariant under cyclic shifts of the state coordinates.

Models
------
1. raw_global_qrc:
   One global quantum feature map Phi(x_t) -> all outputs via unconstrained Ridge.
   This is a standard non-symmetric QRC readout baseline.

2. local_untied_qrc:
   Same local patch quantum features as the symmetric model, but each coordinate
   has an independent Ridge readout. This is the fairest non-symmetric comparison:
   same local feature tensor, same number of quantum feature evaluations, same shots.

3. cyclic_shared_sym_qrc:
   Same local patch quantum features, but a single shared Ridge readout is used for
   all cyclic positions. This enforces cyclic equivariance of the readout.

Two forecasting modes are evaluated:
- state: predict x_{t+h} directly.
- residual: predict x_{t+h} - x_t and add x_t as a skip/persistence connection.

The residual mode is included because one-step chaotic forecasting is often dominated
by persistence; it is a stricter test of whether symmetry still helps once the identity
component is removed.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import time
import zipfile
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import wilcoxon


# ------------------------------ Lorenz-96 data ------------------------------

def l96_rhs(x: np.ndarray, F: float = 8.0) -> np.ndarray:
    """Lorenz-96 RHS with cyclic boundary conditions."""
    return (np.roll(x, -1) - np.roll(x, 2)) * np.roll(x, 1) - x + F


def integrate_l96(
    K: int = 10,
    steps: int = 2600,
    dt: float = 0.01,
    F: float = 8.0,
    seed: int = 123,
    sample_stride: int = 5,
    burn_in: int = 1500,
) -> np.ndarray:
    """Integrate Lorenz-96 and return sampled states."""
    rng = np.random.default_rng(seed)
    x = F * np.ones(K) + 0.01 * rng.normal(size=K)
    xs: List[np.ndarray] = []
    total_steps = burn_in + steps * sample_stride
    for s in range(total_steps):
        k1 = l96_rhs(x, F)
        k2 = l96_rhs(x + 0.5 * dt * k1, F)
        k3 = l96_rhs(x + 0.5 * dt * k2, F)
        k4 = l96_rhs(x + dt * k3, F)
        x = x + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        if s >= burn_in and (s - burn_in) % sample_stride == 0:
            xs.append(x.copy())
    return np.asarray(xs)


def make_local_patches(X: np.ndarray, offsets: Tuple[int, ...] = (-2, -1, 0, 1)) -> np.ndarray:
    """Return local cyclic patches X[t, i+offset] for every t and coordinate i."""
    T, K = X.shape
    patches = np.empty((T, K, len(offsets)), dtype=float)
    for j, off in enumerate(offsets):
        # patch[t, i, j] = X[t, i + off] with cyclic indexing.
        patches[:, :, j] = np.roll(X, -off, axis=1)
    return patches


# ------------------------------ Quantum feature map ------------------------------

@dataclass
class PauliObservable:
    new_index: np.ndarray
    phase: np.ndarray
    name: str


class QuantumFeatureMap:
    """Small exact statevector quantum reservoir / random feature map."""

    def __init__(self, input_dim: int, n_qubits: int = 4, depth: int = 2, seed: int = 0):
        self.input_dim = input_dim
        self.n_qubits = n_qubits
        self.depth = depth
        self.state_dim = 2 ** n_qubits
        rng = np.random.default_rng(seed)
        self.Wy = rng.normal(scale=0.75, size=(depth, n_qubits, input_dim))
        self.Wz = rng.normal(scale=0.75, size=(depth, n_qubits, input_dim))
        self.Wx = rng.normal(scale=0.25, size=(depth, n_qubits, input_dim))
        self.by = rng.uniform(-np.pi, np.pi, size=(depth, n_qubits))
        self.bz = rng.uniform(-np.pi, np.pi, size=(depth, n_qubits))
        self.bx = rng.uniform(-0.5, 0.5, size=(depth, n_qubits))
        self._idx0_cache: Dict[int, Tuple[np.ndarray, np.ndarray]] = {}
        self.cnot_perms = [self._cnot_perm(c, (c + 1) % n_qubits) for c in range(n_qubits)]
        self.observables = self._make_observables()
        self.feature_dim = 1 + len(self.observables)  # include intercept

    def _bit(self, idx: np.ndarray, q: int) -> np.ndarray:
        return (idx >> (self.n_qubits - 1 - q)) & 1

    def _basis_pair_indices(self, q: int) -> Tuple[np.ndarray, np.ndarray]:
        if q not in self._idx0_cache:
            mask = 1 << (self.n_qubits - 1 - q)
            idx0 = np.array([i for i in range(self.state_dim) if (i & mask) == 0], dtype=int)
            idx1 = idx0 | mask
            self._idx0_cache[q] = (idx0, idx1)
        return self._idx0_cache[q]

    def _cnot_perm(self, control: int, target: int) -> np.ndarray:
        idx = np.arange(self.state_dim)
        cbit = self._bit(idx, control)
        mask = 1 << (self.n_qubits - 1 - target)
        return np.where(cbit == 1, idx ^ mask, idx)

    def _obs(self, name: str, paulis: Dict[int, str]) -> PauliObservable:
        idx = np.arange(self.state_dim)
        new_idx = idx.copy()
        phase = np.ones(self.state_dim, dtype=complex)
        for q, p in paulis.items():
            bit = self._bit(idx, q)
            if p == "Z":
                phase *= np.where(bit == 0, 1.0, -1.0)
            elif p == "X":
                new_idx ^= 1 << (self.n_qubits - 1 - q)
            elif p == "Y":
                phase *= np.where(bit == 0, 1j, -1j)
                new_idx ^= 1 << (self.n_qubits - 1 - q)
            else:
                raise ValueError(f"Unknown Pauli {p}")
        return PauliObservable(new_index=new_idx, phase=phase, name=name)

    def _make_observables(self) -> List[PauliObservable]:
        obs: List[PauliObservable] = []
        for P in ["Z", "X", "Y"]:
            for q in range(self.n_qubits):
                obs.append(self._obs(f"{P}{q}", {q: P}))
        for P in ["Z", "X"]:
            for q in range(self.n_qubits):
                r = (q + 1) % self.n_qubits
                obs.append(self._obs(f"{P}{q}{P}{r}", {q: P, r: P}))
        for q in range(self.n_qubits):
            for r in range(q + 1, self.n_qubits):
                if abs(q - r) != 1 and not (q == 0 and r == self.n_qubits - 1):
                    obs.append(self._obs(f"Z{q}Z{r}", {q: "Z", r: "Z"}))
        return obs

    def _apply_ry(self, state: np.ndarray, q: int, theta: np.ndarray) -> np.ndarray:
        idx0, idx1 = self._basis_pair_indices(q)
        a = state[:, idx0].copy()
        b = state[:, idx1].copy()
        c = np.cos(theta / 2.0)[:, None]
        s = np.sin(theta / 2.0)[:, None]
        state[:, idx0] = c * a - s * b
        state[:, idx1] = s * a + c * b
        return state

    def _apply_rx(self, state: np.ndarray, q: int, theta: np.ndarray) -> np.ndarray:
        idx0, idx1 = self._basis_pair_indices(q)
        a = state[:, idx0].copy()
        b = state[:, idx1].copy()
        c = np.cos(theta / 2.0)[:, None]
        s = np.sin(theta / 2.0)[:, None]
        state[:, idx0] = c * a - 1j * s * b
        state[:, idx1] = -1j * s * a + c * b
        return state

    def _apply_rz(self, state: np.ndarray, q: int, theta: np.ndarray) -> np.ndarray:
        idx0, idx1 = self._basis_pair_indices(q)
        state[:, idx0] *= np.exp(-0.5j * theta)[:, None]
        state[:, idx1] *= np.exp(0.5j * theta)[:, None]
        return state

    def transform(self, X: np.ndarray, batch_size: int = 50000) -> np.ndarray:
        outs: List[np.ndarray] = []
        for start in range(0, len(X), batch_size):
            U = X[start : start + batch_size]
            B = len(U)
            state = np.zeros((B, self.state_dim), dtype=complex)
            state[:, 0] = 1.0
            for q in range(self.n_qubits):
                state = self._apply_ry(state, q, np.full(B, np.pi / 2.0))
            for d in range(self.depth):
                for q in range(self.n_qubits):
                    state = self._apply_ry(state, q, U @ self.Wy[d, q] + self.by[d, q])
                    state = self._apply_rz(state, q, U @ self.Wz[d, q] + self.bz[d, q])
                    state = self._apply_rx(state, q, U @ self.Wx[d, q] + self.bx[d, q])
                for perm in self.cnot_perms:
                    new_state = np.empty_like(state)
                    new_state[:, perm] = state
                    state = new_state
            feats = np.empty((B, self.feature_dim), dtype=float)
            feats[:, 0] = 1.0
            for j, obs in enumerate(self.observables, start=1):
                feats[:, j] = np.real(
                    np.sum(np.conjugate(state[:, obs.new_index]) * obs.phase[None, :] * state, axis=1)
                )
            outs.append(np.clip(feats, -1.0, 1.0))
        return np.vstack(outs)


def add_shot_noise(F: np.ndarray, shots: Optional[int], rng: np.random.Generator) -> np.ndarray:
    """Gaussian approximation to finite-shot Pauli expectation noise."""
    if shots is None:
        return F.copy()
    G = F.copy()
    # Feature 0 is intercept, not measured.
    std = np.sqrt(np.maximum(1e-9, 1.0 - G[:, 1:] ** 2) / float(shots))
    G[:, 1:] = np.clip(G[:, 1:] + rng.normal(scale=std), -1.0, 1.0)
    return G


# ------------------------------ Ridge models ------------------------------

def ridge_fit(X: np.ndarray, Y: np.ndarray, alpha: float) -> np.ndarray:
    A = X.T @ X + alpha * np.eye(X.shape[1])
    A[0, 0] -= alpha  # do not penalize intercept
    return np.linalg.solve(A, X.T @ Y)


def nrmse(Yhat: np.ndarray, Y: np.ndarray) -> float:
    return float(np.sqrt(np.mean((Yhat - Y) ** 2)) / np.std(Y))


def select_global(F: np.ndarray, Y_target: np.ndarray, tr: np.ndarray, val: np.ndarray, alphas: np.ndarray):
    best = None
    for alpha in alphas:
        W = ridge_fit(F[tr], Y_target[tr], alpha)
        err = nrmse(F[val] @ W, Y_target[val])
        if best is None or err < best[0]:
            best = (err, alpha, W)
    return best[1], best[2]


def select_shared(Floc: np.ndarray, Y_target: np.ndarray, tr: np.ndarray, val: np.ndarray, alphas: np.ndarray):
    D = Floc.shape[-1]
    Xtr = Floc[tr].reshape(-1, D)
    ytr = Y_target[tr].reshape(-1, 1)
    Xval = Floc[val].reshape(-1, D)
    yval = Y_target[val].reshape(-1, 1)
    best = None
    for alpha in alphas:
        w = ridge_fit(Xtr, ytr, alpha)
        err = nrmse(Xval @ w, yval)
        if best is None or err < best[0]:
            best = (err, alpha, w)
    return best[1], best[2]


def select_untied(Floc: np.ndarray, Y_target: np.ndarray, tr: np.ndarray, val: np.ndarray, alphas: np.ndarray):
    K = Y_target.shape[1]
    D = Floc.shape[-1]
    best = None
    for alpha in alphas:
        Ws = np.empty((K, D), dtype=float)
        Yhat_val = np.empty_like(Y_target[val])
        for i in range(K):
            w = ridge_fit(Floc[tr, i, :], Y_target[tr, i : i + 1], alpha)
            Ws[i] = w[:, 0]
            Yhat_val[:, i] = Floc[val, i, :] @ w[:, 0]
        err = nrmse(Yhat_val, Y_target[val])
        if best is None or err < best[0]:
            best = (err, alpha, Ws)
    return best[1], best[2]


# ------------------------------ Experiment ------------------------------

def prepare_data(args) -> Tuple[np.ndarray, np.ndarray, np.ndarray, Dict[str, float]]:
    raw = integrate_l96(
        K=args.K,
        steps=args.steps + args.horizon + 10,
        dt=args.dt,
        F=args.F,
        seed=args.data_seed,
        sample_stride=args.sample_stride,
        burn_in=args.burn_in,
    )
    X = raw[:-args.horizon]
    Y = raw[args.horizon :]
    max_train = max(args.train_sizes)
    T = max_train + args.n_val + args.n_test
    X = X[:T]
    Y = Y[:T]
    # Scalar normalization preserves cyclic symmetry across coordinates.
    mean = float(X[:max_train].mean())
    std = float(X[:max_train].std())
    Xs = (X - mean) / std
    Ys = (Y - mean) / std
    patches = make_local_patches(Xs, offsets=tuple(args.patch_offsets))
    meta = dict(mean=mean, std=std, K=args.K, F=args.F, horizon=args.horizon, sample_stride=args.sample_stride)
    return Xs, Ys, patches, meta


def run_one_seed(seed: int, Xs: np.ndarray, Ys: np.ndarray, patches: np.ndarray, args) -> pd.DataFrame:
    T, K = Xs.shape
    local_qfm = QuantumFeatureMap(
        input_dim=patches.shape[-1], n_qubits=args.local_qubits, depth=args.depth, seed=seed
    )
    global_qfm = QuantumFeatureMap(
        input_dim=K, n_qubits=args.global_qubits, depth=args.depth, seed=seed + 10000
    )
    Floc_exact = local_qfm.transform(patches.reshape(-1, patches.shape[-1])).reshape(T, K, -1)
    Fglob_exact = global_qfm.transform(Xs)
    alphas = np.logspace(args.alpha_min_exp, args.alpha_max_exp, args.n_alphas)
    max_train = max(args.train_sizes)
    val = np.arange(max_train, max_train + args.n_val)
    test = np.arange(max_train + args.n_val, max_train + args.n_val + args.n_test)
    rows = []
    for shots_raw in args.shots:
        shots = None if shots_raw < 0 else int(shots_raw)
        shot_label = "exact" if shots is None else str(shots)
        rng = np.random.default_rng(args.noise_seed_base + seed * 1000 + (0 if shots is None else shots))
        Fglob = add_shot_noise(Fglob_exact, shots, rng)
        Floc = add_shot_noise(Floc_exact.reshape(-1, Floc_exact.shape[-1]), shots, rng).reshape(Floc_exact.shape)
        for target_mode in args.target_modes:
            if target_mode == "state":
                Y_target = Ys
            elif target_mode == "residual":
                Y_target = Ys - Xs
            else:
                raise ValueError(target_mode)
            for train_size in args.train_sizes:
                tr = np.arange(train_size)

                # Persistence baseline for context, no fitted parameters.
                if target_mode == "residual":
                    pred_persist = Xs[test]
                    rows.append(
                        dict(seed=seed, shots=shot_label, train_size=train_size, target_mode=target_mode,
                             model="persistence", nrmse=nrmse(pred_persist, Ys[test]), alpha=np.nan,
                             feature_dim=0, readout_params=0, quantum_evals_per_time=0)
                    )

                # Raw global QRC.
                alpha, W = select_global(Fglob, Y_target, tr, val, alphas)
                pred_target = Fglob[test] @ W
                pred = Xs[test] + pred_target if target_mode == "residual" else pred_target
                rows.append(
                    dict(seed=seed, shots=shot_label, train_size=train_size, target_mode=target_mode,
                         model="raw_global_qrc", nrmse=nrmse(pred, Ys[test]), alpha=alpha,
                         feature_dim=Fglob.shape[-1], readout_params=Fglob.shape[-1] * K,
                         quantum_evals_per_time=1)
                )

                # Local untied QRC: same local features as sym model, but no weight sharing.
                alpha, Ws = select_untied(Floc, Y_target, tr, val, alphas)
                pred_target = np.empty_like(Ys[test])
                for i in range(K):
                    pred_target[:, i] = Floc[test, i, :] @ Ws[i]
                pred = Xs[test] + pred_target if target_mode == "residual" else pred_target
                rows.append(
                    dict(seed=seed, shots=shot_label, train_size=train_size, target_mode=target_mode,
                         model="local_untied_qrc", nrmse=nrmse(pred, Ys[test]), alpha=alpha,
                         feature_dim=Floc.shape[-1], readout_params=Floc.shape[-1] * K,
                         quantum_evals_per_time=K)
                )

                # Cyclic shared / symmetry-tied QRC.
                alpha, w = select_shared(Floc, Y_target, tr, val, alphas)
                pred_target = (Floc[test].reshape(-1, Floc.shape[-1]) @ w).reshape(len(test), K)
                pred = Xs[test] + pred_target if target_mode == "residual" else pred_target
                rows.append(
                    dict(seed=seed, shots=shot_label, train_size=train_size, target_mode=target_mode,
                         model="cyclic_shared_sym_qrc", nrmse=nrmse(pred, Ys[test]), alpha=alpha,
                         feature_dim=Floc.shape[-1], readout_params=Floc.shape[-1],
                         quantum_evals_per_time=K)
                )
    return pd.DataFrame(rows)


def aggregate(trials: pd.DataFrame) -> pd.DataFrame:
    group_cols = ["target_mode", "shots", "train_size", "model"]
    rows = []
    for keys, g in trials.groupby(group_cols):
        vals = g["nrmse"].to_numpy()
        rows.append(dict(zip(group_cols, keys), mean_nrmse=float(vals.mean()), std_nrmse=float(vals.std(ddof=1)),
                         sem_nrmse=float(vals.std(ddof=1) / math.sqrt(len(vals))), n=int(len(vals))))
    return pd.DataFrame(rows)


def paired_stats(trials: pd.DataFrame, baseline: str, model: str = "cyclic_shared_sym_qrc", n_boot: int = 5000) -> pd.DataFrame:
    rows = []
    rng = np.random.default_rng(42)
    for (target_mode, shots, train_size), g in trials.groupby(["target_mode", "shots", "train_size"]):
        pivot = g.pivot_table(index="seed", columns="model", values="nrmse", aggfunc="first")
        if baseline not in pivot.columns or model not in pivot.columns:
            continue
        pivot = pivot.dropna(subset=[baseline, model])
        base = pivot[baseline].to_numpy()
        sym = pivot[model].to_numpy()
        gains = (base - sym) / base
        if len(gains) > 1:
            boots = [rng.choice(gains, size=len(gains), replace=True).mean() for _ in range(n_boot)]
            lo, hi = np.percentile(boots, [2.5, 97.5])
            try:
                p = float(wilcoxon(base, sym, alternative="greater").pvalue)
            except Exception:
                p = np.nan
        else:
            lo = hi = p = np.nan
        rows.append(
            dict(target_mode=target_mode, shots=shots, train_size=train_size, baseline=baseline,
                 model=model, mean_baseline=float(base.mean()), mean_model=float(sym.mean()),
                 mean_relative_gain=float(gains.mean()), ci95_low=float(lo), ci95_high=float(hi),
                 win_rate=float(np.mean(sym < base)), p_wilcoxon=float(p), n=int(len(gains)))
        )
    return pd.DataFrame(rows)


def make_plots(summary: pd.DataFrame, paired: pd.DataFrame, out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    for target_mode in summary["target_mode"].unique():
        for shots in summary["shots"].unique():
            sub = summary[(summary.target_mode == target_mode) & (summary.shots == shots)]
            if sub.empty:
                continue
            plt.figure(figsize=(8, 5))
            for model in ["raw_global_qrc", "local_untied_qrc", "cyclic_shared_sym_qrc", "persistence"]:
                m = sub[sub.model == model].sort_values("train_size")
                if m.empty:
                    continue
                plt.errorbar(m.train_size, m.mean_nrmse, yerr=m.sem_nrmse, marker="o", capsize=3, label=model)
            plt.xscale("log")
            plt.xlabel("Training time steps")
            plt.ylabel("Test NRMSE")
            plt.title(f"Lorenz-96 QRC — target={target_mode}, shots={shots}")
            plt.legend()
            plt.tight_layout()
            plt.savefig(os.path.join(out_dir, f"nrmse_{target_mode}_shots-{shots}.png"), dpi=180)
            plt.close()

    # Relative gains against fairest baseline.
    fair = paired[paired.baseline == "local_untied_qrc"]
    if not fair.empty:
        for target_mode in fair.target_mode.unique():
            plt.figure(figsize=(8, 5))
            for shots in fair.shots.unique():
                m = fair[(fair.target_mode == target_mode) & (fair.shots == shots)].sort_values("train_size")
                if m.empty:
                    continue
                plt.plot(m.train_size, 100 * m.mean_relative_gain, marker="o", label=f"shots={shots}")
            plt.axhline(0.0, linewidth=1)
            plt.xscale("log")
            plt.xlabel("Training time steps")
            plt.ylabel("Relative NRMSE gain vs local untied QRC (%)")
            plt.title(f"Cyclic symmetry benefit — target={target_mode}")
            plt.legend()
            plt.tight_layout()
            plt.savefig(os.path.join(out_dir, f"relative_gain_vs_local_{target_mode}.png"), dpi=180)
            plt.close()


def write_report(args, meta: Dict[str, float], summary: pd.DataFrame, paired: pd.DataFrame, out_dir: str) -> None:
    lines = []
    lines.append("# Lorenz-96 cyclic-symmetry QRC report\n")
    lines.append("## Setup\n")
    lines.append(f"- Dataset: standard Lorenz-96, K={args.K}, F={args.F}, sample_stride={args.sample_stride}, horizon={args.horizon}.\n")
    lines.append("- Symmetry used: cyclic coordinate shift. The model does not alter the task or add artificial symmetry breaking.\n")
    lines.append("- Fair QRC comparison: `local_untied_qrc` and `cyclic_shared_sym_qrc` use exactly the same local QRC feature tensor and the same quantum evaluations per time step; only the readout tying differs.\n")
    lines.append(f"- Seeds: {args.n_seeds}; train sizes: {args.train_sizes}; shots: {args.shots}; target modes: {args.target_modes}.\n")
    lines.append(f"- Local QRC: {args.local_qubits} qubits, depth {args.depth}; global QRC: {args.global_qubits} qubits, depth {args.depth}.\n")
    lines.append("\n## Summary NRMSE\n\n")
    for target_mode in args.target_modes:
        for shots_label in sorted(summary.shots.unique(), key=lambda x: (x != "exact", str(x))):
            sub = summary[(summary.target_mode == target_mode) & (summary.shots == shots_label)]
            if sub.empty:
                continue
            lines.append(f"### target={target_mode}, shots={shots_label}\n\n")
            table = sub.pivot(index="train_size", columns="model", values="mean_nrmse").round(4)
            lines.append(table.to_markdown())
            lines.append("\n\n")
    lines.append("## Paired gains of cyclic_shared_sym_qrc\n\n")
    for baseline in ["local_untied_qrc", "raw_global_qrc"]:
        sub = paired[paired.baseline == baseline]
        if sub.empty:
            continue
        lines.append(f"### Against {baseline}\n\n")
        cols = ["target_mode", "shots", "train_size", "mean_baseline", "mean_model", "mean_relative_gain", "ci95_low", "ci95_high", "win_rate", "p_wilcoxon"]
        lines.append(sub[cols].round(4).to_markdown(index=False))
        lines.append("\n\n")
    lines.append("## Interpretation\n\n")
    lines.append("The cyclic shared model is the clean symmetry test: it uses the same local quantum features as the untied baseline, but ties the readout across cyclic positions. A win here is not due to more features or more shots; it is due to the symmetry constraint / parameter sharing.\n\n")
    lines.append("The residual mode is intentionally stricter: a persistence skip already solves much of one-step forecasting, so any remaining improvement is expected to be smaller.\n")
    with open(os.path.join(out_dir, "report.md"), "w") as f:
        f.write("".join(lines))


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--out_dir", type=str, default="/mnt/data/l96_symqrc/results_v1")
    p.add_argument("--K", type=int, default=10)
    p.add_argument("--F", type=float, default=8.0)
    p.add_argument("--dt", type=float, default=0.01)
    p.add_argument("--sample_stride", type=int, default=5)
    p.add_argument("--horizon", type=int, default=1)
    p.add_argument("--burn_in", type=int, default=1500)
    p.add_argument("--steps", type=int, default=2600)
    p.add_argument("--data_seed", type=int, default=123)
    p.add_argument("--n_val", type=int, default=400)
    p.add_argument("--n_test", type=int, default=800)
    p.add_argument("--train_sizes", type=int, nargs="+", default=[25, 50, 100, 200, 500])
    p.add_argument("--n_seeds", type=int, default=15)
    p.add_argument("--shots", type=int, nargs="+", default=[-1, 256, 64], help="-1 means exact/no shot noise")
    p.add_argument("--target_modes", type=str, nargs="+", default=["state", "residual"])
    p.add_argument("--patch_offsets", type=int, nargs="+", default=[-2, -1, 0, 1])
    p.add_argument("--local_qubits", type=int, default=4)
    p.add_argument("--global_qubits", type=int, default=5)
    p.add_argument("--depth", type=int, default=2)
    p.add_argument("--alpha_min_exp", type=float, default=-8)
    p.add_argument("--alpha_max_exp", type=float, default=3)
    p.add_argument("--n_alphas", type=int, default=14)
    p.add_argument("--noise_seed_base", type=int, default=999)
    return p.parse_args()


def main():
    args = parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    t0 = time.time()
    Xs, Ys, patches, meta = prepare_data(args)
    all_trials = []
    for seed in range(args.n_seeds):
        print(f"seed {seed+1}/{args.n_seeds}", flush=True)
        all_trials.append(run_one_seed(seed, Xs, Ys, patches, args))
    trials = pd.concat(all_trials, ignore_index=True)
    summary = aggregate(trials)
    paired_local = paired_stats(trials, baseline="local_untied_qrc")
    paired_global = paired_stats(trials, baseline="raw_global_qrc")
    paired = pd.concat([paired_local, paired_global], ignore_index=True)
    trials.to_csv(os.path.join(args.out_dir, "trials.csv"), index=False)
    summary.to_csv(os.path.join(args.out_dir, "summary.csv"), index=False)
    paired.to_csv(os.path.join(args.out_dir, "paired_stats.csv"), index=False)
    with open(os.path.join(args.out_dir, "config.json"), "w") as f:
        json.dump({**vars(args), **{"meta": meta, "runtime_seconds": time.time() - t0}}, f, indent=2)
    make_plots(summary, paired, args.out_dir)
    write_report(args, meta, summary, paired, args.out_dir)
    # Package results + script.
    zip_path = os.path.join(os.path.dirname(args.out_dir), "l96_symqrc_results_package.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(__file__, arcname="l96_symqrc_experiment.py")
        for root, _, files in os.walk(args.out_dir):
            for fn in files:
                path = os.path.join(root, fn)
                z.write(path, arcname=os.path.relpath(path, os.path.dirname(args.out_dir)))
    print("\nWrote:", args.out_dir)
    print("Package:", zip_path)
    print(summary.pivot_table(index=["target_mode", "shots", "train_size"], columns="model", values="mean_nrmse").round(4))


if __name__ == "__main__":
    main()
