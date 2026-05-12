"""
Robust Hamiltonian-level cyclic Sym-QRC experiments on Lorenz-96.

This is an optimized version of the full prototype. It keeps the genuinely
Hamiltonian-/circuit-level symmetry idea but removes redundant Pauli rotations
and overly large observable sets so that multi-seed sweeps can finish.

Main question:
  Does a cyclic Hamiltonian-level QRC remain competitive with normal/local QRC
  and readout-level/data-pooling symmetry baselines under robust sweeps?

Models:
  - persistence: x_{t+1}=x_t
  - local_untied_qrc: K separate readouts on identical local 4-qubit QRC features
  - readout_shared_sym_qrc / cyclic_data_aug_pool_qrc: one shared local readout
  - ham_cyclic_onebody_qrc: cyclic K-qubit transverse-Ising QRC, one-body observables
  - ham_cyclic_pairs_qrc: + oriented local two-body observables
  - ham_cyclic_rich_context_qrc: + mixed pairs, three-body stencils, invariant global context
  - ham_cyclic_rich_untied_readout_qrc: same Hamiltonian features but untied readout
  - global_random_rich_flat_qrc: same size global circuit with site-dependent/random symmetry-breaking parameters and flat dense readout

The Hamiltonian-level QRC uses:
  - shared local encoding rule at every cyclic site,
  - translationally invariant transverse fields and ZZ ring couplings,
  - cyclic observable orbits,
  - optional invariant context features,
  - shared readout for equivariance.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import time
import zipfile
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import wilcoxon

# ----------------------------- Lorenz-96 ---------------------------------

def l96_rhs(x: np.ndarray, F: float = 8.0) -> np.ndarray:
    return (np.roll(x, -1) - np.roll(x, 2)) * np.roll(x, 1) - x + F


def integrate_l96(K: int, steps: int, dt: float = 0.01, F: float = 8.0,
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


def make_local_patches(X: np.ndarray, offsets: Sequence[int]) -> np.ndarray:
    T, K = X.shape
    P = np.empty((T, K, len(offsets)), dtype=float)
    for j, off in enumerate(offsets):
        P[:, :, j] = np.roll(X, -int(off), axis=1)
    return P

# ---------------------------- Quantum ops --------------------------------

@dataclass(frozen=True)
class PauliObs:
    new_index: np.ndarray
    phase: np.ndarray
    name: str
    group: str


class Ops:
    def __init__(self, n: int):
        self.n = n
        self.dim = 1 << n
        self._pairs: Dict[int, Tuple[np.ndarray, np.ndarray]] = {}
        self._z: Dict[int, np.ndarray] = {}
        self._obs: Dict[Tuple[Tuple[Tuple[int,str],...],str,str], PauliObs] = {}
        self.idx = np.arange(self.dim)

    def bit(self, q: int) -> np.ndarray:
        return (self.idx >> (self.n - 1 - q)) & 1

    def zsign(self, q: int) -> np.ndarray:
        if q not in self._z:
            self._z[q] = np.where(self.bit(q) == 0, 1.0, -1.0)
        return self._z[q]

    def pairs(self, q: int) -> Tuple[np.ndarray, np.ndarray]:
        if q not in self._pairs:
            mask = 1 << (self.n - 1 - q)
            idx0 = np.array([i for i in range(self.dim) if (i & mask) == 0], dtype=int)
            idx1 = idx0 | mask
            self._pairs[q] = (idx0, idx1)
        return self._pairs[q]

    def rx(self, state: np.ndarray, q: int, theta: np.ndarray) -> np.ndarray:
        i0, i1 = self.pairs(q)
        a = state[:, i0].copy(); b = state[:, i1].copy()
        c = np.cos(theta/2.0)[:, None]; s = np.sin(theta/2.0)[:, None]
        state[:, i0] = c*a - 1j*s*b
        state[:, i1] = -1j*s*a + c*b
        return state

    def ry(self, state: np.ndarray, q: int, theta: np.ndarray) -> np.ndarray:
        i0, i1 = self.pairs(q)
        a = state[:, i0].copy(); b = state[:, i1].copy()
        c = np.cos(theta/2.0)[:, None]; s = np.sin(theta/2.0)[:, None]
        state[:, i0] = c*a - s*b
        state[:, i1] = s*a + c*b
        return state

    def rz(self, state: np.ndarray, q: int, theta: np.ndarray) -> np.ndarray:
        i0, i1 = self.pairs(q)
        state[:, i0] *= np.exp(-0.5j * theta)[:, None]
        state[:, i1] *= np.exp(0.5j * theta)[:, None]
        return state

    def rzz(self, state: np.ndarray, q: int, r: int, theta: float) -> np.ndarray:
        zz = self.zsign(q) * self.zsign(r)
        state *= np.exp(-0.5j * float(theta) * zz)[None, :]
        return state

    def obs(self, name: str, paulis: Dict[int,str], group: str) -> PauliObs:
        key = (tuple(sorted(paulis.items())), name, group)
        if key in self._obs:
            return self._obs[key]
        new_idx = self.idx.copy()
        phase = np.ones(self.dim, dtype=complex)
        for q, p in sorted(paulis.items()):
            bit = self.bit(q)
            if p == 'Z':
                phase *= np.where(bit == 0, 1.0, -1.0)
            elif p == 'X':
                new_idx ^= 1 << (self.n - 1 - q)
            elif p == 'Y':
                phase *= np.where(bit == 0, 1j, -1j)
                new_idx ^= 1 << (self.n - 1 - q)
            else:
                raise ValueError(p)
        o = PauliObs(new_idx, phase, name, group)
        self._obs[key] = o
        return o

    def expect(self, state: np.ndarray, obs: PauliObs) -> np.ndarray:
        return np.real(np.sum(np.conjugate(state[:, obs.new_index]) * obs.phase[None, :] * state, axis=1))

# ---------------------------- Feature maps -------------------------------

class LocalPatchQFM:
    def __init__(self, input_dim: int, n_qubits: int = 4, depth: int = 2, seed: int = 0):
        self.input_dim = input_dim
        self.n = n_qubits
        self.depth = depth
        self.ops = Ops(n_qubits)
        rng = np.random.default_rng(seed)
        self.Wy = rng.normal(scale=0.75, size=(depth, n_qubits, input_dim))
        self.Wz = rng.normal(scale=0.75, size=(depth, n_qubits, input_dim))
        self.Wx = rng.normal(scale=0.25, size=(depth, n_qubits, input_dim))
        self.by = rng.uniform(-np.pi, np.pi, size=(depth, n_qubits))
        self.bz = rng.uniform(-np.pi, np.pi, size=(depth, n_qubits))
        self.bx = rng.uniform(-0.5, 0.5, size=(depth, n_qubits))
        self.J = rng.uniform(-0.9, 0.9, size=(depth, n_qubits))
        self.observables = self._make_obs()
        self.feature_dim = 1 + len(self.observables)

    def _make_obs(self) -> List[PauliObs]:
        obs = []
        for P in ['Z','X','Y']:
            for q in range(self.n):
                obs.append(self.ops.obs(f'{P}{q}', {q:P}, 'one'))
        for P in ['Z','X','Y']:
            for q in range(self.n):
                obs.append(self.ops.obs(f'{P}{q}{P}{(q+1)%self.n}', {q:P,(q+1)%self.n:P}, 'pair'))
        return obs

    def transform(self, U: np.ndarray, batch_size: int = 60000) -> np.ndarray:
        outs=[]
        for start in range(0, len(U), batch_size):
            X = U[start:start+batch_size]
            B = len(X)
            state = np.zeros((B, self.ops.dim), dtype=complex); state[:,0]=1.0
            for q in range(self.n):
                state = self.ops.ry(state, q, np.full(B, np.pi/2))
            for d in range(self.depth):
                for q in range(self.n):
                    state = self.ops.ry(state, q, X @ self.Wy[d,q] + self.by[d,q])
                    state = self.ops.rz(state, q, X @ self.Wz[d,q] + self.bz[d,q])
                    state = self.ops.rx(state, q, X @ self.Wx[d,q] + self.bx[d,q])
                for q in range(self.n):
                    state = self.ops.rzz(state, q, (q+1)%self.n, self.J[d,q])
            F = np.empty((B, self.feature_dim), dtype=float)
            F[:,0] = 1.0
            for j,o in enumerate(self.observables, start=1):
                F[:,j] = self.ops.expect(state, o)
            outs.append(np.clip(F, -1.0, 1.0))
        return np.vstack(outs)

class CyclicHamiltonianQFM:
    def __init__(self, K: int, offsets: Sequence[int], depth: int = 2, seed: int = 0,
                 mode: str = 'cyclic', obs_set: str = 'rich_context'):
        assert mode in {'cyclic','random'}
        assert obs_set in {'onebody','pairs','rich_context'}
        self.K = K; self.n = K; self.offsets = tuple(int(o) for o in offsets)
        self.depth = depth; self.mode = mode; self.obs_set = obs_set
        self.ops = Ops(K)
        rng = np.random.default_rng(seed)
        n_enc = 1 if mode == 'cyclic' else K
        self.Wy = rng.normal(scale=0.55, size=(depth, n_enc, len(offsets)))
        self.Wz = rng.normal(scale=0.55, size=(depth, n_enc, len(offsets)))
        self.Wx = rng.normal(scale=0.22, size=(depth, n_enc, len(offsets)))
        self.by = rng.uniform(-np.pi, np.pi, size=(depth, n_enc))
        self.bz = rng.uniform(-np.pi, np.pi, size=(depth, n_enc))
        self.bx = rng.uniform(-0.45, 0.45, size=(depth, n_enc))
        n_h = 1 if mode == 'cyclic' else K
        self.hx = rng.uniform(-0.50, 0.50, size=(depth, n_h))
        self.hy = rng.uniform(-0.35, 0.35, size=(depth, n_h))
        self.hz = rng.uniform(-0.35, 0.35, size=(depth, n_h))
        self.J1 = rng.uniform(-0.95, 0.95, size=(depth, n_h))
        self.J2 = rng.uniform(-0.55, 0.55, size=(depth, n_h))
        self.site_obs, self.ctx_groups = self._make_observables()
        self.feature_dim = 1 + len(self.site_obs[0]) + len(self.ctx_groups)

    def s(self, i: int, off: int) -> int:
        return (i + off) % self.K

    def _make_site_obs(self, i: int) -> List[PauliObs]:
        obs=[]
        # one-body observables around the local stencil
        offs = [0] if self.obs_set == 'onebody' else [0,-1,1]
        if self.obs_set == 'rich_context':
            offs = [0,-1,1,-2,2]
        for off in offs:
            q = self.s(i, off)
            for P in ['Z','X','Y']:
                obs.append(self.ops.obs(f'{P}{off:+d}', {q:P}, f'one_{off:+d}_{P}'))
        if self.obs_set in {'pairs','rich_context'}:
            pair_offs = [1,-1]
            if self.obs_set == 'rich_context':
                pair_offs = [1,-1,2,-2]
            for off in pair_offs:
                for P in ['Z','X','Y']:
                    obs.append(self.ops.obs(f'{P}0{P}{off:+d}', {self.s(i,0):P,self.s(i,off):P}, f'pair_{P}_{off:+d}'))
        if self.obs_set == 'rich_context':
            # oriented mixed correlations and a few local three-body stencils.
            for off in [1,-1,2,-2]:
                for P,Q in [('Z','X'),('X','Z'),('Z','Y'),('Y','Z')]:
                    obs.append(self.ops.obs(f'{P}0{Q}{off:+d}', {self.s(i,0):P,self.s(i,off):Q}, f'mixed_{P}{Q}_{off:+d}'))
            for offs, pats in [((-1,0,1), [('Z','Z','Z'),('X','X','X'),('Y','Y','Y'),('Z','X','Z')]),
                               ((-2,-1,0), [('Z','Z','Z'),('Z','Y','Z')]),
                               ((0,1,2), [('Z','Z','Z'),('X','Z','X')])]:
                qs = [self.s(i,o) for o in offs]
                for pat in pats:
                    obs.append(self.ops.obs(''.join(f'{p}{o:+d}' for p,o in zip(pat,offs)),
                                            {qs[0]:pat[0],qs[1]:pat[1],qs[2]:pat[2]}, 'three'))
        return obs

    def _make_observables(self) -> Tuple[List[List[PauliObs]], List[List[PauliObs]]]:
        site_obs = [self._make_site_obs(i) for i in range(self.K)]
        ctx_groups=[]
        if self.obs_set == 'rich_context':
            # Each inner list is averaged over the orbit to form an invariant feature.
            for P in ['Z','X','Y']:
                ctx_groups.append([self.ops.obs(f'mean_{P}{q}', {q:P}, f'ctx_{P}') for q in range(self.K)])
            for r in [1,2]:
                for P in ['Z','X','Y']:
                    ctx_groups.append([self.ops.obs(f'mean_{P}{q}{P}{(q+r)%self.K}', {q:P,(q+r)%self.K:P}, f'ctx_{P}{P}_r{r}') for q in range(self.K)])
        return site_obs, ctx_groups

    def transform_site(self, X: np.ndarray, batch_size: int = 1200) -> np.ndarray:
        P_all = make_local_patches(X, self.offsets)
        outs=[]
        for start in range(0, len(X), batch_size):
            P = P_all[start:start+batch_size]
            B = len(P)
            state = np.zeros((B, self.ops.dim), dtype=complex); state[:,0]=1.0
            for q in range(self.K):
                state = self.ops.ry(state, q, np.full(B, np.pi/2))
            for d in range(self.depth):
                for q in range(self.K):
                    idx = 0 if self.mode == 'cyclic' else q
                    patch = P[:, q, :]
                    state = self.ops.ry(state, q, patch @ self.Wy[d,idx] + self.by[d,idx])
                    state = self.ops.rz(state, q, patch @ self.Wz[d,idx] + self.bz[d,idx])
                    state = self.ops.rx(state, q, patch @ self.Wx[d,idx] + self.bx[d,idx])
                # translationally invariant/random transverse-field Ising-like Hamiltonian block
                for q in range(self.K):
                    h = 0 if self.mode == 'cyclic' else q
                    state = self.ops.rx(state, q, np.full(B, self.hx[d,h]))
                    state = self.ops.ry(state, q, np.full(B, self.hy[d,h]))
                    state = self.ops.rz(state, q, np.full(B, self.hz[d,h]))
                for q in range(self.K):
                    h = 0 if self.mode == 'cyclic' else q
                    state = self.ops.rzz(state, q, (q+1)%self.K, self.J1[d,h])
                for q in range(self.K):
                    h = 0 if self.mode == 'cyclic' else q
                    state = self.ops.rzz(state, q, (q+2)%self.K, self.J2[d,h])
            n_site = len(self.site_obs[0]); n_ctx = len(self.ctx_groups)
            F = np.empty((B, self.K, 1+n_site+n_ctx), dtype=float)
            F[:,:,0] = 1.0
            for i in range(self.K):
                for j,o in enumerate(self.site_obs[i], start=1):
                    F[:,i,j] = self.ops.expect(state, o)
            for c, group in enumerate(self.ctx_groups):
                vals = np.vstack([self.ops.expect(state, o) for o in group]).T.mean(axis=1)
                F[:,:,1+n_site+c] = vals[:,None]
            outs.append(np.clip(F, -1.0, 1.0))
        return np.vstack(outs)

# ------------------------------ Fitting ----------------------------------

def add_shot_noise(F: np.ndarray, shots: Optional[int], rng: np.random.Generator) -> np.ndarray:
    if shots is None:
        return F.copy()
    G = F.copy(); arr = G[...,1:]
    std = np.sqrt(np.maximum(1e-9, 1.0 - arr**2) / float(shots))
    G[...,1:] = np.clip(arr + rng.normal(scale=std, size=arr.shape), -1.0, 1.0)
    return G


def ridge_fit(X: np.ndarray, Y: np.ndarray, alpha: float) -> np.ndarray:
    A = X.T @ X + alpha * np.eye(X.shape[1])
    A[0,0] -= alpha
    return np.linalg.solve(A, X.T @ Y)


def nrmse(pred: np.ndarray, y: np.ndarray) -> float:
    return float(np.sqrt(np.mean((pred-y)**2)) / (np.std(y) + 1e-12))


def select_shared(F: np.ndarray, Yt: np.ndarray, tr: np.ndarray, val: np.ndarray, alphas: np.ndarray):
    D = F.shape[-1]
    Xtr = F[tr].reshape(-1,D); ytr = Yt[tr].reshape(-1,1)
    Xv = F[val].reshape(-1,D); yv = Yt[val].reshape(-1,1)
    best=None
    for a in alphas:
        w = ridge_fit(Xtr,ytr,a)
        err = nrmse(Xv @ w, yv)
        if best is None or err < best[0]: best = (err,a,w)
    return best[1], best[2]


def select_untied(F: np.ndarray, Yt: np.ndarray, tr: np.ndarray, val: np.ndarray, alphas: np.ndarray):
    K = Yt.shape[1]; D = F.shape[-1]
    best=None
    for a in alphas:
        W = np.empty((K,D)); pv = np.empty_like(Yt[val])
        for i in range(K):
            wi = ridge_fit(F[tr,i,:], Yt[tr,i:i+1], a)[:,0]
            W[i]=wi; pv[:,i]=F[val,i,:] @ wi
        err = nrmse(pv, Yt[val])
        if best is None or err < best[0]: best=(err,a,W)
    return best[1], best[2]


def select_flat(F: np.ndarray, Yt: np.ndarray, tr: np.ndarray, val: np.ndarray, alphas: np.ndarray):
    B,K,D = F.shape
    X = np.concatenate([np.ones((B,1)), F[:,:,1:].reshape(B, K*(D-1))], axis=1)
    best=None
    for a in alphas:
        W = ridge_fit(X[tr], Yt[tr], a)
        err = nrmse(X[val] @ W, Yt[val])
        if best is None or err < best[0]: best=(err,a,W,X)
    return best[1], best[2], best[3]

# ------------------------------ Diagnostics ------------------------------

def feature_equivariance_error_global(qfm: CyclicHamiltonianQFM, X: np.ndarray, n: int = 40) -> float:
    X0 = X[:n]
    F0 = qfm.transform_site(X0)
    Xs = np.roll(X0, 1, axis=1)
    Fs = qfm.transform_site(Xs)
    return float(np.linalg.norm(Fs - np.roll(F0, 1, axis=1)) / (np.linalg.norm(F0) + 1e-12))


def feature_equivariance_error_local(qfm: LocalPatchQFM, X: np.ndarray, offsets: Sequence[int], n: int = 40) -> float:
    X0 = X[:n]
    P0 = make_local_patches(X0, offsets); T,K,Din = P0.shape
    F0 = qfm.transform(P0.reshape(-1,Din)).reshape(T,K,-1)
    Xs = np.roll(X0, 1, axis=1)
    Ps = make_local_patches(Xs, offsets)
    Fs = qfm.transform(Ps.reshape(-1,Din)).reshape(T,K,-1)
    return float(np.linalg.norm(Fs - np.roll(F0, 1, axis=1)) / (np.linalg.norm(F0) + 1e-12))

# ------------------------------ Experiment -------------------------------

def prepare_data(args):
    need = max(args.train_sizes) + args.n_val + args.n_test + args.horizon + 20
    raw = integrate_l96(args.K, steps=need, dt=args.dt, F=args.F, seed=args.data_seed,
                        sample_stride=args.sample_stride, burn_in=args.burn_in)
    X = raw[:-args.horizon]
    Y = raw[args.horizon:]
    T = max(args.train_sizes) + args.n_val + args.n_test
    X = X[:T]; Y = Y[:T]
    m = X[:max(args.train_sizes)].mean(); s = X[:max(args.train_sizes)].std()
    return (X-m)/s, (Y-m)/s, {'mean': float(m), 'std': float(s)}


def run_seed(seed: int, X: np.ndarray, Y: np.ndarray, args):
    K = args.K; offsets = tuple(args.patch_offsets); T=len(X)
    max_train = max(args.train_sizes)
    val = np.arange(max_train, max_train+args.n_val)
    test = np.arange(max_train+args.n_val, max_train+args.n_val+args.n_test)
    alphas = np.logspace(args.alpha_min_exp, args.alpha_max_exp, args.n_alphas)
    Yres = Y - X

    P = make_local_patches(X, offsets); Tin,K,Din = P.shape
    local_qfm = LocalPatchQFM(Din, n_qubits=args.local_qubits, depth=args.local_depth, seed=seed)
    F_local_exact = local_qfm.transform(P.reshape(-1,Din)).reshape(T,K,-1)

    qfms = {
        'ham_cyclic_onebody_qrc': CyclicHamiltonianQFM(K, offsets, depth=args.ham_depth, seed=seed+1000, mode='cyclic', obs_set='onebody'),
        'ham_cyclic_pairs_qrc': CyclicHamiltonianQFM(K, offsets, depth=args.ham_depth, seed=seed+2000, mode='cyclic', obs_set='pairs'),
        'ham_cyclic_rich_context_qrc': CyclicHamiltonianQFM(K, offsets, depth=args.ham_depth, seed=seed+3000, mode='cyclic', obs_set='rich_context'),
        'global_random_rich_qrc': CyclicHamiltonianQFM(K, offsets, depth=args.ham_depth, seed=seed+4000, mode='random', obs_set='rich_context'),
    }
    F_exact = {}
    for name,q in qfms.items():
        F_exact[name] = q.transform_site(X, batch_size=args.batch_size)

    eq_rows = [dict(K=K, seed=seed, feature_map='local_patch_shared_features',
                    equivariance_error=feature_equivariance_error_local(local_qfm, X, offsets, args.equiv_n))]
    for name,q in qfms.items():
        eq_rows.append(dict(K=K, seed=seed, feature_map=name,
                            equivariance_error=feature_equivariance_error_global(q, X, args.equiv_n)))

    rows=[]
    for shots_raw in args.shots:
        shots = None if shots_raw < 0 else int(shots_raw)
        shot_label = 'exact' if shots is None else str(shots)
        rng = np.random.default_rng(args.noise_seed_base + 100000*seed + (shots or 0))
        F_local = add_shot_noise(F_local_exact, shots, rng)
        F_maps = {n: add_shot_noise(F, shots, rng) for n,F in F_exact.items()}
        for train_size in args.train_sizes:
            tr = np.arange(train_size)
            # persistence baseline
            rows.append(dict(K=K, seed=seed, shots=shot_label, train_size=train_size, model='persistence',
                             nrmse=nrmse(X[test], Y[test]), alpha=np.nan, feature_dim=0, readout_params=0,
                             quantum_evals_per_step=0, symmetry_level='none'))
            # local untied
            a,W = select_untied(F_local, Yres, tr, val, alphas)
            pt = np.empty_like(Y[test])
            for i in range(K): pt[:,i] = F_local[test,i,:] @ W[i]
            rows.append(dict(K=K, seed=seed, shots=shot_label, train_size=train_size, model='local_untied_qrc',
                             nrmse=nrmse(X[test]+pt, Y[test]), alpha=a, feature_dim=F_local.shape[-1], readout_params=F_local.shape[-1]*K,
                             quantum_evals_per_step=K, symmetry_level='none/local_untied'))
            # local shared/data augmented pool
            a,w = select_shared(F_local, Yres, tr, val, alphas)
            pt = (F_local[test].reshape(-1,F_local.shape[-1]) @ w).reshape(len(test),K)
            err = nrmse(X[test]+pt, Y[test])
            for model,level in [('readout_shared_sym_qrc','readout'),('cyclic_data_aug_pool_qrc','data_aug_pool')]:
                rows.append(dict(K=K, seed=seed, shots=shot_label, train_size=train_size, model=model,
                                 nrmse=err, alpha=a, feature_dim=F_local.shape[-1], readout_params=F_local.shape[-1],
                                 quantum_evals_per_step=K, symmetry_level=level))
            # Hamiltonian-level shared/untied/flat baselines
            for name,F in F_maps.items():
                if name == 'global_random_rich_qrc':
                    # shared site readout and flat dense readout as two baselines
                    a,w = select_shared(F, Yres, tr, val, alphas)
                    pt = (F[test].reshape(-1,F.shape[-1]) @ w).reshape(len(test),K)
                    rows.append(dict(K=K, seed=seed, shots=shot_label, train_size=train_size, model='global_random_rich_shared_qrc',
                                     nrmse=nrmse(X[test]+pt,Y[test]), alpha=a, feature_dim=F.shape[-1], readout_params=F.shape[-1],
                                     quantum_evals_per_step=1, symmetry_level='random_global/shared_readout'))
                    a,Wflat,Fflat = select_flat(F, Yres, tr, val, alphas)
                    pt = Fflat[test] @ Wflat
                    rows.append(dict(K=K, seed=seed, shots=shot_label, train_size=train_size, model='global_random_rich_flat_qrc',
                                     nrmse=nrmse(X[test]+pt,Y[test]), alpha=a, feature_dim=Fflat.shape[-1], readout_params=Fflat.shape[-1]*K,
                                     quantum_evals_per_step=1, symmetry_level='random_global/flat_readout'))
                    continue
                a,w = select_shared(F, Yres, tr, val, alphas)
                pt = (F[test].reshape(-1,F.shape[-1]) @ w).reshape(len(test),K)
                level = {'ham_cyclic_onebody_qrc':'hamiltonian+onebody',
                         'ham_cyclic_pairs_qrc':'hamiltonian+pairs',
                         'ham_cyclic_rich_context_qrc':'hamiltonian+rich_context'}[name]
                rows.append(dict(K=K, seed=seed, shots=shot_label, train_size=train_size, model=name,
                                 nrmse=nrmse(X[test]+pt,Y[test]), alpha=a, feature_dim=F.shape[-1], readout_params=F.shape[-1],
                                 quantum_evals_per_step=1, symmetry_level=level))
                if name == 'ham_cyclic_rich_context_qrc':
                    a,Wu = select_untied(F, Yres, tr, val, alphas)
                    ptu = np.empty_like(Y[test])
                    for i in range(K): ptu[:,i] = F[test,i,:] @ Wu[i]
                    rows.append(dict(K=K, seed=seed, shots=shot_label, train_size=train_size, model='ham_cyclic_rich_untied_readout_qrc',
                                     nrmse=nrmse(X[test]+ptu,Y[test]), alpha=a, feature_dim=F.shape[-1], readout_params=F.shape[-1]*K,
                                     quantum_evals_per_step=1, symmetry_level='hamiltonian+rich_context+untied_readout'))
    return pd.DataFrame(rows), pd.DataFrame(eq_rows)

# ------------------------------- Reporting -------------------------------

def aggregate(df: pd.DataFrame) -> pd.DataFrame:
    cols = ['K','shots','train_size','model','symmetry_level']
    rows=[]
    for keys,g in df.groupby(cols):
        vals = g.nrmse.to_numpy()
        rows.append(dict(zip(cols,keys), mean_nrmse=float(vals.mean()), std_nrmse=float(vals.std(ddof=1)) if len(vals)>1 else 0.0,
                         sem_nrmse=float(vals.std(ddof=1)/math.sqrt(len(vals))) if len(vals)>1 else 0.0, n=int(len(vals)),
                         median_nrmse=float(np.median(vals)), mean_feature_dim=float(g.feature_dim.mean()),
                         mean_readout_params=float(g.readout_params.mean()), mean_quantum_evals_per_step=float(g.quantum_evals_per_step.mean())))
    return pd.DataFrame(rows)


def paired(df: pd.DataFrame, baseline: str, boot: int = 2000, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows=[]
    for keys,g in df.groupby(['K','shots','train_size']):
        b = g[g.model==baseline].set_index('seed').nrmse
        if b.empty: continue
        for model in sorted(g.model.unique()):
            if model == baseline: continue
            m = g[g.model==model].set_index('seed').nrmse
            seeds = sorted(set(b.index) & set(m.index))
            if not seeds: continue
            bv = b.loc[seeds].to_numpy(); mv = m.loc[seeds].to_numpy()
            rel = (bv-mv)/bv
            if len(rel) > 1:
                boots = [rel[rng.integers(0,len(rel),len(rel))].mean() for _ in range(boot)]
                lo,hi = np.percentile(boots,[2.5,97.5])
                try:
                    p = float(wilcoxon(bv,mv,zero_method='wilcox',alternative='two-sided').pvalue)
                except Exception:
                    p = np.nan
            else:
                lo=hi=float(rel.mean()); p=np.nan
            rows.append(dict(K=keys[0], shots=keys[1], train_size=keys[2], baseline=baseline, model=model,
                             mean_baseline=float(bv.mean()), mean_model=float(mv.mean()), mean_relative_gain=float(rel.mean()),
                             ci95_low=float(lo), ci95_high=float(hi), win_rate=float(np.mean(mv < bv)), n_pairs=len(seeds), p_wilcoxon=p))
    return pd.DataFrame(rows)


def holm_correct(pvals: pd.Series) -> pd.Series:
    vals = pvals.to_numpy(dtype=float)
    out = np.full_like(vals, np.nan, dtype=float)
    finite = np.where(np.isfinite(vals))[0]
    order = finite[np.argsort(vals[finite])]
    m = len(order)
    prev = 0.0
    for rank, idx in enumerate(order):
        adj = min(1.0, (m-rank)*vals[idx])
        prev = max(prev, adj)
        out[idx] = prev
    return pd.Series(out, index=pvals.index)


def make_plots(summary: pd.DataFrame, p_local: pd.DataFrame, p_shared: pd.DataFrame, eq: pd.DataFrame, out: str):
    os.makedirs(out, exist_ok=True)
    for K in sorted(summary.K.unique()):
        for shots in summary.shots.unique():
            sub = summary[(summary.K==K)&(summary.shots==shots)]
            if sub.empty: continue
            plt.figure(figsize=(11,6))
            order = ['persistence','local_untied_qrc','readout_shared_sym_qrc','ham_cyclic_onebody_qrc','ham_cyclic_pairs_qrc','ham_cyclic_rich_context_qrc','global_random_rich_flat_qrc']
            for model in order:
                g = sub[sub.model==model].sort_values('train_size')
                if g.empty: continue
                plt.errorbar(g.train_size,g.mean_nrmse,yerr=g.sem_nrmse,marker='o',capsize=3,label=model)
            plt.xscale('log'); plt.xlabel('train steps'); plt.ylabel('test NRMSE')
            plt.title(f'Lorenz-96 residual forecasting, K={K}, shots={shots}')
            plt.legend(fontsize=8); plt.tight_layout()
            plt.savefig(os.path.join(out,f'nrmse_K{K}_shots-{shots}.png'),dpi=180); plt.close()
            # gains vs local and shared
            for tbl,name,base in [(p_local,'gain_vs_local','local untied'),(p_shared,'gain_vs_shared','readout shared')]:
                subg = tbl[(tbl.K==K)&(tbl.shots==shots)]
                if subg.empty: continue
                plt.figure(figsize=(10,5))
                for model in ['readout_shared_sym_qrc','ham_cyclic_onebody_qrc','ham_cyclic_pairs_qrc','ham_cyclic_rich_context_qrc','global_random_rich_flat_qrc']:
                    g = subg[subg.model==model].sort_values('train_size')
                    if g.empty: continue
                    plt.plot(g.train_size,100*g.mean_relative_gain,marker='o',label=model)
                plt.axhline(0,color='black',linestyle='--',linewidth=1)
                plt.xscale('log'); plt.xlabel('train steps'); plt.ylabel(f'relative gain vs {base} (%)')
                plt.title(f'Paired gains, K={K}, shots={shots}')
                plt.legend(fontsize=8); plt.tight_layout()
                plt.savefig(os.path.join(out,f'{name}_K{K}_shots-{shots}.png'),dpi=180); plt.close()
    # equivariance errors
    eqs = eq.groupby(['K','feature_map']).equivariance_error.agg(['mean','std']).reset_index()
    for K in sorted(eqs.K.unique()):
        g = eqs[eqs.K==K].sort_values('mean')
        plt.figure(figsize=(10,5))
        plt.bar(g.feature_map,g['mean'],yerr=g['std'].fillna(0.0),capsize=3)
        plt.yscale('symlog',linthresh=1e-8); plt.ylabel('equivariance error')
        plt.title(f'Cyclic feature equivariance diagnostic, K={K}')
        plt.xticks(rotation=35,ha='right'); plt.tight_layout()
        plt.savefig(os.path.join(out,f'equivariance_K{K}.png'),dpi=180); plt.close()


def write_report(args, summary, p_local, p_shared, eq, out, runtime):
    lines=[]
    lines.append('# Robust Hamiltonian-level cyclic Sym-QRC on Lorenz-96\n\n')
    lines.append(f'Runtime: {runtime:.1f}s. K values: {args.K_values}. Seeds per K: {args.n_seeds}. Train sizes: {args.train_sizes}. Shots: {args.shots}. Target: residual forecasting with persistence skip.\n\n')
    lines.append('## Main message\n\n')
    lines.append('This run is designed to move beyond a proof of concept: multiple reservoir seeds, multiple training sizes, finite-shot perturbations, two system sizes, strong local/readout-sharing/data-pooling baselines, Hamiltonian observable ablations, random global baselines, paired statistics, and equivariance diagnostics.\n\n')
    lines.append('## Equivariance diagnostics\n\n')
    lines.append(eq.groupby(['K','feature_map']).equivariance_error.agg(['mean','std']).reset_index().round(8).to_markdown(index=False))
    lines.append('\n\n')
    lines.append('## Mean NRMSE summary\n\n')
    piv = summary.pivot_table(index=['K','shots','train_size'], columns='model', values='mean_nrmse')
    lines.append(piv.round(4).to_markdown())
    lines.append('\n\n')
    lines.append('## Paired gains vs local untied QRC\n\n')
    cols=['K','shots','train_size','model','mean_baseline','mean_model','mean_relative_gain','ci95_low','ci95_high','win_rate','p_wilcoxon','p_holm']
    lines.append(p_local[cols].round(4).to_markdown(index=False))
    lines.append('\n\n')
    lines.append('## Paired gains vs readout-shared/data-pooling QRC\n\n')
    lines.append(p_shared[cols].round(4).to_markdown(index=False))
    lines.append('\n\n')
    # Compact interpretation based on aggregate slices
    lines.append('## Interpretation template\n\n')
    lines.append('- Readout-shared local QRC is the strongest simple baseline and is equivalent to cyclic data pooling in this local-patch formulation.\n')
    lines.append('- Hamiltonian-level symmetry is validated by near-zero equivariance error for cyclic Hamiltonian feature maps and high error for the random global feature map.\n')
    lines.append('- The observable ablation is central: one-body < pairs < rich/context tells us whether Hamiltonian-level symmetry only works when the measurement layer exposes enough equivariant information.\n')
    lines.append('- The honest claim should be based on paired gains against both local untied and readout-shared/data-pooling baselines, not only against raw QRC.\n')
    lines.append('- `quantum_evals_per_step` is reported because local-patch baselines require K independent local circuit evaluations per time step, while the global Hamiltonian model produces all cyclic site features in one K-qubit circuit evaluation.\n')
    with open(os.path.join(out,'report.md'),'w') as f:
        f.write(''.join(lines))


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out_dir', default='experiments/final_reviewer_experiments/core_l96_smoke_results')
    ap.add_argument('--K_values', type=int, nargs='+', default=[6,8])
    ap.add_argument('--n_seeds', type=int, default=12)
    ap.add_argument('--seed_offset', type=int, default=0)
    ap.add_argument('--train_sizes', type=int, nargs='+', default=[25,50,100,200,400])
    ap.add_argument('--shots', type=int, nargs='+', default=[-1,64,256])
    ap.add_argument('--n_val', type=int, default=220)
    ap.add_argument('--n_test', type=int, default=420)
    ap.add_argument('--F', type=float, default=8.0)
    ap.add_argument('--dt', type=float, default=0.01)
    ap.add_argument('--sample_stride', type=int, default=5)
    ap.add_argument('--horizon', type=int, default=1)
    ap.add_argument('--burn_in', type=int, default=1500)
    ap.add_argument('--data_seed', type=int, default=123)
    ap.add_argument('--patch_offsets', type=int, nargs='+', default=[-2,-1,0,1,2])
    ap.add_argument('--local_qubits', type=int, default=4)
    ap.add_argument('--local_depth', type=int, default=2)
    ap.add_argument('--ham_depth', type=int, default=2)
    ap.add_argument('--batch_size', type=int, default=1200)
    ap.add_argument('--alpha_min_exp', type=float, default=-8)
    ap.add_argument('--alpha_max_exp', type=float, default=4)
    ap.add_argument('--n_alphas', type=int, default=12)
    ap.add_argument('--noise_seed_base', type=int, default=2026)
    ap.add_argument('--equiv_n', type=int, default=35)
    return ap.parse_args()


def main():
    args = parse_args(); os.makedirs(args.out_dir, exist_ok=True)
    t0=time.time()
    all_trials=[]; all_eq=[]
    for K in args.K_values:
        args.K = K
        X,Y,meta = prepare_data(args)
        for s in range(args.n_seeds):
            seed = args.seed_offset+s
            print(f'K={K} seed {s+1}/{args.n_seeds}', flush=True)
            tr,eq = run_seed(seed,X,Y,args)
            all_trials.append(tr); all_eq.append(eq)
    trials = pd.concat(all_trials,ignore_index=True)
    eq = pd.concat(all_eq,ignore_index=True)
    summary = aggregate(trials)
    p_local = paired(trials,'local_untied_qrc')
    p_shared = paired(trials,'readout_shared_sym_qrc')
    if len(p_local): p_local['p_holm'] = p_local.groupby(['K','shots','train_size']).p_wilcoxon.transform(holm_correct)
    if len(p_shared): p_shared['p_holm'] = p_shared.groupby(['K','shots','train_size']).p_wilcoxon.transform(holm_correct)
    runtime=time.time()-t0
    trials.to_csv(os.path.join(args.out_dir,'trials.csv'),index=False)
    summary.to_csv(os.path.join(args.out_dir,'summary.csv'),index=False)
    p_local.to_csv(os.path.join(args.out_dir,'paired_vs_local_untied.csv'),index=False)
    p_shared.to_csv(os.path.join(args.out_dir,'paired_vs_readout_shared.csv'),index=False)
    eq.to_csv(os.path.join(args.out_dir,'equivariance_errors.csv'),index=False)
    with open(os.path.join(args.out_dir,'config.json'),'w') as f:
        json.dump({**{k:v for k,v in vars(args).items() if k!='K'}, 'runtime_seconds': runtime}, f, indent=2)
    make_plots(summary,p_local,p_shared,eq,args.out_dir)
    write_report(args,summary,p_local,p_shared,eq,args.out_dir,runtime)
    pkg = os.path.join(os.path.dirname(args.out_dir),'l96_hamiltonian_symqrc_robust_fast_package.zip')
    with zipfile.ZipFile(pkg,'w',zipfile.ZIP_DEFLATED) as z:
        z.write(__file__,arcname='l96_hamiltonian_symqrc_robust_fast.py')
        for root,_,files in os.walk(args.out_dir):
            for fn in files:
                path=os.path.join(root,fn)
                z.write(path,arcname=os.path.relpath(path,os.path.dirname(args.out_dir)))
    print('Wrote',args.out_dir)
    print('Package',pkg)
    print(summary.pivot_table(index=['K','shots','train_size'],columns='model',values='mean_nrmse').round(4))
    print('\nPaired vs readout shared for main model')
    print(p_shared[p_shared.model=='ham_cyclic_rich_context_qrc'].round(4).to_string(index=False))

if __name__ == '__main__':
    main()
