#!/usr/bin/env python3
"""Cluster-robust (hierarchical bootstrap) statistics for the WeatherBench2
z500 longitude-ring data-efficiency sweep.

Independence structure: the 100 reservoir seed indices are the independent
replication unit. The same seed pair (untied rng(220000+s), tied
rng(231000+s)) is reused at every train size and every latitude, so
latitude bands and train sizes are dependent within a seed. The correct
cluster bootstrap therefore resamples SEEDS with replacement and pools all
gains belonging to the drawn seeds.

Outputs:
 (1) full 10-80 sweep pooled mean gain + seed-cluster bootstrap 95% CI
 (2) conservative train in {20,40,80} subset, same method
 (3) per-seed pooled gains: min / max / fraction positive
 (4) sensitivity: same bootstrap but resampling the 5 latitude bands
 plus an explicit check that seeds are shared across latitudes/train sizes.
"""

import numpy as np
import pandas as pd

from pathlib import Path

CSV = str(Path(__file__).resolve().parent / "exp7_weatherbench_realdata_stress"
          / "dataefficiency" / "datasweep_paired.csv")
N_BOOT = 10_000
RNG_SEED = 20260710

df = pd.read_csv(CSV, dtype={"config": str})
comp = df[df["config"] == "1111"].copy()  # one paired comparison per row
assert len(comp) == 3500, len(comp)

# ---------------------------------------------------------------- seed sharing
# Is seed s at latitude A the same seed index (=> same reservoir draw, since
# reservoir params derive only from rng(220000+s)/rng(231000+s)) as at lat B?
lats = np.sort(comp["actual_lat"].unique())
trains = np.sort(comp["train_size"].unique())
seed_sets = {lat: set(comp.loc[comp["actual_lat"] == lat, "seed"]) for lat in lats}
same_across_lat = all(seed_sets[lat] == seed_sets[lats[0]] for lat in lats)
seed_sets_t = {t: set(comp.loc[comp["train_size"] == t, "seed"]) for t in trains}
same_across_train = all(seed_sets_t[t] == seed_sets_t[trains[0]] for t in trains)
cell_counts = comp.groupby(["train_size", "actual_lat", "seed"]).size()
balanced = (cell_counts == 1).all()
n_seeds = comp["seed"].nunique()

print("=== seed-sharing check ===")
print(f"latitudes: {list(lats)}")
print(f"train sizes: {list(trains)}")
print(f"unique seeds: {n_seeds} (range {comp['seed'].min()}-{comp['seed'].max()})")
print(f"identical seed set at every latitude:  {same_across_lat}")
print(f"identical seed set at every train size: {same_across_train}")
print(f"exactly one comparison per (train,lat,seed) cell: {balanced}")
print("=> seed s at latitude A and latitude B is the SAME seed index, hence the")
print("   same reservoir-parameter pair (params depend only on the seed-derived")
print("   RNG streams, not on latitude/train size). Seeds are the only")
print("   independent replication unit; 35 gains share each seed.\n")


def seed_cluster_bootstrap(sub: pd.DataFrame, rng: np.random.Generator,
                           n_boot: int = N_BOOT):
    """Resample seed clusters with replacement; statistic = pooled mean gain.

    Design is balanced (every seed has the same number of rows), so the pooled
    mean over resampled clusters equals the mean of the drawn seeds' per-seed
    means.
    """
    per_seed = sub.groupby("seed")["gain"].mean()
    vals = per_seed.to_numpy()
    n = len(vals)
    idx = rng.integers(0, n, size=(n_boot, n))
    boot = vals[idx].mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return sub["gain"].mean(), lo, hi, per_seed


def lat_cluster_bootstrap(sub: pd.DataFrame, rng: np.random.Generator,
                          n_boot: int = N_BOOT):
    """Sensitivity: resample the latitude bands with replacement instead."""
    per_lat = sub.groupby("actual_lat")["gain"].mean()
    vals = per_lat.to_numpy()
    n = len(vals)
    idx = rng.integers(0, n, size=(n_boot, n))
    boot = vals[idx].mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return sub["gain"].mean(), lo, hi, per_lat


rng = np.random.default_rng(RNG_SEED)

# (1) full sweep, seed clusters
m1, lo1, hi1, per_seed_full = seed_cluster_bootstrap(comp, rng)
print("=== (1) full 10-80 sweep, seed-cluster bootstrap (n=3500, 100 seeds) ===")
print(f"pooled mean gain: {m1*100:+.3f}%   95% CI [{lo1*100:+.3f}%, {hi1*100:+.3f}%]"
      f"   ({N_BOOT} resamples, numpy seed {RNG_SEED})\n")

# (2) conservative {20,40,80} subset, seed clusters
cons = comp[comp["train_size"].isin([20, 40, 80])]
assert len(cons) == 1500
m2, lo2, hi2, per_seed_cons = seed_cluster_bootstrap(cons, rng)
print("=== (2) conservative train in {20,40,80}, seed-cluster bootstrap (n=1500) ===")
print(f"pooled mean gain: {m2*100:+.3f}%   95% CI [{lo2*100:+.3f}%, {hi2*100:+.3f}%]\n")

# (3) per-seed pooled gains (full sweep, 35 comparisons per seed)
frac_pos = (per_seed_full > 0).mean()
n_pos = int((per_seed_full > 0).sum())
print("=== (3) per-seed pooled gains, full sweep (35 comparisons per seed) ===")
print(f"min: {per_seed_full.min()*100:+.3f}% (seed {per_seed_full.idxmin()})   "
      f"max: {per_seed_full.max()*100:+.3f}% (seed {per_seed_full.idxmax()})")
print(f"seeds with positive pooled gain: {n_pos}/{len(per_seed_full)} "
      f"({frac_pos*100:.1f}%)")
fp_c = (per_seed_cons > 0).mean()
print(f"[conservative subset: min {per_seed_cons.min()*100:+.3f}%, "
      f"max {per_seed_cons.max()*100:+.3f}%, positive "
      f"{int((per_seed_cons > 0).sum())}/{len(per_seed_cons)} ({fp_c*100:.1f}%)]\n")

# (4) sensitivity: resample latitudes instead of seeds
m4, lo4, hi4, per_lat_full = lat_cluster_bootstrap(comp, rng)
m4c, lo4c, hi4c, per_lat_cons = lat_cluster_bootstrap(cons, rng)
print("=== (4) sensitivity: latitude-cluster bootstrap (5 clusters only) ===")
print(f"full sweep:    mean {m4*100:+.3f}%   95% CI [{lo4*100:+.3f}%, {hi4*100:+.3f}%]")
print(f"conservative:  mean {m4c*100:+.3f}%   95% CI [{lo4c*100:+.3f}%, {hi4c*100:+.3f}%]")
print("per-latitude pooled means (full sweep):")
for lat, v in per_lat_full.items():
    print(f"  lat {lat:+8.4f}: {v*100:+.3f}%")
print("(only 5 latitude clusters -> percentile CI is coarse; reported as sensitivity only)")
