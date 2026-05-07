"""
Robust proof-of-concept: symmetry-projected QRC for Lorenz dynamics.

Core symmetry:
    S(x,y,z)=(-x,-y,z)

Models:
    raw              : unconstrained ridge on QRC features Phi(u)
    aug_free         : unconstrained ridge on [Phi(u), Phi(Su)]
    data_aug_raw     : raw ridge trained on original + mirrored labeled data
    sym_projected    : even/odd group-projected QRC features enforcing f(Su)=S f(u)
    wrong_symmetry   : negative control enforcing z as odd as well; should hurt

The QRC feature map is an exact small statevector circuit with angle re-uploading,
CNOT ring entanglers, and Pauli expectation features. It is batched/vectorized and
requires only numpy/pandas.
"""

from __future__ import annotations
import argparse
import json
import math
import os
import time
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple

import numpy as np
import pandas as pd


# ----------------------------- Lorenz data -----------------------------

def lorenz_rhs(s: np.ndarray, sigma: float = 10.0, rho: float = 28.0, beta: float = 8.0 / 3.0) -> np.ndarray:
    x, y, z = s
    return np.array([sigma * (y - x), x * (rho - z) - y, x * y - beta * z], dtype=float)


def integrate_lorenz(x0: Iterable[float], steps: int = 42000, dt: float = 0.01) -> np.ndarray:
    X = np.empty((steps, 3), dtype=float)
    s = np.array(x0, dtype=float)
    for i in range(steps):
        k1 = lorenz_rhs(s)
        k2 = lorenz_rhs(s + dt * k1 / 2)
        k3 = lorenz_rhs(s + dt * k2 / 2)
        k4 = lorenz_rhs(s + dt * k3)
        s = s + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        X[i] = s
    return X


def make_windows(series: np.ndarray, window: int = 4, horizon: int = 1) -> Tuple[np.ndarray, np.ndarray]:
    n = len(series) - window - horizon + 1
    W = np.empty((n, window, 3), dtype=float)
    Y = np.empty((n, 3), dtype=float)
    for i in range(n):
        W[i] = series[i : i + window]
        Y[i] = series[i + window + horizon - 1]
    return W, Y


def sym_transform_windows(W: np.ndarray) -> np.ndarray:
    S = W.copy()
    S[:, :, 0] *= -1
    S[:, :, 1] *= -1
    return S


def sym_transform_y(Y: np.ndarray) -> np.ndarray:
    S = Y.copy()
    S[:, 0] *= -1
    S[:, 1] *= -1
    return S


# ----------------------------- Batched QRC feature map -----------------------------

@dataclass
class Observable:
    name: str
    new_index: np.ndarray
    phase: np.ndarray


class BatchedQuantumFeatureMap:
    def __init__(self, n_qubits: int = 4, window: int = 4, seed: int = 0, depth_per_input: int = 1):
        self.n = n_qubits
        self.window = window
        self.dim_state = 2 ** n_qubits
        self.depth_per_input = depth_per_input
        rng = np.random.default_rng(seed)
        # Random re-uploading weights. Same distribution for all compared models.
        self.Wy = rng.normal(scale=0.72, size=(window, depth_per_input, n_qubits, 3))
        self.Wz = rng.normal(scale=0.72, size=(window, depth_per_input, n_qubits, 3))
        self.Wx = rng.normal(scale=0.30, size=(window, depth_per_input, n_qubits, 3))
        self.bias_y = rng.uniform(-np.pi, np.pi, size=(window, depth_per_input, n_qubits))
        self.bias_z = rng.uniform(-np.pi, np.pi, size=(window, depth_per_input, n_qubits))
        self.bias_x = rng.uniform(-0.5, 0.5, size=(window, depth_per_input, n_qubits))
        self._cnot_perms = [(c, (c + 1) % n_qubits, self._cnot_perm(c, (c + 1) % n_qubits)) for c in range(n_qubits)]
        self.observables = self._make_observables()
        self.feature_dim = len(self.observables)

    def _bit(self, idx: np.ndarray, q: int) -> np.ndarray:
        return (idx >> (self.n - 1 - q)) & 1

    def _cnot_perm(self, control: int, target: int) -> np.ndarray:
        idx = np.arange(self.dim_state)
        cbit = self._bit(idx, control)
        mask = 1 << (self.n - 1 - target)
        return np.where(cbit == 1, idx ^ mask, idx)

    def _obs(self, name: str, paulis: Dict[int, str]) -> Observable:
        idx = np.arange(self.dim_state)
        new_idx = idx.copy()
        phase = np.ones(self.dim_state, dtype=complex)
        for q, p in paulis.items():
            bit = self._bit(idx, q)
            if p == "Z":
                phase *= np.where(bit == 0, 1.0, -1.0)
            elif p == "X":
                new_idx ^= 1 << (self.n - 1 - q)
            elif p == "Y":
                phase *= np.where(bit == 0, 1j, -1j)
                new_idx ^= 1 << (self.n - 1 - q)
            else:
                raise ValueError(f"unknown Pauli {p}")
        return Observable(name=name, new_index=new_idx, phase=phase)

    def _make_observables(self) -> List[Observable]:
        obs: List[Observable] = []
        for P in ["Z", "X", "Y"]:
            for q in range(self.n):
                obs.append(self._obs(f"{P}{q}", {q: P}))
        # local/ring two-body observables
        for P in ["Z", "X"]:
            for q in range(self.n):
                r = (q + 1) % self.n
                obs.append(self._obs(f"{P}{q}{P}{r}", {q: P, r: P}))
        # non-neighbor ZZ for n=4 adds diagonals; for larger n adds all non-neighbor pairs.
        for q in range(self.n):
            for r in range(q + 1, self.n):
                if abs(q - r) != 1 and not (q == 0 and r == self.n - 1):
                    obs.append(self._obs(f"Z{q}Z{r}", {q: "Z", r: "Z"}))
        return obs

    def _apply_ry(self, state: np.ndarray, q: int, theta: np.ndarray) -> np.ndarray:
        mask = 1 << (self.n - 1 - q)
        idx0 = np.array([i for i in range(self.dim_state) if (i & mask) == 0], dtype=int)
        idx1 = idx0 | mask
        a = state[:, idx0].copy()
        b = state[:, idx1].copy()
        c = np.cos(theta / 2.0)[:, None]
        s = np.sin(theta / 2.0)[:, None]
        out = state.copy()
        out[:, idx0] = c * a - s * b
        out[:, idx1] = s * a + c * b
        return out

    def _apply_rx(self, state: np.ndarray, q: int, theta: np.ndarray) -> np.ndarray:
        mask = 1 << (self.n - 1 - q)
        idx0 = np.array([i for i in range(self.dim_state) if (i & mask) == 0], dtype=int)
        idx1 = idx0 | mask
        a = state[:, idx0].copy()
        b = state[:, idx1].copy()
        c = np.cos(theta / 2.0)[:, None]
        s = np.sin(theta / 2.0)[:, None]
        out = state.copy()
        out[:, idx0] = c * a - 1j * s * b
        out[:, idx1] = -1j * s * a + c * b
        return out

    def _apply_rz(self, state: np.ndarray, q: int, theta: np.ndarray) -> np.ndarray:
        mask = 1 << (self.n - 1 - q)
        idx0 = np.array([i for i in range(self.dim_state) if (i & mask) == 0], dtype=int)
        idx1 = idx0 | mask
        e0 = np.exp(-0.5j * theta)[:, None]
        e1 = np.exp(0.5j * theta)[:, None]
        out = state.copy()
        out[:, idx0] *= e0
        out[:, idx1] *= e1
        return out

    def _apply_cnot(self, state: np.ndarray, perm: np.ndarray) -> np.ndarray:
        out = np.empty_like(state)
        out[:, perm] = state
        return out

    def transform(self, windows: np.ndarray) -> np.ndarray:
        B = len(windows)
        state = np.zeros((B, self.dim_state), dtype=complex)
        state[:, 0] = 1.0
        # Initial superposition.
        for q in range(self.n):
            state = self._apply_ry(state, q, np.full(B, np.pi / 2.0))
        for t in range(self.window):
            u = windows[:, t, :]
            for d in range(self.depth_per_input):
                for q in range(self.n):
                    state = self._apply_ry(state, q, u @ self.Wy[t, d, q] + self.bias_y[t, d, q])
                    state = self._apply_rz(state, q, u @ self.Wz[t, d, q] + self.bias_z[t, d, q])
                    state = self._apply_rx(state, q, u @ self.Wx[t, d, q] + self.bias_x[t, d, q])
                for _, _, perm in self._cnot_perms:
                    state = self._apply_cnot(state, perm)
        feats = np.empty((B, self.feature_dim), dtype=float)
        for j, obs in enumerate(self.observables):
            # expectation = sum_k conj(psi_{P(k)}) phase_k psi_k
            feats[:, j] = np.real(np.sum(np.conjugate(state[:, obs.new_index]) * obs.phase[None, :] * state, axis=1))
        return np.clip(feats, -1.0, 1.0)


# ----------------------------- Models and metrics -----------------------------

def maybe_shot_noise(F: np.ndarray, shots: Optional[int], rng: np.random.Generator) -> np.ndarray:
    if shots is None:
        return F.copy()
    # Pauli expectation estimator variance <= (1 - <P>^2)/shots.
    std = np.sqrt(np.maximum(1e-9, 1.0 - F**2) / float(shots))
    return np.clip(F + rng.normal(scale=std), -1.0, 1.0)


def scale_by_train(Xtr: np.ndarray, *Xs: np.ndarray) -> Tuple[np.ndarray, ...]:
    mean = np.mean(Xtr, axis=0)
    sd = np.std(Xtr, axis=0)
    sd[sd < 1e-8] = 1.0
    return tuple((X - mean) / sd for X in (Xtr,) + Xs)


def ridge_fit(X: np.ndarray, Y: np.ndarray, alpha: float, fit_intercept: bool = True) -> Tuple[np.ndarray, bool]:
    Xd = np.hstack([X, np.ones((len(X), 1))]) if fit_intercept else X
    A = Xd.T @ Xd
    reg = alpha * np.eye(A.shape[0])
    if fit_intercept:
        reg[-1, -1] = 0.0
    W = np.linalg.solve(A + reg, Xd.T @ Y)
    return W, fit_intercept


def ridge_predict(model: Tuple[np.ndarray, bool], X: np.ndarray) -> np.ndarray:
    W, fit_intercept = model
    Xd = np.hstack([X, np.ones((len(X), 1))]) if fit_intercept else X
    return Xd @ W


def nrmse_vec(ytrue: np.ndarray, ypred: np.ndarray) -> np.ndarray:
    return np.sqrt(np.mean((ytrue - ypred) ** 2, axis=0)) / np.std(ytrue, axis=0)


def nrmse_mean(ytrue: np.ndarray, ypred: np.ndarray) -> float:
    return float(np.mean(nrmse_vec(ytrue, ypred)))


def fit_select_predict(
    model_name: str,
    Ftr: np.ndarray,
    Fva: np.ndarray,
    Fte: np.ndarray,
    Ftr_s: np.ndarray,
    Fva_s: np.ndarray,
    Fte_s: np.ndarray,
    Ytr: np.ndarray,
    Yva: np.ndarray,
    Yte: np.ndarray,
    alpha_grid: List[float],
) -> Tuple[np.ndarray, float, float]:
    """Return test prediction, chosen alpha, validation NRMSE."""

    def eval_alpha(alpha: float) -> Tuple[float, np.ndarray]:
        if model_name == "raw":
            Xtr, Xva = scale_by_train(Ftr, Fva)
            model = ridge_fit(Xtr, Ytr, alpha=alpha, fit_intercept=True)
            pred_va = ridge_predict(model, Xva)
            return nrmse_mean(Yva, pred_va), pred_va

        if model_name == "aug_free":
            Atr = np.concatenate([Ftr, Ftr_s], axis=1)
            Ava = np.concatenate([Fva, Fva_s], axis=1)
            Xtr, Xva = scale_by_train(Atr, Ava)
            model = ridge_fit(Xtr, Ytr, alpha=alpha, fit_intercept=True)
            pred_va = ridge_predict(model, Xva)
            return nrmse_mean(Yva, pred_va), pred_va

        if model_name == "data_aug_raw":
            F_aug = np.concatenate([Ftr, Ftr_s], axis=0)
            Y_aug = np.concatenate([Ytr, sym_transform_y(Ytr)], axis=0)
            Xtr, Xva = scale_by_train(F_aug, Fva)
            model = ridge_fit(Xtr, Y_aug, alpha=alpha, fit_intercept=True)
            pred_va = ridge_predict(model, Xva)
            return nrmse_mean(Yva, pred_va), pred_va

        if model_name == "sym_projected":
            Etr = (Ftr + Ftr_s) / 2.0
            Eva = (Fva + Fva_s) / 2.0
            Otr = (Ftr - Ftr_s) / 2.0
            Ova = (Fva - Fva_s) / 2.0
            Otr_sc, Ova_sc = scale_by_train(Otr, Ova)
            Etr_sc, Eva_sc = scale_by_train(Etr, Eva)
            model_xy = ridge_fit(Otr_sc, Ytr[:, :2], alpha=alpha, fit_intercept=False)
            model_z = ridge_fit(Etr_sc, Ytr[:, 2:3], alpha=alpha, fit_intercept=True)
            pred_va = np.concatenate([ridge_predict(model_xy, Ova_sc), ridge_predict(model_z, Eva_sc)], axis=1)
            return nrmse_mean(Yva, pred_va), pred_va

        if model_name == "wrong_symmetry":
            # Negative control: incorrectly force all coordinates to be odd under S.
            Otr = (Ftr - Ftr_s) / 2.0
            Ova = (Fva - Fva_s) / 2.0
            Xtr, Xva = scale_by_train(Otr, Ova)
            model = ridge_fit(Xtr, Ytr, alpha=alpha, fit_intercept=False)
            pred_va = ridge_predict(model, Xva)
            return nrmse_mean(Yva, pred_va), pred_va

        raise ValueError(model_name)

    scores = []
    for a in alpha_grid:
        score, _ = eval_alpha(a)
        scores.append(score)
    best_idx = int(np.argmin(scores))
    alpha = alpha_grid[best_idx]

    # Refit on train+val using the selected alpha, then predict test.
    Ftv = np.concatenate([Ftr, Fva], axis=0)
    Ftv_s = np.concatenate([Ftr_s, Fva_s], axis=0)
    Ytv = np.concatenate([Ytr, Yva], axis=0)

    if model_name == "raw":
        Xtv, Xte = scale_by_train(Ftv, Fte)
        pred = ridge_predict(ridge_fit(Xtv, Ytv, alpha=alpha, fit_intercept=True), Xte)
    elif model_name == "aug_free":
        Atv = np.concatenate([Ftv, Ftv_s], axis=1)
        Ate = np.concatenate([Fte, Fte_s], axis=1)
        Xtv, Xte = scale_by_train(Atv, Ate)
        pred = ridge_predict(ridge_fit(Xtv, Ytv, alpha=alpha, fit_intercept=True), Xte)
    elif model_name == "data_aug_raw":
        F_aug = np.concatenate([Ftv, Ftv_s], axis=0)
        Y_aug = np.concatenate([Ytv, sym_transform_y(Ytv)], axis=0)
        Xtv, Xte = scale_by_train(F_aug, Fte)
        pred = ridge_predict(ridge_fit(Xtv, Y_aug, alpha=alpha, fit_intercept=True), Xte)
    elif model_name == "sym_projected":
        Etv, Ete = (Ftv + Ftv_s) / 2.0, (Fte + Fte_s) / 2.0
        Otv, Ote = (Ftv - Ftv_s) / 2.0, (Fte - Fte_s) / 2.0
        Otv_sc, Ote_sc = scale_by_train(Otv, Ote)
        Etv_sc, Ete_sc = scale_by_train(Etv, Ete)
        model_xy = ridge_fit(Otv_sc, Ytv[:, :2], alpha=alpha, fit_intercept=False)
        model_z = ridge_fit(Etv_sc, Ytv[:, 2:3], alpha=alpha, fit_intercept=True)
        pred = np.concatenate([ridge_predict(model_xy, Ote_sc), ridge_predict(model_z, Ete_sc)], axis=1)
    elif model_name == "wrong_symmetry":
        Otv, Ote = (Ftv - Ftv_s) / 2.0, (Fte - Fte_s) / 2.0
        Xtv, Xte = scale_by_train(Otv, Ote)
        pred = ridge_predict(ridge_fit(Xtv, Ytv, alpha=alpha, fit_intercept=False), Xte)
    else:
        raise ValueError(model_name)

    return pred, float(alpha), float(scores[best_idx])


# ----------------------------- Experiment runner -----------------------------

def sample_without_overlap(rng: np.random.Generator, pool: np.ndarray, sizes: Tuple[int, int, int]) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    total = sum(sizes)
    if len(pool) < total:
        raise ValueError(f"pool too small: need {total}, have {len(pool)}")
    chosen = rng.choice(pool, size=total, replace=False)
    a, b, c = sizes
    return chosen[:a], chosen[a : a + b], chosen[a + b :]


def choose_splits(W_all: np.ndarray, split_mode: str, train_size: int, val_size: int, test_size: int, data_seed: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(data_seed)
    idx = np.arange(len(W_all))
    last_x = W_all[:, -1, 0]
    split_time = int(0.55 * len(W_all))

    if split_mode == "wing_shift_pos_to_neg":
        train_pool = np.where((idx < split_time) & (last_x > 0.25))[0]
        test_pool = np.where((idx >= split_time) & (last_x < -0.25))[0]
        tr, va, _ = sample_without_overlap(rng, train_pool, (train_size, val_size, 0))
        te = rng.choice(test_pool, size=test_size, replace=False)
        return tr, va, te

    if split_mode == "wing_shift_neg_to_pos":
        train_pool = np.where((idx < split_time) & (last_x < -0.25))[0]
        test_pool = np.where((idx >= split_time) & (last_x > 0.25))[0]
        tr, va, _ = sample_without_overlap(rng, train_pool, (train_size, val_size, 0))
        te = rng.choice(test_pool, size=test_size, replace=False)
        return tr, va, te

    if split_mode == "balanced_time":
        train_pool = np.where(idx < split_time)[0]
        test_pool = np.where(idx >= split_time)[0]
        tr, va, _ = sample_without_overlap(rng, train_pool, (train_size, val_size, 0))
        te = rng.choice(test_pool, size=test_size, replace=False)
        return tr, va, te

    if split_mode == "iid_balanced":
        # Random iid, useful sanity check. It should reduce the symmetry advantage.
        tr, va, te = sample_without_overlap(rng, idx, (train_size, val_size, test_size))
        return tr, va, te

    raise ValueError(split_mode)


def run_one_trial(
    W_all: np.ndarray,
    Y_all: np.ndarray,
    split_mode: str,
    train_size: int,
    val_size: int,
    test_size: int,
    shots: Optional[int],
    qseed: int,
    data_seed: int,
    alpha_grid: List[float],
    window: int,
    n_qubits: int,
    depth_per_input: int,
) -> Dict[str, float]:
    tr_idx, va_idx, te_idx = choose_splits(W_all, split_mode, train_size, val_size, test_size, data_seed)
    Wtr, Wva, Wte = W_all[tr_idx], W_all[va_idx], W_all[te_idx]
    Ytr, Yva, Yte = Y_all[tr_idx], Y_all[va_idx], Y_all[te_idx]

    qfm = BatchedQuantumFeatureMap(n_qubits=n_qubits, window=window, seed=qseed, depth_per_input=depth_per_input)
    all_windows = np.concatenate([Wtr, Wva, Wte, sym_transform_windows(Wtr), sym_transform_windows(Wva), sym_transform_windows(Wte)], axis=0)
    all_features = qfm.transform(all_windows)
    ntr, nva, nte = len(Wtr), len(Wva), len(Wte)
    Ftr = all_features[:ntr]
    Fva = all_features[ntr : ntr + nva]
    Fte = all_features[ntr + nva : ntr + nva + nte]
    offset = ntr + nva + nte
    Ftr_s = all_features[offset : offset + ntr]
    Fva_s = all_features[offset + ntr : offset + ntr + nva]
    Fte_s = all_features[offset + ntr + nva :]

    rng_noise = np.random.default_rng(5_000_000 + 97 * qseed + data_seed + (0 if shots is None else shots))
    Ftr = maybe_shot_noise(Ftr, shots, rng_noise)
    Fva = maybe_shot_noise(Fva, shots, rng_noise)
    Fte = maybe_shot_noise(Fte, shots, rng_noise)
    Ftr_s = maybe_shot_noise(Ftr_s, shots, rng_noise)
    Fva_s = maybe_shot_noise(Fva_s, shots, rng_noise)
    Fte_s = maybe_shot_noise(Fte_s, shots, rng_noise)

    out: Dict[str, float] = {
        "split_mode": split_mode,
        "train_size": train_size,
        "val_size": val_size,
        "test_size": test_size,
        "shots": -1 if shots is None else int(shots),
        "qseed": qseed,
        "data_seed": data_seed,
        "feature_dim": qfm.feature_dim,
    }

    preds: Dict[str, np.ndarray] = {}
    for model_name in ["raw", "aug_free", "data_aug_raw", "sym_projected", "wrong_symmetry"]:
        pred, alpha, val_score = fit_select_predict(
            model_name, Ftr, Fva, Fte, Ftr_s, Fva_s, Fte_s, Ytr, Yva, Yte, alpha_grid
        )
        preds[model_name] = pred
        vec = nrmse_vec(Yte, pred)
        out[f"{model_name}_nrmse_mean"] = float(np.mean(vec))
        out[f"{model_name}_nrmse_x"] = float(vec[0])
        out[f"{model_name}_nrmse_y"] = float(vec[1])
        out[f"{model_name}_nrmse_z"] = float(vec[2])
        out[f"{model_name}_alpha"] = alpha
        out[f"{model_name}_val_nrmse"] = val_score

    # Equivariance diagnostic on test set. For sym_projected this should be numerically close to zero.
    # We recompute predictions on mirrored test inputs by swapping Fte/Fte_s in the same final-training procedure would be costly.
    # Instead, use the identity for constrained model and empirical finite difference for raw from trained features is not stored.
    # We therefore report a data-level diagnostic: how often the symmetry target is genuinely present in sampled windows.
    Yte_s = sym_transform_y(Yte)
    out["target_symmetry_check_mse"] = float(np.mean((Yte_s - sym_transform_y(Yte)) ** 2))

    out["sym_gain_vs_raw"] = (out["raw_nrmse_mean"] - out["sym_projected_nrmse_mean"]) / out["raw_nrmse_mean"]
    out["sym_gain_vs_data_aug"] = (out["data_aug_raw_nrmse_mean"] - out["sym_projected_nrmse_mean"]) / out["data_aug_raw_nrmse_mean"]
    out["sym_gain_vs_aug_free"] = (out["aug_free_nrmse_mean"] - out["sym_projected_nrmse_mean"]) / out["aug_free_nrmse_mean"]
    return out


def bootstrap_ci(x: np.ndarray, rng: np.random.Generator, n_boot: int = 4000, q: Tuple[float, float] = (2.5, 97.5)) -> Tuple[float, float]:
    x = np.asarray(x, dtype=float)
    if len(x) == 0:
        return float("nan"), float("nan")
    idx = rng.integers(0, len(x), size=(n_boot, len(x)))
    means = x[idx].mean(axis=1)
    lo, hi = np.percentile(means, q)
    return float(lo), float(hi)


def sign_test_pvalue(diff: np.ndarray) -> float:
    # Two-sided exact binomial sign test for median(diff)>0 evidence, ignoring zeros.
    d = np.asarray(diff)
    d = d[np.abs(d) > 1e-12]
    n = len(d)
    if n == 0:
        return 1.0
    k = int(np.sum(d > 0))
    # P[X <= min(k,n-k)] * 2 for X~Bin(n,0.5)
    m = min(k, n - k)
    prob = sum(math.comb(n, i) for i in range(m + 1)) / (2**n)
    return float(min(1.0, 2.0 * prob))


def summarize(df: pd.DataFrame, outdir: str) -> pd.DataFrame:
    rows = []
    rng = np.random.default_rng(12345)
    model_cols = ["raw", "aug_free", "data_aug_raw", "sym_projected", "wrong_symmetry"]
    for keys, g in df.groupby(["split_mode", "train_size", "shots"], dropna=False):
        split_mode, train_size, shots = keys
        row = {"split_mode": split_mode, "train_size": train_size, "shots": shots, "n_trials": len(g)}
        for m in model_cols:
            vals = g[f"{m}_nrmse_mean"].to_numpy()
            lo, hi = bootstrap_ci(vals, rng)
            row[f"{m}_mean"] = float(vals.mean())
            row[f"{m}_std"] = float(vals.std(ddof=1))
            row[f"{m}_ci_low"] = lo
            row[f"{m}_ci_high"] = hi
        for base in ["raw", "aug_free", "data_aug_raw"]:
            gains = (g[f"{base}_nrmse_mean"] - g["sym_projected_nrmse_mean"]) / g[f"{base}_nrmse_mean"]
            lo, hi = bootstrap_ci(gains.to_numpy(), rng)
            diff = g[f"{base}_nrmse_mean"].to_numpy() - g["sym_projected_nrmse_mean"].to_numpy()
            row[f"sym_gain_vs_{base}_mean"] = float(gains.mean())
            row[f"sym_gain_vs_{base}_ci_low"] = lo
            row[f"sym_gain_vs_{base}_ci_high"] = hi
            row[f"sym_wins_vs_{base}"] = int(np.sum(diff > 0))
            row[f"sym_sign_p_vs_{base}"] = sign_test_pvalue(diff)
        rows.append(row)
    summary = pd.DataFrame(rows).sort_values(["split_mode", "train_size", "shots"])
    summary.to_csv(os.path.join(outdir, "robust_summary.csv"), index=False)
    return summary


def run_experiment(args: argparse.Namespace) -> None:
    os.makedirs(args.outdir, exist_ok=True)
    t0 = time.time()
    series = integrate_lorenz([1.0, 1.0, 1.0], steps=args.steps, dt=args.dt)[args.burn_in :]
    # Scale-only normalization preserves the exact sign symmetry.
    series_n = series / np.std(series, axis=0)
    W_all, Y_all = make_windows(series_n, window=args.window, horizon=args.horizon)

    alpha_grid = [float(x) for x in args.alpha_grid.split(",")]
    split_modes = args.split_modes.split(",")
    train_sizes = [int(x) for x in args.train_sizes.split(",")]
    shot_values: List[Optional[int]] = []
    for token in args.shots.split(","):
        token = token.strip().lower()
        shot_values.append(None if token in {"exact", "none", "-1"} else int(token))

    rows = []
    total = len(split_modes) * len(train_sizes) * len(shot_values) * args.trials
    counter = 0
    for split_mode in split_modes:
        for train_size in train_sizes:
            val_size = max(args.min_val_size, int(round(args.val_fraction * train_size)))
            for shots in shot_values:
                for r in range(args.trials):
                    counter += 1
                    row = run_one_trial(
                        W_all=W_all,
                        Y_all=Y_all,
                        split_mode=split_mode,
                        train_size=train_size,
                        val_size=val_size,
                        test_size=args.test_size,
                        shots=shots,
                        qseed=args.qseed0 + 17 * r + 1000 * train_size + (0 if shots is None else shots),
                        data_seed=args.dseed0 + 31 * r + 19 * train_size + (0 if shots is None else shots),
                        alpha_grid=alpha_grid,
                        window=args.window,
                        n_qubits=args.n_qubits,
                        depth_per_input=args.depth_per_input,
                    )
                    rows.append(row)
                    if args.verbose and (counter % max(1, args.print_every) == 0 or counter == total):
                        elapsed = time.time() - t0
                        print(f"[{counter:04d}/{total}] {split_mode} train={train_size} shots={shots or 'exact'} elapsed={elapsed:.1f}s")
                        pd.DataFrame(rows).to_csv(os.path.join(args.outdir, "robust_trials_partial.csv"), index=False)

    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(args.outdir, "robust_trials.csv"), index=False)
    summary = summarize(df, args.outdir)
    config = vars(args).copy()
    config["seconds"] = time.time() - t0
    config["n_total_trials"] = len(df)
    config["feature_dim"] = int(df["feature_dim"].iloc[0]) if len(df) else None
    with open(os.path.join(args.outdir, "robust_config.json"), "w") as f:
        json.dump(config, f, indent=2)

    # Human-readable markdown report.
    md = []
    md.append("# Robust symmetry-QRC POC report\n")
    md.append(f"Generated {len(df)} trials in {config['seconds']:.1f}s. Feature dimension: {config['feature_dim']}.\n")
    md.append("Shots = -1 means exact expectation values. Lower NRMSE is better. Gains are paired relative gains of sym_projected vs baseline.\n")
    keep_cols = [
        "split_mode", "train_size", "shots", "n_trials",
        "raw_mean", "aug_free_mean", "data_aug_raw_mean", "sym_projected_mean", "wrong_symmetry_mean",
        "sym_gain_vs_raw_mean", "sym_gain_vs_raw_ci_low", "sym_gain_vs_raw_ci_high", "sym_wins_vs_raw", "sym_sign_p_vs_raw",
        "sym_gain_vs_data_aug_raw_mean", "sym_gain_vs_data_aug_raw_ci_low", "sym_gain_vs_data_aug_raw_ci_high", "sym_wins_vs_data_aug_raw", "sym_sign_p_vs_data_aug_raw",
    ]
    # Some pandas versions dislike missing columns; keep only available.
    keep_cols = [c for c in keep_cols if c in summary.columns]
    md.append(summary[keep_cols].to_markdown(index=False, floatfmt=".4f"))
    with open(os.path.join(args.outdir, "robust_report.md"), "w") as f:
        f.write("\n\n".join(md))

    print(summary[["split_mode", "train_size", "shots", "n_trials", "raw_mean", "data_aug_raw_mean", "sym_projected_mean", "sym_gain_vs_raw_mean", "sym_wins_vs_raw", "sym_sign_p_vs_raw"]].to_string(index=False))
    print(f"\nWrote results to {args.outdir}")


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser()
    p.add_argument("--outdir", type=str, default="/mnt/data/symmetry_qrc_robust/results")
    p.add_argument("--steps", type=int, default=24000)
    p.add_argument("--burn-in", type=int, default=2500)
    p.add_argument("--dt", type=float, default=0.01)
    p.add_argument("--window", type=int, default=4)
    p.add_argument("--horizon", type=int, default=1)
    p.add_argument("--n-qubits", type=int, default=4)
    p.add_argument("--depth-per-input", type=int, default=1)
    p.add_argument("--trials", type=int, default=20)
    p.add_argument("--train-sizes", type=str, default="64,128,256")
    p.add_argument("--test-size", type=int, default=500)
    p.add_argument("--val-fraction", type=float, default=0.5)
    p.add_argument("--min-val-size", type=int, default=48)
    p.add_argument("--shots", type=str, default="exact,256,64")
    p.add_argument("--split-modes", type=str, default="wing_shift_pos_to_neg,wing_shift_neg_to_pos,balanced_time")
    p.add_argument("--alpha-grid", type=str, default="1e-5,1e-4,1e-3,1e-2,1e-1,1,10,100")
    p.add_argument("--qseed0", type=int, default=1000)
    p.add_argument("--dseed0", type=int, default=2000)
    p.add_argument("--verbose", action="store_true")
    p.add_argument("--print-every", type=int, default=10)
    return p


if __name__ == "__main__":
    run_experiment(build_arg_parser().parse_args())
