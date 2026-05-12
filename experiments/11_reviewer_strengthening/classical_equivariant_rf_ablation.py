from __future__ import annotations

import argparse
import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import cross_dataset_20seed_experiments as cross
import reviewer_strengthening_experiments as rev


MODEL_LABELS = {
    "ham_cyclic_rich_context_qrc": "HamRich Sym-QRC",
    "local_untied_qrc": "normal QRC",
    "readout_shared_sym_qrc": "shared-readout QRC",
    "classical_equiv_tanh_rf_61": "classical equivariant tanh RF",
    "classical_equiv_rff_61": "classical equivariant RFF",
    "classical_equiv_poly_rf_61": "classical equivariant polynomial RF",
    "classical_equiv_rf_best_61": "best classical equivariant RF",
}


@dataclass(frozen=True)
class RFCandidate:
    family: str
    scale: float
    rep: int
    n_local: int = 48
    n_context: int = 12

    @property
    def model(self) -> str:
        if self.family == "tanh":
            return "classical_equiv_tanh_rf_61"
        if self.family == "rff":
            return "classical_equiv_rff_61"
        if self.family == "poly":
            return "classical_equiv_poly_rf_61"
        raise ValueError(self.family)

    @property
    def candidate_id(self) -> str:
        return f"{self.family}_scale{self.scale:g}_rep{self.rep}"


def candidate_grid(scales: Sequence[float], n_reps: int) -> List[RFCandidate]:
    candidates: List[RFCandidate] = []
    for family in ["tanh", "rff", "poly"]:
        for rep in range(n_reps):
            for scale in scales:
                candidates.append(RFCandidate(family=family, scale=float(scale), rep=rep))
    return candidates


def polynomial_basis(patches: np.ndarray) -> np.ndarray:
    parts = [patches, patches * patches]
    p = patches.shape[-1]
    cross_terms = []
    for i in range(p):
        for j in range(i + 1, p):
            cross_terms.append(patches[..., i : i + 1] * patches[..., j : j + 1])
    if cross_terms:
        parts.append(np.concatenate(cross_terms, axis=-1))
    return np.concatenate(parts, axis=-1)


def linear_cka_flat(F: np.ndarray, target: np.ndarray) -> float:
    return rev.linear_cka(F.reshape(-1, F.shape[-1]), target.reshape(-1, 1))


def feature_rank_flat(F: np.ndarray) -> int:
    return rev.feature_rank(F.reshape(-1, F.shape[-1]))


def transform_candidate(
    patches: np.ndarray,
    candidate: RFCandidate,
    seed: int,
) -> Tuple[np.ndarray, int]:
    rng = np.random.default_rng(seed)
    T, K, patch_dim = patches.shape
    n_local = int(candidate.n_local)
    n_context = int(candidate.n_context)

    if candidate.family == "tanh":
        W_local = rng.normal(size=(n_local, patch_dim))
        b_local = rng.uniform(-np.pi, np.pi, size=n_local)
        W_context = rng.normal(size=(n_context, patch_dim))
        b_context = rng.uniform(-np.pi, np.pi, size=n_context)
        local = np.tanh(candidate.scale * (patches @ W_local.T) + b_local)
        ctx_site = np.tanh(candidate.scale * (patches @ W_context.T) + b_context)
        fixed_params = W_local.size + b_local.size + W_context.size + b_context.size
    elif candidate.family == "rff":
        if n_local % 2 or n_context % 2:
            raise ValueError("RFF feature counts must be even")
        local_pairs = n_local // 2
        context_pairs = n_context // 2
        W_local = rng.normal(scale=candidate.scale, size=(local_pairs, patch_dim))
        phase_local = rng.uniform(-np.pi, np.pi, size=local_pairs)
        W_context = rng.normal(scale=candidate.scale, size=(context_pairs, patch_dim))
        phase_context = rng.uniform(-np.pi, np.pi, size=context_pairs)
        proj_local = patches @ W_local.T + phase_local
        proj_context = patches @ W_context.T + phase_context
        local = np.concatenate([np.cos(proj_local), np.sin(proj_local)], axis=-1)
        ctx_site = np.concatenate([np.cos(proj_context), np.sin(proj_context)], axis=-1)
        fixed_params = W_local.size + phase_local.size + W_context.size + phase_context.size
    elif candidate.family == "poly":
        basis = polynomial_basis(patches)
        basis_dim = basis.shape[-1]
        W_local = rng.normal(size=(n_local, basis_dim))
        b_local = rng.uniform(-np.pi, np.pi, size=n_local)
        W_context = rng.normal(size=(n_context, basis_dim))
        b_context = rng.uniform(-np.pi, np.pi, size=n_context)
        local = np.tanh(candidate.scale * (basis @ W_local.T) + b_local)
        ctx_site = np.tanh(candidate.scale * (basis @ W_context.T) + b_context)
        fixed_params = W_local.size + b_local.size + W_context.size + b_context.size
    else:
        raise ValueError(candidate.family)

    ctx = np.broadcast_to(ctx_site.mean(axis=1, keepdims=True), (T, K, n_context))
    F = np.empty((T, K, 1 + n_local + n_context), dtype=float)
    F[..., 0] = 1.0
    F[..., 1 : 1 + n_local] = local
    F[..., 1 + n_local :] = ctx
    if not np.isfinite(F).all():
        raise FloatingPointError(candidate.candidate_id)
    return np.clip(F, -1.0, 1.0), int(fixed_params)


def fit_shared_candidate(
    F: np.ndarray,
    X: np.ndarray,
    Y: np.ndarray,
    tr: np.ndarray,
    val: np.ndarray,
    test: np.ndarray,
    alphas: np.ndarray,
) -> Tuple[np.ndarray, float, float]:
    alpha, w = rev.base.select_shared(F, Y - X, tr, val, alphas)
    val_pred = X[val] + (F[val].reshape(-1, F.shape[-1]) @ w).reshape(len(val), Y.shape[1])
    pred = X[test] + (F[test].reshape(-1, F.shape[-1]) @ w).reshape(len(test), Y.shape[1])
    return pred, float(alpha), rev.base.nrmse(val_pred, Y[val])


def equivariance_error_for_candidate(
    X: np.ndarray,
    offsets: Sequence[int],
    candidate: RFCandidate,
    seed: int,
    n: int,
) -> float:
    X0 = X[:n]
    F0, _ = transform_candidate(rev.base.make_local_patches(X0, offsets), candidate, seed)
    Xs = np.roll(X0, 1, axis=1)
    Fs, _ = transform_candidate(rev.base.make_local_patches(Xs, offsets), candidate, seed)
    return float(np.linalg.norm(Fs - np.roll(F0, 1, axis=1)) / (np.linalg.norm(F0) + 1e-12))


def select_best_candidates(
    candidate_features: Dict[str, Tuple[RFCandidate, np.ndarray, int]],
    X: np.ndarray,
    Y: np.ndarray,
    tr: np.ndarray,
    val: np.ndarray,
    test: np.ndarray,
    alphas: np.ndarray,
    candidate_ids: Iterable[str],
) -> Dict[str, object]:
    best: Dict[str, object] | None = None
    for cid in candidate_ids:
        candidate, F, fixed_params = candidate_features[cid]
        pred, alpha, val_nrmse = fit_shared_candidate(F, X, Y, tr, val, test, alphas)
        test_nrmse = rev.base.nrmse(pred, Y[test])
        if best is None or val_nrmse < float(best["val_nrmse"]):
            best = {
                "candidate": candidate,
                "F": F,
                "fixed_random_params": fixed_params,
                "pred": pred,
                "alpha": alpha,
                "val_nrmse": val_nrmse,
                "nrmse": test_nrmse,
            }
    assert best is not None
    return best


def load_qrc_trials(path: Path, dataset_keys: Sequence[str], train_sizes: Sequence[int], n_seeds: int) -> pd.DataFrame:
    qrc = pd.read_csv(path)
    keep_models = [
        "local_untied_qrc",
        "readout_shared_sym_qrc",
        "ham_cyclic_rich_context_qrc",
        "full_symmetry_1111_qrc",
    ]
    return qrc[
        qrc["dataset_key"].isin(dataset_keys)
        & qrc["train_size"].isin(train_sizes)
        & qrc["seed"].between(0, n_seeds - 1)
        & (qrc["noise_condition"] == "exact")
        & qrc["model"].isin(keep_models)
    ].copy()


def run_ablation(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    dataset_keys = args.datasets or ["Lorenz96_K6"]
    train_sizes = [int(v) for v in args.train_sizes]
    n_val = int(args.n_val)
    n_test = int(args.n_test)
    n_seeds = int(args.n_seeds)
    need = max(train_sizes) + n_val + n_test
    candidates = candidate_grid([float(v) for v in args.scales], int(args.n_reps))
    qrc_trials = load_qrc_trials(Path(args.qrc_trials_path), dataset_keys, train_sizes, n_seeds)

    rows: List[Dict[str, object]] = []
    diagnostics: List[Dict[str, object]] = []
    metadata: Dict[str, object] = {
        "datasets": dataset_keys,
        "train_sizes": train_sizes,
        "n_seeds": n_seeds,
        "n_val": n_val,
        "n_test": n_test,
        "feature_dim": 61,
        "n_local_features": 48,
        "n_context_features": 12,
        "candidate_count_total": len(candidates),
        "candidate_families": sorted({c.family for c in candidates}),
        "candidate_scales": [float(v) for v in args.scales],
        "candidate_reps": int(args.n_reps),
        "qrc_trials_path": str(args.qrc_trials_path),
    }

    for dataset_key in dataset_keys:
        display_name, K, maker = cross.DATASETS[dataset_key]
        print(f"[classical-rf] {dataset_key} K={K}", flush=True)
        X_raw, Y_raw, meta = maker(need)
        X, Y, norm = cross.normalize_xy(X_raw[:need], Y_raw[:need], max(train_sizes))
        metadata[dataset_key] = {"display_name": display_name, "K": K, **meta, **norm}
        cfg_args = rev.make_base_args(K, train_sizes, n_val, n_test, int(args.batch_size))
        val = np.arange(max(train_sizes), max(train_sizes) + n_val)
        test = np.arange(max(train_sizes) + n_val, max(train_sizes) + n_val + n_test)
        alphas = np.logspace(cfg_args.alpha_min_exp, cfg_args.alpha_max_exp, cfg_args.n_alphas)
        patches = rev.base.make_local_patches(X, cfg_args.patch_offsets)

        for seed in range(n_seeds):
            print(f"[classical-rf] {dataset_key} seed {seed + 1}/{n_seeds}", flush=True)
            candidate_features: Dict[str, Tuple[RFCandidate, np.ndarray, int]] = {}
            for idx, candidate in enumerate(candidates):
                feature_seed = int(args.seed_offset) + 100_000 * seed + 10_000 * candidate.rep + 100 * idx
                F, fixed_params = transform_candidate(patches, candidate, feature_seed)
                candidate_features[candidate.candidate_id] = (candidate, F, fixed_params)

            if seed == 0:
                for idx, candidate in enumerate(candidates):
                    if candidate.rep != 0:
                        continue
                    feature_seed = int(args.seed_offset) + 100_000 * seed + 10_000 * candidate.rep + 100 * idx
                    diagnostics.append(
                        {
                            "dataset_key": dataset_key,
                            "dataset": display_name,
                            "K": K,
                            "family": candidate.family,
                            "scale": candidate.scale,
                            "rep": candidate.rep,
                            "feature_dim": 61,
                            "equivariance_error": equivariance_error_for_candidate(
                                X,
                                cfg_args.patch_offsets,
                                candidate,
                                feature_seed,
                                min(int(args.equiv_n), len(X)),
                            ),
                        }
                    )

            family_to_ids: Dict[str, List[str]] = {"tanh": [], "rff": [], "poly": []}
            for cid, (candidate, _, _) in candidate_features.items():
                family_to_ids[candidate.family].append(cid)
            all_candidate_ids = list(candidate_features.keys())

            for train_size in train_sizes:
                tr = np.arange(train_size)
                selected_specs = []
                for family, ids in family_to_ids.items():
                    selected_specs.append((RFCandidate(family=family, scale=0.0, rep=-1).model, ids))
                selected_specs.append(("classical_equiv_rf_best_61", all_candidate_ids))

                for model, ids in selected_specs:
                    best = select_best_candidates(candidate_features, X, Y, tr, val, test, alphas, ids)
                    candidate = best["candidate"]
                    F = best["F"]
                    rows.append(
                        {
                            "dataset_key": dataset_key,
                            "dataset": display_name,
                            "K": K,
                            "seed": seed,
                            "train_size": train_size,
                            "noise_condition": "exact",
                            "model": model,
                            "nrmse": float(best["nrmse"]),
                            "val_nrmse": float(best["val_nrmse"]),
                            "alpha": float(best["alpha"]),
                            "feature_dim": int(F.shape[-1]),
                            "readout_params": int(F.shape[-1]),
                            "fixed_random_params": int(best["fixed_random_params"]),
                            "measurement_groups": 0,
                            "depth_native_rzz": 0,
                            "depth_cnot_decomposed": 0,
                            "selected_family": candidate.family,
                            "selected_scale": float(candidate.scale),
                            "selected_rep": int(candidate.rep),
                            "candidate_count": int(len(ids)),
                            "feature_rank_train": feature_rank_flat(F[tr]),
                            "target_cka_train": linear_cka_flat(F[tr], (Y - X)[tr]),
                        }
                    )

    rf_trials = pd.DataFrame(rows)
    diagnostics_df = pd.DataFrame(diagnostics)
    combined = pd.concat([qrc_trials, rf_trials], ignore_index=True, sort=False)
    summary = rev.aggregate_trials(combined, ["dataset_key", "dataset", "K", "noise_condition", "train_size"])
    paired_vs_ham = rev.paired_table(
        combined,
        "ham_cyclic_rich_context_qrc",
        ["dataset_key", "dataset", "K", "noise_condition", "train_size"],
    )
    paired_vs_rf = rev.paired_table(
        combined,
        "classical_equiv_rf_best_61",
        ["dataset_key", "dataset", "K", "noise_condition", "train_size"],
    )
    key = build_key_table(summary)

    rf_trials.to_csv(out_dir / "classical_equiv_rf_trials.csv", index=False)
    combined.to_csv(out_dir / "classical_equiv_rf_combined_trials.csv", index=False)
    summary.to_csv(out_dir / "classical_equiv_rf_summary.csv", index=False)
    paired_vs_ham.to_csv(out_dir / "classical_equiv_rf_paired_vs_hamrich.csv", index=False)
    paired_vs_rf.to_csv(out_dir / "classical_equiv_rf_paired_vs_best_rf.csv", index=False)
    key.to_csv(out_dir / "classical_equiv_rf_key_table.csv", index=False)
    diagnostics_df.to_csv(out_dir / "classical_equiv_rf_equivariance.csv", index=False)
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    plot_nrmse(summary, out_dir / "classical_equiv_rf_nrmse.png")
    plot_gains(key, out_dir / "classical_equiv_rf_hamrich_vs_best_rf_gain.png")
    write_report(out_dir, key, diagnostics_df)

    if args.paper_gfx_dir:
        paper_dir = Path(args.paper_gfx_dir)
        paper_dir.mkdir(parents=True, exist_ok=True)
        for name in ["classical_equiv_rf_nrmse.png", "classical_equiv_rf_hamrich_vs_best_rf_gain.png"]:
            shutil.copyfile(out_dir / name, paper_dir / f"{out_dir.name}_{name}")

    print(key.to_string(index=False))
    print(f"wrote {out_dir / 'classical_equiv_rf_key_table.csv'}")


def build_key_table(summary: pd.DataFrame) -> pd.DataFrame:
    rows = []
    classical_models = [
        "classical_equiv_tanh_rf_61",
        "classical_equiv_rff_61",
        "classical_equiv_poly_rf_61",
        "classical_equiv_rf_best_61",
    ]
    for keys, group in summary.groupby(["dataset_key", "dataset", "K", "train_size"]):
        dataset_key, dataset, K, train_size = keys
        values = group.set_index("model")["mean_nrmse"]
        if "ham_cyclic_rich_context_qrc" not in values:
            continue
        ham = float(values["ham_cyclic_rich_context_qrc"])
        classical_values = values.reindex(classical_models).dropna()
        if classical_values.empty:
            continue
        best_model = str(classical_values.idxmin())
        best = float(classical_values.loc[best_model])
        row = {
            "dataset_key": dataset_key,
            "dataset": dataset,
            "K": int(K),
            "train_size": int(train_size),
            "hamrich_nrmse": ham,
            "classical_tanh_rf_nrmse": float(values.get("classical_equiv_tanh_rf_61", np.nan)),
            "classical_rff_nrmse": float(values.get("classical_equiv_rff_61", np.nan)),
            "classical_poly_rf_nrmse": float(values.get("classical_equiv_poly_rf_61", np.nan)),
            "classical_best_rf_nrmse": float(values.get("classical_equiv_rf_best_61", np.nan)),
            "best_classical_label": MODEL_LABELS.get(best_model, best_model),
            "best_classical_nrmse": best,
            "hamrich_gain_vs_best_classical": (best - ham) / max(abs(best), 1e-12),
            "hamrich_better_than_best_classical": bool(ham < best),
        }
        rows.append(row)
    return pd.DataFrame(rows).sort_values(["dataset_key", "train_size"])


def plot_nrmse(summary: pd.DataFrame, out_path: Path) -> None:
    selected = [
        "ham_cyclic_rich_context_qrc",
        "classical_equiv_tanh_rf_61",
        "classical_equiv_rff_61",
        "classical_equiv_poly_rf_61",
        "classical_equiv_rf_best_61",
        "readout_shared_sym_qrc",
    ]
    colors = {
        "ham_cyclic_rich_context_qrc": "#b6423c",
        "classical_equiv_tanh_rf_61": "#4d7c59",
        "classical_equiv_rff_61": "#2f6f9f",
        "classical_equiv_poly_rf_61": "#6f4d8f",
        "classical_equiv_rf_best_61": "#111111",
        "readout_shared_sym_qrc": "#8b949e",
    }
    datasets = list(summary["dataset_key"].drop_duplicates())
    ncols = min(2, len(datasets))
    nrows = int(np.ceil(len(datasets) / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(7.4 * ncols, 3.8 * nrows), squeeze=False)
    for ax, dataset_key in zip(axes.ravel(), datasets):
        sub_all = summary[summary["dataset_key"] == dataset_key]
        title = str(sub_all["dataset"].iloc[0])
        for model in selected:
            sub = sub_all[sub_all["model"] == model].sort_values("train_size")
            if sub.empty:
                continue
            ax.plot(
                sub["train_size"],
                sub["mean_nrmse"],
                marker="o",
                lw=1.55,
                ms=3.8,
                color=colors[model],
                label=MODEL_LABELS.get(model, model),
            )
        ax.set_title(title, fontweight="bold")
        ax.set_xlabel("training samples")
        ax.set_ylabel("test NRMSE")
        ax.grid(True, color="#d9d9d9", lw=0.45, alpha=0.8)
    for ax in axes.ravel()[len(datasets):]:
        ax.axis("off")
    handles, labels = axes.ravel()[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, loc="upper center", ncol=min(3, len(labels)))
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    fig.savefig(out_path, bbox_inches="tight", dpi=170)
    plt.close(fig)


def plot_gains(key: pd.DataFrame, out_path: Path) -> None:
    datasets = list(key["dataset_key"].drop_duplicates())
    ncols = min(2, len(datasets))
    nrows = int(np.ceil(len(datasets) / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(7.2 * ncols, 3.5 * nrows), squeeze=False)
    for ax, dataset_key in zip(axes.ravel(), datasets):
        sub = key[key["dataset_key"] == dataset_key].sort_values("train_size")
        gains = 100.0 * sub["hamrich_gain_vs_best_classical"]
        colors = np.where(gains >= 0.0, "#b6423c", "#61768a")
        ax.axhline(0.0, color="#111111", lw=0.8)
        ax.bar(sub["train_size"].astype(str), gains, color=colors, width=0.68)
        for idx, value in enumerate(gains):
            va = "bottom" if value >= 0.0 else "top"
            ax.text(idx, value + (0.8 if value >= 0.0 else -0.8), f"{value:+.1f}%", ha="center", va=va, fontsize=7.5)
        ax.set_title(str(sub["dataset"].iloc[0]), fontweight="bold")
        ax.set_xlabel("training samples")
        ax.set_ylabel("HamRich gain vs best classical RF")
        ax.grid(True, axis="y", color="#d9d9d9", lw=0.45, alpha=0.8)
    for ax in axes.ravel()[len(datasets):]:
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight", dpi=170)
    plt.close(fig)


def write_report(out_dir: Path, key: pd.DataFrame, diagnostics: pd.DataFrame) -> None:
    wins = key[key["hamrich_better_than_best_classical"]]
    losses = key[~key["hamrich_better_than_best_classical"]]
    if len(wins) == 0:
        verdict = (
            "HamRich does not beat the best 61-feature cyclic/equivariant classical RF control on any reported setting. "
            "This rules out a quantum-specific performance-advantage claim for this protocol; the safer interpretation is symmetry-aware equivariant feature engineering."
        )
    else:
        win_cells = ", ".join(f"{row.dataset_key}@{int(row.train_size)}" for row in wins.itertuples(index=False))
        verdict = (
            f"HamRich beats the best 61-feature cyclic/equivariant classical RF control on {len(wins)} of {len(key)} settings: {win_cells}. "
            f"It loses on {len(losses)} settings, so any quantum-specific performance claim must be restricted to the positive cells."
        )
    lines = [
        "# Classical equivariant random-feature ablation\n\n",
        "This ablation compares HamRich Sym-QRC to cyclic/equivariant classical random-feature maps with the same local cyclic patches, shared readout, ridge grid, train/test protocol, and 61 readout features. ",
        "Each classical RF row uses 48 site-local nonlinear features plus 12 invariant context features formed by orbit-averaging shared local random features.\n\n",
        "Positive HamRich gain means HamRich has lower NRMSE than the best classical RF control.\n\n",
        "## Verdict\n\n",
        verdict,
        "\n\n",
        "## Key Table\n\n",
        key.to_markdown(index=False, floatfmt=".6f"),
        "\n\n## Equivariance Checks\n\n",
    ]
    if len(diagnostics):
        lines.append(diagnostics.to_markdown(index=False, floatfmt=".3e"))
    else:
        lines.append("No diagnostics were generated.\n")
    lines.extend(
        [
            "\n\n## Files\n\n",
            "- `classical_equiv_rf_trials.csv`\n",
            "- `classical_equiv_rf_combined_trials.csv`\n",
            "- `classical_equiv_rf_summary.csv`\n",
            "- `classical_equiv_rf_paired_vs_hamrich.csv`\n",
            "- `classical_equiv_rf_paired_vs_best_rf.csv`\n",
            "- `classical_equiv_rf_key_table.csv`\n",
            "- `classical_equiv_rf_equivariance.csv`\n",
            "- `classical_equiv_rf_nrmse.png`\n",
            "- `classical_equiv_rf_hamrich_vs_best_rf_gain.png`\n",
        ]
    )
    (out_dir / "README_classical_equiv_rf_ablation.md").write_text("".join(lines))


def parse_args() -> argparse.Namespace:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--out_dir", default=str(root / "results_classical_equiv_rf_ablation_lowdata"))
    parser.add_argument(
        "--qrc_trials_path",
        default=str(
            root
            / "experiment_2_cross_dataset_lowdata_fullsym_vs_esn"
            / "experiment_2_cross_dataset_lowdata_trials.csv"
        ),
    )
    parser.add_argument("--datasets", nargs="+", default=["Lorenz96_K6"])
    parser.add_argument("--n_seeds", type=int, default=20)
    parser.add_argument("--train_sizes", type=int, nargs="+", default=[10, 20, 30, 40, 50, 60, 70, 80, 90, 100])
    parser.add_argument("--n_val", type=int, default=220)
    parser.add_argument("--n_test", type=int, default=420)
    parser.add_argument("--batch_size", type=int, default=180)
    parser.add_argument("--scales", type=float, nargs="+", default=[0.5, 1.0, 2.0, 4.0])
    parser.add_argument("--n_reps", type=int, default=3)
    parser.add_argument("--seed_offset", type=int, default=20260509)
    parser.add_argument("--equiv_n", type=int, default=64)
    parser.add_argument(
        "--paper_gfx_dir",
        default=str(root.parents[1] / "paper" / "v3_final" / "symqrc_paper_v3" / "gfx" / "results"),
    )
    return parser.parse_args()


def main() -> None:
    run_ablation(parse_args())


if __name__ == "__main__":
    main()
