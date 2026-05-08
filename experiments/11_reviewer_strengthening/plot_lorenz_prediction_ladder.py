from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import reviewer_strengthening_experiments as rev


FOUR_STAGE_LADDER: Sequence[Tuple[str, str]] = (
    ("local_untied_qrc", "Local untied readouts"),
    ("readout_shared_sym_qrc", "Shared cyclic readout"),
    ("ham_cyclic_pairs_qrc", "Cyclic H + pair orbit"),
    ("ham_cyclic_rich_context_qrc", "Cyclic H + rich/context orbit"),
)

OBSERVABLE_LADDER: Sequence[Tuple[str, str]] = (
    ("readout_shared_sym_qrc", "Shared cyclic readout"),
    ("ham_cyclic_onebody_qrc", "Cyclic H + one-body orbit"),
    ("ham_cyclic_pairs_qrc", "Cyclic H + pair orbit"),
    ("ham_cyclic_rich_context_qrc", "Cyclic H + rich/context orbit"),
)


def prediction_nrmse(pred: np.ndarray, target: np.ndarray) -> float:
    return float(np.sqrt(np.mean((pred - target) ** 2)) / (np.std(target) + 1e-12))


def build_features(
    X: np.ndarray,
    K: int,
    seed: int,
    args: object,
    models: Sequence[str],
) -> Dict[str, np.ndarray]:
    features: Dict[str, np.ndarray] = {}
    patches = rev.base.make_local_patches(X, args.patch_offsets)

    if "local_untied_qrc" in models or "readout_shared_sym_qrc" in models:
        local_qfm = rev.base.LocalPatchQFM(
            patches.shape[-1],
            args.local_qubits,
            args.local_depth,
            seed=seed,
        )
        features["local"] = local_qfm.transform(
            patches.reshape(-1, patches.shape[-1])
        ).reshape(len(X), K, -1)

    specs = {
        "ham_cyclic_onebody_qrc": ("onebody", seed + 1000),
        "ham_cyclic_pairs_qrc": ("pairs", seed + 2000),
        "ham_cyclic_rich_context_qrc": ("rich_context", seed + 3000),
    }
    for model, (obs_set, q_seed) in specs.items():
        if model not in models:
            continue
        qfm = rev.base.CyclicHamiltonianQFM(
            K,
            args.patch_offsets,
            args.ham_depth,
            seed=q_seed,
            mode="cyclic",
            obs_set=obs_set,
        )
        features[model] = qfm.transform_site(X, batch_size=args.batch_size)

    return features


def fit_predictions(
    X: np.ndarray,
    Y: np.ndarray,
    K: int,
    seed: int,
    train_size: int,
    n_val: int,
    n_test: int,
    batch_size: int,
    ladder: Sequence[Tuple[str, str]],
) -> Tuple[pd.DataFrame, pd.DataFrame, np.ndarray]:
    run_args = rev.make_base_args(K, [train_size], n_val, n_test, batch_size)
    max_train = train_size
    tr = np.arange(train_size)
    val = np.arange(max_train, max_train + n_val)
    test = np.arange(max_train + n_val, max_train + n_val + n_test)
    alphas = np.logspace(run_args.alpha_min_exp, run_args.alpha_max_exp, run_args.n_alphas)
    models = [name for name, _ in ladder]
    features = build_features(X, K, seed, run_args, models)

    prediction_rows: List[pd.DataFrame] = []
    metric_rows: List[Dict[str, object]] = []
    y_test = Y[test]

    for order, (model, label) in enumerate(ladder, start=1):
        if model == "local_untied_qrc":
            pred, alpha = rev.fit_untied_prediction(features["local"], X, Y, tr, val, test, alphas)
            feature_dim = features["local"].shape[-1]
            readout_params = feature_dim * K
        elif model == "readout_shared_sym_qrc":
            pred, alpha = rev.fit_shared_prediction(features["local"], X, Y, tr, val, test, alphas)
            feature_dim = features["local"].shape[-1]
            readout_params = feature_dim
        else:
            pred, alpha = rev.fit_shared_prediction(features[model], X, Y, tr, val, test, alphas)
            feature_dim = features[model].shape[-1]
            readout_params = feature_dim

        full_nrmse = rev.base.nrmse(pred, y_test)
        metric_rows.append(
            {
                "stage": order,
                "model": model,
                "label": label,
                "K": K,
                "seed": seed,
                "train_size": train_size,
                "n_val": n_val,
                "n_test": n_test,
                "alpha": alpha,
                "nrmse": full_nrmse,
                "feature_dim": feature_dim,
                "readout_params": readout_params,
            }
        )

        frame = pd.DataFrame(
            {
                "test_step": np.arange(len(test)),
                "absolute_index": test,
                "stage": order,
                "model": model,
                "label": label,
            }
        )
        for site in range(K):
            frame[f"true_site{site}"] = y_test[:, site]
            frame[f"pred_site{site}"] = pred[:, site]
            frame[f"abs_error_site{site}"] = np.abs(pred[:, site] - y_test[:, site])
        prediction_rows.append(frame)

    return pd.concat(prediction_rows, ignore_index=True), pd.DataFrame(metric_rows), test


def plot_ladder(
    predictions: pd.DataFrame,
    metrics: pd.DataFrame,
    out_path: Path,
    site: int,
    plot_len: int,
    title: str,
) -> None:
    colors = ["#7f8c8d", "#2f6f9f", "#208f74", "#b6423c"]
    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.linewidth": 0.8,
            "figure.dpi": 150,
        }
    )
    fig, axes = plt.subplots(4, 1, figsize=(7.2, 6.8), sharex=True)
    x = np.arange(plot_len)
    true_col = f"true_site{site}"
    pred_col = f"pred_site{site}"

    for ax, (_, metric), color in zip(axes, metrics.iterrows(), colors):
        subset = predictions[predictions["model"] == metric["model"]].head(plot_len)
        true = subset[true_col].to_numpy()
        pred = subset[pred_col].to_numpy()
        seg_nrmse = prediction_nrmse(pred, true)

        ax.plot(x, true, color="#111111", lw=1.25, label="target")
        ax.plot(x, pred, color=color, lw=1.25, label="prediction")
        ax.fill_between(x, true, pred, color=color, alpha=0.16, linewidth=0)
        ax.set_ylabel("x0(t+1)")
        ax.text(
            0.01,
            0.89,
            f"{int(metric['stage'])}. {metric['label']}",
            transform=ax.transAxes,
            ha="left",
            va="top",
            fontsize=9.2,
            fontweight="bold",
        )
        ax.text(
            0.99,
            0.89,
            f"test NRMSE {metric['nrmse']:.3f} | window {seg_nrmse:.3f}",
            transform=ax.transAxes,
            ha="right",
            va="top",
            fontsize=8.6,
            color="#333333",
        )
        ax.grid(True, color="#d9d9d9", lw=0.45, alpha=0.75)

    axes[0].legend(loc="lower right", frameon=False, ncol=2, handlelength=2.5)
    axes[-1].set_xlabel("test time step")
    fig.suptitle(title, fontsize=11.5, fontweight="bold", y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def write_readme(out_dir: Path, metrics: pd.DataFrame, figure_path: Path, csv_path: Path) -> None:
    lines = [
        "# Lorenz-96 prediction ladder plot\n\n",
        "This diagnostic visualizes one held-out Lorenz-96 K=6 test window through the four-stage symmetry-placement ladder.\n",
        "The plot is not an additional statistical test; it is a qualitative companion to the paired 20-seed CSV tables.\n\n",
        "## Stages\n\n",
        metrics[["stage", "model", "label", "nrmse", "feature_dim", "readout_params"]].to_markdown(index=False),
        "\n\n## Files\n\n",
        f"- Figure: `{figure_path.name}`\n",
        f"- Full time-series CSV: `{csv_path.name}`\n",
        f"- Metrics CSV: `lorenz96_prediction_ladder_metrics_{figure_path.stem.split('lorenz96_prediction_ladder_')[-1]}.csv`\n",
    ]
    (out_dir / f"README_lorenz_prediction_ladder_{figure_path.stem.split('_')[-1]}.md").write_text("".join(lines))


def parse_args() -> argparse.Namespace:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--K", type=int, default=6)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--train_size", type=int, default=400)
    parser.add_argument("--n_val", type=int, default=220)
    parser.add_argument("--n_test", type=int, default=420)
    parser.add_argument("--batch_size", type=int, default=180)
    parser.add_argument("--site", type=int, default=0)
    parser.add_argument("--plot_len", type=int, default=160)
    parser.add_argument("--ladder", choices=["stage", "observable"], default="stage")
    parser.add_argument(
        "--out_dir",
        default=str(root / "results_cross_task_ho_ablation_20seeds"),
    )
    parser.add_argument(
        "--paper_gfx_dir",
        default=str(
            Path(__file__).resolve().parents[2]
            / "paper"
            / "v3_final"
            / "symqrc_paper_v3"
            / "gfx"
            / "results"
        ),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.site < 0 or args.site >= args.K:
        raise ValueError(f"--site must be in [0, {args.K - 1}]")

    ladder = FOUR_STAGE_LADDER if args.ladder == "stage" else OBSERVABLE_LADDER
    run_args = rev.make_base_args(args.K, [args.train_size], args.n_val, args.n_test, args.batch_size)
    X, Y, norm = rev.base.prepare_data(run_args)
    predictions, metrics, _ = fit_predictions(
        X,
        Y,
        args.K,
        args.seed,
        args.train_size,
        args.n_val,
        args.n_test,
        args.batch_size,
        ladder,
    )

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = f"K{args.K}_seed{args.seed}_train{args.train_size}_{args.ladder}"
    csv_path = out_dir / f"lorenz96_prediction_ladder_{suffix}.csv"
    metrics_path = out_dir / f"lorenz96_prediction_ladder_metrics_{suffix}.csv"
    fig_path = out_dir / f"lorenz96_prediction_ladder_{suffix}.png"
    paper_name = (
        "lorenz96_k6_prediction_ladder.png"
        if args.ladder == "stage"
        else "lorenz96_k6_observable_ladder.png"
    )
    paper_fig_path = Path(args.paper_gfx_dir) / paper_name

    predictions.to_csv(csv_path, index=False)
    metrics.to_csv(metrics_path, index=False)
    metadata = {
        "dataset": "Lorenz-96",
        "K": args.K,
        "seed": args.seed,
        "train_size": args.train_size,
        "n_val": args.n_val,
        "n_test": args.n_test,
        "site": args.site,
        "plot_len": args.plot_len,
        "ladder": args.ladder,
        "normalization": norm,
    }
    (out_dir / f"lorenz96_prediction_ladder_{suffix}.json").write_text(json.dumps(metadata, indent=2))

    title = (
        f"Lorenz-96 K={args.K}: prediction improves along the symmetry-placement ladder"
        if args.ladder == "stage"
        else f"Lorenz-96 K={args.K}: observable-orbit ablation on the same test window"
    )
    plot_ladder(
        predictions,
        metrics,
        fig_path,
        args.site,
        args.plot_len,
        title,
    )
    paper_fig_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(fig_path, paper_fig_path)
    write_readme(out_dir, metrics, fig_path, csv_path)

    print(metrics.to_string(index=False))
    print(f"wrote {fig_path}")
    print(f"wrote {csv_path}")
    print(f"copied {paper_fig_path}")


if __name__ == "__main__":
    main()
