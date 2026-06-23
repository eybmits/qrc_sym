from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

import numpy as np
import pandas as pd

import datasets as cross
import ehor_factorial_features as ehor
import qrc_experiment_utils as rev
import statistics_utils as stats


ALIGNED_MODEL = "O-aligned-61"
SCRAMBLED_MODEL = "O-scrambled-61"
SCRAMBLED_MEAN_MODEL = "O-scrambled-61-mean"
RANDOM_MODEL = "O-random-61"

DEFAULT_DATASETS = list(cross.PAPER_DIGITAL_DATASETS)
REPRESENTATIVE_DATASETS = list(cross.PAPER_DIGITAL_DATASETS)
FEATURE_BUDGETS = [4, 8, 16, 32, 61]
FEATURE_DIM = 61


def _is_cyclic_shift(perm: np.ndarray) -> bool:
    k = len(perm)
    delta = (perm - np.arange(k)) % k
    return bool(np.all(delta == delta[0]))


def _sample_derangement(rng: np.random.Generator, k: int) -> np.ndarray:
    for _ in range(10000):
        perm = rng.permutation(k)
        if np.all(perm != np.arange(k)) and not _is_cyclic_shift(perm):
            return perm.astype(int)
    raise RuntimeError(f"could not sample non-cyclic derangement for K={k}")


def make_scramble_plans(
    *,
    k: int,
    feature_dim: int,
    n_scrambles: int,
    seed: int,
) -> Dict[int, np.ndarray]:
    rng = np.random.default_rng(seed)
    plans: Dict[int, np.ndarray] = {}
    identity = np.arange(k, dtype=int)
    for scramble_id in range(int(n_scrambles)):
        plan = np.empty((feature_dim, k), dtype=int)
        plan[0] = identity
        for d in range(1, feature_dim):
            plan[d] = _sample_derangement(rng, k)
        plans[int(scramble_id)] = plan
    return plans


def apply_observable_scramble(features: np.ndarray, plan: np.ndarray) -> np.ndarray:
    out = features.copy()
    for d in range(1, features.shape[-1]):
        out[:, :, d] = features[:, plan[d], d]
    return out


class RandomObservableEHQFM(ehor.DecoupledEHQFM):
    """Same reservoir parameters as HAMRICH, but non-orbit channel assignment.

    The channel budget is category matched to the aligned 61-dimensional map:
    bias + 15 one-body + 12 same-Pauli pairs + 16 mixed pairs + 8 three-body
    local probes + 9 context-like averages.  Each site receives a deterministic
    but independently shuffled local channel order, so feature channel d is not
    a cyclic orbit across sites.  Context channels average random local strings
    of the same Pauli weight categories instead of aligned orbit templates.
    """

    def __init__(
        self,
        K: int,
        offsets: Sequence[int],
        *,
        depth: int = 2,
        seed: int = 0,
        observable_seed: int = 0,
    ):
        self.observable_seed = int(observable_seed)
        self.random_observable_specs: List[Dict[str, object]] = []
        super().__init__(
            K,
            offsets,
            depth=depth,
            seed=seed,
            encoding_tied=True,
            hamiltonian_tied=True,
            observable_orbits=True,
        )

    def _one_terms(self, site: int) -> List[Tuple[str, Dict[int, str], str]]:
        terms = []
        for off in [0, -1, 1, -2, 2]:
            for p in "ZXY":
                terms.append((f"{p}{off:+d}_site{site}", {self.s(site, off): p}, f"random_one_{off:+d}_{p}"))
        return terms

    def _pair_terms(self, site: int) -> List[Tuple[str, Dict[int, str], str]]:
        terms = []
        for off in [1, -1, 2, -2]:
            for p in "ZXY":
                terms.append(
                    (
                        f"{p}0{p}{off:+d}_site{site}",
                        {self.s(site, 0): p, self.s(site, off): p},
                        f"random_pair_{p}_{off:+d}",
                    )
                )
        return terms

    def _mixed_terms(self, site: int) -> List[Tuple[str, Dict[int, str], str]]:
        terms = []
        for off in [1, -1, 2, -2]:
            for p, q in [("Z", "X"), ("X", "Z"), ("Z", "Y"), ("Y", "Z")]:
                terms.append(
                    (
                        f"{p}0{q}{off:+d}_site{site}",
                        {self.s(site, 0): p, self.s(site, off): q},
                        f"random_mixed_{p}{q}_{off:+d}",
                    )
                )
        return terms

    def _three_terms(self, site: int) -> List[Tuple[str, Dict[int, str], str]]:
        terms = []
        three_blocks = [
            ((-1, 0, 1), [("Z", "Z", "Z"), ("X", "X", "X"), ("Y", "Y", "Y"), ("Z", "X", "Z")]),
            ((-2, -1, 0), [("Z", "Z", "Z"), ("Z", "Y", "Z")]),
            ((0, 1, 2), [("Z", "Z", "Z"), ("X", "Z", "X")]),
        ]
        for offs, patterns in three_blocks:
            qs = [self.s(site, off) for off in offs]
            for pat in patterns:
                terms.append(
                    (
                        "".join(f"{p}{off:+d}" for p, off in zip(pat, offs)) + f"_site{site}",
                        {qs[0]: pat[0], qs[1]: pat[1], qs[2]: pat[2]},
                        "random_three",
                    )
                )
        return terms

    def _make_site_obs(self, i: int):
        rng = np.random.default_rng(self.observable_seed + 7919 * int(i) + 17 * self.K)
        obs = []
        for category, terms in [
            ("one", self._one_terms(i)),
            ("pair", self._pair_terms(i)),
            ("mixed", self._mixed_terms(i)),
            ("three", self._three_terms(i)),
        ]:
            order = rng.permutation(len(terms))
            for pos, idx in enumerate(order):
                name, paulis, group = terms[int(idx)]
                obs_name = f"rand_{category}_{pos:02d}_{name}"
                obs.append(self.ops.obs(obs_name, paulis, group))
                self.random_observable_specs.append(
                    {
                        "kind": "site",
                        "site": int(i),
                        "category": category,
                        "channel_position": int(len(obs)),
                        "name": obs_name,
                        "paulis": {str(k): v for k, v in sorted(paulis.items())},
                    }
                )
        return obs

    def _make_context_groups(self) -> List[List[object]]:
        rng = np.random.default_rng(self.observable_seed + 104729 + 31 * self.K)
        groups = []
        one_offsets = [0, -1, 1, -2, 2]
        pair_offsets = [1, -1, 2, -2]
        for c in range(3):
            group = []
            for q in range(self.K):
                off = int(rng.choice(one_offsets))
                p = str(rng.choice(list("ZXY")))
                paulis = {self.s(q, off): p}
                name = f"rand_ctx_one{c}_q{q}_{p}{off:+d}"
                group.append(self.ops.obs(name, paulis, f"random_ctx_one_{c}"))
                self.random_observable_specs.append(
                    {
                        "kind": "context",
                        "context": int(c),
                        "category": "one",
                        "source_site": int(q),
                        "name": name,
                        "paulis": {str(k): v for k, v in sorted(paulis.items())},
                    }
                )
            groups.append(group)
        for c in range(6):
            group = []
            for q in range(self.K):
                off = int(rng.choice(pair_offsets))
                p = str(rng.choice(list("ZXY")))
                paulis = {self.s(q, 0): p, self.s(q, off): p}
                name = f"rand_ctx_pair{c}_q{q}_{p}{off:+d}"
                group.append(self.ops.obs(name, paulis, f"random_ctx_pair_{c}"))
                self.random_observable_specs.append(
                    {
                        "kind": "context",
                        "context": int(c + 3),
                        "category": "pair",
                        "source_site": int(q),
                        "name": name,
                        "paulis": {str(k): v for k, v in sorted(paulis.items())},
                    }
                )
            groups.append(group)
        return groups

    def _make_observables(self):
        site_obs = [self._make_site_obs(i) for i in range(self.K)]
        ctx_groups = self._make_context_groups()
        return site_obs, ctx_groups


def fit_shared(
    features: np.ndarray,
    X: np.ndarray,
    Y: np.ndarray,
    train_index: np.ndarray,
    val_index: np.ndarray,
    test_index: np.ndarray,
    alphas: np.ndarray,
) -> tuple[float, float]:
    pred, alpha = rev.fit_shared_prediction(features, X, Y, train_index, val_index, test_index, alphas)
    return float(rev.base.nrmse(pred, Y[test_index])), float(alpha)


def feature_indices(m: int) -> np.ndarray:
    m = int(m)
    if m < 2 or m > FEATURE_DIM:
        raise ValueError(f"unsupported feature budget: {m}")
    return np.arange(m, dtype=int)


def select_features(features: np.ndarray, m: int) -> np.ndarray:
    return features[:, :, feature_indices(m)]


def equivariance_error_from_features(F0: np.ndarray, Fs: np.ndarray, *, m: int = FEATURE_DIM, shift: int = 1) -> float:
    idx = feature_indices(m)
    A = F0[:, :, idx]
    B = Fs[:, :, idx]
    target = np.roll(A, int(shift), axis=1)
    return float(np.linalg.norm(B - target) / (np.linalg.norm(A) + 1e-12))


def build_mean_trials(trials: pd.DataFrame) -> pd.DataFrame:
    keep = trials[trials["model"].isin([ALIGNED_MODEL, RANDOM_MODEL])].copy()
    scrambled = trials[trials["model"] == SCRAMBLED_MODEL].copy()
    group_cols = [
        "dataset_key",
        "dataset",
        "K",
        "seed",
        "train_size",
        "noise_condition",
        "E",
        "H",
        "R",
        "feature_dim",
        "readout_params",
        "fixed_random_params",
        "normalization_mean",
        "normalization_std",
        "generator",
    ]
    mean_rows = (
        scrambled.groupby(group_cols, dropna=False)
        .agg(nrmse=("nrmse", "mean"), alpha=("alpha", "mean"), n_scrambles=("scramble_id", "nunique"))
        .reset_index()
    )
    mean_rows["model"] = SCRAMBLED_MEAN_MODEL
    mean_rows["scramble_id"] = -1
    keep["n_scrambles"] = np.where(keep["model"] == ALIGNED_MODEL, 0, 0)
    cols = [
        "dataset_key",
        "dataset",
        "K",
        "seed",
        "train_size",
        "noise_condition",
        "model",
        "scramble_id",
        "nrmse",
        "alpha",
        "E",
        "H",
        "R",
        "feature_dim",
        "readout_params",
        "fixed_random_params",
        "n_scrambles",
        "normalization_mean",
        "normalization_std",
        "generator",
    ]
    return pd.concat([keep[cols], mean_rows[cols]], ignore_index=True).sort_values(
        ["dataset_key", "seed", "train_size", "model"]
    )


def paired_summary(
    df: pd.DataFrame,
    *,
    baseline_model: str,
    model: str,
    group_cols: Sequence[str],
    comparison: str,
    seed_offset: int,
) -> pd.DataFrame:
    rows = []
    for keys, group in df.groupby(list(group_cols), dropna=False):
        if not isinstance(keys, tuple):
            keys = (keys,)
        base = group[group["model"] == baseline_model].set_index("seed")["nrmse"]
        mod = group[group["model"] == model].set_index("seed")["nrmse"]
        seeds = sorted(set(base.index) & set(mod.index))
        if not seeds:
            continue
        st = stats.paired_stats(
            base.loc[seeds].to_numpy(),
            mod.loc[seeds].to_numpy(),
            seed=seed_offset + len(rows),
            n_boot=2000,
        )
        row = dict(zip(group_cols, keys))
        row.update(st)
        row["comparison"] = comparison
        row["baseline_model"] = baseline_model
        row["model"] = model
        rows.append(row)
    out = pd.DataFrame(rows)
    if len(out):
        out = stats.add_q_values(out)
        out = stats.add_robust_flag(out)
    return out


def build_train400_summary(scrambled: pd.DataFrame, random: pd.DataFrame) -> pd.DataFrame:
    rows = []
    scr = scrambled[scrambled["train_size"] == 400]
    rnd = random[random["train_size"] == 400]
    for dataset_key in sorted(set(scr["dataset_key"]) | set(rnd["dataset_key"])):
        s = scr[scr["dataset_key"] == dataset_key]
        r = rnd[rnd["dataset_key"] == dataset_key]
        if s.empty or r.empty:
            continue
        row = {
            "dataset_key": dataset_key,
            "dataset": s["dataset"].iloc[0],
            "K": int(s["K"].iloc[0]),
            "scrambled_mean_nrmse": float(s["baseline_mean_nrmse"].iloc[0]),
            "random_mean_nrmse": float(r["baseline_mean_nrmse"].iloc[0]),
            "aligned_vs_scrambled_nrmse": float(s["model_mean_nrmse"].iloc[0]),
            "aligned_vs_random_nrmse": float(r["model_mean_nrmse"].iloc[0]),
            "aligned_gain_vs_scrambled": float(s["relative_gain"].iloc[0]),
            "aligned_gain_vs_random": float(r["relative_gain"].iloc[0]),
            "scrambled_robust_positive": bool(s["robust_positive"].iloc[0]),
            "random_robust_positive": bool(r["robust_positive"].iloc[0]),
        }
        rows.append(row)
    return pd.DataFrame(rows)


def build_budget_outputs(budget_trials: pd.DataFrame) -> pd.DataFrame:
    out = paired_summary(
        budget_trials,
        baseline_model="random-m",
        model="aligned-m",
        group_cols=["dataset_key", "dataset", "K", "feature_budget_m"],
        comparison="aligned_m_vs_random_m",
        seed_offset=20260622,
    )
    return out.sort_values(["dataset_key", "feature_budget_m"]) if len(out) else out


def write_report(out_dir: Path, metadata: Dict[str, object], train400: pd.DataFrame, budget: pd.DataFrame) -> None:
    lines = [
        "# Exp. 6 equal-budget O-measurement control\n\n",
        "This experiment fixes E=H=R=1 and changes only how the 61 measured channels per site are aligned. ",
        "The aligned model is the HAMRICH orbit-complete map. The scrambled control reuses the same feature tensor ",
        "with non-cyclic site assignments. The random control keeps the same feature count and Pauli-weight categories ",
        "but removes the orbit-consistent channel ordering.\n\n",
        f"Datasets: {', '.join(metadata['datasets'])}. Seeds: {metadata['n_seeds']}. Train sizes: {metadata['train_sizes']}.\n\n",
        "## Train-400 summary\n\n",
    ]
    lines.append(train400.round(6).to_markdown(index=False) if len(train400) else "No rows.")
    lines.append("\n\n## Budget curve summary\n\n")
    lines.append(budget.round(6).to_markdown(index=False) if len(budget) else "No rows.")
    lines.extend(
        [
            "\n\n## Files\n\n",
            "- `exp6_trials.csv`: aligned, scrambled, and random 61-feature trials.\n",
            "- `exp6_scrambled_mean_trials.csv`: aligned, random, and mean-scrambled trials.\n",
            "- `exp6_paired_aligned_vs_scrambled.csv`: paired aligned-vs-mean-scrambled statistics.\n",
            "- `exp6_paired_aligned_vs_random.csv`: paired aligned-vs-random statistics.\n",
            "- `exp6_budget_trials.csv` and `exp6_budget_curve.csv`: aligned-vs-random budget curve.\n",
            "- `exp6_equivariance_errors.csv`: normalized cyclic feature equivariance diagnostics.\n",
        ]
    )
    (out_dir / "README.md").write_text("".join(lines))


def run(args: argparse.Namespace) -> None:
    t0 = time.time()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    train_sizes = [int(v) for v in args.train_sizes]
    datasets = [str(v) for v in args.datasets]
    budgets = [int(v) for v in args.feature_budgets]
    representative = set(str(v) for v in args.budget_datasets)
    rows: List[Dict[str, object]] = []
    budget_rows: List[Dict[str, object]] = []
    equiv_rows: List[Dict[str, object]] = []
    scramble_payload: Dict[str, object] = {}
    random_specs_payload: Dict[str, object] = {
        "protocol": "category-matched per-site random channel ordering plus random context-like averages",
        "feature_dim": FEATURE_DIM,
        "feature_count_includes_bias": True,
        "site_feature_counts": {"one": 15, "pair": 12, "mixed": 16, "three": 8, "context": 9, "bias": 1},
        "examples": {},
    }

    for dataset_key in datasets:
        display, k, maker = cross.DATASETS[dataset_key]
        need = max(train_sizes) + int(args.n_val) + int(args.n_test)
        X_raw, Y_raw, meta = maker(need)
        X, Y, norm = cross.normalize_xy(X_raw[:need], Y_raw[:need], max(train_sizes))
        cfg = rev.make_base_args(k, train_sizes, int(args.n_val), int(args.n_test), int(args.batch_size))
        val = np.arange(max(train_sizes), max(train_sizes) + cfg.n_val)
        test = np.arange(max(train_sizes) + cfg.n_val, max(train_sizes) + cfg.n_val + cfg.n_test)
        alphas = np.logspace(cfg.alpha_min_exp, cfg.alpha_max_exp, cfg.n_alphas)
        plans = make_scramble_plans(
            k=k,
            feature_dim=FEATURE_DIM,
            n_scrambles=int(args.n_scrambles),
            seed=int(args.scramble_seed) + 1000 * int(k),
        )
        scramble_payload[dataset_key] = {str(sid): plan.tolist() for sid, plan in plans.items()}

        for seed in range(int(args.n_seeds)):
            print(f"[exp6] {dataset_key} seed {seed + 1}/{int(args.n_seeds)}", flush=True)
            qrc_seed = int(seed) + int(args.qrc_seed_offset)
            random_obs_seed = int(seed) + int(args.random_observable_seed_offset) + 1000 * int(k)
            aligned_qfm = ehor.DecoupledEHQFM(
                k,
                cfg.patch_offsets,
                depth=cfg.ham_depth,
                seed=qrc_seed,
                encoding_tied=True,
                hamiltonian_tied=True,
                observable_orbits=True,
            )
            random_qfm = RandomObservableEHQFM(
                k,
                cfg.patch_offsets,
                depth=cfg.ham_depth,
                seed=qrc_seed,
                observable_seed=random_obs_seed,
            )
            aligned_features = aligned_qfm.transform_site(X, batch_size=cfg.batch_size)
            random_features = random_qfm.transform_site(X, batch_size=cfg.batch_size)
            if int(aligned_features.shape[-1]) != FEATURE_DIM or int(random_features.shape[-1]) != FEATURE_DIM:
                raise AssertionError(
                    f"unexpected feature dimensions for {dataset_key} seed {seed}: "
                    f"{aligned_features.shape[-1]}, {random_features.shape[-1]}"
                )
            if dataset_key not in random_specs_payload["examples"] and int(seed) == 0:
                random_specs_payload["examples"][dataset_key] = random_qfm.random_observable_specs[:80]

            scrambled_features = {
                sid: apply_observable_scramble(aligned_features, plan) for sid, plan in plans.items()
            }
            fixed_params = ehor.fixed_random_param_count(aligned_qfm)
            random_fixed_params = ehor.fixed_random_param_count(random_qfm)

            n_eq = min(int(args.equiv_n), len(X))
            X0 = X[:n_eq]
            Xs = np.roll(X0, int(args.equiv_shift), axis=1)
            aligned_eq0 = aligned_qfm.transform_site(X0, batch_size=cfg.batch_size)
            aligned_eqs = aligned_qfm.transform_site(Xs, batch_size=cfg.batch_size)
            random_eq0 = random_qfm.transform_site(X0, batch_size=cfg.batch_size)
            random_eqs = random_qfm.transform_site(Xs, batch_size=cfg.batch_size)

            equiv_rows.append(
                {
                    "dataset_key": dataset_key,
                    "dataset": display,
                    "K": int(k),
                    "seed": int(seed),
                    "model": ALIGNED_MODEL,
                    "scramble_id": -1,
                    "feature_budget_m": FEATURE_DIM,
                    "equivariance_error": equivariance_error_from_features(
                        aligned_eq0, aligned_eqs, m=FEATURE_DIM, shift=int(args.equiv_shift)
                    ),
                }
            )
            equiv_rows.append(
                {
                    "dataset_key": dataset_key,
                    "dataset": display,
                    "K": int(k),
                    "seed": int(seed),
                    "model": RANDOM_MODEL,
                    "scramble_id": -1,
                    "feature_budget_m": FEATURE_DIM,
                    "equivariance_error": equivariance_error_from_features(
                        random_eq0, random_eqs, m=FEATURE_DIM, shift=int(args.equiv_shift)
                    ),
                }
            )
            for sid, plan in plans.items():
                equiv_rows.append(
                    {
                        "dataset_key": dataset_key,
                        "dataset": display,
                        "K": int(k),
                        "seed": int(seed),
                        "model": SCRAMBLED_MODEL,
                        "scramble_id": int(sid),
                        "feature_budget_m": FEATURE_DIM,
                        "equivariance_error": equivariance_error_from_features(
                            apply_observable_scramble(aligned_eq0, plan),
                            apply_observable_scramble(aligned_eqs, plan),
                            m=FEATURE_DIM,
                            shift=int(args.equiv_shift),
                        ),
                    }
                )
            if dataset_key in representative:
                for m in budgets:
                    equiv_rows.append(
                        {
                            "dataset_key": dataset_key,
                            "dataset": display,
                            "K": int(k),
                            "seed": int(seed),
                            "model": "aligned-m",
                            "scramble_id": -1,
                            "feature_budget_m": int(m),
                            "equivariance_error": equivariance_error_from_features(
                                aligned_eq0, aligned_eqs, m=int(m), shift=int(args.equiv_shift)
                            ),
                        }
                    )
                    equiv_rows.append(
                        {
                            "dataset_key": dataset_key,
                            "dataset": display,
                            "K": int(k),
                            "seed": int(seed),
                            "model": "random-m",
                            "scramble_id": -1,
                            "feature_budget_m": int(m),
                            "equivariance_error": equivariance_error_from_features(
                                random_eq0, random_eqs, m=int(m), shift=int(args.equiv_shift)
                            ),
                        }
                    )

            for train_size in train_sizes:
                tr = np.arange(int(train_size))
                aligned_nrmse, aligned_alpha = fit_shared(aligned_features, X, Y, tr, val, test, alphas)
                rows.append(
                    {
                        "dataset_key": dataset_key,
                        "dataset": display,
                        "K": int(k),
                        "seed": int(seed),
                        "train_size": int(train_size),
                        "noise_condition": "exact",
                        "model": ALIGNED_MODEL,
                        "scramble_id": -1,
                        "nrmse": aligned_nrmse,
                        "alpha": aligned_alpha,
                        "E": 1,
                        "H": 1,
                        "R": 1,
                        "feature_dim": FEATURE_DIM,
                        "readout_params": FEATURE_DIM,
                        "fixed_random_params": int(fixed_params),
                        "normalization_mean": float(norm["mean"]),
                        "normalization_std": float(norm["std"]),
                        "generator": str(meta.get("generator", "")),
                    }
                )
                random_nrmse, random_alpha = fit_shared(random_features, X, Y, tr, val, test, alphas)
                rows.append(
                    {
                        "dataset_key": dataset_key,
                        "dataset": display,
                        "K": int(k),
                        "seed": int(seed),
                        "train_size": int(train_size),
                        "noise_condition": "exact",
                        "model": RANDOM_MODEL,
                        "scramble_id": -1,
                        "nrmse": random_nrmse,
                        "alpha": random_alpha,
                        "E": 1,
                        "H": 1,
                        "R": 1,
                        "feature_dim": FEATURE_DIM,
                        "readout_params": FEATURE_DIM,
                        "fixed_random_params": int(random_fixed_params),
                        "normalization_mean": float(norm["mean"]),
                        "normalization_std": float(norm["std"]),
                        "generator": str(meta.get("generator", "")),
                    }
                )
                for sid, F_scr in scrambled_features.items():
                    nrmse, alpha = fit_shared(F_scr, X, Y, tr, val, test, alphas)
                    rows.append(
                        {
                            "dataset_key": dataset_key,
                            "dataset": display,
                            "K": int(k),
                            "seed": int(seed),
                            "train_size": int(train_size),
                            "noise_condition": "exact",
                            "model": SCRAMBLED_MODEL,
                            "scramble_id": int(sid),
                            "nrmse": nrmse,
                            "alpha": alpha,
                            "E": 1,
                            "H": 1,
                            "R": 1,
                            "feature_dim": FEATURE_DIM,
                            "readout_params": FEATURE_DIM,
                            "fixed_random_params": int(fixed_params),
                            "normalization_mean": float(norm["mean"]),
                            "normalization_std": float(norm["std"]),
                            "generator": str(meta.get("generator", "")),
                        }
                    )
                if dataset_key in representative:
                    for m in budgets:
                        Fa = select_features(aligned_features, int(m))
                        Fr = select_features(random_features, int(m))
                        nrmse_a, alpha_a = fit_shared(Fa, X, Y, tr, val, test, alphas)
                        nrmse_r, alpha_r = fit_shared(Fr, X, Y, tr, val, test, alphas)
                        for model_name, nrmse, alpha in [
                            ("aligned-m", nrmse_a, alpha_a),
                            ("random-m", nrmse_r, alpha_r),
                        ]:
                            budget_rows.append(
                                {
                                    "dataset_key": dataset_key,
                                    "dataset": display,
                                    "K": int(k),
                                    "seed": int(seed),
                                    "train_size": int(train_size),
                                    "feature_budget_m": int(m),
                                    "noise_condition": "exact",
                                    "model": model_name,
                                    "nrmse": float(nrmse),
                                    "alpha": float(alpha),
                                    "E": 1,
                                    "H": 1,
                                    "R": 1,
                                    "readout_params": int(m),
                                    "normalization_mean": float(norm["mean"]),
                                    "normalization_std": float(norm["std"]),
                                    "generator": str(meta.get("generator", "")),
                                }
                            )

    trials = pd.DataFrame(rows).sort_values(["dataset_key", "seed", "train_size", "model", "scramble_id"])
    mean_trials = build_mean_trials(trials)
    paired_scrambled = paired_summary(
        mean_trials,
        baseline_model=SCRAMBLED_MEAN_MODEL,
        model=ALIGNED_MODEL,
        group_cols=["dataset_key", "dataset", "K", "train_size"],
        comparison="aligned_vs_scrambled_mean",
        seed_offset=20260601,
    ).sort_values(["dataset_key", "train_size"])
    paired_random = paired_summary(
        mean_trials,
        baseline_model=RANDOM_MODEL,
        model=ALIGNED_MODEL,
        group_cols=["dataset_key", "dataset", "K", "train_size"],
        comparison="aligned_vs_random",
        seed_offset=20260611,
    ).sort_values(["dataset_key", "train_size"])
    budget_trials = pd.DataFrame(budget_rows).sort_values(
        ["dataset_key", "feature_budget_m", "seed", "train_size", "model"]
    )
    budget_curve = build_budget_outputs(budget_trials[budget_trials["train_size"] == 400])
    train400 = build_train400_summary(paired_scrambled, paired_random)
    equiv = pd.DataFrame(equiv_rows).sort_values(["dataset_key", "seed", "model", "feature_budget_m", "scramble_id"])

    metadata = {
        "datasets": datasets,
        "budget_datasets": sorted(representative),
        "n_seeds": int(args.n_seeds),
        "train_sizes": train_sizes,
        "feature_budgets": budgets,
        "n_val": int(args.n_val),
        "n_test": int(args.n_test),
        "batch_size": int(args.batch_size),
        "n_scrambles": int(args.n_scrambles),
        "scramble_seed": int(args.scramble_seed),
        "qrc_seed_offset": int(args.qrc_seed_offset),
        "random_observable_seed_offset": int(args.random_observable_seed_offset),
        "feature_dim": FEATURE_DIM,
        "feature_count_includes_bias": True,
        "E": 1,
        "H": 1,
        "R": 1,
        "noise_condition": "exact",
        "elapsed_sec": time.time() - t0,
    }

    trials.to_csv(out_dir / "exp6_trials.csv", index=False)
    mean_trials.to_csv(out_dir / "exp6_scrambled_mean_trials.csv", index=False)
    paired_scrambled.to_csv(out_dir / "exp6_paired_aligned_vs_scrambled.csv", index=False)
    paired_random.to_csv(out_dir / "exp6_paired_aligned_vs_random.csv", index=False)
    budget_trials.to_csv(out_dir / "exp6_budget_trials.csv", index=False)
    budget_curve.to_csv(out_dir / "exp6_budget_curve.csv", index=False)
    train400.to_csv(out_dir / "exp6_train400_summary.csv", index=False)
    equiv.to_csv(out_dir / "exp6_equivariance_errors.csv", index=False)
    (out_dir / "scramble_plans.json").write_text(json.dumps(scramble_payload, indent=2))
    (out_dir / "random_observable_specs.json").write_text(json.dumps(random_specs_payload, indent=2))
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    write_report(out_dir, metadata, train400, budget_curve)
    print(f"[exp6] wrote {out_dir}", flush=True)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Equal-budget O-measurement control for SymQRC.")
    parser.add_argument("--out_dir", default=str(root / "exp6_measurement_budget_control"))
    parser.add_argument("--datasets", nargs="+", choices=sorted(cross.DATASETS.keys()), default=DEFAULT_DATASETS)
    parser.add_argument("--budget_datasets", nargs="+", choices=sorted(cross.DATASETS.keys()), default=REPRESENTATIVE_DATASETS)
    parser.add_argument("--n_seeds", type=int, default=20)
    parser.add_argument("--train_sizes", type=int, nargs="+", default=[100, 200, 400])
    parser.add_argument("--feature_budgets", type=int, nargs="+", default=FEATURE_BUDGETS)
    parser.add_argument("--n_val", type=int, default=220)
    parser.add_argument("--n_test", type=int, default=420)
    parser.add_argument("--batch_size", type=int, default=180)
    parser.add_argument("--n_scrambles", type=int, default=5)
    parser.add_argument("--scramble_seed", type=int, default=20260622)
    parser.add_argument("--qrc_seed_offset", type=int, default=11100)
    parser.add_argument("--random_observable_seed_offset", type=int, default=606100)
    parser.add_argument("--equiv_n", type=int, default=18)
    parser.add_argument("--equiv_shift", type=int, default=1)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    run(parse_args(argv))


if __name__ == "__main__":
    main()
