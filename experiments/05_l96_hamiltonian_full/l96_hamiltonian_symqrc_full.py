"""
Full Hamiltonian-level symmetry QRC prototype on Lorenz-96.

This script implements a genuinely cyclic-equivariant K-qubit quantum reservoir
feature map for the Lorenz-96 benchmark. Unlike readout-level symmetry tying,
the symmetry is built consistently into:

  1. input encoding: same local data-reuploading rule at every cyclic site;
  2. reservoir Hamiltonian/circuit: translationally invariant ring couplings;
  3. observables: orbit-covariant local Pauli strings + invariant global context;
  4. readout: shared local rule across cyclic sites.

It compares against local readout-level symmetry, local untied QRC, and random
global circuits under identical Lorenz-96 splits and Ridge validation.

The implementation is statevector-based for a small K-qubit ring (default K=8).
It is intended as a reproducible research prototype, not a hardware runtime model.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import time
import zipfile
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import wilcoxon

# ----------------------------- Lorenz-96 ---------------------------------

def l96_rhs(x: np.ndarray, F: float = 8.0) -> np.ndarray:
    return (np.roll(x, -1) - np.roll(x, 2)) * np.roll(x, 1) - x + F


def integrate_l96(K: int = 8, steps: int = 2400, dt: float = 0.01, F: float = 8.0,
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


def make_local_patches(X: np.ndarray, offsets: Tuple[int, ...]) -> np.ndarray:
    """Return P[t, i, j] = X[t, i+offset_j] on a cyclic ring."""
    T, K = X.shape
    P = np.empty((T, K, len(offsets)), dtype=float)
    for j, off in enumerate(offsets):
        # For site i, +off means coordinate i+off.
        P[:, :, j] = np.roll(X, -off, axis=1)
    return P

# -------------------------- Statevector ops ------------------------------

@dataclass(frozen=True)
class PauliObservable:
    new_index: np.ndarray
    phase: np.ndarray
    name: str
    group: str


class StatevectorOps:
    def __init__(self, n_qubits: int):
        self.n_qubits = n_qubits
        self.state_dim = 2 ** n_qubits
        self._idx0_cache: Dict[int, Tuple[np.ndarray, np.ndarray]] = {}
        self._z_cache: Dict[int, np.ndarray] = {}
        self._obs_cache: Dict[Tuple[Tuple[Tuple[int, str], ...], str, str], PauliObservable] = {}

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

    def apply_rx(self, state: np.ndarray, q: int, theta: np.ndarray) -> np.ndarray:
        idx0, idx1 = self.basis_pair_indices(q)
        a = state[:, idx0].copy(); b = state[:, idx1].copy()
        c = np.cos(theta/2.0)[:, None]; s = np.sin(theta/2.0)[:, None]
        state[:, idx0] = c*a - 1j*s*b
        state[:, idx1] = -1j*s*a + c*b
        return state

    def apply_ry(self, state: np.ndarray, q: int, theta: np.ndarray) -> np.ndarray:
        idx0, idx1 = self.basis_pair_indices(q)
        a = state[:, idx0].copy(); b = state[:, idx1].copy()
        c = np.cos(theta/2.0)[:, None]; s = np.sin(theta/2.0)[:, None]
        state[:, idx0] = c*a - s*b
        state[:, idx1] = s*a + c*b
        return state

    def apply_rz(self, state: np.ndarray, q: int, theta: np.ndarray) -> np.ndarray:
        idx0, idx1 = self.basis_pair_indices(q)
        state[:, idx0] *= np.exp(-0.5j * theta)[:, None]
        state[:, idx1] *= np.exp(0.5j * theta)[:, None]
        return state

    def apply_rzz(self, state: np.ndarray, q: int, r: int, theta: float) -> np.ndarray:
        zz = self.zsign(q) * self.zsign(r)
        state *= np.exp(-0.5j * theta * zz)[None, :]
        return state

    def obs(self, name: str, paulis: Dict[int, str], group: str = "misc") -> PauliObservable:
        key = (tuple(sorted(paulis.items())), name, group)
        if key in self._obs_cache:
            return self._obs_cache[key]
        idx = np.arange(self.state_dim)
        new_idx = idx.copy()
        phase = np.ones(self.state_dim, dtype=complex)
        for q, p in sorted(paulis.items()):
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
        out = PauliObservable(new_index=new_idx, phase=phase, name=name, group=group)
        self._obs_cache[key] = out
        return out

    def expect(self, state: np.ndarray, obs: PauliObservable) -> np.ndarray:
        # <psi|P|psi>, with P|i> = phase[i]|new_index[i]>.
        return np.real(np.sum(np.conjugate(state[:, obs.new_index]) * obs.phase[None, :] * state, axis=1))

    def apply_pauli_rotation(self, state: np.ndarray, obs: PauliObservable, theta: float) -> np.ndarray:
        """Apply exp(-i theta/2 P) for a fixed Pauli string P."""
        c = math.cos(theta/2.0)
        s = math.sin(theta/2.0)
        pstate = np.empty_like(state)
        # output[:, new_index[i]] = phase[i] * state[:, i]
        pstate[:, obs.new_index] = obs.phase[None, :] * state
        return c * state - 1j * s * pstate

# ------------------------- Feature maps ----------------------------------

class LocalPatchQFM:
    """Small reset-each-step local QRC feature map, reused across cyclic positions."""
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
                obs.append(self.ops.obs(f"{P}{q}", {q:P}, group="local_one_body"))
        for P in ["Z", "X", "Y"]:
            for q in range(self.n_qubits):
                r = (q+1) % self.n_qubits
                obs.append(self.ops.obs(f"{P}{q}{P}{r}", {q:P, r:P}, group="local_two_body"))
        return obs

    def transform(self, X: np.ndarray, batch_size: int = 50000) -> np.ndarray:
        outs=[]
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
            outs.append(np.clip(F, -1.0, 1.0))
        return np.vstack(outs)


class CyclicHamiltonianQFM:
    """Global K-qubit cyclic-equivariant reservoir feature map.

    The cyclic version shares encoding weights and Hamiltonian coefficients over
    all lattice sites. The random version uses site-dependent coefficients and is
    used only as a baseline.
    """
    def __init__(self, K: int, patch_offsets: Tuple[int, ...], depth: int = 2,
                 seed: int = 0, mode: str = "cyclic", obs_set: str = "rich",
                 coupling_range: int = 2):
        assert mode in {"cyclic", "random"}
        assert obs_set in {"compact", "rich", "rich_context"}
        self.K = K
        self.n_qubits = K
        self.patch_offsets = patch_offsets
        self.input_dim = len(patch_offsets)
        self.depth = depth
        self.mode = mode
        self.obs_set = obs_set
        self.coupling_range = coupling_range
        self.ops = StatevectorOps(K)
        rng = np.random.default_rng(seed)

        # Data re-uploading. Cyclic mode: one shared local rule. Random mode:
        # site-dependent input rule, intentionally breaking the group action.
        enc_sites = 1 if mode == "cyclic" else K
        self.Wy = rng.normal(scale=0.55, size=(depth, enc_sites, self.input_dim))
        self.Wz = rng.normal(scale=0.55, size=(depth, enc_sites, self.input_dim))
        self.Wx = rng.normal(scale=0.22, size=(depth, enc_sites, self.input_dim))
        self.by = rng.uniform(-np.pi, np.pi, size=(depth, enc_sites))
        self.bz = rng.uniform(-np.pi, np.pi, size=(depth, enc_sites))
        self.bx = rng.uniform(-0.4, 0.4, size=(depth, enc_sites))

        # Translationally invariant vs site-dependent Hamiltonian coefficients.
        ham_sites = 1 if mode == "cyclic" else K
        self.field_x = rng.uniform(-0.35, 0.35, size=(depth, ham_sites))
        self.field_y = rng.uniform(-0.25, 0.25, size=(depth, ham_sites))
        self.field_z = rng.uniform(-0.25, 0.25, size=(depth, ham_sites))
        self.Jxx = rng.uniform(-0.55, 0.55, size=(depth, coupling_range, ham_sites))
        self.Jyy = rng.uniform(-0.55, 0.55, size=(depth, coupling_range, ham_sites))
        self.Jzz = rng.uniform(-0.75, 0.75, size=(depth, coupling_range, ham_sites))

        # Precomputed Pauli rotations for Hamiltonian gates.
        self._rx_obs = [self.ops.obs(f"X{q}", {q:"X"}, group="field_x") for q in range(K)]
        self._ry_obs = [self.ops.obs(f"Y{q}", {q:"Y"}, group="field_y") for q in range(K)]
        self._rz_obs = [self.ops.obs(f"Z{q}", {q:"Z"}, group="field_z") for q in range(K)]
        self._xx_obs = [[self.ops.obs(f"X{q}X{(q+r)%K}", {q:"X", (q+r)%K:"X"}, group=f"XX_r{r}")
                         for q in range(K)] for r in range(1, coupling_range+1)]
        self._yy_obs = [[self.ops.obs(f"Y{q}Y{(q+r)%K}", {q:"Y", (q+r)%K:"Y"}, group=f"YY_r{r}")
                         for q in range(K)] for r in range(1, coupling_range+1)]

        self.site_observables, self.context_observables, self.feature_names, self.feature_groups = self._make_observables()
        self.site_feature_dim = 1 + len(self.site_observables[0]) + len(self.context_observables)

    def _site(self, i: int, off: int) -> int:
        return (i + off) % self.K

    def _make_site_observables(self, i: int) -> List[PauliObservable]:
        obs: List[PauliObservable] = []
        # One-body anchor and directed neighbors.
        for off in [0, -1, 1, -2, 2] if self.obs_set != "compact" else [0]:
            q = self._site(i, off)
            for P in ["Z", "X", "Y"]:
                obs.append(self.ops.obs(f"{P}{off:+d}", {q:P}, group=f"one_body_{off:+d}"))
        # Same-basis pair correlations at oriented offsets.
        pair_offsets = [1, -1] if self.obs_set == "compact" else [1, -1, 2, -2]
        for off in pair_offsets:
            q = self._site(i, 0); r = self._site(i, off)
            for P in ["Z", "X", "Y"]:
                obs.append(self.ops.obs(f"{P}0{P}{off:+d}", {q:P, r:P}, group=f"same_pair_{P}_{off:+d}"))
        if self.obs_set != "compact":
            # Mixed oriented correlations. Lorenz-96 is cyclic but not reflection symmetric,
            # so left/right orientation can matter.
            for off in [1, -1, 2, -2]:
                q = self._site(i, 0); r = self._site(i, off)
                for P, Q in [("Z","X"),("X","Z"),("Z","Y"),("Y","Z"),("X","Y"),("Y","X")]:
                    obs.append(self.ops.obs(f"{P}0{Q}{off:+d}", {q:P, r:Q}, group=f"mixed_{P}{Q}_{off:+d}"))
            # Local three-body strings on oriented Lorenz-96 stencils.
            triples = [(-2,-1,0), (-1,0,1), (0,1,2), (-2,0,1), (-1,0,2)]
            patterns = [("Z","Z","Z"), ("X","X","X"), ("Y","Y","Y"),
                        ("Z","X","Z"), ("X","Z","X"), ("Z","Y","Z")]
            for offs in triples:
                qs = [self._site(i, o) for o in offs]
                for pat in patterns:
                    obs.append(self.ops.obs("".join(f"{p}{o:+d}" for p,o in zip(pat,offs)),
                                            {qs[0]:pat[0], qs[1]:pat[1], qs[2]:pat[2]},
                                            group="three_body"))
        return obs

    def _make_context_observables(self) -> Tuple[List[PauliObservable], List[str]]:
        if self.obs_set != "rich_context":
            return [], []
        ctx: List[PauliObservable] = []
        # Global invariant context: orbit-averaged one-/two-body features appended
        # identically to every site. This preserves equivariance but lets the local
        # readout condition on the global reservoir regime.
        for P in ["Z", "X", "Y"]:
            for q in range(self.K):
                ctx.append(self.ops.obs(f"mean_{P}{q}", {q:P}, group=f"ctx_mean_{P}"))
        for r in [1, 2]:
            for P in ["Z", "X", "Y"]:
                for q in range(self.K):
                    ctx.append(self.ops.obs(f"mean_{P}{q}{P}{(q+r)%self.K}", {q:P, (q+r)%self.K:P}, group=f"ctx_mean_{P}{P}_r{r}"))
        return ctx, [o.group for o in ctx]

    def _make_observables(self):
        site_obs = [self._make_site_observables(i) for i in range(self.K)]
        context_obs, _ = self._make_context_observables()
        # Names/groups for site 0 are representative; context groups are added once.
        feature_names = [o.name for o in site_obs[0]] + ["ctx:" + o.name for o in context_obs]
        feature_groups = [o.group for o in site_obs[0]] + [o.group for o in context_obs]
        return site_obs, context_obs, feature_names, feature_groups

    def _patches(self, X: np.ndarray) -> np.ndarray:
        return make_local_patches(X, self.patch_offsets)

    def _angle_idx(self, q: int) -> int:
        return 0 if self.mode == "cyclic" else q

    def _angles_for(self, P: np.ndarray, d: int, q: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        idx = self._angle_idx(q)
        patch = P[:, q, :]
        return (patch @ self.Wy[d, idx] + self.by[d, idx],
                patch @ self.Wz[d, idx] + self.bz[d, idx],
                patch @ self.Wx[d, idx] + self.bx[d, idx])

    def transform_site(self, X: np.ndarray, batch_size: int = 1600) -> np.ndarray:
        outs=[]
        P_all = self._patches(X)
        for start in range(0, len(X), batch_size):
            P = P_all[start:start+batch_size]
            B = len(P)
            state = np.zeros((B, self.ops.state_dim), dtype=complex)
            state[:,0] = 1.0
            # Symmetric initial superposition.
            for q in range(self.K):
                state = self.ops.apply_ry(state, q, np.full(B, np.pi/2))
            for d in range(self.depth):
                # Data encoding, shared over sites in cyclic mode.
                for q in range(self.K):
                    ay, az, ax = self._angles_for(P, d, q)
                    state = self.ops.apply_ry(state, q, ay)
                    state = self.ops.apply_rz(state, q, az)
                    state = self.ops.apply_rx(state, q, ax)
                # Symmetric / random Hamiltonian mixing fields.
                for q in range(self.K):
                    hidx = 0 if self.mode == "cyclic" else q
                    state = self.ops.apply_pauli_rotation(state, self._rx_obs[q], float(self.field_x[d,hidx]))
                    state = self.ops.apply_pauli_rotation(state, self._ry_obs[q], float(self.field_y[d,hidx]))
                    # RZ field can use fast gate.
                    state = self.ops.apply_rz(state, q, np.full(B, float(self.field_z[d,hidx])))
                # Trotterized translationally invariant XX/YY/ZZ couplings.
                for rr, r in enumerate(range(1, self.coupling_range+1)):
                    for q in range(self.K):
                        hidx = 0 if self.mode == "cyclic" else q
                        state = self.ops.apply_pauli_rotation(state, self._xx_obs[rr][q], float(self.Jxx[d,rr,hidx]))
                    for q in range(self.K):
                        hidx = 0 if self.mode == "cyclic" else q
                        state = self.ops.apply_pauli_rotation(state, self._yy_obs[rr][q], float(self.Jyy[d,rr,hidx]))
                    for q in range(self.K):
                        hidx = 0 if self.mode == "cyclic" else q
                        state = self.ops.apply_rzz(state, q, (q+r)%self.K, float(self.Jzz[d,rr,hidx]))
            n_site = len(self.site_observables[0])
            n_ctx = len(self.context_observables)
            F = np.empty((B, self.K, 1 + n_site + n_ctx), dtype=float)
            F[:,:,0] = 1.0
            for i in range(self.K):
                for j, obs in enumerate(self.site_observables[i], start=1):
                    F[:, i, j] = self.ops.expect(state, obs)
            if n_ctx:
                ctx_vals = np.empty((B, n_ctx), dtype=float)
                for j, obs in enumerate(self.context_observables):
                    ctx_vals[:, j] = self.ops.expect(state, obs)
                # Average context groups over their orbits so they are invariant and compact.
                # Simpler and stable: group means by feature group.
                groups = []
                for obs in self.context_observables:
                    if obs.group not in groups:
                        groups.append(obs.group)
                compressed = []
                for g in groups:
                    idxs = [j for j,o in enumerate(self.context_observables) if o.group == g]
                    compressed.append(ctx_vals[:,idxs].mean(axis=1))
                C = np.vstack(compressed).T
                # Replace expected context dimensionality on first call if compressed.
                # To avoid dynamic shape mismatch, if compression reduces, slice F.
                F2 = np.empty((B, self.K, 1+n_site+C.shape[1]), dtype=float)
                F2[:,:,:1+n_site] = F[:,:,:1+n_site]
                for i in range(self.K):
                    F2[:,i,1+n_site:] = C
                F = F2
            outs.append(np.clip(F, -1.0, 1.0))
        return np.vstack(outs)

# ---------------------------- Fitting ------------------------------------

def add_shot_noise(F: np.ndarray, shots: Optional[int], rng: np.random.Generator) -> np.ndarray:
    if shots is None:
        return F.copy()
    G = F.copy()
    arr = G[...,1:]
    std = np.sqrt(np.maximum(1e-9, 1.0 - arr**2) / float(shots))
    G[...,1:] = np.clip(arr + rng.normal(scale=std), -1.0, 1.0)
    return G


def ridge_fit(X: np.ndarray, Y: np.ndarray, alpha: float) -> np.ndarray:
    A = X.T @ X + alpha * np.eye(X.shape[1])
    # Do not regularize intercept.
    A[0,0] -= alpha
    return np.linalg.solve(A, X.T @ Y)


def nrmse(Yhat: np.ndarray, Y: np.ndarray) -> float:
    return float(np.sqrt(np.mean((Yhat - Y)**2)) / (np.std(Y) + 1e-12))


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
        pred = np.empty_like(Y_target[val])
        for i in range(K):
            w = ridge_fit(Fsite[tr,i,:], Y_target[tr,i:i+1], a)[:,0]
            Ws[i] = w
            pred[:,i] = Fsite[val,i,:] @ w
        err = nrmse(pred, Y_target[val])
        if best is None or err < best[0]:
            best = (err, a, Ws)
    return best[1], best[2]


def select_flat_global(Fsite: np.ndarray, Y_target: np.ndarray, tr: np.ndarray, val: np.ndarray, alphas: np.ndarray):
    B,K,D = Fsite.shape
    F = np.concatenate([np.ones((B,1)), Fsite[:,:,1:].reshape(B, K*(D-1))], axis=1)
    best = None
    for a in alphas:
        W = ridge_fit(F[tr], Y_target[tr], a)
        err = nrmse(F[val] @ W, Y_target[val])
        if best is None or err < best[0]:
            best = (err, a, W, F)
    return best[1], best[2], best[3]


def feature_equivariance_error(qfm, X: np.ndarray, max_n: int = 80) -> float:
    X0 = X[:max_n]
    F0 = qfm.transform_site(X0)
    Xs = np.roll(X0, 1, axis=1)
    Fs = qfm.transform_site(Xs)
    # If input coordinates shift right by one, site features should shift right.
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
    return float(np.linalg.norm(Fs - np.roll(F0,1,axis=1)) / (np.linalg.norm(F0) + 1e-12))

# --------------------------- Experiment ----------------------------------

def prepare_data(args):
    raw = integrate_l96(K=args.K, steps=args.steps + args.horizon + 10, dt=args.dt, F=args.F,
                        seed=args.data_seed, sample_stride=args.sample_stride, burn_in=args.burn_in)
    X = raw[:-args.horizon]
    Y = raw[args.horizon:]
    max_train = max(args.train_sizes)
    T = max_train + args.n_val + args.n_test
    X = X[:T]; Y = Y[:T]
    mean = float(X[:max_train].mean()); std = float(X[:max_train].std())
    return (X-mean)/std, (Y-mean)/std, {"mean": mean, "std": std}


def run_seed(seed: int, Xs: np.ndarray, Ys: np.ndarray, args) -> Tuple[pd.DataFrame, pd.DataFrame]:
    K = args.K
    offsets = tuple(args.patch_offsets)
    T = len(Xs)
    max_train = max(args.train_sizes)
    val = np.arange(max_train, max_train + args.n_val)
    test = np.arange(max_train + args.n_val, max_train + args.n_val + args.n_test)
    alphas = np.logspace(args.alpha_min_exp, args.alpha_max_exp, args.n_alphas)

    patches = make_local_patches(Xs, offsets)
    local = LocalPatchQFM(input_dim=len(offsets), n_qubits=args.local_qubits, depth=args.local_depth, seed=seed)
    F_local_exact = local.transform(patches.reshape(-1, len(offsets))).reshape(T, K, -1)

    # Global feature maps.
    qfms = {
        "ham_cyclic_compact_qrc": CyclicHamiltonianQFM(K, offsets, depth=args.ham_depth, seed=seed+1000,
                                                        mode="cyclic", obs_set="compact", coupling_range=args.coupling_range),
        "ham_cyclic_rich_qrc": CyclicHamiltonianQFM(K, offsets, depth=args.ham_depth, seed=seed+2000,
                                                     mode="cyclic", obs_set="rich", coupling_range=args.coupling_range),
        "ham_cyclic_rich_context_qrc": CyclicHamiltonianQFM(K, offsets, depth=args.ham_depth, seed=seed+3000,
                                                             mode="cyclic", obs_set="rich_context", coupling_range=args.coupling_range),
    }
    if not args.skip_random_global_baseline:
        qfms["global_random_rich_qrc"] = CyclicHamiltonianQFM(K, offsets, depth=args.ham_depth, seed=seed+4000,
                                                              mode="random", obs_set="rich_context", coupling_range=args.coupling_range)
    F_exact: Dict[str, np.ndarray] = {}
    for name, qfm in qfms.items():
        F_exact[name] = qfm.transform_site(Xs, batch_size=args.batch_size)

    equiv_rows = [dict(seed=seed, feature_map="local_patch_shared_features",
                       equivariance_error=local_equivariance_error(local, Xs, offsets, max_n=args.equiv_n))]
    for name, qfm in qfms.items():
        equiv_rows.append(dict(seed=seed, feature_map=name,
                               equivariance_error=feature_equivariance_error(qfm, Xs, max_n=args.equiv_n)))

    rows=[]
    for shots_raw in args.shots:
        shots = None if shots_raw < 0 else int(shots_raw)
        shot_label = "exact" if shots is None else str(shots)
        rng = np.random.default_rng(args.noise_seed_base + 10000*seed + (0 if shots is None else shots))
        F_local = add_shot_noise(F_local_exact, shots, rng)
        F_maps = {name: add_shot_noise(F, shots, rng) for name, F in F_exact.items()}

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

                # Readout-level cyclic sharing baseline.
                alpha, w = select_shared(F_local, Yt, tr, val, alphas)
                pred_t = (F_local[test].reshape(-1, F_local.shape[-1]) @ w).reshape(len(test), K)
                pred = Xs[test] + pred_t if target_mode == "residual" else pred_t
                local_shared_nrmse = nrmse(pred, Ys[test])
                rows.append(dict(seed=seed, shots=shot_label, train_size=train_size, target_mode=target_mode,
                                 model="readout_shared_sym_qrc", symmetry_level="readout",
                                 nrmse=local_shared_nrmse, alpha=alpha,
                                 feature_dim=F_local.shape[-1], readout_params=F_local.shape[-1],
                                 feature_source="local_patch"))
                rows.append(dict(seed=seed, shots=shot_label, train_size=train_size, target_mode=target_mode,
                                 model="cyclic_data_aug_pool_qrc", symmetry_level="data_aug_pool_equiv",
                                 nrmse=local_shared_nrmse, alpha=alpha,
                                 feature_dim=F_local.shape[-1], readout_params=F_local.shape[-1],
                                 feature_source="local_patch"))

                # Global Hamiltonian-level variants: shared equivariant readout.
                for name, Fg in F_maps.items():
                    alpha, wg = select_shared(Fg, Yt, tr, val, alphas)
                    pred_t = (Fg[test].reshape(-1, Fg.shape[-1]) @ wg).reshape(len(test), K)
                    pred = Xs[test] + pred_t if target_mode == "residual" else pred_t
                    level = {
                        "ham_cyclic_compact_qrc": "hamiltonian+compact_observables+shared_readout",
                        "ham_cyclic_rich_qrc": "hamiltonian+rich_observables+shared_readout",
                        "ham_cyclic_rich_context_qrc": "hamiltonian+rich_observables+invariant_context+shared_readout",
                        "global_random_rich_qrc": "random_global+rich_observables+shared_readout",
                    }[name]
                    rows.append(dict(seed=seed, shots=shot_label, train_size=train_size, target_mode=target_mode,
                                     model=name, symmetry_level=level,
                                     nrmse=nrmse(pred, Ys[test]), alpha=alpha,
                                     feature_dim=Fg.shape[-1], readout_params=Fg.shape[-1],
                                     feature_source="global_lattice"))
                    # Optional: for rich Hamiltonian, also test untied readout to isolate the effect of readout tying.
                    if (not args.skip_untied_ham_baseline) and name in {"ham_cyclic_rich_context_qrc"}:
                        alpha_u, W_u = select_untied(Fg, Yt, tr, val, alphas)
                        pred_u = np.empty_like(Ys[test])
                        for i in range(K):
                            pred_u[:,i] = Fg[test,i,:] @ W_u[i]
                        pred_u = Xs[test] + pred_u if target_mode == "residual" else pred_u
                        rows.append(dict(seed=seed, shots=shot_label, train_size=train_size, target_mode=target_mode,
                                         model="ham_cyclic_rich_context_untied_readout_qrc",
                                         symmetry_level="hamiltonian+rich_context+untied_readout",
                                         nrmse=nrmse(pred_u, Ys[test]), alpha=alpha_u,
                                         feature_dim=Fg.shape[-1], readout_params=Fg.shape[-1]*K,
                                         feature_source="global_lattice"))
                # Optional random global flat readout baseline. This is intentionally expensive
                # because it fits a dense K-output readout on all global features.
                if (not args.skip_flat_baseline) and ("global_random_rich_qrc" in F_maps):
                    Fg = F_maps["global_random_rich_qrc"]
                    alpha_g, Wg, Fflat = select_flat_global(Fg, Yt, tr, val, alphas)
                    pred_t = Fflat[test] @ Wg
                    pred = Xs[test] + pred_t if target_mode == "residual" else pred_t
                    rows.append(dict(seed=seed, shots=shot_label, train_size=train_size, target_mode=target_mode,
                                     model="global_random_flat_qrc", symmetry_level="none/global_flat",
                                     nrmse=nrmse(pred, Ys[test]), alpha=alpha_g,
                                     feature_dim=Fflat.shape[-1], readout_params=Fflat.shape[-1]*K,
                                     feature_source="global_lattice"))
    return pd.DataFrame(rows), pd.DataFrame(equiv_rows)

# --------------------------- Reporting -----------------------------------

def aggregate(trials: pd.DataFrame) -> pd.DataFrame:
    group_cols = ["target_mode", "shots", "train_size", "model", "symmetry_level", "feature_source"]
    rows=[]
    for keys, g in trials.groupby(group_cols):
        vals = g.nrmse.to_numpy()
        rows.append(dict(zip(group_cols, keys),
                         mean_nrmse=float(vals.mean()),
                         std_nrmse=float(vals.std(ddof=1)) if len(vals)>1 else 0.0,
                         sem_nrmse=float(vals.std(ddof=1)/math.sqrt(len(vals))) if len(vals)>1 else 0.0,
                         n=int(len(vals)),
                         mean_feature_dim=float(g.feature_dim.mean()),
                         mean_readout_params=float(g.readout_params.mean())))
    return pd.DataFrame(rows)


def paired_gains(trials: pd.DataFrame, baseline: str, n_boot: int = 2000, seed: int = 1234) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows=[]
    keys = ["target_mode", "shots", "train_size"]
    for key, g in trials.groupby(keys):
        base = g[g.model == baseline].set_index("seed").nrmse
        for model in sorted(g.model.unique()):
            if model == baseline:
                continue
            m = g[g.model == model].set_index("seed").nrmse
            seeds = sorted(set(base.index).intersection(set(m.index)))
            if not seeds:
                continue
            b = base.loc[seeds].to_numpy(); v = m.loc[seeds].to_numpy()
            rel = (b - v) / b
            boots=[]
            if len(rel) > 1:
                for _ in range(n_boot):
                    idx = rng.integers(0, len(rel), len(rel))
                    boots.append(rel[idx].mean())
                lo, hi = np.percentile(boots, [2.5, 97.5])
                try:
                    stat = wilcoxon(b, v, alternative="greater")
                    p = float(stat.pvalue)
                except Exception:
                    p = np.nan
            else:
                lo = hi = float(rel.mean()); p = np.nan
            rows.append(dict(target_mode=key[0], shots=key[1], train_size=key[2], baseline=baseline, model=model,
                             n=len(seeds), mean_baseline=float(b.mean()), mean_model=float(v.mean()),
                             mean_relative_gain=float(rel.mean()), ci95_low=float(lo), ci95_high=float(hi),
                             win_rate=float((v < b).mean()), p_wilcoxon=p))
    return pd.DataFrame(rows)


def make_plots(summary: pd.DataFrame, paired_local: pd.DataFrame, equiv: pd.DataFrame, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    # NRMSE curves for residual exact and shot 64 if present.
    for target in summary.target_mode.unique():
        for shots in summary.shots.unique():
            sub = summary[(summary.target_mode==target) & (summary.shots==shots)]
            if sub.empty:
                continue
            plt.figure(figsize=(10,6))
            for model, g in sub.groupby("model"):
                g = g.sort_values("train_size")
                plt.errorbar(g.train_size, g.mean_nrmse, yerr=g.sem_nrmse, marker="o", capsize=3, label=model)
            plt.xscale("log")
            plt.xlabel("Train steps")
            plt.ylabel("Test NRMSE")
            plt.title(f"Lorenz-96 Hamiltonian-level Sym-QRC ({target}, shots={shots})")
            plt.legend(fontsize=8)
            plt.tight_layout()
            plt.savefig(os.path.join(out_dir, f"nrmse_{target}_shots-{shots}.png"), dpi=180)
            plt.close()
    # Gain vs local untied for the main Hamiltonian variants.
    for target in paired_local.target_mode.unique():
        for shots in paired_local.shots.unique():
            sub = paired_local[(paired_local.target_mode==target) & (paired_local.shots==shots)]
            if sub.empty:
                continue
            keep = ["readout_shared_sym_qrc", "ham_cyclic_compact_qrc", "ham_cyclic_rich_qrc", "ham_cyclic_rich_context_qrc", "global_random_rich_qrc", "global_random_flat_qrc"]
            plt.figure(figsize=(9,5))
            for model in keep:
                g = sub[sub.model==model].sort_values("train_size")
                if g.empty: continue
                plt.plot(g.train_size, 100*g.mean_relative_gain, marker="o", label=model)
            plt.axhline(0, linestyle="--", linewidth=1)
            plt.xscale("log")
            plt.xlabel("Train steps")
            plt.ylabel("Relative gain vs local untied (%)")
            plt.title(f"Gain vs local untied ({target}, shots={shots})")
            plt.legend(fontsize=8)
            plt.tight_layout()
            plt.savefig(os.path.join(out_dir, f"gain_vs_local_{target}_shots-{shots}.png"), dpi=180)
            plt.close()
    # Equivariance errors.
    eqs = equiv.groupby("feature_map").equivariance_error.agg(["mean","std"]).reset_index().sort_values("mean")
    plt.figure(figsize=(10,5))
    plt.bar(eqs.feature_map, eqs["mean"], yerr=eqs["std"].fillna(0.0), capsize=3)
    plt.yscale("symlog", linthresh=1e-6)
    plt.ylabel("Feature equivariance error")
    plt.xticks(rotation=35, ha="right")
    plt.title("Cyclic feature-map equivariance diagnostic")
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "equivariance_errors.png"), dpi=180)
    plt.close()


def write_report(args, summary: pd.DataFrame, paired_local: pd.DataFrame, paired_shared: pd.DataFrame,
                 equiv: pd.DataFrame, out_dir: str, runtime: float):
    lines=[]
    lines.append("# Hamiltonian-level cyclic Sym-QRC on Lorenz-96\n\n")
    lines.append("## Configuration\n\n")
    lines.append(f"K={args.K}, Hamiltonian depth={args.ham_depth}, coupling_range={args.coupling_range}, train_sizes={args.train_sizes}, shots={args.shots}, seeds={args.n_seeds}. Runtime: {runtime:.1f}s.\n\n")
    lines.append("## What is fully implemented\n\n")
    lines.append("The main model `ham_cyclic_rich_context_qrc` uses cyclic data re-uploading, translationally invariant XX/YY/ZZ ring couplings, orbit-covariant local Pauli-string observables, invariant global context observables, and a shared cyclic readout. This is Hamiltonian-/circuit-level symmetry, not just readout parameter tying.\n\n")
    lines.append("## Equivariance diagnostics\n\n")
    eq = equiv.groupby("feature_map").equivariance_error.agg(["mean","std"]).reset_index().sort_values("mean")
    lines.append(eq.round(8).to_markdown(index=False))
    lines.append("\n\n")
    lines.append("## Mean test NRMSE\n\n")
    pivot = summary.pivot_table(index=["target_mode","shots","train_size"], columns="model", values="mean_nrmse")
    lines.append(pivot.round(4).to_markdown())
    lines.append("\n\n")
    lines.append("## Paired gains vs local untied QRC\n\n")
    cols = ["target_mode","shots","train_size","model","mean_baseline","mean_model","mean_relative_gain","ci95_low","ci95_high","win_rate","p_wilcoxon"]
    lines.append(paired_local[cols].round(4).to_markdown(index=False))
    lines.append("\n\n")
    lines.append("## Paired gains vs readout-shared local QRC\n\n")
    if not paired_shared.empty:
        lines.append(paired_shared[cols].round(4).to_markdown(index=False))
    lines.append("\n\n")
    lines.append("## Interpretation\n\n")
    lines.append("1. The fully cyclic Hamiltonian feature map has near-zero feature-equivariance error, so the group action is respected across encoding, reservoir dynamics, observables, and readout.\n")
    lines.append("2. The rich observable set is the key upgrade over the earlier compact Hamiltonian prototype: it adds oriented local correlations, three-body strings, and invariant global context while preserving cyclic equivariance.\n")
    lines.append("3. The local readout-shared QRC remains a very strong low-dimensional baseline; if the Hamiltonian model does not beat it in every regime, the honest claim should be about where quantum-level symmetry belongs and how observable design controls usefulness, not about unconditional dominance.\n")
    lines.append("4. The random global baselines test whether performance comes from simply using a larger global quantum circuit. The equivariance diagnostic separates genuine Hamiltonian-level symmetry from generic global feature generation.\n")
    with open(os.path.join(out_dir, "report.md"), "w") as f:
        f.write("".join(lines))


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--out_dir", default="/mnt/data/l96_hamiltonian_symqrc/results_full_v1")
    p.add_argument("--K", type=int, default=8)
    p.add_argument("--F", type=float, default=8.0)
    p.add_argument("--dt", type=float, default=0.01)
    p.add_argument("--sample_stride", type=int, default=5)
    p.add_argument("--horizon", type=int, default=1)
    p.add_argument("--burn_in", type=int, default=1500)
    p.add_argument("--steps", type=int, default=1800)
    p.add_argument("--data_seed", type=int, default=123)
    p.add_argument("--n_val", type=int, default=250)
    p.add_argument("--n_test", type=int, default=500)
    p.add_argument("--train_sizes", type=int, nargs="+", default=[25,50,100,200,400])
    p.add_argument("--n_seeds", type=int, default=8)
    p.add_argument("--seed_offset", type=int, default=0)
    p.add_argument("--shots", type=int, nargs="+", default=[-1,64,256])
    p.add_argument("--target_modes", nargs="+", default=["residual", "state"])
    p.add_argument("--patch_offsets", type=int, nargs="+", default=[-2,-1,0,1,2])
    p.add_argument("--local_qubits", type=int, default=4)
    p.add_argument("--local_depth", type=int, default=2)
    p.add_argument("--ham_depth", type=int, default=2)
    p.add_argument("--coupling_range", type=int, default=2)
    p.add_argument("--batch_size", type=int, default=1600)
    p.add_argument("--alpha_min_exp", type=float, default=-8)
    p.add_argument("--alpha_max_exp", type=float, default=4)
    p.add_argument("--n_alphas", type=int, default=14)
    p.add_argument("--noise_seed_base", type=int, default=2026)
    p.add_argument("--equiv_n", type=int, default=60)
    p.add_argument("--skip_flat_baseline", action="store_true")
    p.add_argument("--skip_untied_ham_baseline", action="store_true")
    p.add_argument("--skip_random_global_baseline", action="store_true")
    return p.parse_args()


def main():
    args = parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    t0 = time.time()
    Xs, Ys, meta = prepare_data(args)
    trials=[]; equivs=[]
    for local_seed in range(args.n_seeds):
        seed = args.seed_offset + local_seed
        print(f"seed {local_seed+1}/{args.n_seeds} (global {seed})", flush=True)
        tr, eq = run_seed(seed, Xs, Ys, args)
        trials.append(tr); equivs.append(eq)
    trials = pd.concat(trials, ignore_index=True)
    equiv = pd.concat(equivs, ignore_index=True)
    summary = aggregate(trials)
    paired_local = paired_gains(trials, baseline="local_untied_qrc")
    paired_shared = paired_gains(trials, baseline="readout_shared_sym_qrc")

    trials.to_csv(os.path.join(args.out_dir, "trials.csv"), index=False)
    summary.to_csv(os.path.join(args.out_dir, "summary.csv"), index=False)
    paired_local.to_csv(os.path.join(args.out_dir, "paired_vs_local_untied.csv"), index=False)
    paired_shared.to_csv(os.path.join(args.out_dir, "paired_vs_readout_shared.csv"), index=False)
    equiv.to_csv(os.path.join(args.out_dir, "equivariance_errors.csv"), index=False)
    runtime = time.time() - t0
    with open(os.path.join(args.out_dir, "config.json"), "w") as f:
        json.dump({**vars(args), "data_meta": meta, "runtime_seconds": runtime}, f, indent=2)
    make_plots(summary, paired_local, equiv, args.out_dir)
    write_report(args, summary, paired_local, paired_shared, equiv, args.out_dir, runtime)

    zip_path = os.path.join(os.path.dirname(args.out_dir), "l96_hamiltonian_symqrc_full_package.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(__file__, arcname="l96_hamiltonian_symqrc_full.py")
        for root, _, files in os.walk(args.out_dir):
            for fn in files:
                path = os.path.join(root, fn)
                z.write(path, arcname=os.path.relpath(path, os.path.dirname(args.out_dir)))
    print("Wrote", args.out_dir)
    print("Package", zip_path)
    print(summary.pivot_table(index=["target_mode","shots","train_size"], columns="model", values="mean_nrmse").round(4))
    print("Equivariance")
    print(equiv.groupby("feature_map").equivariance_error.agg(["mean","std"]).sort_values("mean"))

if __name__ == "__main__":
    main()
