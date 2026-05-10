# Symmetry-aware / Hamiltonian-level QRC code release

This archive contains the code, result CSVs, plots, and LaTeX sources generated for the SymQRC paper draft.

## Recommended starting points

1. `experiments/06_l96_hamiltonian_robust_K6/results_K6_20seeds_final/l96_hamiltonian_symqrc_robust_fast.py`  
   Main robust Lorenz-96 K=6 Hamiltonian-level Sym-QRC experiment.

2. `experiments/09_broad_cross_dataset/scripts/broad_symqrc_validation.py`  
   Broad cross-dataset validation on Lorenz-96, CML, Advection, Burgers, KS, and Mackey-Glass negative control.

3. `experiments/10_final_extensions/symqrc_final_experiments_fast.py`  
   Final extensions used for the v3 paper: K=10 scaling, shot sweep, budget-fair measurement analysis, observable ablation, rollout/VPT diagnostics.

4. `experiments/11_reviewer_strengthening/README.md`
   Clean final reviewer-strengthening package. It keeps exactly three final experiment lines: the cross-dataset E/H/O/R factorial, the Lorenz-96 K=6 low-data QRC-vs-ESN comparison, and the Lorenz-96 K=6 matched cyclic RF feature-map control.

5. `paper/v3_final/symqrc_paper_v3/`
   Final LaTeX source for the rewritten paper.

## Folder map

- `experiments/00_lorenz63_poc/`: first Lorenz-63 symmetry proof-of-concept.
- `experiments/01_lorenz63_robust/`: robust Lorenz-63 readout-projection and budget-fair checks.
- `experiments/02_mixture_symmetry_breaking/`: mixture of symmetric and raw experts for symmetry breaking.
- `experiments/03_l96_readout_symqrc/`: Lorenz-96 readout-level cyclic sharing experiments.
- `experiments/04_l96_symmetry_layers/`: readout/observable/encoding/Hamiltonian symmetry-placement comparison.
- `experiments/05_l96_hamiltonian_full/`: first full Hamiltonian-level QRC implementation.
- `experiments/06_l96_hamiltonian_robust_K6/`: main robust K=6 Hamiltonian-level results.
- `experiments/07_cross_dataset_initial/`: first cross-dataset pilots.
- `experiments/08_pdebench_burgers_validation/`: periodic Burgers/PDEBench-equation validation.
- `experiments/09_broad_cross_dataset/`: broader cross-dataset validation.
- `experiments/10_final_extensions/`: final additions for the v3 paper.
- `experiments/11_reviewer_strengthening/`: cleaned reviewer-facing Exp. 1/2/3 evidence package.
- `paper/`: v3 LaTeX source and PDFs.
- `raw_packages/`: original zip packages preserved exactly.
- `results/`: selected result directories copied for convenience.

## Environment

Install dependencies with:

```bash
pip install -r requirements.txt
```

The experiments are pure Python/NumPy/SciPy simulations. Large K global statevector experiments can be slow because the Hilbert-space dimension scales as 2^K.

## Notes

The code was written during iterative research exploration. The most polished scripts are the K=6 robust script, the broad cross-dataset script, the final extensions script, and the reviewer-strengthening runner listed above.

## Current reviewer-strengthened claim

The final reviewer package supports two separated claims. First, symmetry-aware
QRC is best understood as a joint placement problem across encoding,
Hamiltonian, observable orbits, and readout: in the cleaned 7-setting
Experiment 1 factorial, full EHOR symmetry is the best saved configuration in
every dataset/K setting. Second, Lorenz-96 `K=6` contains bounded regimes where
the full-symmetry reservoir is sample-efficient against ESNs and where the
Hamiltonian quantum feature map beats matched cyclic random features. These are
not stated as broad quantum-advantage claims.

Key reviewer-strengthening artifacts:

- `experiments/11_reviewer_strengthening/README.md`
- `experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial/experiment_1_cross_dataset_ehor_factorial_compact_summary_formatted.csv`
- `experiments/11_reviewer_strengthening/experiment_1_cross_dataset_ehor_factorial/experiment_1_cross_dataset_ehor_factorial_main_table_formatted.csv`
- `experiments/11_reviewer_strengthening/experiment_2_lorenz96_k6_lowdata_fullsym_vs_esn/experiment_2_lowdata_fullsym_vs_esn_key_table.csv`
- `experiments/11_reviewer_strengthening/experiment_3_lorenz96_k6_h_train_quantum_featuremap_vs_best_rf/experiment_3_k6_robust_positive_cells.csv`
