"""Span-versus-basis control: invariant span, wrong basis.

A fixed, seeded orthogonal matrix Q mixes the K sensor slots of every
non-bias channel of the aligned feature tensor. Because Q is invertible,
the measured span is unchanged; because Q is orthogonal, the dense ridge
readout (uniform penalty over all channels) is exactly invariant. But the
mixed features no longer transform by a block permutation under cyclic
shifts, so the shared sensor-wise readout loses the structure it needs.

The contrast isolates the paper's corrected thesis: the information lives
in the invariant span, and observable-orbit completion is the basis whose
induced representation a shared local readout can intertwine.

Writes ``exp8_readout_controls/span_basis_control.csv``; anchors come from
the seed-paired ``exp8_trials.csv``.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd

import datasets as cross
import ehor_factorial_features as ehor
import qrc_experiment_utils as rev
from run_exp1_minimal_orbit_audit import FEATURE_DIM

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "exp8_readout_controls"

NEED, TR, VAL, TEST = 340, 100, 80, 160
MIX_SEED_BASE = 20260712


def orthogonal_mix(k: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(MIX_SEED_BASE + seed)
    q, r = np.linalg.qr(rng.normal(size=(k, k)))
    return q * np.sign(np.diag(r))[None, :]


def apply_mix(features: np.ndarray, q: np.ndarray) -> np.ndarray:
    out = features.copy()
    out[:, :, 1:] = np.einsum("ij,tja->tia", q, features[:, :, 1:])
    return out


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datasets", nargs="+", choices=sorted(cross.DATASETS.keys()),
                        default=list(cross.PAPER_DIGITAL_DATASETS))
    parser.add_argument("--n_seeds", type=int, default=100)
    parser.add_argument("--out_csv", default=str(OUT_DIR / "span_basis_control.csv"))
    args = parser.parse_args(argv)

    tr = np.arange(TR)
    val = np.arange(TR, TR + VAL)
    test = np.arange(TR + VAL, NEED)
    alphas = np.logspace(-8, 4, 12)

    rows = []
    for key in args.datasets:
        display, k, maker = cross.DATASETS[key]
        X_raw, Y_raw, _ = maker(NEED)
        X, Y, _ = cross.normalize_xy(X_raw[:NEED], Y_raw[:NEED], TR)
        cfg = rev.make_base_args(k, [TR], VAL, TEST, 180)

        for seed in range(int(args.n_seeds)):
            qfm = ehor.DecoupledEHQFM(
                k, cfg.patch_offsets, depth=cfg.ham_depth, seed=seed + 11_000,
                encoding_tied=True, hamiltonian_tied=True, observable_orbits=True,
            )
            aligned = qfm.transform_site(X, batch_size=cfg.batch_size)
            mixed = apply_mix(aligned, orthogonal_mix(k, seed))

            pred_s, alpha_s = rev.fit_shared_prediction(mixed, X, Y, tr, val, test, alphas)
            pred_u, alpha_u = rev.fit_untied_prediction(mixed, X, Y, tr, val, test, alphas)
            _, _, design_a = rev.base.select_flat(aligned, Y - X, tr, val, alphas)
            alpha_d, W_d, design_m = rev.base.select_flat(mixed, Y - X, tr, val, alphas)
            dense_mixed = float(rev.base.nrmse(X[test] + design_m[test] @ W_d, Y[test]))

            rows.append({
                "dataset_key": key, "K": int(k), "seed": int(seed),
                "mixed_shared_nrmse": float(rev.base.nrmse(pred_s, Y[test])),
                "mixed_untied_nrmse": float(rev.base.nrmse(pred_u, Y[test])),
                "mixed_dense_nrmse": dense_mixed,
            })
        print(f"[span-basis] {key} done ({args.n_seeds} seeds)", flush=True)

    df = pd.DataFrame(rows)
    out_csv = Path(args.out_csv)
    if out_csv.exists():
        prev = pd.read_csv(out_csv)
        df = pd.concat([prev, df]).drop_duplicates(subset=["dataset_key", "seed"], keep="last")
    df = df.sort_values(["dataset_key", "seed"])
    df.to_csv(out_csv, index=False)

    anchors = pd.read_csv(OUT_DIR / "exp8_trials.csv").pivot_table(
        index=["dataset_key", "seed"], columns="model", values="nrmse")
    j = df.set_index(["dataset_key", "seed"]).join(anchors)
    base = j["anchor_0000"]
    print("\nmean relative gain vs untied baseline (per-pair estimator):")
    for col, label in [("anchor_1111", "aligned shared"), ("mixed_shared_nrmse", "mixed shared"),
                       ("mixed_untied_nrmse", "mixed untied"), ("mixed_dense_nrmse", "mixed dense"),
                       ("dense_aligned", "aligned dense")]:
        rel = ((base - j[col]) / base).groupby(level=0).mean()
        print(f"  {label:<16} mean {100 * rel.mean():+6.1f}%  (min setting {100 * rel.min():+6.1f}%)")
    print("\ndense invariance: max |mixed_dense - dense_aligned| =",
          float((j["mixed_dense_nrmse"] - j["dense_aligned"]).abs().max()))


if __name__ == "__main__":
    main()
