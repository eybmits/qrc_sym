# WeatherBench2 real-data longitude-ring stress test

This folder documents the real-data stress test used in the QAI manuscript.
It is a paired QRC-internal test of the cyclic symmetry-placement rule when the
task symmetry is approximate. It is not a general weather-forecasting
benchmark.

## Exact dataset subset

The preparation script reads the public WeatherBench2 ERA5 six-hourly Zarr
archive

```text
gs://weatherbench2/datasets/era5/1959-2023_01_10-6h-64x32_equiangular_conservative.zarr
```

and writes `prepared.nc` with the following exact selection.

- Source variables are `2m_temperature` and `geopotential` at level 500.
- Output variables are named `t2m` and `z500`.
- The inclusive time window is 2015-01-01 00:00 through 2015-05-31 18:00.
- The cadence is six hours and the resulting dimensions are 604 times by 32
  latitudes by 64 longitudes.
- The archived reference cache has SHA256
  `1885148589e452f199fc4fbc53c3e7fd9fc4d8065342f6e0c0219c65701b5e5c`.

The NetCDF cache is not committed because it is a slice of an external
dataset. Preparing it requires `xarray`, `zarr`, `gcsfs`, `dask`, and `scipy`.
From the repository root, run

```bash
python3 experiments/paper_experiments/prepare_weatherbench2_subset.py \
  --output /path/to/weatherbench2/prepared.nc \
  --verify-checksum
```

To verify an existing cache without opening the remote Zarr archive, run

```bash
python3 experiments/paper_experiments/prepare_weatherbench2_subset.py \
  --output /path/to/weatherbench2/prepared.nc \
  --verify-only
```

The script explicitly writes NetCDF3 64-bit-offset format with SciPy to make
the reference checksum reproducible. A checksum mismatch means that the file
is not byte-identical to the archived cache. Inspect the reported selection,
dimensions, dependency versions, and serialization backend before treating a
numerically equivalent file as the same artifact.

## Forecasting setup

The paper-facing stress test uses `z500` and the following fixed design.

- The sensor ring contains `K=8` longitudes at 0, 45, through 315 degrees.
- The latitude rings are the nearest grid points to -42, -19, 19, 42, and 59
  degrees.
- The target is 24 hours ahead, or four six-hour steps.
- Training sizes are 10, 15, 20, 30, 40, 60, and 80 steps.
- Validation and test lengths are 80 and 240 steps.
- The experiment uses 100 reservoir seeds and three fixed non-cyclic
  observable scrambles for the baseline.
- Ridge selection uses 12 logarithmically spaced values from `10^-8` through
  `10^4`.
- Both configurations expose the same 61-feature measurement budget.

Configuration `0000` uses untied encoding, untied ring parameters,
non-cyclic scrambled observable assignments, and untied readouts.
Configuration `1111` uses tied encoding, tied cyclic ring parameters,
orbit-consistent observables, and a shared cyclic readout. Each row compares
the two configurations at the same training size, latitude, and seed.

## Reproduce the full sweep

The command below spells out all paper-facing values even though they are also
the runner defaults.

```bash
python3 experiments/paper_experiments/run_weatherbench_realdata_spin61.py \
  --prepared_nc /path/to/weatherbench2/prepared.nc \
  --out_dir /tmp/qrc_weatherbench_full \
  --train_sizes 10 15 20 30 40 60 80 \
  --latitudes -42 -19 19 42 59 \
  --n_val 80 \
  --n_test 240 \
  --n_seeds 100 \
  --n_scrambles 3
```

The runner records the input checksum and the complete run configuration in
`metadata.json`. Its paired output is
`weatherbench_z500_ring_spin61_paired.csv`. The checked paper-figure input is
`dataefficiency/datasweep_paired.csv`, which uses the same schema and full
seven-size design. Run the plotting script to regenerate the figure and the
machine-readable statistical summary.

```bash
python3 experiments/paper_experiments/plot_weatherbench_dataefficiency.py
```

For a quick functional check rather than a paper reproduction, run

```bash
python3 experiments/paper_experiments/run_weatherbench_realdata_spin61.py \
  --prepared_nc /path/to/weatherbench2/prepared.nc \
  --out_dir /tmp/qrc_weatherbench_smoke \
  --train_sizes 20 \
  --latitudes -42 \
  --n_val 20 \
  --n_test 40 \
  --n_seeds 1 \
  --n_scrambles 1
```

## Checked results and uncertainty

Across the complete 10 through 80 sweep, the aligned configuration improves
over the baseline by 5.608 percent on average. A percentile bootstrap that
resamples all observations belonging to a reservoir seed as one cluster gives
a 95 percent interval of 5.566 to 5.651 percent. All 100 seed-level pooled
gains are positive.

| training steps | paired comparisons | mean gain |
|---:|---:|---:|
| 10 | 500 | 11.374% |
| 15 | 500 | 8.547% |
| 20 | 500 | 4.522% |
| 30 | 500 | 4.434% |
| 40 | 500 | 3.507% |
| 60 | 500 | 4.041% |
| 80 | 500 | 2.834% |
| full sweep | 3500 | 5.608% |

The conservative subset at training sizes 20, 40, and 80 is taken from this
same 100-seed full sweep. It is not a separate 20-seed experiment. Its mean
gain is 3.621 percent with a seed-cluster bootstrap 95 percent interval of
3.578 to 3.663 percent.

Seed indices are reused across all latitude rings and training sizes, so the
3500 rows are not independent replicates. The independent experimental unit
for the reported interval is the reservoir seed. These intervals quantify
variation across the 100 reservoir draws conditional on the fixed 2015 data
window and selected latitude rings. They do not quantify uncertainty across
years, independent weather regimes, or climates.

## Output files

The runner writes the following files in its output directory.

- `weatherbench_z500_ring_spin61_trials.csv` contains raw `0000` and `1111`
  results.
- `weatherbench_z500_ring_spin61_paired.csv` contains paired gains.
- `weatherbench_z500_ring_spin61_summary.csv` contains seed-cluster confidence
  intervals by training size and for the complete requested sweep.
- `weatherbench_z500_ring_spin61_by_lat_train.csv` contains latitude and
  training-size breakdowns.
- `metadata.json` records the exact parameters, source, cache checksum, and
  bootstrap method.

The plotting script writes
`dataefficiency/datasweep_seed_cluster_summary.json`. The independent audit
script `weatherbench_seed_bootstrap.py` reports the same full-sweep and
conservative statistics plus latitude-cluster sensitivity results.
