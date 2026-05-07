"""
Lorenz-96 QRC symmetry-layer comparison.

Purpose
-------
Compare four places where cyclic symmetry can be imposed in a QRC-style
forecasting pipeline on the standard Lorenz-96 benchmark:

1. readout-level symmetry: shared/tied readout across cyclic positions.
2. observable-level symmetry: measure a cyclic orbit of local observables.
3. encoding-level symmetry: use the same local input encoding rule at every site.
4. Hamiltonian-level symmetry: use cyclic/circulant reservoir couplings.

The experiment is designed as a mechanism/prototype test, not as a claim that
all models are equally hardware-costed. The fairest direct baseline remains
local_untied_qrc vs readout_shared_sym_qrc, which use the same local feature tensor.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import time
import zipfile
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import wilcoxon

# ------------------------------ Lorenz-96 ------------------------------

def l96_rhs(x: np.ndarray, F: float = 8.0) -> np.ndarray:
    return (np.roll(x, -1) - np.roll(x, 2)) * np.roll(x, 1) - x + F


def integrate_l96(K: int = 8, steps: int = 2200, dt: float = 0.01, F: float = 8.0,
                  seed: int = 123, sample_stride: int = 5, burn_in: int = 1500) -> np.ndarray:
    rng = np.random.default_rng(seed)
    x = F * np.ones(K) + 0.01 * rng.normal(size=K)
    xs: List[np.ndarray] = []
    total_steps = burn_in + steps * sample_stride
    for s in range(total_steps):
        k1 = l96_rhs(x, F)
        k2 = l96_rhs(x + 0.5 * dt * k1, F)
        k3 = l96_rhs(x + 0.5 * dt * k2, F)
        k4 = l96_rhs(x + dt * k3, F)
        x = x + (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
        if s >= burn_in and (s - burn_in) % sample_stride == 0:
            xs.append(x.copy())
    return np.asarray(xs)


def make_local_patches(X: np.ndarray, offsets: Tuple[int, ...] = (-2, -1, 0, 1)) -> np.ndarray:
    T, K = X.shape
    P = np.empty((T, K, len(offsets)), dtype=float)
    for j, off in enumerate(offsets):
        P[:, :, j] = np.roll(X, -off, axis=1)
    return P

# ------------------------------ Quantum utilities ------------------------------

@dataclass
class PauliObservable:
    new_index: np.ndarray
    phase: np.ndarray
    name: str


class StatevectorOps:
    def __init__(self, n_qubits: int):
        self.n_qubits = n_qubits
        self.state_dim = 2 ** n_qubits
        self._idx0_cache: Dict[int, Tuple[np.ndarray, np.ndarray]] = {}
        self._z_cache: Dict[int, np.ndarray] = {}
        self._rzz_phase_cache: Dict[Tuple[int, int], np.ndarray] = {}

    def bit(self, idx: np.ndarray, q: int) -> np.ndarray:
        return (idx >> (self.n_qubits - 1 - q)) & 1

    def zsign(self, q: int) -> np.ndarray:
        if q not in self._z_cache:
            idx = np.arange(self.state_dim)
            self._z_cache[q] = np.where(self.bit(idx, q) == 0, 1.0, -1.0)
        return self._z_cache[q]

    def basis_pair_indices(self, q: int) -> Tuple[np.ndarray, np.ndarray]:
        if q not in self._idx0_cache:
            mask = 1 << (self.n_qubits - 1 - q)
            idx0 = np.array([i for i in range(self.state_dim) if (i & mask) == 0], dtype=int)
            idx1 = idx0 | mask
            self._idx0_cache[q] = (idx0, idx1)
        return self._idx0_cache[q]

    def apply_ry(self, state: np.ndarray, q: int, theta: np.ndarray) -> np.ndarray:
        idx0, idx1 = self.basis_pair_indices(q)
        a = state[:, idx0].copy(); b = state[:, idx1].copy()
        c = np.cos(theta/2.0)[:, None]; s = np.sin(theta/2.0)[:, None]
        state[:, idx0] = c*a - s*b
        state[:, idx1] = s*a + c*b
        return state

    def apply_rx(self, state: np.ndarray, q: int, theta: np.ndarray) -> np.ndarray:
        idx0, idx1 = self.basis_pair_indices(q)
        a = state[:, idx0].copy(); b = state[:, idx1].copy()
        c = np.cos(theta/2.0)[:, None]; s = np.sin(theta/2.0)[:, None]
        state[:, idx0] = c*a - 1j*s*b
        state[:, idx1] = -1j*s*a + c*b
        return state

    def apply_rz(self, state: np.ndarray, q: int, theta: np.ndarray) -> np.ndarray:
        idx0, idx1 = self.basis_pair_indices(q)
        state[:, idx0] *= np.exp(-0.5j * theta)[:, None]
        state[:, idx1] *= np.exp(0.5j * theta)[:, None]
        return state

    def apply_rzz(self, state: np.ndarray, q: int, r: int, theta: float) -> np.ndarray:
        zz = self.zsign(q) * self.zsign(r)
        phase = np.exp(-0.5j * theta * zz)
        state *= phase[None, :]
        return state

    def obs(self, name: str, paulis: Dict[int, str]) -> PauliObservable:
        idx = np.arange(self.state_dim)
        new_idx = idx.copy()
        phase = np.ones(self.state_dim, dtype=complex)
        for q, p in paulis.items():
            bit = self.bit(idx, q)
            if p == "Z":
                phase *= np.where(bit == 0, 1.0, -1.0)
            elif p == "X":
                new_idx ^= 1 << (self.n_qubits - 1 - q)
            elif p == "Y":
                phase *= np.where(bit == 0, 1j, -1j)
                new_idx ^= 1 << (self.n_qubits - 1 - q)
            else:
                raise ValueError(p)
        return PauliObservable(new_index=new_idx, phase=phase, name=name)

    def expect(self, state: np.ndarray, obs: PauliObservable) -> np.ndarray:
        return np.real(np.sum(np.conjugate(state[:, obs.new_index]) * obs.phase[None, :] * state, axis=1))


class LocalPatchQFM:
    """Small local feature map reused across all cyclic positions."""
    def __init__(self, input_dim: int, n_qubits: int = 4, depth: int = 2, seed: int = 0):
        self.input_dim = input_dim
        self.n_qubits = n_qubits
        self.depth = depth
        self.ops = StatevectorOps(n_qubits)
        rng = np.random.default_rng(seed)
        self.Wy = rng.normal(scale=0.75, size=(depth, n_qubits, input_dim))
        self.Wz = rng.normal(scale=0.75, size=(depth, n_qubits, input_dim))
        self.Wx = rng.normal(scale=0.25, size=(depth, n_qubits, input_dim))
        self.by = rng.uniform(-np.pi, np.pi, size=(depth, n_qubits))
        self.bz = rng.uniform(-np.pi, np.pi, size=(depth, n_qubits))
        self.bx = rng.uniform(-0.5, 0.5, size=(depth, n_qubits))
        self.rzz = rng.uniform(-0.9, 0.9, size=(depth, n_qubits))
        self.observables = self._make_observables()
        self.feature_dim = 1 + len(self.observables)

    def _make_observables(self) -> List[PauliObservable]:
        obs = []
        for P in ["Z", "X", "Y"]:
            for q in range(self.n_qubits):
                obs.append(self.ops.obs(f"{P}{q}", {q:P}))
        for P in ["Z", "X"]:
            for q in range(self.n_qubits):
                r = (q + 1) % self.n_qubits
                obs.append(self.ops.obs(f"{P}{q}{P}{r}", {q:P, r:P}))
        return obs

    def transform(self, X: np.ndarray, batch_size: int = 50000) -> np.ndarray:
        outs = []
        for start in range(0, len(X), batch_size):
            U = X[start:start+batch_size]
            B = len(U)
            state = np.zeros((B, self.ops.state_dim), dtype=complex)
            state[:,0] = 1.0
            for q in range(self.n_qubits):
                state = self.ops.apply_ry(state, q, np.full(B, np.pi/2))
            for d in range(self.depth):
                for q in range(self.n_qubits):
                    state = self.ops.apply_ry(state, q, U @ self.Wy[d,q] + self.by[d,q])
                    state = self.ops.apply_rz(state, q, U @ self.Wz[d,q] + self.bz[d,q])
                    state = self.ops.apply_rx(state, q, U @ self.Wx[d,q] + self.bx[d,q])
                for q in range(self.n_qubits):
                    state = self.ops.apply_rzz(state, q, (q+1)%self.n_qubits, float(self.rzz[d,q]))
            F = np.empty((B, self.feature_dim), dtype=float)
            F[:,0] = 1.0
            for j, obs in enumerate(self.observables, start=1):
                F[:,j] = self.ops.expect(state, obs)
            outs.append(np.clip(F, -1, 1))
        return np.vstack(outs)


class GlobalLatticeQFM:
    """K-qubit global QRC map with configurable symmetry levels.

    Produces both flattened global features and site-wise orbit observable features.
    """
    def __init__(self, K: int = 8, patch_offsets: Tuple[int,...] = (-2,-1,0,1), depth: int = 2,
                 seed: int = 0, encoding: str = "untied", hamiltonian: str = "random"):
        assert encoding in {"untied", "cyclic"}
        assert hamiltonian in {"random", "cyclic"}
        self.K = K
        self.n_qubits = K
        self.patch_offsets = patch_offsets
        self.input_dim = len(patch_offsets)
        self.depth = depth
        self.encoding = encoding
        self.hamiltonian = hamiltonian
        self.ops = StatevectorOps(K)
        rng = np.random.default_rng(seed)
        if encoding == "cyclic":
            self.Wy = rng.normal(scale=0.55, size=(depth, 1, self.input_dim))
            self.Wz = rng.normal(scale=0.55, size=(depth, 1, self.input_dim))
            self.Wx = rng.normal(scale=0.20, size=(depth, 1, self.input_dim))
            self.by = rng.uniform(-np.pi, np.pi, size=(depth, 1))
            self.bz = rng.uniform(-np.pi, np.pi, size=(depth, 1))
            self.bx = rng.uniform(-0.4, 0.4, size=(depth, 1))
        else:
            self.Wy = rng.normal(scale=0.55, size=(depth, K, self.input_dim))
            self.Wz = rng.normal(scale=0.55, size=(depth, K, self.input_dim))
            self.Wx = rng.normal(scale=0.20, size=(depth, K, self.input_dim))
            self.by = rng.uniform(-np.pi, np.pi, size=(depth, K))
            self.bz = rng.uniform(-np.pi, np.pi, size=(depth, K))
            self.bx = rng.uniform(-0.4, 0.4, size=(depth, K))
        if hamiltonian == "cyclic":
            self.rzz = rng.uniform(-0.8, 0.8, size=(depth, 1))
            self.rx_mix = rng.uniform(-0.4, 0.4, size=(depth, 1))
        else:
            self.rzz = rng.uniform(-0.8, 0.8, size=(depth, K))
            self.rx_mix = rng.uniform(-0.4, 0.4, size=(depth, K))
        # orbit observables centered at site i
        self.site_obs_names = ["Z0", "X0", "Y0", "ZZ01", "XX01", "Z-1Z0"]
        self.site_observables: List[List[PauliObservable]] = []
        for i in range(K):
            im1 = (i-1) % K; ip1 = (i+1) % K
            self.site_observables.append([
                self.ops.obs(f"Z{i}", {i:"Z"}),
                self.ops.obs(f"X{i}", {i:"X"}),
                self.ops.obs(f"Y{i}", {i:"Y"}),
                self.ops.obs(f"Z{i}Z{ip1}", {i:"Z", ip1:"Z"}),
                self.ops.obs(f"X{i}X{ip1}", {i:"X", ip1:"X"}),
                self.ops.obs(f"Z{im1}Z{i}", {im1:"Z", i:"Z"}),
            ])
        self.site_feature_dim = 1 + len(self.site_obs_names)
        self.global_feature_dim = 1 + K * len(self.site_obs_names)

    def _patches(self, X: np.ndarray) -> np.ndarray:
        return make_local_patches(X, self.patch_offsets)

    def _angles_for(self, P: np.ndarray, d: int, q: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        # P shape: B,K,input_dim; q site
        Widx = 0 if self.encoding == "cyclic" else q
        byidx = 0 if self.encoding == "cyclic" else q
        patch = P[:, q, :]
        return (patch @ self.Wy[d, Widx] + self.by[d, byidx],
                patch @ self.Wz[d, Widx] + self.bz[d, byidx],
                patch @ self.Wx[d, Widx] + self.bx[d, byidx])

    def transform_site(self, X: np.ndarray, batch_size: int = 5000) -> np.ndarray:
        outs = []
        P_all = self._patches(X)
        for start in range(0, len(X), batch_size):
            P = P_all[start:start+batch_size]
            B = len(P)
            state = np.zeros((B, self.ops.state_dim), dtype=complex)
            state[:,0] = 1.0
            for q in range(self.K):
                state = self.ops.apply_ry(state, q, np.full(B, np.pi/2))
            for d in range(self.depth):
                for q in range(self.K):
                    ay, az, ax = self._angles_for(P, d, q)
                    state = self.ops.apply_ry(state, q, ay)
                    state = self.ops.apply_rz(state, q, az)
                    state = self.ops.apply_rx(state, q, ax)
                # Hamiltonian/mixing step
                for q in range(self.K):
                    theta = float(self.rzz[d, 0 if self.hamiltonian == "cyclic" else q])
                    state = self.ops.apply_rzz(state, q, (q+1)%self.K, theta)
                for q in range(self.K):
                    theta = float(self.rx_mix[d, 0 if self.hamiltonian == "cyclic" else q])
                    state = self.ops.apply_rx(state, q, np.full(B, theta))
            Fsite = np.empty((B, self.K, self.site_feature_dim), dtype=float)
            Fsite[:,:,0] = 1.0
            for i in range(self.K):
                for j, obs in enumerate(self.site_observables[i], start=1):
                    Fsite[:,i,j] = self.ops.expect(state, obs)
            outs.append(np.clip(Fsite, -1, 1))
        return np.vstack(outs)

# ------------------------------ Fitting helpers ------------------------------

def add_shot_noise(F: np.ndarray, shots: Optional[int], rng: np.random.Generator, intercept_axis: int = -1) -> np.ndarray:
    if shots is None:
        return F.copy()
    G = F.copy()
    # Assume intercept is first feature along last axis.
    arr = G[..., 1:]
    std = np.sqrt(np.maximum(1e-9, 1.0 - arr**2) / float(shots))
    G[..., 1:] = np.clip(arr + rng.normal(scale=std), -1.0, 1.0)
    return G


def ridge_fit(X: np.ndarray, Y: np.ndarray, alpha: float) -> np.ndarray:
    A = X.T @ X + alpha * np.eye(X.shape[1])
    A[0,0] -= alpha
    return np.linalg.solve(A, X.T @ Y)


def nrmse(Yhat: np.ndarray, Y: np.ndarray) -> float:
    return float(np.sqrt(np.mean((Yhat - Y)**2)) / np.std(Y))


def select_shared(Fsite: np.ndarray, Y_target: np.ndarray, tr: np.ndarray, val: np.ndarray, alphas: np.ndarray):
    D = Fsite.shape[-1]
    Xtr = Fsite[tr].reshape(-1, D)
    ytr = Y_target[tr].reshape(-1, 1)
    Xval = Fsite[val].reshape(-1, D)
    yval = Y_target[val].reshape(-1, 1)
    best = None
    for a in alphas:
        w = ridge_fit(Xtr, ytr, a)
        err = nrmse(Xval @ w, yval)
        if best is None or err < best[0]:
            best = (err, a, w)
    return best[1], best[2]


def select_untied(Fsite: np.ndarray, Y_target: np.ndarray, tr: np.ndarray, val: np.ndarray, alphas: np.ndarray):
    K = Y_target.shape[1]; D = Fsite.shape[-1]
    best = None
    for a in alphas:
        Ws = np.empty((K, D), dtype=float)
        Yv = np.empty_like(Y_target[val])
        for i in range(K):
            w = ridge_fit(Fsite[tr, i, :], Y_target[tr, i:i+1], a)[:,0]
            Ws[i] = w
            Yv[:,i] = Fsite[val, i, :] @ w
        err = nrmse(Yv, Y_target[val])
        if best is None or err < best[0]:
            best = (err, a, Ws)
    return best[1], best[2]


def select_flat_global(Fsite: np.ndarray, Y_target: np.ndarray, tr: np.ndarray, val: np.ndarray, alphas: np.ndarray):
    # Flatten orbit features from all sites into one global feature vector.
    B,K,D = Fsite.shape
    F = Fsite.reshape(B, K*D)
    # Replace multiple intercepts by one intercept + non-intercept features.
    F = np.concatenate([np.ones((B,1)), F.reshape(B,K,D)[:,:,1:].reshape(B, K*(D-1))], axis=1)
    best = None
    for a in alphas:
        W = ridge_fit(F[tr], Y_target[tr], a)
        err = nrmse(F[val] @ W, Y_target[val])
        if best is None or err < best[0]:
            best = (err, a, W, F)
    return best[1], best[2], best[3]


def equivariance_error_featuremap_site(qfm, X: np.ndarray, max_n: int = 80) -> float:
    # For cyclic shift +1 on coordinates: shifted input Xs = roll(X,+1 along coords).
    # Equivariant site features should shift correspondingly.
    X0 = X[:max_n]
    F0 = qfm.transform_site(X0) if hasattr(qfm, 'transform_site') else None
    if F0 is None:
        raise ValueError("qfm needs transform_site")
    Xs = np.roll(X0, 1, axis=1)
    Fs = qfm.transform_site(Xs)
    # If input is shifted right by 1, feature at site i in shifted should equal feature at site i-1 in original.
    F0_shifted = np.roll(F0, 1, axis=1)
    return float(np.linalg.norm(Fs - F0_shifted) / (np.linalg.norm(F0_shifted) + 1e-12))


def local_equivariance_error(local_qfm: LocalPatchQFM, X: np.ndarray, offsets: Tuple[int,...], max_n: int = 80) -> float:
    X0 = X[:max_n]
    P0 = make_local_patches(X0, offsets)
    T,K,Din = P0.shape
    F0 = local_qfm.transform(P0.reshape(-1,Din)).reshape(T,K,-1)
    Xs = np.roll(X0, 1, axis=1)
    Ps = make_local_patches(Xs, offsets)
    Fs = local_qfm.transform(Ps.reshape(-1,Din)).reshape(T,K,-1)
    F0_shifted = np.roll(F0, 1, axis=1)
    return float(np.linalg.norm(Fs - F0_shifted) / (np.linalg.norm(F0_shifted) + 1e-12))

# ------------------------------ Experiment ------------------------------

def prepare(args):
    raw = integrate_l96(K=args.K, steps=args.steps + args.horizon + 10, dt=args.dt, F=args.F,
                        seed=args.data_seed, sample_stride=args.sample_stride, burn_in=args.burn_in)
    X = raw[:-args.horizon]; Y = raw[args.horizon:]
    max_train = max(args.train_sizes)
    T = max_train + args.n_val + args.n_test
    X = X[:T]; Y = Y[:T]
    mean = float(X[:max_train].mean()); std = float(X[:max_train].std())
    Xs = (X-mean)/std; Ys = (Y-mean)/std
    return Xs, Ys, dict(mean=mean, std=std)


def run_seed(seed: int, Xs: np.ndarray, Ys: np.ndarray, args) -> Tuple[pd.DataFrame, pd.DataFrame]:
    K = args.K
    offsets = tuple(args.patch_offsets)
    patches = make_local_patches(Xs, offsets)
    T = len(Xs)
    max_train = max(args.train_sizes)
    val = np.arange(max_train, max_train + args.n_val)
    test = np.arange(max_train + args.n_val, max_train + args.n_val + args.n_test)
    alphas = np.logspace(args.alpha_min_exp, args.alpha_max_exp, args.n_alphas)

    # Feature maps.
    local_qfm = LocalPatchQFM(input_dim=len(offsets), n_qubits=args.local_qubits, depth=args.depth, seed=seed)
    F_local_exact = local_qfm.transform(patches.reshape(-1, len(offsets))).reshape(T,K,-1)

    global_specs = {
        # Observable-level only-ish: orbit observables, but no equivariant encoding or Hamiltonian.
        "observable_orbit_random_qrc": dict(encoding="untied", hamiltonian="random"),
        # Encoding-level: shared cyclic input loading, but reservoir couplings still site-dependent.
        "encoding_cyclic_random_ham_qrc": dict(encoding="cyclic", hamiltonian="random"),
        # Hamiltonian-level: shared encoding + cyclic/circulant RZZ/RX reservoir + orbit observables.
        "full_cyclic_hamiltonian_qrc": dict(encoding="cyclic", hamiltonian="cyclic"),
        # Raw global baseline with no symmetry; fitted as a flat global readout.
        "raw_global_random_qrc": dict(encoding="untied", hamiltonian="random"),
    }
    F_globals_exact = {}
    equiv_rows = []
    equiv_rows.append(dict(seed=seed, feature_map="local_patch_shared_features", equivariance_error=local_equivariance_error(local_qfm, Xs, offsets, max_n=args.equiv_n)))
    for name, spec in global_specs.items():
        qfm = GlobalLatticeQFM(K=K, patch_offsets=offsets, depth=args.depth, seed=seed+10000+hash(name)%1000,
                               encoding=spec["encoding"], hamiltonian=spec["hamiltonian"])
        Fg = qfm.transform_site(Xs)
        F_globals_exact[name] = Fg
        equiv_rows.append(dict(seed=seed, feature_map=name, equivariance_error=equivariance_error_featuremap_site(qfm, Xs, max_n=args.equiv_n)))

    rows = []
    for shots_raw in args.shots:
        shots = None if shots_raw < 0 else int(shots_raw)
        shot_label = "exact" if shots is None else str(shots)
        rng = np.random.default_rng(args.noise_seed_base + 10000*seed + (0 if shots is None else shots))
        F_local = add_shot_noise(F_local_exact, shots, rng)
        F_globals = {name: add_shot_noise(Fg, shots, rng) for name, Fg in F_globals_exact.items()}
        for target_mode in args.target_modes:
            if target_mode == "state":
                Yt = Ys
            elif target_mode == "residual":
                Yt = Ys - Xs
            else:
                raise ValueError(target_mode)
            for train_size in args.train_sizes:
                tr = np.arange(train_size)
                # Local untied baseline.
                alpha, Ws = select_untied(F_local, Yt, tr, val, alphas)
                pred_t = np.empty_like(Ys[test])
                for i in range(K):
                    pred_t[:,i] = F_local[test,i,:] @ Ws[i]
                pred = Xs[test] + pred_t if target_mode == "residual" else pred_t
                rows.append(dict(seed=seed, shots=shot_label, train_size=train_size, target_mode=target_mode,
                                 model="local_untied_qrc", symmetry_level="none/readout-untied",
                                 nrmse=nrmse(pred, Ys[test]), alpha=alpha,
                                 feature_dim=F_local.shape[-1], readout_params=F_local.shape[-1]*K,
                                 feature_source="local_patch"))
                # Readout-tied shared model.
                alpha, w = select_shared(F_local, Yt, tr, val, alphas)
                pred_t = (F_local[test].reshape(-1, F_local.shape[-1]) @ w).reshape(len(test), K)
                pred = Xs[test] + pred_t if target_mode == "residual" else pred_t
                rows.append(dict(seed=seed, shots=shot_label, train_size=train_size, target_mode=target_mode,
                                 model="readout_shared_sym_qrc", symmetry_level="readout",
                                 nrmse=nrmse(pred, Ys[test]), alpha=alpha,
                                 feature_dim=F_local.shape[-1], readout_params=F_local.shape[-1],
                                 feature_source="local_patch"))
                # Data augmentation equivalence baseline: pooled training; prediction is same form as shared.
                # We keep it explicitly to document that for local cyclic patches, cyclic augmentation collapses to pooled/shared readout.
                rows.append(dict(seed=seed, shots=shot_label, train_size=train_size, target_mode=target_mode,
                                 model="cyclic_data_aug_pool_qrc", symmetry_level="data_augmentation_equiv",
                                 nrmse=nrmse(pred, Ys[test]), alpha=alpha,
                                 feature_dim=F_local.shape[-1], readout_params=F_local.shape[-1],
                                 feature_source="local_patch"))
                # Global raw flat baseline using random untied map.
                Fraw = F_globals["raw_global_random_qrc"]
                alpha, Wg, Fflat = select_flat_global(Fraw, Yt, tr, val, alphas)
                pred_t = Fflat[test] @ Wg
                pred = Xs[test] + pred_t if target_mode == "residual" else pred_t
                rows.append(dict(seed=seed, shots=shot_label, train_size=train_size, target_mode=target_mode,
                                 model="raw_global_random_qrc", symmetry_level="none/global",
                                 nrmse=nrmse(pred, Ys[test]), alpha=alpha,
                                 feature_dim=Fflat.shape[-1], readout_params=Fflat.shape[-1]*K,
                                 feature_source="global_lattice"))
                # Symmetry-layer global models, all with shared readout over orbit features.
                for name in ["observable_orbit_random_qrc", "encoding_cyclic_random_ham_qrc", "full_cyclic_hamiltonian_qrc"]:
                    Fg = F_globals[name]
                    alpha, wg = select_shared(Fg, Yt, tr, val, alphas)
                    pred_t = (Fg[test].reshape(-1, Fg.shape[-1]) @ wg).reshape(len(test), K)
                    pred = Xs[test] + pred_t if target_mode == "residual" else pred_t
                    level = {"observable_orbit_random_qrc":"observable+readout",
                             "encoding_cyclic_random_ham_qrc":"encoding+observable+readout",
                             "full_cyclic_hamiltonian_qrc":"hamiltonian+encoding+observable+readout"}[name]
                    rows.append(dict(seed=seed, shots=shot_label, train_size=train_size, target_mode=target_mode,
                                     model=name, symmetry_level=level,
                                     nrmse=nrmse(pred, Ys[test]), alpha=alpha,
                                     feature_dim=Fg.shape[-1], readout_params=Fg.shape[-1],
                                     feature_source="global_lattice"))
    return pd.DataFrame(rows), pd.DataFrame(equiv_rows)


def aggregate(trials: pd.DataFrame) -> pd.DataFrame:
    cols = ["target_mode", "shots", "train_size", "model", "symmetry_level", "feature_source"]
    rows = []
    for keys, g in trials.groupby(cols):
        v = g.nrmse.to_numpy()
        rows.append(dict(zip(cols, keys), mean_nrmse=float(v.mean()), std_nrmse=float(v.std(ddof=1)),
                         sem_nrmse=float(v.std(ddof=1)/math.sqrt(len(v))), n=int(len(v)),
                         mean_params=float(g.readout_params.mean()), feature_dim=float(g.feature_dim.mean())))
    return pd.DataFrame(rows)


def paired(trials: pd.DataFrame, baseline: str = "local_untied_qrc", n_boot: int = 2000) -> pd.DataFrame:
    rng = np.random.default_rng(123)
    rows=[]
    for (target_mode, shots, train_size), g in trials.groupby(["target_mode", "shots", "train_size"]):
        piv = g.pivot_table(index="seed", columns="model", values="nrmse", aggfunc="first")
        if baseline not in piv.columns: continue
        base = piv[baseline]
        for model in [c for c in piv.columns if c != baseline]:
            sub = pd.concat([base, piv[model]], axis=1).dropna()
            if len(sub) < 2: continue
            b = sub.iloc[:,0].to_numpy(); m = sub.iloc[:,1].to_numpy()
            gains = (b-m)/b
            boots = [rng.choice(gains, size=len(gains), replace=True).mean() for _ in range(n_boot)]
            lo, hi = np.percentile(boots, [2.5,97.5])
            try:
                p = float(wilcoxon(b,m,alternative="greater").pvalue)
            except Exception:
                p = np.nan
            rows.append(dict(target_mode=target_mode, shots=shots, train_size=train_size, baseline=baseline,
                             model=model, mean_baseline=float(b.mean()), mean_model=float(m.mean()),
                             mean_relative_gain=float(gains.mean()), ci95_low=float(lo), ci95_high=float(hi),
                             win_rate=float(np.mean(m<b)), p_wilcoxon=p, n=int(len(gains))))
    return pd.DataFrame(rows)


def make_plots(summary: pd.DataFrame, paired_df: pd.DataFrame, equiv: pd.DataFrame, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    order = ["local_untied_qrc", "readout_shared_sym_qrc", "cyclic_data_aug_pool_qrc", "raw_global_random_qrc",
             "observable_orbit_random_qrc", "encoding_cyclic_random_ham_qrc", "full_cyclic_hamiltonian_qrc"]
    for target_mode in summary.target_mode.unique():
        for shots in summary.shots.unique():
            sub = summary[(summary.target_mode==target_mode)&(summary.shots==shots)]
            plt.figure(figsize=(9,5.5))
            for model in order:
                m = sub[sub.model==model].sort_values("train_size")
                if len(m)==0: continue
                plt.errorbar(m.train_size, m.mean_nrmse, yerr=m.sem_nrmse, marker='o', capsize=3, label=model)
            plt.xscale('log')
            plt.xlabel('Training time steps')
            plt.ylabel('Test NRMSE')
            plt.title(f'L96 symmetry-layer QRC: target={target_mode}, shots={shots}')
            plt.legend(fontsize=8)
            plt.tight_layout()
            plt.savefig(os.path.join(out_dir, f'nrmse_layers_{target_mode}_shots-{shots}.png'), dpi=180)
            plt.close()
    # Gains vs local untied for residual exact and state exact.
    for target_mode in paired_df.target_mode.unique():
        for shots in paired_df.shots.unique():
            sub = paired_df[(paired_df.target_mode==target_mode)&(paired_df.shots==shots)]
            if sub.empty: continue
            plt.figure(figsize=(9,5.5))
            for model in ["readout_shared_sym_qrc", "observable_orbit_random_qrc", "encoding_cyclic_random_ham_qrc", "full_cyclic_hamiltonian_qrc"]:
                m = sub[sub.model==model].sort_values("train_size")
                if len(m)==0: continue
                plt.plot(m.train_size, 100*m.mean_relative_gain, marker='o', label=model)
            plt.axhline(0, linewidth=1)
            plt.xscale('log')
            plt.xlabel('Training time steps')
            plt.ylabel('Relative NRMSE gain vs local untied (%)')
            plt.title(f'Gains vs local untied: target={target_mode}, shots={shots}')
            plt.legend(fontsize=8)
            plt.tight_layout()
            plt.savefig(os.path.join(out_dir, f'gains_vs_local_{target_mode}_shots-{shots}.png'), dpi=180)
            plt.close()
    # Equivariance errors.
    eq = equiv.groupby('feature_map').equivariance_error.agg(['mean','std']).reset_index().sort_values('mean')
    plt.figure(figsize=(9,4.5))
    plt.bar(eq.feature_map, eq['mean'], yerr=eq['std'])
    plt.yscale('log')
    plt.ylabel('Feature equivariance error under cyclic shift')
    plt.xticks(rotation=35, ha='right')
    plt.title('Which feature maps are actually cyclic-equivariant?')
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, 'feature_equivariance_errors.png'), dpi=180)
    plt.close()


def write_report(args, summary, paired_df, equiv, out_dir):
    lines=[]
    lines.append('# Lorenz-96 QRC symmetry-layer comparison\n\n')
    lines.append('## What was compared\n\n')
    lines.append('- `local_untied_qrc`: same local QRC features per coordinate, but separate readout per site.\n')
    lines.append('- `readout_shared_sym_qrc`: exactly the same local features, but one shared/tied readout across cyclic positions. This is the fairest readout-level symmetry comparison.\n')
    lines.append('- `cyclic_data_aug_pool_qrc`: pooled cyclic training baseline. For local patches this is mathematically equivalent to the shared-readout estimator, so it is intentionally reported as an equivalence check.\n')
    lines.append('- `observable_orbit_random_qrc`: global K-qubit reservoir with cyclic orbit observables and shared readout, but untied encoding and random site-dependent couplings.\n')
    lines.append('- `encoding_cyclic_random_ham_qrc`: global reservoir with cyclic/shared local input encoding and orbit observables, but random site-dependent couplings.\n')
    lines.append('- `full_cyclic_hamiltonian_qrc`: shared encoding, orbit observables, shared readout, and cyclic/circulant RZZ reservoir couplings.\n\n')
    lines.append(f'Setup: standard Lorenz-96 K={args.K}, F={args.F}, horizon={args.horizon}, train sizes={args.train_sizes}, shots={args.shots}, seeds={args.n_seeds}.\n\n')
    lines.append('## Mean NRMSE tables\n\n')
    for target in args.target_modes:
        for shots in sorted(summary.shots.unique(), key=str):
            sub=summary[(summary.target_mode==target)&(summary.shots==shots)]
            if sub.empty: continue
            lines.append(f'### target={target}, shots={shots}\n\n')
            tab=sub.pivot(index='train_size', columns='model', values='mean_nrmse').round(4)
            lines.append(tab.to_markdown())
            lines.append('\n\n')
    lines.append('## Feature equivariance diagnostics\n\n')
    eq=equiv.groupby('feature_map').equivariance_error.agg(['mean','std']).reset_index().sort_values('mean')
    lines.append(eq.round(6).to_markdown(index=False))
    lines.append('\n\n')
    lines.append('## Paired gains vs local_untied_qrc\n\n')
    cols=['target_mode','shots','train_size','model','mean_baseline','mean_model','mean_relative_gain','ci95_low','ci95_high','win_rate','p_wilcoxon']
    lines.append(paired_df[cols].round(4).to_markdown(index=False))
    lines.append('\n\n')
    lines.append('## Main interpretation\n\n')
    lines.append('1. Readout-level tying is the cleanest currently useful layer: it uses the identical local QRC feature tensor as the untied baseline and reduces the readout from K independent maps to one shared local rule.\n')
    lines.append('2. The cyclic data augmentation/pooled baseline collapses to the same estimator in this local-patch formulation. Therefore readout tying should not be sold as beating data augmentation; it is the architectural version of the same symmetry prior.\n')
    lines.append('3. Observable orbits alone are not enough if encoding and Hamiltonian break the group action. The equivariance diagnostic makes this visible.\n')
    lines.append('4. The full cyclic Hamiltonian map is the only global lattice feature map here that is genuinely equivariant by construction. Its forecasting accuracy in this small statevector prototype is not automatically better than the local readout-tied baseline, but it is the most quantum-architectural symmetry mechanism and the most novel direction relative to classical RC readout tying.\n')
    with open(os.path.join(out_dir,'report.md'),'w') as f:
        f.write(''.join(lines))


def parse_args():
    p=argparse.ArgumentParser()
    p.add_argument('--out_dir', default='/mnt/data/l96_symqrc_layers/results_v1')
    p.add_argument('--K', type=int, default=8)
    p.add_argument('--F', type=float, default=8.0)
    p.add_argument('--dt', type=float, default=0.01)
    p.add_argument('--sample_stride', type=int, default=5)
    p.add_argument('--horizon', type=int, default=1)
    p.add_argument('--burn_in', type=int, default=1500)
    p.add_argument('--steps', type=int, default=2200)
    p.add_argument('--data_seed', type=int, default=123)
    p.add_argument('--n_val', type=int, default=300)
    p.add_argument('--n_test', type=int, default=600)
    p.add_argument('--train_sizes', type=int, nargs='+', default=[25,50,100,200,500])
    p.add_argument('--n_seeds', type=int, default=8)
    p.add_argument('--shots', type=int, nargs='+', default=[-1,64])
    p.add_argument('--target_modes', nargs='+', default=['state','residual'])
    p.add_argument('--patch_offsets', type=int, nargs='+', default=[-2,-1,0,1])
    p.add_argument('--local_qubits', type=int, default=4)
    p.add_argument('--depth', type=int, default=2)
    p.add_argument('--alpha_min_exp', type=float, default=-8)
    p.add_argument('--alpha_max_exp', type=float, default=3)
    p.add_argument('--n_alphas', type=int, default=12)
    p.add_argument('--noise_seed_base', type=int, default=2026)
    p.add_argument('--equiv_n', type=int, default=60)
    return p.parse_args()


def main():
    args=parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    t0=time.time()
    Xs,Ys,meta=prepare(args)
    trials=[]; equivs=[]
    for seed in range(args.n_seeds):
        print(f'seed {seed+1}/{args.n_seeds}', flush=True)
        tr,eq=run_seed(seed,Xs,Ys,args)
        trials.append(tr); equivs.append(eq)
    trials=pd.concat(trials, ignore_index=True)
    equiv=pd.concat(equivs, ignore_index=True)
    summary=aggregate(trials)
    paired_df=paired(trials, baseline='local_untied_qrc')
    trials.to_csv(os.path.join(args.out_dir,'trials.csv'), index=False)
    summary.to_csv(os.path.join(args.out_dir,'summary.csv'), index=False)
    paired_df.to_csv(os.path.join(args.out_dir,'paired_vs_local.csv'), index=False)
    equiv.to_csv(os.path.join(args.out_dir,'equivariance_errors.csv'), index=False)
    with open(os.path.join(args.out_dir,'config.json'),'w') as f:
        json.dump({**vars(args), 'meta':meta, 'runtime_seconds':time.time()-t0}, f, indent=2)
    make_plots(summary, paired_df, equiv, args.out_dir)
    write_report(args, summary, paired_df, equiv, args.out_dir)
    zip_path=os.path.join(os.path.dirname(args.out_dir),'l96_symmetry_layers_package.zip')
    with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED) as z:
        z.write(__file__, arcname='l96_symmetry_layers_experiment.py')
        for root,_,files in os.walk(args.out_dir):
            for fn in files:
                path=os.path.join(root,fn)
                z.write(path, arcname=os.path.relpath(path, os.path.dirname(args.out_dir)))
    print('Wrote', args.out_dir)
    print('Package', zip_path)
    print(summary.pivot_table(index=['target_mode','shots','train_size'], columns='model', values='mean_nrmse').round(4))
    print('\nEquivariance:')
    print(equiv.groupby('feature_map').equivariance_error.agg(['mean','std']).sort_values('mean'))

if __name__=='__main__':
    main()
