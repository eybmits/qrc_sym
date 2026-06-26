# WeatherBench2 real-data longitude-ring stress test

This folder documents the real-data stress test used in the QAI manuscript.
The experiment is intentionally scoped: it is not a weather-forecasting
benchmark claim, but a paired QRC-internal test of whether the cyclic
symmetry-placement rule still helps when the task symmetry is only
approximate.

## Dataset

The input is a prepared WeatherBench2/ERA5 NetCDF file with variables
`z500` and `t2m` on a regular latitude-longitude grid. The paper-facing
stress test uses only:

- variable: `z500`, 500-hPa geopotential height
- time range in the local prepared cache: 2015-01-01 00:00 to
  2015-05-31 18:00, 6-hourly
- grid in the local prepared cache: 32 latitudes x 64 longitudes
- sensor ring: `K=8` longitudes `[0, 45, ..., 315]`
- latitude rings: nearest grid points to `[-42, -19, 19, 42, 59]`
- forecast target: 24 hours ahead (`horizon_steps=4` at 6-hour spacing)

The prepared NetCDF is not committed because it is an external dataset cache.
Pass its path explicitly:

```bash
python3 experiments/paper_experiments/run_weatherbench_realdata_spin61.py \
  --prepared_nc /path/to/weatherbench2/prepared.nc
```

The script also checks `WEATHERBENCH_PREPARED_NC` when `--prepared_nc` is not
passed.

## Model comparison

The reported comparison is paired `0000` versus `1111` using the same
61-feature measurement budget:

- reservoir: mean-field dissipative cyclic spin ring, `K=8`
- `0000`: untied encoding, untied ring parameters, non-cyclic scrambled
  observable assignment, untied readout
- `1111`: tied encoding, tied cyclic ring parameters, orbit-consistent
  observable assignment, shared cyclic readout
- baseline scrambling: mean over three non-cyclic observable assignments
- ridge grid: `10^-8` to `10^4`, 12 logarithmic values
- train sizes: `20, 40, 80`
- validation/test: `80/240`
- reservoir seeds: `20`

## Reproduce

From the repository root:

```bash
python3 experiments/paper_experiments/run_weatherbench_realdata_spin61.py \
  --prepared_nc /path/to/weatherbench2/prepared.nc \
  --out_dir experiments/paper_experiments/exp7_weatherbench_realdata_stress
```

For a quick smoke test:

```bash
python3 experiments/paper_experiments/run_weatherbench_realdata_spin61.py \
  --prepared_nc /path/to/weatherbench2/prepared.nc \
  --out_dir /tmp/weatherbench_realdata_smoke \
  --train_sizes 20 \
  --latitudes -42.0 \
  --n_val 20 \
  --n_test 40 \
  --n_seeds 1 \
  --n_scrambles 1
```

## Paper result

`1111` robustly improves over `0000` in every paired trial.

| train | 0000 NRMSE | 1111 NRMSE | gain | win rate |
|---:|---:|---:|---:|---:|
| 20 | 0.6280 | 0.5965 | +4.55% | 100/100 |
| 40 | 0.6096 | 0.5879 | +3.38% | 100/100 |
| 80 | 0.5995 | 0.5814 | +2.77% | 100/100 |
| all | 0.6124 | 0.5886 | +3.56% | 300/300 |

Bootstrap 95% confidence intervals for mean gain:

- all: `[+3.33%, +3.81%]`
- train 20: `[+4.05%, +5.08%]`
- train 40: `[+3.05%, +3.70%]`
- train 80: `[+2.47%, +3.08%]`

Generated files:

- `weatherbench_z500_ring_spin61_trials.csv`: raw `0000` and `1111` rows
- `weatherbench_z500_ring_spin61_paired.csv`: paired gain table
- `weatherbench_z500_ring_spin61_summary.csv`: train-size summary
- `weatherbench_z500_ring_spin61_by_lat_train.csv`: latitude/train breakdown
- `metadata.json`: exact run metadata
