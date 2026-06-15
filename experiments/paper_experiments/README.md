# Final Experiments

This directory contains the reproducible experiment package used by the paper.

## Files

- `run_*.py`, `run_*.sh`: experiment entry points.
- `*_statistics.csv`, `*_summary.csv`, `*_trials.csv`: checked result tables.
- `plot_prediction_traces.py`, `plot_publication_figures.py`: paper figure generation.
- `sync_paper_figures.py`: copies selected PDFs into the manuscript `gfx/` directory.
- `validate_package.py`: validates tables, figures, and manifest paths.
- `ARTIFACT_MANIFEST.csv`: machine-readable artifact index.
- `REPRODUCE.md`: reproduction commands.

## Experiment Folders

| Folder | Content |
|---|---|
| `exp1_symmetry_placement_factorial/` | E/H/O/R symmetry-placement factorial. |
| `exp1_symmetry_placement_realistic_k/` | Realistic-K subset for the main paper figure. |
| `exp2_low_data_qrc_vs_esn/` | Low-data QRC versus ESN tables. |
| `exp2_qrc_vs_matched_esn_ks_k8_longtrain/` | KS K=8 matched-ESN support table and figure. |
| `exp3_quantum_feature_map_vs_cyclic_rf/` | Quantum feature map versus cyclic random-feature control. |
| `exp4_measurement_visible_symmetry/` | Measurement-visible symmetry control and hardware pilot artifacts. |
| `exp5_dissipative_spin_ring_validation/` | Dissipative spin-ring support grid. |
| `exp5_dissipative_spin_ring_realistic_k/` | Realistic-K spin-ring support table. |
