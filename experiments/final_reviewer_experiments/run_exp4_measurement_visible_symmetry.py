from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Dict, Sequence

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import datasets as cross
import ehor_factorial_features as ehor
import qrc_experiment_utils as rev
import statistics_utils as stats


ALIGNED_MODEL = "aligned_observable_assignment_qrc"
CYCLIC_MODEL = "cyclic_shifted_observable_assignment_qrc"
SCRAMBLED_MODEL = "scrambled_observable_assignment_qrc"
SCRAMBLED_MEAN_MODEL = "scrambled_mean_observable_assignment_qrc"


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
    """Return fixed per-feature site derangements.

    The plan maps output site i to source site plan[d, i] for feature channel d.
    Bias channel d=0 is left untouched. Every non-bias feature channel gets a
    deterministic non-cyclic derangement. This is intentionally an offline
    re-assignment of the same measured feature pool, not a different circuit or
    a different observable set.
    """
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


def cyclic_shift_features(features: np.ndarray, shift: int) -> np.ndarray:
    out = features.copy()
    out[:, :, 1:] = np.roll(out[:, :, 1:], int(shift), axis=1)
    return out


def noisy_measurement_features(
    exact_features: np.ndarray,
    *,
    noise_condition: str,
    seed: int,
    shots: int | None,
) -> np.ndarray:
    if noise_condition == "exact":
        return exact_features.copy()
    if shots is None:
        raise ValueError(f"noise condition {noise_condition} requires a finite shot count")
    rng = np.random.default_rng(seed)
    return rev.base.add_shot_noise(exact_features, int(shots), rng)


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


def build_mean_trials(trials: pd.DataFrame) -> pd.DataFrame:
    aligned = trials[trials["model"] == ALIGNED_MODEL].copy()
    cyclic = trials[trials["model"] == CYCLIC_MODEL].copy()
    scrambled = trials[trials["model"] == SCRAMBLED_MODEL].copy()
    group_cols = [
        "dataset_key",
        "dataset",
        "K",
        "seed",
        "train_size",
        "noise_condition",
        "shots",
    ]
    mean_rows = (
        scrambled.groupby(group_cols)
        .agg(
            nrmse=("nrmse", "mean"),
            alpha=("alpha", "mean"),
            feature_dim=("feature_dim", "first"),
            readout_params=("readout_params", "first"),
            fixed_random_params=("fixed_random_params", "first"),
            n_scrambles=("scramble_id", "nunique"),
            normalization_mean=("normalization_mean", "first"),
            normalization_std=("normalization_std", "first"),
            generator=("generator", "first"),
        )
        .reset_index()
    )
    mean_rows["model"] = SCRAMBLED_MEAN_MODEL
    mean_rows["scramble_id"] = -1
    mean_rows["cyclic_shift"] = 0
    keep = list(trials.columns)
    combined = pd.concat([aligned[keep], cyclic[keep], mean_rows[keep]], ignore_index=True)
    return combined.sort_values(["noise_condition", "seed", "train_size", "model"])


def paired_aligned_vs_scrambled_mean(mean_trials: pd.DataFrame, by_train: bool) -> pd.DataFrame:
    key_cols = ["dataset_key", "dataset", "K", "seed", "train_size", "noise_condition", "shots"]
    group_cols = ["dataset_key", "dataset", "K", "noise_condition", "shots"]
    if by_train:
        group_cols.append("train_size")
    baseline = mean_trials[mean_trials["model"] == SCRAMBLED_MEAN_MODEL][key_cols + ["nrmse"]].rename(
        columns={"nrmse": "scrambled_mean_nrmse"}
    )
    aligned = mean_trials[mean_trials["model"] == ALIGNED_MODEL][key_cols + ["nrmse"]].rename(
        columns={"nrmse": "aligned_nrmse"}
    )
    merged = baseline.merge(aligned, on=key_cols)
    rows = []
    for keys, group in merged.groupby(group_cols):
        key_dict = dict(zip(group_cols, keys if isinstance(keys, tuple) else (keys,)))
        s = stats.paired_stats(
            group["scrambled_mean_nrmse"],
            group["aligned_nrmse"],
            seed=20260514 + int(key_dict["K"]) * 1000 + int(key_dict.get("train_size", 0)),
        )
        rows.append(
            {
                **key_dict,
                "baseline_model": SCRAMBLED_MEAN_MODEL,
                "model": ALIGNED_MODEL,
                **s,
            }
        )
    out = pd.DataFrame(rows)
    if len(out):
        out = stats.add_q_values(out)
        out = stats.add_robust_flag(out)
        out["gain_pct"] = out["relative_gain"].map(stats.format_pct)
        out["ci95_pct"] = out.apply(
            lambda r: f"[{stats.format_pct(r.relative_ci95_low)}, {stats.format_pct(r.relative_ci95_high)}]",
            axis=1,
        )
    return out.sort_values(group_cols) if len(out) else out


def paired_aligned_vs_cyclic(mean_trials: pd.DataFrame, by_train: bool) -> pd.DataFrame:
    key_cols = ["dataset_key", "dataset", "K", "seed", "train_size", "noise_condition", "shots"]
    group_cols = ["dataset_key", "dataset", "K", "noise_condition", "shots"]
    if by_train:
        group_cols.append("train_size")
    baseline = mean_trials[mean_trials["model"] == CYCLIC_MODEL][key_cols + ["nrmse"]].rename(
        columns={"nrmse": "cyclic_shifted_nrmse"}
    )
    aligned = mean_trials[mean_trials["model"] == ALIGNED_MODEL][key_cols + ["nrmse"]].rename(
        columns={"nrmse": "aligned_nrmse"}
    )
    merged = baseline.merge(aligned, on=key_cols)
    rows = []
    for keys, group in merged.groupby(group_cols):
        key_dict = dict(zip(group_cols, keys if isinstance(keys, tuple) else (keys,)))
        s = stats.paired_stats(
            group["cyclic_shifted_nrmse"],
            group["aligned_nrmse"],
            seed=20260514 + int(key_dict["K"]) * 1000 + int(key_dict.get("train_size", 0)) + 99,
        )
        rows.append(
            {
                **key_dict,
                "baseline_model": CYCLIC_MODEL,
                "model": ALIGNED_MODEL,
                **s,
            }
        )
    out = pd.DataFrame(rows)
    if len(out):
        out = stats.add_q_values(out)
        out = stats.add_robust_flag(out)
        out["gain_pct"] = out["relative_gain"].map(stats.format_pct)
        out["ci95_pct"] = out.apply(
            lambda r: f"[{stats.format_pct(r.relative_ci95_low)}, {stats.format_pct(r.relative_ci95_high)}]",
            axis=1,
        )
    return out.sort_values(group_cols) if len(out) else out


def paired_per_scramble(trials: pd.DataFrame) -> pd.DataFrame:
    key_cols = ["dataset_key", "dataset", "K", "seed", "train_size", "noise_condition", "shots"]
    aligned = trials[trials["model"] == ALIGNED_MODEL][key_cols + ["nrmse"]].rename(
        columns={"nrmse": "aligned_nrmse"}
    )
    rows = []
    for keys, group in trials[trials["model"] == SCRAMBLED_MODEL].groupby(
        ["dataset_key", "dataset", "K", "noise_condition", "shots", "scramble_id"]
    ):
        dataset_key, dataset, k, noise_condition, shots, scramble_id = keys
        scr = group[key_cols + ["nrmse"]].rename(columns={"nrmse": "scrambled_nrmse"})
        merged = scr.merge(aligned, on=key_cols)
        s = stats.paired_stats(
            merged["scrambled_nrmse"],
            merged["aligned_nrmse"],
            seed=20260514 + int(k) * 1000 + int(scramble_id),
        )
        rows.append(
            {
                "dataset_key": dataset_key,
                "dataset": dataset,
                "K": int(k),
                "noise_condition": noise_condition,
                "shots": int(shots),
                "scramble_id": int(scramble_id),
                "baseline_model": SCRAMBLED_MODEL,
                "model": ALIGNED_MODEL,
                **s,
            }
        )
    out = pd.DataFrame(rows)
    if len(out):
        out = stats.add_q_values(out)
        out = stats.add_robust_flag(out)
        out["gain_pct"] = out["relative_gain"].map(stats.format_pct)
    return out.sort_values(["noise_condition", "scramble_id"]) if len(out) else out


def plot_by_train(by_train: pd.DataFrame, out_dir: Path) -> None:
    if by_train.empty:
        return
    plot_dir = out_dir / "plots"
    plot_dir.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(5.6, 3.2), dpi=250)
    colors = {"exact": "#085041", "shot1024": "#1D9E75", "shot4096": "#5DCAA5"}
    for noise_condition, group in by_train.groupby("noise_condition"):
        group = group.sort_values("train_size")
        y = 100.0 * group["relative_gain"].to_numpy()
        lo = 100.0 * group["relative_ci95_low"].to_numpy()
        hi = 100.0 * group["relative_ci95_high"].to_numpy()
        color = colors.get(str(noise_condition), "#1D9E75")
        ax.plot(group["train_size"], y, marker="o", color=color, linewidth=1.8, label=str(noise_condition))
        ax.fill_between(group["train_size"], lo, hi, color=color, alpha=0.12, linewidth=0)
    ax.axhline(0, color="#222222", linewidth=0.8)
    ax.set_xlabel("training samples")
    ax.set_ylabel("aligned gain vs scrambled (%)")
    ax.legend(frameon=False, fontsize=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout(pad=0.2)
    fig.savefig(plot_dir / "exp4_aligned_vs_scrambled_by_train.pdf", bbox_inches="tight", pad_inches=0.02)
    fig.savefig(plot_dir / "exp4_aligned_vs_scrambled_by_train.png", bbox_inches="tight", pad_inches=0.02, dpi=300)
    plt.close(fig)


def write_report(
    out_dir: Path,
    overall: pd.DataFrame,
    by_train: pd.DataFrame,
    cyclic_overall: pd.DataFrame,
    cyclic_by_train: pd.DataFrame,
    per_scramble: pd.DataFrame,
    metadata: dict[str, object],
) -> None:
    lines = [
        "# Experiment 4: Simulated measurement-visible symmetry test\n\n",
        "This experiment prepares the proposed hardware control in simulation. It does not compare a symmetric circuit to a non-symmetric circuit. Instead, it runs one symmetric Hamiltonian QRC feature map, applies the same simulated measurement noise to the same Pauli-orbit feature pool, and compares two offline assignments of those measured features to the shared site-wise readout.\n\n",
        "## Question / claim boundary\n\n",
        "Does the Pauli-orbit feature pool help because its symmetry-compatible site assignment is visible to the readout? The aligned and scrambled models use identical circuits, qubits, feature count, measurement budget, shot condition, validation/test split, and ridge grid. The only changed object is the assignment of measured expectation values to site-wise feature channels.\n\n",
        "## Protocol\n\n",
        f"- Dataset: `{metadata['dataset_key']}` ({metadata['dataset']} K={metadata['K']}).\n",
        f"- Seeds: {metadata['n_seeds']} paired reservoir seeds.\n",
        f"- Train sizes: {', '.join(map(str, metadata['train_sizes']))}.\n",
        f"- Validation/test: {metadata['n_val']}/{metadata['n_test']}.\n",
        f"- Noise conditions: {', '.join(metadata['noise_conditions'])}.\n",
        f"- Scrambled controls: {metadata['n_scrambles']} fixed non-cyclic derangements per non-bias feature channel.\n",
        f"- Cyclic-shift sanity control: fixed shift `{metadata['cyclic_shift']}`. This preserves cyclic structure and should be much closer to aligned than non-cyclic scrambles.\n",
        "- Aligned model: `E=1,H=1,O=1,R=1` full-symmetry assignment.\n",
        "- Cyclic-shifted model: same feature tensor shifted by a global cyclic site offset before shared readout training.\n",
        "- Scrambled model: same measured feature tensor, but every non-bias observable channel is assigned through a fixed non-cyclic site derangement before shared readout training.\n",
        "- Statistics: paired bootstrap 95% CI, Wilcoxon signed-rank p-value, BH q-value, win-rate, and paired Cohen dz. Positive gain means aligned has lower NRMSE than the scrambled control.\n\n",
        "## Overall paired aligned-vs-scrambled-mean result\n\n",
        overall.to_markdown(index=False) if len(overall) else "No rows.",
        "\n\n## By-train paired result\n\n",
        by_train.to_markdown(index=False) if len(by_train) else "No rows.",
        "\n\n## Overall paired aligned-vs-cyclic-shifted result\n\n",
        cyclic_overall.to_markdown(index=False) if len(cyclic_overall) else "No rows.",
        "\n\n## By-train paired aligned-vs-cyclic-shifted result\n\n",
        cyclic_by_train.to_markdown(index=False) if len(cyclic_by_train) else "No rows.",
        "\n\n## Per-scramble diagnostic\n\n",
        per_scramble.to_markdown(index=False) if len(per_scramble) else "No rows.",
        "\n\n## Files\n\n",
        "- `exp4_trials.csv`: aligned and per-derangement scrambled trials.\n",
        "- `exp4_scrambled_mean_trials.csv`: aligned rows plus the mean over fixed scrambled assignments for each paired seed/split/noise cell.\n",
        "- `exp4_paired_aligned_vs_scrambled_mean.csv`: main paired statistical table.\n",
        "- `exp4_paired_aligned_vs_cyclic_shifted.csv`: paired sanity-control table.\n",
        "- `exp4_by_train_statistics.csv`: train-size-resolved paired statistical table.\n",
        "- `exp4_by_train_cyclic_shifted_statistics.csv`: train-size-resolved cyclic-shift sanity table.\n",
        "- `exp4_per_scramble_statistics.csv`: diagnostic table for each fixed derangement.\n",
        "- `plots/exp4_aligned_vs_scrambled_by_train.{pdf,png}`.\n",
        "- `metadata.json`.\n",
    ]
    (out_dir / "README.md").write_text("".join(lines))


def build_outputs(out_dir: Path, metadata: dict[str, object]) -> None:
    trials = pd.read_csv(out_dir / "exp4_trials.csv")
    mean_trials = build_mean_trials(trials)
    overall = paired_aligned_vs_scrambled_mean(mean_trials, by_train=False)
    by_train = paired_aligned_vs_scrambled_mean(mean_trials, by_train=True)
    cyclic_overall = paired_aligned_vs_cyclic(mean_trials, by_train=False)
    cyclic_by_train = paired_aligned_vs_cyclic(mean_trials, by_train=True)
    per_scramble = paired_per_scramble(trials)
    summary = (
        trials.groupby(["dataset_key", "dataset", "K", "noise_condition", "train_size", "model"])
        .agg(
            mean_nrmse=("nrmse", "mean"),
            std_nrmse=("nrmse", "std"),
            n=("nrmse", "size"),
            feature_dim=("feature_dim", "first"),
            readout_params=("readout_params", "first"),
        )
        .reset_index()
    )
    trials.to_csv(out_dir / "exp4_trials.csv", index=False)
    mean_trials.to_csv(out_dir / "exp4_scrambled_mean_trials.csv", index=False)
    summary.to_csv(out_dir / "exp4_summary.csv", index=False)
    overall.to_csv(out_dir / "exp4_paired_aligned_vs_scrambled_mean.csv", index=False)
    by_train.to_csv(out_dir / "exp4_by_train_statistics.csv", index=False)
    cyclic_overall.to_csv(out_dir / "exp4_paired_aligned_vs_cyclic_shifted.csv", index=False)
    cyclic_by_train.to_csv(out_dir / "exp4_by_train_cyclic_shifted_statistics.csv", index=False)
    per_scramble.to_csv(out_dir / "exp4_per_scramble_statistics.csv", index=False)
    plot_by_train(by_train, out_dir)
    write_report(out_dir, overall, by_train, cyclic_overall, cyclic_by_train, per_scramble, metadata)


def run(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    dataset_key = str(args.dataset)
    display, k, maker = cross.DATASETS[dataset_key]
    train_sizes = [int(v) for v in args.train_sizes]
    noise_conditions = [str(v) for v in args.noise_conditions]
    need = max(train_sizes) + int(args.n_val) + int(args.n_test)
    X_raw, Y_raw, meta = maker(need)
    X, Y, norm = cross.normalize_xy(X_raw[:need], Y_raw[:need], max(train_sizes))
    cfg = rev.make_base_args(k, train_sizes, int(args.n_val), int(args.n_test), int(args.batch_size))
    val = np.arange(max(train_sizes), max(train_sizes) + int(args.n_val))
    test = np.arange(max(train_sizes) + int(args.n_val), max(train_sizes) + int(args.n_val) + int(args.n_test))
    alphas = np.logspace(cfg.alpha_min_exp, cfg.alpha_max_exp, cfg.n_alphas)

    rows: list[dict[str, object]] = []
    feature_dim = 61
    plans = make_scramble_plans(
        k=k,
        feature_dim=feature_dim,
        n_scrambles=int(args.n_scrambles),
        seed=int(args.scramble_seed),
    )
    plan_payload = {str(sid): plan.tolist() for sid, plan in plans.items()}
    (out_dir / "scramble_plans.json").write_text(json.dumps(plan_payload, indent=2))

    for seed in range(int(args.n_seeds)):
        print(f"[exp4] {dataset_key} seed {seed + 1}/{int(args.n_seeds)}", flush=True)
        qfm = ehor.DecoupledEHQFM(
            k,
            cfg.patch_offsets,
            depth=cfg.ham_depth,
            seed=int(seed) + int(args.qrc_seed_offset),
            encoding_tied=True,
            hamiltonian_tied=True,
            observable_orbits=True,
        )
        exact_features = qfm.transform_site(X, batch_size=cfg.batch_size)
        fixed_params = ehor.fixed_random_param_count(qfm)
        if int(exact_features.shape[-1]) != feature_dim:
            raise AssertionError(f"unexpected feature dimension: {exact_features.shape[-1]}")

        for noise_condition in noise_conditions:
            if noise_condition == "exact":
                shots = None
                shot_value = -1
            elif noise_condition.startswith("shot"):
                shots = int(noise_condition.replace("shot", ""))
                shot_value = int(shots)
            else:
                raise ValueError(f"unsupported noise condition: {noise_condition}")
            measured_features = noisy_measurement_features(
                exact_features,
                noise_condition=noise_condition,
                shots=shots,
                seed=int(args.noise_seed_offset) + 100_000 * int(seed) + int(max(shot_value, 0)),
            )
            cyclic_features = cyclic_shift_features(measured_features, int(args.cyclic_shift))
            scrambled_features = {
                sid: apply_observable_scramble(measured_features, plan) for sid, plan in plans.items()
            }

            for train_size in train_sizes:
                tr = np.arange(int(train_size))
                aligned_nrmse, aligned_alpha = fit_shared(measured_features, X, Y, tr, val, test, alphas)
                rows.append(
                    {
                        "dataset_key": dataset_key,
                        "dataset": display,
                        "K": int(k),
                        "seed": int(seed),
                        "train_size": int(train_size),
                        "noise_condition": noise_condition,
                        "shots": int(shot_value),
                        "model": ALIGNED_MODEL,
                        "scramble_id": -1,
                        "cyclic_shift": 0,
                        "nrmse": float(aligned_nrmse),
                        "alpha": float(aligned_alpha),
                        "feature_dim": int(feature_dim),
                        "readout_params": int(feature_dim),
                        "fixed_random_params": int(fixed_params),
                        "n_scrambles": int(args.n_scrambles),
                        "normalization_mean": float(norm["mean"]),
                        "normalization_std": float(norm["std"]),
                        "generator": str(meta.get("generator", "")),
                    }
                )
                cyclic_nrmse, cyclic_alpha = fit_shared(cyclic_features, X, Y, tr, val, test, alphas)
                rows.append(
                    {
                        "dataset_key": dataset_key,
                        "dataset": display,
                        "K": int(k),
                        "seed": int(seed),
                        "train_size": int(train_size),
                        "noise_condition": noise_condition,
                        "shots": int(shot_value),
                        "model": CYCLIC_MODEL,
                        "scramble_id": -1,
                        "cyclic_shift": int(args.cyclic_shift),
                        "nrmse": float(cyclic_nrmse),
                        "alpha": float(cyclic_alpha),
                        "feature_dim": int(feature_dim),
                        "readout_params": int(feature_dim),
                        "fixed_random_params": int(fixed_params),
                        "n_scrambles": int(args.n_scrambles),
                        "normalization_mean": float(norm["mean"]),
                        "normalization_std": float(norm["std"]),
                        "generator": str(meta.get("generator", "")),
                    }
                )
                for scramble_id, F_scr in scrambled_features.items():
                    nrmse, alpha = fit_shared(F_scr, X, Y, tr, val, test, alphas)
                    rows.append(
                        {
                            "dataset_key": dataset_key,
                            "dataset": display,
                            "K": int(k),
                            "seed": int(seed),
                            "train_size": int(train_size),
                            "noise_condition": noise_condition,
                            "shots": int(shot_value),
                            "model": SCRAMBLED_MODEL,
                            "scramble_id": int(scramble_id),
                            "cyclic_shift": 0,
                            "nrmse": float(nrmse),
                            "alpha": float(alpha),
                            "feature_dim": int(feature_dim),
                            "readout_params": int(feature_dim),
                            "fixed_random_params": int(fixed_params),
                            "n_scrambles": int(args.n_scrambles),
                            "normalization_mean": float(norm["mean"]),
                            "normalization_std": float(norm["std"]),
                            "generator": str(meta.get("generator", "")),
                        }
                    )

    metadata = {
        "dataset_key": dataset_key,
        "dataset": display,
        "K": int(k),
        "n_seeds": int(args.n_seeds),
        "train_sizes": train_sizes,
        "n_val": int(args.n_val),
        "n_test": int(args.n_test),
        "batch_size": int(args.batch_size),
        "noise_conditions": noise_conditions,
        "n_scrambles": int(args.n_scrambles),
        "cyclic_shift": int(args.cyclic_shift),
        "scramble_seed": int(args.scramble_seed),
        "qrc_seed_offset": int(args.qrc_seed_offset),
        "noise_seed_offset": int(args.noise_seed_offset),
        "feature_dim": int(feature_dim),
        "readout_params": int(feature_dim),
        "generator": str(meta.get("generator", "")),
        "normalization_mean": float(norm["mean"]),
        "normalization_std": float(norm["std"]),
        "elapsed_sec": time.time() - t0,
    }
    pd.DataFrame(rows).sort_values(
        ["noise_condition", "seed", "train_size", "model", "scramble_id"]
    ).to_csv(out_dir / "exp4_trials.csv", index=False)
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    build_outputs(out_dir, metadata)
    print(f"[exp4] wrote {out_dir}", flush=True)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Simulated measurement-visible symmetry control.")
    parser.add_argument("--out_dir", default=str(root / "exp4_measurement_visible_symmetry"))
    parser.add_argument("--dataset", choices=sorted(cross.DATASETS.keys()), default="Advection_K6")
    parser.add_argument("--n_seeds", type=int, default=20)
    parser.add_argument("--train_sizes", type=int, nargs="+", default=[100, 200, 400])
    parser.add_argument("--n_val", type=int, default=220)
    parser.add_argument("--n_test", type=int, default=420)
    parser.add_argument("--batch_size", type=int, default=180)
    parser.add_argument("--noise_conditions", nargs="+", default=["exact", "shot1024", "shot4096"])
    parser.add_argument("--n_scrambles", type=int, default=5)
    parser.add_argument("--cyclic_shift", type=int, default=1)
    parser.add_argument("--scramble_seed", type=int, default=20260514)
    parser.add_argument("--qrc_seed_offset", type=int, default=11100)
    parser.add_argument("--noise_seed_offset", type=int, default=20260514)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    run(parse_args(argv))


if __name__ == "__main__":
    main()
