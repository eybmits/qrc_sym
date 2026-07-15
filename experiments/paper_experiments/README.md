# Paper Experiments

Active experiment package for *Exploiting Symmetry in Quantum Reservoir
Computing*: the figure/table scripts, the experiment runners, and the checked CSV
summaries that back the reported results.

The primary six-page paper uses Figs. 1--3 and no tables. The extended eight-page
edition additionally uses Figs. 4--5 and the generated tables below.

## Figure and table scripts

- `plot_equivariance_demo.py` — Fig. 2, the equivariance demonstration.
- `plot_publication_figures.py` — Fig. 3 (fixed-budget E/H/O/R audit) and Fig. 4
  (equal-budget O-layer control).
- `plot_weatherbench_dataefficiency.py` — Fig. 5, the WeatherBench data-efficiency
  curve.
- `make_paper_tables.py` — generates the checked LaTeX tables from CSV summaries.
- `sync_paper_figures.py` — copies regenerated figure PDFs into `paper/qai2026/gfx/`.

## Experiment runners

- `run_exp1_minimal_orbit_audit.py` — the canonical fixed-61 E/H/O/R audit
  behind Table III and Fig. 3. `run_all_final_experiments.sh` records the full
  paper invocation.
- `run_exp1_fixed61_ehor_pilot.py` — a quick one-dataset smoke test of the same
  switch structure. It is not the source of the paper-wide audit.
- `run_exp4_ibm_k8_10seed_hardware.py` — runs and aggregates the Advection K=8 IBM
  hardware validation at seed-level statistical units.
- `run_exp6_measurement_budget_control.py` — the equal-budget O-layer control.
- `run_exp8_readout_controls.py` — dense-readout and rotation-augmentation controls.
- `make_classical_ridge_control.py` — oracle-reindexing check and classical cyclic-ridge reference.
- `make_span_basis_control.py` — span-versus-basis control (orthogonal slot recombination).
- `weatherbench_seed_bootstrap.py` — seed-cluster bootstrap for the WeatherBench intervals.
- `weatherbench_statistics.py` — shared seed-cluster bootstrap implementation.
- `prepare_weatherbench2_subset.py` — reconstructs and verifies the exact public
  WeatherBench2 NetCDF subset.
- `run_weatherbench_realdata_spin61.py` — the ERA5/WeatherBench2 z500 stress test.

The `run_realistic_k_experiments.sh` helper drives the realistic-K spin-ring and
O-budget runs; `run_all_final_experiments.sh` reruns the digital audit from
scratch. Reruns require substantial compute (and, for hardware, IBM credentials).

## Experiment folders (checked summaries)

| Folder | Content |
|---|---|
| `exp1_minimal_orbit_full_61/` | Fixed-budget 61-feature E/H/O/R audit (Table III, Fig. 3). |
| `exp4_measurement_visible_symmetry/` | Measurement-visible control and the IBM K=8 hardware-validation outputs (per-seed raw counts, calibration, provenance, seed-level summary). |
| `exp5_dissipative_spin_ring_realistic_k/` | Realistic-K dissipative spin-ring support table. |
| `exp6_measurement_budget_control/` | Equal-budget O-layer control at fixed E=H=R=1 (Fig. 4). |
| `exp7_weatherbench_realdata_stress/` | ERA5/WeatherBench2 z500 real-data stress test (Fig. 5). |
| `exp8_readout_controls/` | Dense-readout, rotation-augmentation, and span/basis controls. |

See `REPRODUCE.md` for the full rebuild and rerun commands.
