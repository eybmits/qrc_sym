# SymQRC final reviewer package

This repository is the minimal reproducibility package for the final
symmetry-aware quantum reservoir computing reviewer experiments.

The source of truth is:

- `experiments/11_reviewer_strengthening/`
- `paper/v3_final/symqrc_paper_v3/`

Older pilot experiments, raw zip archives, copied result folders, and
superseded paper versions were removed from the final branch so that the repo
has one clear experimental line.

## Final Experiments

| Experiment | Scope | Main folder |
|---|---|---|
| Exp. 1 | Cross-dataset `2^4` Encoding/Hamiltonian/Observable/Readout factorial, 7 dataset/K settings, 20 seeds, train `100/200/400`. | `experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial/` |
| Exp. 2 | Cross-dataset low-data full-symmetry QRC versus ESN grid, 7 dataset/K settings, 20 seeds, train `10..100`. | `experiments/11_reviewer_strengthening/experiment_2_cross_dataset_lowdata_fullsym_vs_esn/` |
| Exp. 3 | Cross-dataset horizon/train quantum feature-map versus matched cyclic random features, 7 dataset/K settings, 20 seeds, horizons `1..30`. | `experiments/11_reviewer_strengthening/experiment_3_cross_dataset_h_train_quantum_featuremap_vs_best_rf/` |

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
python3 -m compileall -q experiments/11_reviewer_strengthening
python3 experiments/11_reviewer_strengthening/validate_final_package.py
```

Expected final line:

```text
final reviewer package validation passed
```

For exact rerun commands, artifact names, statistical-test definitions, and
claim boundaries, start here:

```text
experiments/11_reviewer_strengthening/REPRODUCE.md
experiments/11_reviewer_strengthening/FINAL_EXPERIMENT_REPORT.md
experiments/11_reviewer_strengthening/RESULTS_MANIFEST.csv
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
