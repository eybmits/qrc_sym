"""Readout controls for the E/H/O/R audit: dense readout and rotation augmentation.

Two questions the factorial audit leaves open, both about whether the aligned
model's gain could be obtained without measurement alignment:

(A) Can a maximally flexible linear readout undo the scrambled assignment?
    ``dense_scrambled`` regresses every sensor's output on the full K*61
    feature vector of the E+H-aligned, O-scrambled model (the 1101 features
    with the readout constraint removed). ``dense_aligned`` is the same
    readout on fully aligned features, as a control.

(B) Can classical rotation augmentation substitute for alignment?
    ``aug_untied_0000`` / ``aug_shared_0000`` train the untied baseline's
    readouts on the union of all K cyclic rotations of the training series
    (features recomputed per rotation from the same fixed reservoir);
    validation and test stay unaugmented.

Anchor rows (``anchor_0000``, ``anchor_1101``, ``anchor_1111``) re-run the
corresponding audit cells through the identical current code path and serve
as the within-run comparison points, so every contrast below is paired under
one code state and one numerical environment. ``--verify_anchors`` reports
drift against the shipped exp1_trials.csv (per-cell values are sensitive to
the BLAS/alpha-tie environment; the audit's qualitative contrasts are not).
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Dict, List, Sequence

import numpy as np
import pandas as pd

import datasets as cross
import ehor_factorial_features as ehor
import qrc_experiment_utils as rev
import statistics_utils as stats
from run_exp1_minimal_orbit_audit import FEATURE_DIM, apply_scramble, make_scramble_plan

ROOT = Path(__file__).resolve().parent
AUDIT_DIR = ROOT / "exp1_minimal_orbit_full_61"

MODELS = [
    "anchor_0000",
    "anchor_1101",
    "anchor_1111",
    "dense_scrambled",
    "dense_aligned",
    "aug_untied_0000",
    "aug_shared_0000",
]


def dense_prediction(F: np.ndarray, X: np.ndarray, Y: np.ndarray, tr: np.ndarray, val: np.ndarray, test: np.ndarray, alphas: np.ndarray):
    """Every output regresses on the full K*61 feature vector (shared bias column)."""
    alpha, W, design = rev.base.select_flat(F, Y - X, tr, val, alphas)
    pred_res = design[test] @ W
    return X[test] + pred_res, alpha, design.shape[1] * Y.shape[1]


def augmented_untied_prediction(
    F_rot: List[np.ndarray],
    Xt_rot: List[np.ndarray],
    F0: np.ndarray,
    Yt0: np.ndarray,
    X0: np.ndarray,
    tr: np.ndarray,
    val: np.ndarray,
    test: np.ndarray,
    alphas: np.ndarray,
):
    """Sensor-wise ridge on training rows stacked over all K rotations.

    Alpha is selected on the unaugmented validation trajectory, mirroring the
    audit protocol; test predictions use unaugmented features.
    """
    K = Yt0.shape[1]
    D = F0.shape[-1]
    tr_blocks = [np.concatenate([F[tr, i, :] for F in F_rot], axis=0) for i in range(K)]
    tr_targets = [np.concatenate([Yt[tr, i] for Yt in Xt_rot], axis=0) for i in range(K)]
    best = None
    for a in alphas:
        W = np.empty((K, D))
        pv = np.empty_like(Yt0[val])
        for i in range(K):
            W[i] = rev.base.ridge_fit(tr_blocks[i], tr_targets[i][:, None], a)[:, 0]
            pv[:, i] = F0[val, i, :] @ W[i]
        err = rev.base.nrmse(pv, Yt0[val])
        if best is None or err < best[0]:
            best = (err, a, W)
    _, alpha, W = best
    pred_res = np.empty_like(Yt0[test])
    for i in range(K):
        pred_res[:, i] = F0[test, i, :] @ W[i]
    return X0[test] + pred_res, alpha


def augmented_shared_prediction(
    F_rot: List[np.ndarray],
    Xt_rot: List[np.ndarray],
    F0: np.ndarray,
    Yt0: np.ndarray,
    X0: np.ndarray,
    tr: np.ndarray,
    val: np.ndarray,
    test: np.ndarray,
    alphas: np.ndarray,
):
    """One pooled ridge over (rotation x sensor) training rows."""
    D = F0.shape[-1]
    Xtr = np.concatenate([F[tr].reshape(-1, D) for F in F_rot], axis=0)
    ytr = np.concatenate([Yt[tr].reshape(-1, 1) for Yt in Xt_rot], axis=0)
    Xv = F0[val].reshape(-1, D)
    yv = Yt0[val].reshape(-1, 1)
    best = None
    for a in alphas:
        w = rev.base.ridge_fit(Xtr, ytr, a)
        err = rev.base.nrmse(Xv @ w, yv)
        if best is None or err < best[0]:
            best = (err, a, w)
    _, alpha, w = best
    pred_res = (F0[test].reshape(-1, D) @ w).reshape(len(test), Yt0.shape[1])
    return X0[test] + pred_res, alpha


def compute_trials(args: argparse.Namespace, skip_keys: set) -> pd.DataFrame:
    rows: List[Dict[str, object]] = []
    train_sizes = [int(v) for v in args.train_sizes]
    need = max(train_sizes) + int(args.n_val) + int(args.n_test)
    checkpoint_path = Path(args.out_dir) / "exp8_checkpoint.jsonl"

    for dataset_key in [str(v) for v in args.datasets]:
        display_name, k, maker = cross.DATASETS[dataset_key]
        X_raw, Y_raw, _ = maker(need)
        X, Y, _ = cross.normalize_xy(X_raw[:need], Y_raw[:need], max(train_sizes))
        cfg_args = rev.make_base_args(k, train_sizes, int(args.n_val), int(args.n_test), int(args.batch_size))
        val = np.arange(max(train_sizes), max(train_sizes) + cfg_args.n_val)
        test = np.arange(max(train_sizes) + cfg_args.n_val, max(train_sizes) + cfg_args.n_val + cfg_args.n_test)
        alphas = np.logspace(cfg_args.alpha_min_exp, cfg_args.alpha_max_exp, cfg_args.n_alphas)

        for seed in range(int(args.n_seeds)):
            todo = [
                (m, t) for m in MODELS for t in train_sizes
                if (dataset_key, seed, int(t), m) not in skip_keys
            ]
            if not todo:
                continue
            t_seed = time.time()

            # E=1,H=1 feature pipeline, identical to the audit's (e,h)=(1,1) branch.
            qfm11 = ehor.DecoupledEHQFM(
                k, cfg_args.patch_offsets, depth=cfg_args.ham_depth,
                seed=seed + 10_000 * 1 + 1_000 * 1,
                encoding_tied=True, hamiltonian_tied=True, observable_orbits=True,
            )
            aligned11 = qfm11.transform_site(X, batch_size=cfg_args.batch_size)
            plan11 = make_scramble_plan(k, FEATURE_DIM, int(args.scramble_seed) + 100_000 * seed + 10_000 * 1 + 1_000 * 1 + int(k))
            scrambled11 = apply_scramble(aligned11, plan11)

            # E=0,H=0 baseline pipeline, identical to the audit's (0,0) branch.
            qfm00 = ehor.DecoupledEHQFM(
                k, cfg_args.patch_offsets, depth=cfg_args.ham_depth,
                seed=seed,
                encoding_tied=False, hamiltonian_tied=False, observable_orbits=True,
            )
            plan00 = make_scramble_plan(k, FEATURE_DIM, int(args.scramble_seed) + 100_000 * seed + int(k))
            scrambled00 = apply_scramble(qfm00.transform_site(X, batch_size=cfg_args.batch_size), plan00)

            # Rotation-augmented copies of the baseline features (same reservoir,
            # same measurement assignment, rolled inputs and targets).
            need_aug = any(m.startswith("aug_") for m, _ in todo)
            F_rot, Xt_rot, X_rot = [scrambled00], [Y - X], [X]
            if need_aug:
                for s in range(1, k):
                    Xs = np.roll(X, s, axis=1)
                    Ys = np.roll(Y, s, axis=1)
                    Fs = apply_scramble(qfm00.transform_site(Xs, batch_size=cfg_args.batch_size), plan00)
                    F_rot.append(Fs)
                    Xt_rot.append(Ys - Xs)
                    X_rot.append(Xs)

            for train_size in train_sizes:
                tr = np.arange(int(train_size))
                preds: Dict[str, tuple] = {}
                if ("anchor_0000", train_size) in todo:
                    preds["anchor_0000"] = rev.fit_untied_prediction(scrambled00, X, Y, tr, val, test, alphas) + (FEATURE_DIM * k,)
                if ("anchor_1101", train_size) in todo:
                    preds["anchor_1101"] = rev.fit_shared_prediction(scrambled11, X, Y, tr, val, test, alphas) + (FEATURE_DIM,)
                if ("anchor_1111", train_size) in todo:
                    preds["anchor_1111"] = rev.fit_shared_prediction(aligned11, X, Y, tr, val, test, alphas) + (FEATURE_DIM,)
                if ("dense_scrambled", train_size) in todo:
                    p, a, nparam = dense_prediction(scrambled11, X, Y, tr, val, test, alphas)
                    preds["dense_scrambled"] = (p, a, nparam)
                if ("dense_aligned", train_size) in todo:
                    p, a, nparam = dense_prediction(aligned11, X, Y, tr, val, test, alphas)
                    preds["dense_aligned"] = (p, a, nparam)
                if ("aug_untied_0000", train_size) in todo:
                    p, a = augmented_untied_prediction(F_rot, Xt_rot, scrambled00, Y - X, X, tr, val, test, alphas)
                    preds["aug_untied_0000"] = (p, a, FEATURE_DIM * k)
                if ("aug_shared_0000", train_size) in todo:
                    p, a = augmented_shared_prediction(F_rot, Xt_rot, scrambled00, Y - X, X, tr, val, test, alphas)
                    preds["aug_shared_0000"] = (p, a, FEATURE_DIM)

                for model, (pred, alpha, readout_params) in preds.items():
                    rows.append({
                        "dataset_key": dataset_key,
                        "dataset": display_name,
                        "K": int(k),
                        "seed": int(seed),
                        "train_size": int(train_size),
                        "model": model,
                        "nrmse": float(rev.base.nrmse(pred, Y[test])),
                        "alpha": float(alpha),
                        "feature_dim": FEATURE_DIM,
                        "readout_params": int(readout_params),
                        "augmented_rows": int(train_size) * (k if model.startswith("aug_") else 1),
                    })

            with checkpoint_path.open("a", encoding="utf-8") as fh:
                for row in rows:
                    if row["dataset_key"] == dataset_key and row["seed"] == seed:
                        fh.write(json.dumps(row) + "\n")
            print(f"[exp8] {dataset_key} seed {seed + 1}/{args.n_seeds} ({time.time() - t_seed:.1f}s)", flush=True)

    return pd.DataFrame(rows)


def load_checkpoint(out_dir: Path) -> pd.DataFrame:
    path = out_dir / "exp8_checkpoint.jsonl"
    if not path.exists():
        csv = out_dir / "exp8_trials.csv"
        if csv.exists():
            return pd.read_csv(csv)
        return pd.DataFrame()
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    return pd.DataFrame(rows).drop_duplicates(subset=["dataset_key", "seed", "train_size", "model"], keep="last")


def verify_anchors(trials: pd.DataFrame, atol: float = 1e-9) -> None:
    audit = pd.read_csv(AUDIT_DIR / "exp1_trials.csv")
    audit["config_id"] = audit["config_id"].astype(str).str.zfill(4)
    anchor_map = {"anchor_0000": "0000", "anchor_1101": "1101", "anchor_1111": "1111"}
    checked = mismatched = 0
    for model, cfg in anchor_map.items():
        ours = trials[trials["model"] == model]
        ref = audit[audit["config_id"] == cfg]
        merged = ours.merge(ref, on=["dataset_key", "seed", "train_size"], suffixes=("_new", "_audit"))
        checked += len(merged)
        dev = np.abs(merged["nrmse_new"] - merged["nrmse_audit"])
        mismatched += int((dev > atol).sum())
        if len(merged):
            print(f"  {model}: median |dnrmse| = {np.median(dev):.2e}, max = {dev.max():.2e}")
    if checked == 0:
        raise AssertionError("verify_anchors: no overlapping rows found against exp1_trials.csv")
    print(f"[exp8] anchor drift vs shipped audit: {mismatched}/{checked} rows differ beyond atol={atol} "
          "(expected across numerical environments; exp8 contrasts are paired within this run)")


def aggregate(out_dir: Path) -> None:
    trials = load_checkpoint(out_dir)
    trials = trials.sort_values(["dataset_key", "seed", "train_size", "model"])
    trials.to_csv(out_dir / "exp8_trials.csv", index=False)

    indexed = {m: trials[trials["model"] == m].set_index(["dataset_key", "seed", "train_size"])["nrmse"] for m in MODELS}
    contrasts = [(m, "anchor_0000") for m in MODELS if m != "anchor_0000"]
    contrasts += [("aug_untied_0000", "anchor_1111"), ("dense_scrambled", "anchor_1111"), ("dense_scrambled", "anchor_1101")]
    rows = []
    for ci, (model, baseline_id) in enumerate(contrasts):
        sub, baseline = indexed[model], indexed[baseline_id]
        for dataset_key, group in sub.groupby(level=0):
            b = baseline.loc[group.index]
            s = stats.paired_stats(b.to_numpy(), group.to_numpy(), seed=20260710 + 10_000 * ci)
            rows.append({"dataset_key": dataset_key, "model": model, "baseline": baseline_id, **s})
        b_all = baseline.loc[sub.index]
        s = stats.paired_stats(b_all.to_numpy(), sub.to_numpy(), seed=20260710 + 10_000 * ci)
        rows.append({"dataset_key": "ALL", "model": model, "baseline": baseline_id, **s})
    summary = pd.DataFrame(rows)
    summary = stats.add_q_values(summary)
    summary = stats.add_robust_flag(summary)
    summary["gain_pct"] = summary["relative_gain"].map(stats.format_pct)
    summary["ci95_pct"] = summary.apply(
        lambda r: f"[{stats.format_pct(r.relative_ci95_low)}, {stats.format_pct(r.relative_ci95_high)}]", axis=1
    )
    summary.to_csv(out_dir / "exp8_summary.csv", index=False)
    cols = ["dataset_key", "model", "baseline", "gain_pct", "ci95_pct", "win_rate", "q_value"]
    print(summary[summary["dataset_key"] == "ALL"][cols].to_string(index=False))


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out_dir", default=str(ROOT / "exp8_readout_controls"))
    parser.add_argument("--datasets", nargs="+", choices=sorted(cross.DATASETS.keys()), default=list(cross.PAPER_DIGITAL_DATASETS))
    parser.add_argument("--n_seeds", type=int, default=100)
    parser.add_argument("--train_sizes", type=int, nargs="+", default=[100])
    parser.add_argument("--n_val", type=int, default=80)
    parser.add_argument("--n_test", type=int, default=160)
    parser.add_argument("--batch_size", type=int, default=180)
    parser.add_argument("--scramble_seed", type=int, default=20260624)
    parser.add_argument("--verify_anchors", action="store_true", help="check anchors against exp1_trials.csv and exit")
    parser.add_argument("--aggregate_only", action="store_true")
    args = parser.parse_args(argv)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.aggregate_only:
        aggregate(out_dir)
        return

    done = load_checkpoint(out_dir)
    skip = set()
    if len(done):
        skip = {(r.dataset_key, int(r.seed), int(r.train_size), r.model) for r in done.itertuples(index=False)}
    compute_trials(args, skip)

    trials = load_checkpoint(out_dir)
    if args.verify_anchors:
        verify_anchors(trials)
        return
    aggregate(out_dir)


if __name__ == "__main__":
    main()
