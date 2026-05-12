# SymQRC final reviewer package

This repository is the minimal reproducibility package for the final
symmetry-aware quantum reservoir computing reviewer experiments.

The source of truth is:

- `experiments/final_reviewer_experiments/`
- `paper/v3_final/symqrc_paper_v3/`

Older pilot experiments, raw zip archives, copied result folders, and
superseded paper versions were removed from the final branch so that the repo
has one clear experimental line.

## Final Experiments

| Experiment | Scope | Main folder |
|---|---|---|
| Exp. 1 | Cross-dataset `2^4` Encoding/Hamiltonian/Observable/Readout factorial, 7 dataset/K settings, 20 seeds, train `100/200/400`. | `experiments/final_reviewer_experiments/exp1_symmetry_placement_factorial/` |
| Exp. 2 | Cross-dataset low-data full-symmetry QRC versus ESN grid, 7 dataset/K settings, 20 seeds, train `10..100`. | `experiments/final_reviewer_experiments/exp2_low_data_qrc_vs_esn/` |
| Exp. 3 | Cross-dataset horizon/train quantum feature-map versus matched cyclic random features, 7 dataset/K settings, 20 seeds, horizons `1..30`. | `experiments/final_reviewer_experiments/exp3_quantum_feature_map_vs_cyclic_rf/` |

The seven dataset/K settings are:

- `Lorenz96_K6`
- `Lorenz96_K8`
- `Lorenz96_K10`
- `Lorenz96_K12`
- `CoupledMapLattice_K6`
- `Advection_K6`
- `KuramotoSivashinsky_K8`

## Reproduce

Install dependencies:

```bash
pip install -r requirements.txt
```

Validate the saved package:

```bash
python3 experiments/final_reviewer_experiments/plot_publication_figures.py
python3 -m compileall -q experiments/final_reviewer_experiments
python3 experiments/final_reviewer_experiments/validate_package.py
```

Expected final line:

```text
final reviewer package validation passed
```

For exact rerun commands, artifact names, statistical-test definitions, and
claim boundaries, start here:

```text
experiments/final_reviewer_experiments/REPRODUCE.md
experiments/final_reviewer_experiments/FINAL_REPORT.md
experiments/final_reviewer_experiments/ARTIFACT_MANIFEST.csv
```

## Claim Boundary

The final package supports two separated claims:

1. Symmetry-aware QRC is best understood as a joint placement problem across
   encoding, Hamiltonian dynamics, observable orbits, and readout.
2. Matched quantum feature-map gains are bounded, cell-level results against a
   cyclic random-feature control with the same feature count, shared readout,
   ridge protocol, seeds, splits, and candidate-selection budget.

The repo does not claim hardware execution, noise robustness, or general
quantum advantage.
