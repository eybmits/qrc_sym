"""Two repository checks referenced in the paper's evaluation section.

1. Shared cyclic ridge on raw patches: each sensor's residual is predicted
   from its own five-site patch with one weight vector shared around the
   ring (six trained parameters), under the audit's exact splits,
   standardization, residual targets, ridge grid, and metric. Writes
   ``exp8_readout_controls/classical_cyclic_ridge.csv``.

2. Oracle (canonical) reindexing: applying the inverse of the known
   per-channel scramble permutations to the scrambled features must
   reconstruct the aligned feature tensor exactly; asserted per setting.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

import datasets as cross
import ehor_factorial_features as ehor
import qrc_experiment_utils as rev
from run_exp1_minimal_orbit_audit import FEATURE_DIM, apply_scramble, make_scramble_plan

NEED, TR, VAL, TEST = 340, 100, 80, 160
SCRAMBLE_SEED = 20260624
ROOT = Path(__file__).resolve().parent
EXP8_DIR = ROOT / "exp8_readout_controls"


def main() -> None:
    tr = np.arange(TR)
    val = np.arange(TR, TR + VAL)
    test = np.arange(TR + VAL, NEED)
    alphas = np.logspace(-8, 4, 12)
    exp8 = pd.read_csv(EXP8_DIR / "exp8_trials.csv")

    rows = []
    for key in cross.PAPER_DIGITAL_DATASETS:
        display, k, maker = cross.DATASETS[key]
        X_raw, Y_raw, _ = maker(NEED)
        X, Y, _ = cross.normalize_xy(X_raw[:NEED], Y_raw[:NEED], TR)

        # (1) shared cyclic ridge on the raw five-site patches (+ bias)
        F = np.ones((NEED, k, 6))
        for j, off in enumerate([-2, -1, 0, 1, 2]):
            F[:, :, 1 + j] = np.roll(X, -off, axis=1)
        pred, alpha = rev.fit_shared_prediction(F, X, Y, tr, val, test, alphas)
        n_ridge = float(rev.base.nrmse(pred, Y[test]))

        q = exp8[exp8.dataset_key == key].pivot_table(index="seed", columns="model", values="nrmse")
        rows.append({
            "dataset_key": key,
            "K": int(k),
            "classical_shared_ridge_nrmse": n_ridge,
            "alpha": float(alpha),
            "qrc_baseline_mean": float(q["anchor_0000"].mean()),
            "qrc_aligned_mean": float(q["anchor_1111"].mean()),
            "gain_vs_qrc_baseline_pct": float(100 * ((q["anchor_0000"] - n_ridge) / q["anchor_0000"]).mean()),
            "aligned_gain_vs_classical_pct": float(100 * (n_ridge - q["anchor_1111"].mean()) / n_ridge),
        })

        # (2) oracle reindexing: inverse-permuting scrambled features must
        # reproduce the aligned tensor exactly (seed 0, E=H=1 pipeline)
        cfg = rev.make_base_args(k, [TR], VAL, TEST, 180)
        qfm = ehor.DecoupledEHQFM(
            k, cfg.patch_offsets, depth=cfg.ham_depth, seed=0 + 11_000,
            encoding_tied=True, hamiltonian_tied=True, observable_orbits=True,
        )
        aligned = qfm.transform_site(X, batch_size=180)
        plan = make_scramble_plan(k, FEATURE_DIM, SCRAMBLE_SEED + 11_000 + int(k))
        scrambled = apply_scramble(aligned, plan)
        reindexed = scrambled.copy()
        for d in range(1, FEATURE_DIM):
            reindexed[:, plan[d], d] = scrambled[:, :, d]
        assert np.array_equal(reindexed, aligned), f"oracle reindexing failed for {key}"
        print(f"[controls] {key}: reindexing exact; ridge NRMSE {n_ridge:.4f}")

    df = pd.DataFrame(rows)
    df.to_csv(EXP8_DIR / "classical_cyclic_ridge.csv", index=False)
    print(df[["dataset_key", "classical_shared_ridge_nrmse", "qrc_aligned_mean",
              "aligned_gain_vs_classical_pct"]].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
