# Paper Experiments

This directory is the active, paper-facing experiment package for
`Exploiting Symmetry in Quantum Reservoir Computing`.

It contains checked CSVs, deterministic figure/table renderers, manifests,
checksums, and validators. The manuscript uses this package as the audit trail
for its QRC-internal symmetry-placement claim.

## Main Entry Points

- `plot_prediction_traces.py`: renders the representative forecast-trace figure.
- `plot_publication_figures.py`: renders the digital ablation and O-budget figures.
- `sync_paper_figures.py`: copies selected PDFs into `paper/qai2026/gfx/`.
- `make_paper_tables.py`: generates checked LaTeX tables from CSV summaries.
- `run_exp1_fixed61_ehor_pilot.py`: reruns the fixed-61 E/H/O/R pilot used to build the current Fig. 2/Table III artifact family.
- `run_exp1_minimal_orbit_audit.py`: legacy reduced-observable E/H/O/R audit retained for comparison; it is not the current paper-facing audit.
- `run_exp4_ibm_k8_10seed_hardware.py`: runs and aggregates the Advection K=8 IBM hardware validation at seed-level statistical units.
- `run_weatherbench_realdata_spin61.py`: reruns the ERA5/WeatherBench2 z500 longitude-ring Ring-Spin61 stress test.
- `write_artifact_checksums.py`: writes the artifact checksum ledger.
- `validate_package.py`: verifies row counts, required artifacts, figures, and generated tables.
- `REPRODUCE.md`: complete rebuild and validation commands.

## Experiment Folders

| Folder | Content |
|---|---|
| `exp1_minimal_orbit_full_61/` | Current fixed-budget 61-feature E/H/O/R audit used for Fig. 2 and Table III. |
| `exp1_minimal_orbit_full/` | Legacy reduced-observable E/H/O/R audit retained for comparison, not used for current Fig. 2/Table III claims. |
| `exp1_symmetry_placement_factorial/` | Legacy rich-O E/H/O/R factorial retained for audit. |
| `exp1_symmetry_placement_realistic_k/` | Legacy realistic-K digital sweep retained for audit. |
| `exp4_measurement_visible_symmetry/` | Measurement-visible symmetry control and hardware-validation artifacts. |
| `exp5_dissipative_spin_ring_realistic_k/` | Realistic-K dissipative spin-ring support table. |
| `exp5_dissipative_spin_ring_validation/` | Broader spin-ring validation grid retained for audit. |
| `exp6_measurement_budget_control/` | Equal-budget O-layer control at fixed E=H=R=1. |
| `exp7_weatherbench_realdata_stress/` | ERA5/WeatherBench2 z500 longitude-ring real-data stress test for 0000 vs 1111. |
| `exp2_*`, `exp3_*` | Retained classical-control audit artifacts; not foregrounded in the current QAI manuscript. |

## Active Paper Outputs

The active manuscript source is `paper/qai2026/main.tex`. Paper-facing figures
are listed in `publication_figures/FIGURE_REFERENCES.md`; generated tables are
written to `paper/qai2026/txt/`.
