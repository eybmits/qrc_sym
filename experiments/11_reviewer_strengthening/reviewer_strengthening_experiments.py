from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon


BASE_SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "06_l96_hamiltonian_robust_K6"
    / "results_K6_20seeds_final"
    / "l96_hamiltonian_symqrc_robust_fast.py"
)
SPEC = importlib.util.spec_from_file_location("symqrc_base", BASE_SCRIPT)
base = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules["symqrc_base"] = base
SPEC.loader.exec_module(base)


OBS_VARIANTS = ["onebody", "pairs", "mixed", "rich_no_context", "rich_context"]
NOISE_CONDITIONS = ["exact", "gaussian64", "gate_nominal"]
CONDITION_SEED_OFFSETS = {"exact": 0, "gaussian64": 64, "gate_nominal": 31415}


@dataclass(frozen=True)
class NoiseConfig:
    name: str
    shots: Optional[int]
    p1: float = 0.0
    p2: float = 0.0
    readout_p01: float = 0.0
    readout_p10: float = 0.0
    t1: float = 80_000.0
    t2: float = 60_000.0
    gate_time_1q: float = 40.0
    gate_time_2q: float = 280.0
    crosstalk: float = 0.0


NOISE_PRESETS: Dict[str, NoiseConfig] = {
    "exact": NoiseConfig(name="exact", shots=None),
    "gaussian64": NoiseConfig(name="gaussian64", shots=64),
    "gate_nominal": NoiseConfig(
        name="gate_nominal",
        shots=64,
        p1=7.5e-4,
        p2=7.5e-3,
        readout_p01=0.015,
        readout_p10=0.020,
        crosstalk=0.006,
    ),
}


class Args:
    pass


def make_base_args(
    K: int,
    train_sizes: Sequence[int],
    n_val: int,
    n_test: int,
    batch_size: int,
) -> Args:
    args = Args()
    args.K = int(K)
    args.K_values = [int(K)]
    args.train_sizes = [int(v) for v in train_sizes]
    args.n_val = int(n_val)
    args.n_test = int(n_test)
    args.F = 8.0
    args.dt = 0.01
    args.sample_stride = 5
    args.horizon = 1
    args.burn_in = 1500
    args.data_seed = 123
    args.patch_offsets = [-2, -1, 0, 1, 2]
    args.local_qubits = 4
    args.local_depth = 2
    args.ham_depth = 2
    args.batch_size = int(batch_size)
    args.alpha_min_exp = -8
    args.alpha_max_exp = 4
    args.n_alphas = 12
    args.noise_seed_base = 20260507
    args.equiv_n = 18
    args.shots = [-1, 64]
    return args


def profile_config(profile: str) -> Dict[str, object]:
    if profile == "smoke":
        return {
            "scaling": [(6, 1)],
            "hxo": [(6, 1)],
            "train_sizes": [50],
            "n_val": 16,
            "n_test": 24,
            "batch_size": 240,
            "noise_conditions": NOISE_CONDITIONS,
        }
    if profile == "pilot":
        return {
            "scaling": [(8, 4), (10, 3), (12, 2)],
            "hxo": [(6, 4)],
            "train_sizes": [100, 400],
            "n_val": 60,
            "n_test": 120,
            "batch_size": 240,
            "noise_conditions": NOISE_CONDITIONS,
        }
    if profile == "journal_scaling":
        return {
            "scaling": [(8, 10), (10, 10), (12, 4)],
            "hxo": [],
            "train_sizes": [100, 200, 400],
            "n_val": 220,
            "n_test": 420,
            "batch_size": 180,
            "noise_conditions": NOISE_CONDITIONS,
        }
    if profile == "journal_scaling_20seeds":
        return {
            "scaling": [(8, 20), (10, 20), (12, 20)],
            "hxo": [],
            "train_sizes": [100, 200, 400],
            "n_val": 220,
            "n_test": 420,
            "batch_size": 180,
            "noise_conditions": NOISE_CONDITIONS,
        }
    if profile == "full":
        return {
            "scaling": [(8, 20), (10, 20), (12, 8)],
            "hxo": [(6, 10)],
            "train_sizes": [100, 200, 400],
            "n_val": 220,
            "n_test": 420,
            "batch_size": 180,
            "noise_conditions": NOISE_CONDITIONS,
        }
    raise ValueError(f"Unknown profile: {profile}")


def safe_makedirs(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def feature_group_labels(qfm: object) -> List[str]:
    labels = ["bias"]
    labels.extend(obs.group for obs in qfm.site_obs[0])
    labels.extend(f"context_{i}" for i, _ in enumerate(qfm.ctx_groups))
    return labels


def local_group_labels(local_qfm: object) -> List[str]:
    labels = ["bias"]
    labels.extend(obs.group for obs in local_qfm.observables)
    return labels


def fixed_random_param_count(obj: object) -> int:
    total = 0
    for name in ["Wy", "Wz", "Wx", "by", "bz", "bx", "J", "hx", "hy", "hz", "J1", "J2"]:
        value = getattr(obj, name, None)
        if value is not None:
            total += int(np.asarray(value).size)
    return total


def variant_indices(labels: Sequence[str], variant: str, source: str) -> List[int]:
    idx = [0]
    for j, group in enumerate(labels[1:], start=1):
        ok = False
        if source == "local_readout":
            if variant == "onebody":
                ok = group == "one"
            else:
                ok = group in {"one", "pair"}
        elif variant == "onebody":
            ok = group.startswith("one_")
        elif variant == "pairs":
            ok = group.startswith("one_") or group.startswith("pair_")
        elif variant == "mixed":
            ok = group.startswith("one_") or group.startswith("pair_") or group.startswith("mixed_")
        elif variant == "rich_no_context":
            ok = not group.startswith("context_")
        elif variant == "rich_context":
            ok = True
        else:
            raise ValueError(variant)
        if ok:
            idx.append(j)
    return idx


def feature_pauli_weight(labels: Sequence[str]) -> np.ndarray:
    weights = np.ones(len(labels), dtype=float)
    weights[0] = 0.0
    for j, group in enumerate(labels[1:], start=1):
        if group.startswith("pair_") or group.startswith("mixed_"):
            weights[j] = 2.0
        elif group == "three":
            weights[j] = 3.0
        elif group.startswith("context_"):
            # The context features average one- and two-body orbit expectations.
            weights[j] = 1.5
        else:
            weights[j] = 1.0
    return weights


def apply_noise(
    F: np.ndarray,
    labels: Sequence[str],
    condition: str,
    rng: np.random.Generator,
    resource: Dict[str, float],
) -> np.ndarray:
    cfg = NOISE_PRESETS[condition]
    if cfg.name == "exact":
        return F.copy()
    if cfg.name == "gaussian64":
        return base.add_shot_noise(F, cfg.shots, rng)

    G = F.copy()
    arr = G[..., 1:]
    weights = feature_pauli_weight(labels)[1:]
    depth_factor = float(resource["depth_native_rzz"])
    rzz_factor = float(resource["twoq_native_rzz_count"])
    oneq_factor = float(resource["oneq_gate_count"])
    elapsed = depth_factor * cfg.gate_time_1q + rzz_factor * cfg.gate_time_2q / max(1.0, resource["K"])

    gate_shrink = np.exp(-(cfg.p1 * oneq_factor + cfg.p2 * rzz_factor) * weights / max(1.0, resource["K"]))
    dephase_shrink = np.exp(-elapsed * weights / cfg.t2)
    amplitude_shrink = np.exp(-elapsed * weights / (2.0 * cfg.t1))
    readout_bias = cfg.readout_p10 - cfg.readout_p01
    readout_shrink = np.power(1.0 - cfg.readout_p01 - cfg.readout_p10, weights)

    mean = arr * gate_shrink * dephase_shrink * amplitude_shrink * readout_shrink + readout_bias
    var = np.maximum(1e-9, 1.0 - np.clip(mean, -0.999999, 0.999999) ** 2) / float(cfg.shots or 64)
    noisy = mean + rng.normal(scale=np.sqrt(var), size=arr.shape)

    if noisy.ndim == 3 and cfg.crosstalk > 0.0:
        neighbor = 0.5 * (np.roll(noisy, 1, axis=1) + np.roll(noisy, -1, axis=1))
        noisy = (1.0 - cfg.crosstalk) * noisy + cfg.crosstalk * neighbor

    G[..., 1:] = np.clip(noisy, -1.0, 1.0)
    if not np.isfinite(G).all():
        raise FloatingPointError(f"Noise condition produced non-finite values: {condition}")
    return G


@dataclass(frozen=True)
class PauliSpec:
    name: str
    basis: str
    feature_group: str


def basis_from_terms(K: int, terms: Dict[int, str]) -> str:
    chars = ["I"] * K
    for q, p in terms.items():
        chars[q % K] = p
    return "".join(chars)


def spec_for_site(K: int, site: int, variant: str) -> List[PauliSpec]:
    specs: List[PauliSpec] = []

    def s(off: int) -> int:
        return (site + off) % K

    # These variants mirror the feature subsets selected from the rich-context
    # Hamiltonian map: onebody already contains the full local one-body orbit.
    one_offsets = [0, -1, 1, -2, 2]
    for off in one_offsets:
        for p in "ZXY":
            specs.append(PauliSpec(f"site{site}_{p}{off:+d}", basis_from_terms(K, {s(off): p}), f"one_{off:+d}_{p}"))

    if variant in {"pairs", "mixed", "rich_no_context", "rich_context"}:
        pair_offsets = [1, -1, 2, -2]
        for off in pair_offsets:
            for p in "ZXY":
                specs.append(
                    PauliSpec(
                        f"site{site}_{p}0{p}{off:+d}",
                        basis_from_terms(K, {s(0): p, s(off): p}),
                        f"pair_{p}_{off:+d}",
                    )
                )

    if variant in {"mixed", "rich_no_context", "rich_context"}:
        for off in [1, -1, 2, -2]:
            for p, q in [("Z", "X"), ("X", "Z"), ("Z", "Y"), ("Y", "Z")]:
                specs.append(
                    PauliSpec(
                        f"site{site}_{p}0{q}{off:+d}",
                        basis_from_terms(K, {s(0): p, s(off): q}),
                        f"mixed_{p}{q}_{off:+d}",
                    )
                )

    if variant in {"rich_no_context", "rich_context"}:
        three_blocks = [
            ((-1, 0, 1), [("Z", "Z", "Z"), ("X", "X", "X"), ("Y", "Y", "Y"), ("Z", "X", "Z")]),
            ((-2, -1, 0), [("Z", "Z", "Z"), ("Z", "Y", "Z")]),
            ((0, 1, 2), [("Z", "Z", "Z"), ("X", "Z", "X")]),
        ]
        for offsets, patterns in three_blocks:
            for pat in patterns:
                terms = {s(off): p for off, p in zip(offsets, pat)}
                specs.append(PauliSpec(f"site{site}_{''.join(pat)}", basis_from_terms(K, terms), "three"))
    return specs


def context_specs(K: int) -> List[PauliSpec]:
    specs: List[PauliSpec] = []
    for p in "ZXY":
        for q in range(K):
            specs.append(PauliSpec(f"ctx_mean_{p}{q}", basis_from_terms(K, {q: p}), f"ctx_{p}"))
    for r in [1, 2]:
        for p in "ZXY":
            for q in range(K):
                specs.append(
                    PauliSpec(
                        f"ctx_mean_{p}{q}{p}{(q + r) % K}",
                        basis_from_terms(K, {q: p, (q + r) % K: p}),
                        f"ctx_{p}{p}_r{r}",
                    )
                )
    return specs


def observable_specs(K: int, variant: str) -> List[PauliSpec]:
    specs: List[PauliSpec] = []
    for site in range(K):
        specs.extend(spec_for_site(K, site, variant))
    if variant == "rich_context":
        specs.extend(context_specs(K))
    seen = set()
    unique: List[PauliSpec] = []
    for spec in specs:
        key = (spec.basis, spec.name)
        if key not in seen:
            unique.append(spec)
            seen.add(key)
    return unique


def compatible_basis(a: str, b: str) -> bool:
    return all(x == "I" or y == "I" or x == y for x, y in zip(a, b))


def merge_basis(a: str, b: str) -> str:
    return "".join(y if x == "I" else x for x, y in zip(a, b))


def greedy_measurement_groups(specs: Sequence[PauliSpec]) -> List[Dict[str, object]]:
    groups: List[Dict[str, object]] = []
    for spec in sorted(specs, key=lambda s: (s.basis.count("I"), s.basis, s.name)):
        placed = False
        for group in groups:
            basis = str(group["basis"])
            if compatible_basis(basis, spec.basis):
                group["basis"] = merge_basis(basis, spec.basis)
                group["observables"].append(spec.name)
                placed = True
                break
        if not placed:
            groups.append({"basis": spec.basis, "observables": [spec.name]})
    return groups


def edge_coloring_depth(K: int, range_: int) -> int:
    step = math.gcd(K, range_)
    cycle_len = K // step
    if cycle_len <= 2:
        return 1
    return 2 if cycle_len % 2 == 0 else 3


def resource_estimate(K: int, variant: str = "rich_context", ham_depth: int = 2, shots_per_group: int = 1024) -> Dict[str, float]:
    specs = observable_specs(K, variant)
    groups = greedy_measurement_groups(specs)
    rzz_depth = edge_coloring_depth(K, 1) + edge_coloring_depth(K, 2)
    oneq_per_layer = 6 * K
    rzz_per_layer = 2 * K
    native_depth = ham_depth * (6 + rzz_depth)
    cnot_depth = ham_depth * (6 + 3 * rzz_depth)
    return {
        "K": int(K),
        "observable_variant": variant,
        "feature_dim": int(1 + len(spec_for_site(K, 0, variant)) + (9 if variant == "rich_context" else 0)),
        "observable_count_total": int(len(specs)),
        "measurement_groups": int(len(groups)),
        "shots_per_group": int(shots_per_group),
        "depth_native_rzz": int(native_depth),
        "depth_cnot_decomposed": int(cnot_depth),
        "oneq_gate_count": int(ham_depth * oneq_per_layer),
        "twoq_native_rzz_count": int(ham_depth * rzz_per_layer),
        "cnot_count_decomposed": int(2 * ham_depth * rzz_per_layer),
        "readout_count": int(K * len(groups)),
    }


def write_resource_outputs(out_dir: Path, K_values: Sequence[int]) -> pd.DataFrame:
    safe_makedirs(out_dir)
    group_payload: Dict[str, object] = {}
    rows = []
    for K in K_values:
        for variant in OBS_VARIANTS:
            specs = observable_specs(K, variant)
            groups = greedy_measurement_groups(specs)
            key = f"K{K}_{variant}"
            group_payload[key] = groups
            rows.append(resource_estimate(K, variant))
    with open(out_dir / "measurement_groups.json", "w") as f:
        json.dump(group_payload, f, indent=2)
    resources = pd.DataFrame(rows)
    resources.to_csv(out_dir / "resource_estimates.csv", index=False)
    with open(out_dir / "resource_report.md", "w") as f:
        f.write("# Measurement grouping and circuit resources\n\n")
        f.write("Pauli strings are grouped greedily into tensor-product measurement bases. ")
        f.write("Depth is reported both in native RZZ layers and after a simple CNOT-RZ-CNOT decomposition.\n\n")
        f.write(resources.to_markdown(index=False))
        f.write("\n")
    return resources


def fit_shared_prediction(F: np.ndarray, X: np.ndarray, Y: np.ndarray, tr: np.ndarray, val: np.ndarray, test: np.ndarray, alphas: np.ndarray):
    alpha, w = base.select_shared(F, Y - X, tr, val, alphas)
    pred_res = (F[test].reshape(-1, F.shape[-1]) @ w).reshape(len(test), Y.shape[1])
    return X[test] + pred_res, alpha


def fit_untied_prediction(F: np.ndarray, X: np.ndarray, Y: np.ndarray, tr: np.ndarray, val: np.ndarray, test: np.ndarray, alphas: np.ndarray):
    alpha, W = base.select_untied(F, Y - X, tr, val, alphas)
    pred_res = np.empty_like(Y[test])
    for i in range(Y.shape[1]):
        pred_res[:, i] = F[test, i, :] @ W[i]
    return X[test] + pred_res, alpha


def linear_cka(F: np.ndarray, Y: np.ndarray) -> float:
    Xc = F - F.mean(axis=0, keepdims=True)
    Yc = Y - Y.mean(axis=0, keepdims=True)
    num = np.linalg.norm(Xc.T @ Yc, ord="fro") ** 2
    den = np.linalg.norm(Xc.T @ Xc, ord="fro") * np.linalg.norm(Yc.T @ Yc, ord="fro")
    return float(num / den) if den > 0 else 0.0


def feature_rank(F: np.ndarray) -> int:
    X = F - F.mean(axis=0, keepdims=True)
    return int(np.linalg.matrix_rank(X, tol=1e-8))


def paired_table(df: pd.DataFrame, baseline: str, group_cols: Sequence[str], boot: int = 1000) -> pd.DataFrame:
    rng = np.random.default_rng(12345)
    rows = []
    for keys, group in df.groupby(list(group_cols)):
        b = group[group.model == baseline].set_index("seed").nrmse
        if b.empty:
            continue
        for model in sorted(group.model.unique()):
            if model == baseline:
                continue
            m = group[group.model == model].set_index("seed").nrmse
            seeds = sorted(set(b.index) & set(m.index))
            if not seeds:
                continue
            bv = b.loc[seeds].to_numpy()
            mv = m.loc[seeds].to_numpy()
            rel = (bv - mv) / np.maximum(np.abs(bv), 1e-12)
            if len(seeds) > 1:
                samples = [rel[rng.integers(0, len(rel), len(rel))].mean() for _ in range(boot)]
                lo, hi = np.percentile(samples, [2.5, 97.5])
                try:
                    pval = float(wilcoxon(bv, mv, zero_method="wilcox", alternative="two-sided").pvalue)
                except Exception:
                    pval = np.nan
            else:
                lo = hi = float(rel.mean())
                pval = np.nan
            row = {col: val for col, val in zip(group_cols, keys if isinstance(keys, tuple) else (keys,))}
            row.update(
                {
                    "baseline": baseline,
                    "model": model,
                    "mean_baseline": float(bv.mean()),
                    "mean_model": float(mv.mean()),
                    "mean_relative_gain": float(rel.mean()),
                    "ci95_low": float(lo),
                    "ci95_high": float(hi),
                    "win_rate": float(np.mean(mv < bv)),
                    "n_pairs": int(len(seeds)),
                    "p_wilcoxon": pval,
                }
            )
            rows.append(row)
    out = pd.DataFrame(rows)
    if len(out) and "p_wilcoxon" in out:
        out["p_holm"] = out.groupby(list(group_cols))["p_wilcoxon"].transform(base.holm_correct)
    return out


def aggregate_trials(df: pd.DataFrame, group_cols: Sequence[str]) -> pd.DataFrame:
    rows = []
    for keys, group in df.groupby(list(group_cols) + ["model"]):
        vals = group.nrmse.to_numpy()
        key_tuple = keys if isinstance(keys, tuple) else (keys,)
        row = {col: val for col, val in zip(list(group_cols) + ["model"], key_tuple)}
        row.update(
            {
                "mean_nrmse": float(vals.mean()),
                "std_nrmse": float(vals.std(ddof=1)) if len(vals) > 1 else 0.0,
                "n": int(len(vals)),
                "mean_feature_dim": float(group.feature_dim.mean()),
                "mean_readout_params": float(group.readout_params.mean()),
                "mean_fixed_random_params": float(group.fixed_random_params.mean()),
            }
        )
        rows.append(row)
    return pd.DataFrame(rows)


def run_scaling_experiments(out_dir: Path, cfg: Dict[str, object]) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    safe_makedirs(out_dir)
    rows = []
    resources_by_K = {K: resource_estimate(K, "rich_context") for K, _ in cfg["scaling"]}  # type: ignore[index]
    for K, n_seeds in cfg["scaling"]:  # type: ignore[index]
        args = make_base_args(K, cfg["train_sizes"], cfg["n_val"], cfg["n_test"], cfg["batch_size"])  # type: ignore[arg-type]
        X, Y, _ = base.prepare_data(args)
        max_train = max(args.train_sizes)
        val = np.arange(max_train, max_train + args.n_val)
        test = np.arange(max_train + args.n_val, max_train + args.n_val + args.n_test)
        alphas = np.logspace(args.alpha_min_exp, args.alpha_max_exp, args.n_alphas)
        patches = base.make_local_patches(X, args.patch_offsets)
        resource = resources_by_K[K]

        for seed in range(n_seeds):
            print(f"[scaling] K={K} seed {seed + 1}/{n_seeds}", flush=True)
            local_qfm = base.LocalPatchQFM(patches.shape[-1], args.local_qubits, args.local_depth, seed=seed)
            F_local_exact = local_qfm.transform(patches.reshape(-1, patches.shape[-1])).reshape(len(X), K, -1)
            local_labels = local_group_labels(local_qfm)
            local_fixed_params = fixed_random_param_count(local_qfm)

            ham_qfm = base.CyclicHamiltonianQFM(K, args.patch_offsets, args.ham_depth, seed=seed + 3000, mode="cyclic", obs_set="rich_context")
            F_ham_exact = ham_qfm.transform_site(X, batch_size=args.batch_size)
            ham_labels = feature_group_labels(ham_qfm)
            ham_fixed_params = fixed_random_param_count(ham_qfm)

            for condition in cfg["noise_conditions"]:  # type: ignore[index]
                rng = np.random.default_rng(args.noise_seed_base + 100_000 * seed + 1_000 * K + CONDITION_SEED_OFFSETS[condition])
                F_local = apply_noise(F_local_exact, local_labels, condition, rng, resource)
                F_ham = apply_noise(F_ham_exact, ham_labels, condition, rng, resource)
                for train_size in args.train_sizes:
                    tr = np.arange(train_size)
                    model_inputs = [
                        ("local_untied_qrc", F_local, "untied", local_fixed_params, F_local.shape[-1] * K),
                        ("readout_shared_sym_qrc", F_local, "shared", local_fixed_params, F_local.shape[-1]),
                        ("ham_cyclic_rich_context_qrc", F_ham, "shared", ham_fixed_params, F_ham.shape[-1]),
                    ]
                    for model, F, mode, fixed_params, readout_params in model_inputs:
                        if mode == "untied":
                            pred, alpha = fit_untied_prediction(F, X, Y, tr, val, test, alphas)
                        else:
                            pred, alpha = fit_shared_prediction(F, X, Y, tr, val, test, alphas)
                        rows.append(
                            {
                                "K": K,
                                "seed": seed,
                                "train_size": train_size,
                                "noise_condition": condition,
                                "model": model,
                                "nrmse": base.nrmse(pred, Y[test]),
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
    summary = aggregate_trials(trials, ["K", "noise_condition", "train_size"])
    paired_shared = paired_table(trials, "readout_shared_sym_qrc", ["K", "noise_condition", "train_size"])
    paired_local = paired_table(trials, "local_untied_qrc", ["K", "noise_condition", "train_size"])
    trials.to_csv(out_dir / "scaling_trials.csv", index=False)
    summary.to_csv(out_dir / "scaling_summary.csv", index=False)
    paired_shared.to_csv(out_dir / "scaling_paired_vs_shared.csv", index=False)
    paired_local.to_csv(out_dir / "scaling_paired_vs_local_untied.csv", index=False)

    noise_trials = trials[trials["noise_condition"].isin(["exact", "gaussian64", "gate_nominal"])].copy()
    noise_paired = paired_shared[paired_shared["model"] == "ham_cyclic_rich_context_qrc"].copy()
    noise_trials.to_csv(out_dir / "noise_trials.csv", index=False)
    noise_paired.to_csv(out_dir / "noise_paired_vs_shared.csv", index=False)
    plot_noise_sensitivity(noise_paired, out_dir / "noise_sensitivity.png")
    return trials, paired_shared, paired_local


def run_hxo_experiments(out_dir: Path, cfg: Dict[str, object]) -> Tuple[pd.DataFrame, pd.DataFrame]:
    safe_makedirs(out_dir)
    rows = []
    diagnostics = []
    for K, n_seeds in cfg["hxo"]:  # type: ignore[index]
        args = make_base_args(K, cfg["train_sizes"], cfg["n_val"], cfg["n_test"], cfg["batch_size"])  # type: ignore[arg-type]
        X, Y, _ = base.prepare_data(args)
        max_train = max(args.train_sizes)
        val = np.arange(max_train, max_train + args.n_val)
        test = np.arange(max_train + args.n_val, max_train + args.n_val + args.n_test)
        alphas = np.logspace(args.alpha_min_exp, args.alpha_max_exp, args.n_alphas)
        patches = base.make_local_patches(X, args.patch_offsets)
        yres = Y - X
        for seed in range(n_seeds):
            print(f"[hxo] K={K} seed {seed + 1}/{n_seeds}", flush=True)
            local_qfm = base.LocalPatchQFM(patches.shape[-1], args.local_qubits, args.local_depth, seed=seed)
            F_local_full = local_qfm.transform(patches.reshape(-1, patches.shape[-1])).reshape(len(X), K, -1)
            local_labels = local_group_labels(local_qfm)
            local_fixed_params = fixed_random_param_count(local_qfm)
            qfms = {
                "cyclic_ham": base.CyclicHamiltonianQFM(K, args.patch_offsets, args.ham_depth, seed=seed + 3000, mode="cyclic", obs_set="rich_context"),
                "random_global": base.CyclicHamiltonianQFM(K, args.patch_offsets, args.ham_depth, seed=seed + 4000, mode="random", obs_set="rich_context"),
            }
            full_features = {"local_readout": (F_local_full, local_labels)}
            for h_name, qfm in qfms.items():
                full_features[h_name] = (qfm.transform_site(X, batch_size=args.batch_size), feature_group_labels(qfm))
            fixed_by_hamiltonian = {
                "local_readout": local_fixed_params,
                "cyclic_ham": fixed_random_param_count(qfms["cyclic_ham"]),
                "random_global": fixed_random_param_count(qfms["random_global"]),
            }

            equiv_errors = {
                "local_readout": base.feature_equivariance_error_local(local_qfm, X, args.patch_offsets, args.equiv_n),
                "cyclic_ham": base.feature_equivariance_error_global(qfms["cyclic_ham"], X, args.equiv_n),
                "random_global": base.feature_equivariance_error_global(qfms["random_global"], X, args.equiv_n),
            }
            for h_name, (F_full, labels) in full_features.items():
                for variant in OBS_VARIANTS:
                    idx = variant_indices(labels, variant, h_name)
                    F = F_full[:, :, idx]
                    effective_variant = variant
                    if h_name == "local_readout" and variant not in {"onebody", "pairs"}:
                        effective_variant = "pairs"
                    for train_size in args.train_sizes:
                        tr = np.arange(train_size)
                        pred, alpha = fit_shared_prediction(F, X, Y, tr, val, test, alphas)
                        rows.append(
                            {
                                "K": K,
                                "seed": seed,
                                "train_size": train_size,
                                "noise_condition": "exact",
                                "model": f"{h_name}_{variant}",
                                "hamiltonian_level": h_name,
                                "observable_variant": variant,
                                "effective_observable_variant": effective_variant,
                                "nrmse": base.nrmse(pred, Y[test]),
                                "alpha": alpha,
                                "feature_dim": F.shape[-1],
                                "readout_params": F.shape[-1],
                                "fixed_random_params": fixed_by_hamiltonian[h_name],
                                "measurement_groups": resource_estimate(K, variant)["measurement_groups"] if h_name != "local_readout" else 0,
                                "depth_native_rzz": resource_estimate(K, variant)["depth_native_rzz"] if h_name != "local_readout" else 0,
                                "depth_cnot_decomposed": resource_estimate(K, variant)["depth_cnot_decomposed"] if h_name != "local_readout" else 0,
                            }
                        )
                    F_train = F[: max_train].reshape(-1, F.shape[-1])
                    Y_train = yres[: max_train].reshape(-1, 1)
                    diagnostics.append(
                        {
                            "K": K,
                            "seed": seed,
                            "hamiltonian_level": h_name,
                            "observable_variant": variant,
                            "effective_observable_variant": effective_variant,
                            "feature_dim": F.shape[-1],
                            "feature_rank": feature_rank(F_train),
                            "target_alignment_cka": linear_cka(F_train, Y_train),
                            "equivariance_error": equiv_errors[h_name],
                        }
                    )
    trials = pd.DataFrame(rows)
    diag = pd.DataFrame(diagnostics)
    paired = paired_table(trials, "local_readout_pairs", ["K", "noise_condition", "train_size"])
    trials.to_csv(out_dir / "hxo_trials.csv", index=False)
    diag.to_csv(out_dir / "hxo_diagnostics.csv", index=False)
    paired.to_csv(out_dir / "hxo_paired_vs_local_readout_pairs.csv", index=False)
    return trials, diag


def plot_noise_sensitivity(noise_paired: pd.DataFrame, path: Path) -> None:
    if noise_paired.empty:
        return
    plt.figure(figsize=(8, 5))
    for condition, group in noise_paired.groupby("noise_condition"):
        g = group.sort_values(["K", "train_size"])
        label = condition
        x = np.arange(len(g))
        plt.plot(x, 100.0 * g["mean_relative_gain"], marker="o", label=label)
    plt.axhline(0.0, color="black", linestyle="--", linewidth=1)
    plt.ylabel("gain vs readout-shared (%)")
    plt.xlabel("K/train-size settings")
    plt.legend()
    plt.tight_layout()
    plt.savefig(path, dpi=180)
    plt.close()


def run_unit_checks(out_dir: Path) -> None:
    resources = pd.read_csv(out_dir / "resource_estimates.csv")
    if not set([6, 8, 10, 12]).issubset(set(resources["K"].unique())):
        raise AssertionError("resource report must include K=6,8,10,12")
    with open(out_dir / "measurement_groups.json") as f:
        groups = json.load(f)
    for key, group_list in groups.items():
        for group in group_list:
            basis = group["basis"]
            for char in basis:
                if char not in "IXYZ":
                    raise AssertionError(f"invalid basis char in {key}: {basis}")

    scaling_path = out_dir / "scaling_trials.csv"
    if scaling_path.exists():
        trials = pd.read_csv(scaling_path)
        if len(trials) and not np.isfinite(trials["nrmse"]).all():
            raise AssertionError("scaling trials contain non-finite NRMSE")

    exact_check_labels = ["bias", "one_+0_Z", "pair_Z_+1", "mixed_ZX_+1", "three", "context_0"]
    dummy = np.ones((2, 3, len(exact_check_labels))) * 0.25
    dummy[:, :, 0] = 1.0
    noisy = apply_noise(dummy, exact_check_labels, "gate_nominal", np.random.default_rng(1), resource_estimate(6))
    if not np.isfinite(noisy).all() or noisy.min() < -1.0 or noisy.max() > 1.0:
        raise AssertionError("gate noise must remain finite and clipped to [-1,1]")


def write_report(out_dir: Path, profile: str, runtime: float) -> None:
    lines = ["# Reviewer-strengthening SymQRC experiments\n\n"]
    lines.append(f"Profile: `{profile}`. Runtime: {runtime:.1f} seconds.\n\n")
    lines.append("## Verdict tables\n\n")
    aggregate_path = out_dir / "journal_scaling_hamrich_aggregate.csv"
    if aggregate_path.exists():
        lines.append("### Aggregated HamRich scaling verdict\n\n")
        lines.append(
            "Mean relative gain of `ham_cyclic_rich_context_qrc` over "
            "`readout_shared_sym_qrc`, aggregated over train sizes.\n\n"
        )
        agg = pd.read_csv(aggregate_path)
        lines.append(agg.round(5).to_markdown(index=False))
        lines.append("\n\n")

    for title, filename in [
        ("Scaling paired gains vs readout-shared", "scaling_paired_vs_shared.csv"),
        ("Scaling paired gains vs local-untied", "scaling_paired_vs_local_untied.csv"),
        ("Noise paired gains vs readout-shared", "noise_paired_vs_shared.csv"),
    ]:
        path = out_dir / filename
        lines.append(f"### {title}\n\n")
        if path.exists():
            df = pd.read_csv(path)
            if len(df) > 20:
                df = df.head(20)
                lines.append("_Showing first 20 rows; see CSV for full table._\n\n")
            lines.append(df.round(5).to_markdown(index=False))
            lines.append("\n\n")
        else:
            lines.append(f"Missing `{filename}`.\n\n")

    if (out_dir / "hxo_diagnostics.csv").exists():
        lines.append("### Hamiltonian x Observable diagnostics\n\n")
        df = pd.read_csv(out_dir / "hxo_diagnostics.csv")
        if len(df) > 20:
            df = df.head(20)
            lines.append("_Showing first 20 rows; see CSV for full table._\n\n")
        lines.append(df.round(5).to_markdown(index=False))
        lines.append("\n\n")

    lines.append("## Separate summary CSVs\n\n")
    lines.append("- `journal_scaling_hamrich_summary.csv`: per-setting HamRich gains for the journal scaling run.\n")
    lines.append("- `journal_scaling_hamrich_aggregate.csv`: aggregated HamRich scaling verdict by K and noise condition.\n")
    lines.append("- `cross_dataset_evidence_classification.csv`: statistically strong vs directional vs negative-control dataset evidence.\n\n")

    lines.append("## Figure list\n\n")
    lines.append("- `noise_sensitivity.png`: gate-level effective noise vs Gaussian and exact settings.\n\n")
    lines.append("## Claim boundary\n\n")
    lines.append(
        "The supported manuscript claim is a Hamiltonian-level equivariant "
        "quantum feature-map mechanism with explicit measurement resources. "
        "This package does not make a hardware-independent quantum-advantage claim.\n\n"
    )
    lines.append("## Paper insertion points\n\n")
    lines.append("- `txt/5_Experimental-Setup.tex`: add the gate-level effective noise model and measurement grouping after the finite-shot paragraph.\n")
    lines.append("- `txt/6_Evaluation.tex`: add the scaling/resource/noise tables after the current scaling and shot-budget subsections.\n")
    lines.append("- `txt/7_Discussion.tex`: use the Hamiltonian-level quantum feature-map mechanism wording already patched in this release.\n\n")
    lines.append("## Acceptance notes\n\n")
    if profile == "journal_scaling":
        lines.append("- Journal scaling profile uses K=8 with 10 seeds, K=10 with 10 seeds, and K=12 with 4 seeds as a larger-K directional diagnostic.\n")
    elif profile == "journal_scaling_20seeds":
        lines.append("- Journal scaling 20-seed profile uses K=8, K=10, and K=12 with 20 paired seeds each.\n")
    else:
        lines.append("- Full profile targets K=8/K=10 with 20 seeds and K=12 with 8 seeds.\n")
    lines.append("- Fixed random parameters are reported separately from trainable readout parameters.\n")
    with open(out_dir / "README_reviewer_strengthening.md", "w") as f:
        f.write("".join(lines))


def write_summary_csvs(out_dir: Path) -> None:
    scaling_path = out_dir / "scaling_paired_vs_shared.csv"
    if scaling_path.exists():
        scaling = pd.read_csv(scaling_path)
        ham = scaling[scaling["model"] == "ham_cyclic_rich_context_qrc"].copy()
        if len(ham):
            ham["scaling_status"] = np.where(
                ham["n_pairs"] >= 10,
                "robust_scaling",
                np.where(ham["K"] >= 12, "larger_K_directional_diagnostic", "main_or_auxiliary"),
            )
            ham[
                [
                    "scaling_status",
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
            ].to_csv(out_dir / "journal_scaling_hamrich_summary.csv", index=False)

            agg = (
                ham.groupby(["scaling_status", "K", "noise_condition"])
                .agg(
                    n_settings=("train_size", "count"),
                    n_pairs=("n_pairs", "max"),
                    mean_gain_vs_shared=("mean_relative_gain", "mean"),
                    min_gain_vs_shared=("mean_relative_gain", "min"),
                    max_gain_vs_shared=("mean_relative_gain", "max"),
                    mean_win_rate=("win_rate", "mean"),
                    settings_ci_positive=("ci95_low", lambda x: int(np.sum(np.asarray(x) > 0))),
                )
                .reset_index()
            )
            agg.to_csv(out_dir / "journal_scaling_hamrich_aggregate.csv", index=False)

    cross_path = (
        Path(__file__).resolve().parents[1]
        / "09_broad_cross_dataset"
        / "broad_symqrc_validation"
        / "final_cross_dataset_summary"
        / "cross_dataset_verdict.csv"
    )
    if cross_path.exists():
        cross = pd.read_csv(cross_path)

        def classify(row: pd.Series) -> str:
            settings = max(1, int(row["settings"]))
            ci_frac = float(row["settings_ci_positive"]) / settings
            if bool(row["all_settings_positive"]) and int(row["seeds"]) >= 10 and ci_frac >= 0.8:
                return "statistically_strong"
            if float(row["mean_gain_vs_shared"]) > 0 and int(row["positive_settings"]) >= max(1, settings // 2):
                return "directional_positive"
            return "negative_or_no_systematic_gain"

        cross["evidence_class"] = cross.apply(classify, axis=1)
        cross[
            [
                "evidence_class",
                "dataset_label",
                "seeds",
                "settings",
                "mean_gain_vs_shared",
                "min_gain_vs_shared",
                "max_gain_vs_shared",
                "positive_settings",
                "settings_ci_positive",
                "mean_win_rate",
                "mean_baseline_nrmse",
                "mean_model_nrmse",
            ]
        ].to_csv(out_dir / "cross_dataset_evidence_classification.csv", index=False)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", choices=["smoke", "pilot", "journal_scaling", "journal_scaling_20seeds", "full"], default="full")
    parser.add_argument("--out_dir", default=str(Path(__file__).resolve().parent / "results"))
    parser.add_argument("--skip_scaling", action="store_true")
    parser.add_argument("--skip_hxo", action="store_true")
    parser.add_argument("--check_only", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_dir = Path(args.out_dir)
    safe_makedirs(out_dir)
    t0 = time.time()

    if args.check_only:
        run_unit_checks(out_dir)
        print(f"Checks passed for {out_dir}")
        return

    cfg = profile_config(args.profile)
    write_resource_outputs(out_dir, [6, 8, 10, 12])
    if not args.skip_scaling:
        run_scaling_experiments(out_dir, cfg)
    if not args.skip_hxo:
        run_hxo_experiments(out_dir, cfg)
    run_unit_checks(out_dir)
    write_summary_csvs(out_dir)
    write_report(out_dir, args.profile, time.time() - t0)
    print(f"Wrote reviewer-strengthening results to {out_dir}")


if __name__ == "__main__":
    main()
