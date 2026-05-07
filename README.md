# Symmetry-aware / Hamiltonian-level QRC code release

This archive contains the code, result CSVs, plots, and LaTeX sources generated for the SymQRC paper draft.

## Recommended starting points

1. `experiments/06_l96_hamiltonian_robust_K6/results_K6_20seeds_final/l96_hamiltonian_symqrc_robust_fast.py`  
   Main robust Lorenz-96 K=6 Hamiltonian-level Sym-QRC experiment.

2. `experiments/09_broad_cross_dataset/scripts/broad_symqrc_validation.py`  
   Broad cross-dataset validation on Lorenz-96, CML, Advection, Burgers, KS, and Mackey-Glass negative control.

3. `experiments/10_final_extensions/symqrc_final_experiments_fast.py`  
   Final extensions used for the v3 paper: K=10 scaling, shot sweep, budget-fair measurement analysis, observable ablation, rollout/VPT diagnostics.

4. `paper/v3_final/symqrc_paper_v3/`  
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

The code was written during iterative research exploration. The most polished scripts are the K=6 robust script, the broad cross-dataset script, and the final extensions script listed above.
