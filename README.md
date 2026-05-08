# Symmetry-aware / Hamiltonian-level QRC code release

This archive contains the code, result CSVs, plots, and LaTeX sources generated for the SymQRC paper draft.

## Recommended starting points

1. `experiments/06_l96_hamiltonian_robust_K6/results_K6_20seeds_final/l96_hamiltonian_symqrc_robust_fast.py`  
   Main robust Lorenz-96 K=6 Hamiltonian-level Sym-QRC experiment.

2. `experiments/09_broad_cross_dataset/scripts/broad_symqrc_validation.py`  
   Broad cross-dataset validation on Lorenz-96, CML, Advection, Burgers, KS, and Mackey-Glass negative control.

3. `experiments/10_final_extensions/symqrc_final_experiments_fast.py`  
   Final extensions used for the v3 paper: K=10 scaling, shot sweep, budget-fair measurement analysis, observable ablation, rollout/VPT diagnostics.

4. `experiments/11_reviewer_strengthening/reviewer_strengthening_experiments.py`
   Reviewer-strengthening experiments for gate-level effective noise, measurement grouping, resource estimates, stronger scaling, Hamiltonian x Observable diagnostics, and cross-dataset evidence classification. The final 20-seed scaling outputs are in `experiments/11_reviewer_strengthening/results_journal_scaling_20seeds/`; the matched 20-seed cross-dataset rerun is in `experiments/11_reviewer_strengthening/results_cross_dataset_20seeds/`.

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
- `experiments/11_reviewer_strengthening/`: reviewer-focused follow-up experiments and resource/noise diagnostics.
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

The strongest current claim is an architecture/mechanism claim, not a hardware-independent quantum-advantage claim: Hamiltonian-level cyclic QRC improves over readout-level cyclic sharing when the measurement layer exposes expressive covariant Pauli-observable orbits plus invariant context. The final saved scaling run uses Lorenz-96 `K=8`, `K=10`, and `K=12`, with 20 paired reservoir seeds for each `K`, training sizes `100,200,400`, and exact, Gaussian 64-shot, and gate-level effective noise conditions. Aggregated gains over the readout-shared baseline are positive in every saved setting, from 2.9% to 10.9%.

Key reviewer-strengthening artifacts:

- `experiments/11_reviewer_strengthening/FINAL_RESULTS.md`
- `experiments/11_reviewer_strengthening/results_journal_scaling_20seeds/journal_scaling_hamrich_aggregate.csv`
- `experiments/11_reviewer_strengthening/results_journal_scaling_20seeds/journal_scaling_hamrich_summary.csv`
- `experiments/11_reviewer_strengthening/results_cross_dataset_20seeds/cross_dataset_20seed_verdict.csv`
- `experiments/11_reviewer_strengthening/results_cross_dataset_20seeds/cross_dataset_20seed_by_noise.csv`
- `experiments/11_reviewer_strengthening/results_journal_scaling_20seeds/resource_estimates.csv`
