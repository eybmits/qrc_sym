# Rich Covariant Observable-Assignment Control

This folder contains the 12-setting matched control for measurement-visible
covariance. Scope: Lorenz-96, Advection, and Kuramoto-Sivashinsky at K=6, 8,
10, and 12.

Both models use the same symmetric Hamiltonian QRC, the same orbit-complete
61-dimensional Pauli feature tensor, the same readout parameter count, and the
same train/validation/test protocol. The control changes only whether the rich
observable channels remain in covariant cyclic order or are reassigned through
fixed non-cyclic site derangements.

Protocol:

- Seeds: 20 paired reservoir seeds.
- Train sizes: 100, 200, 400.
- Validation/test: 220/420.
- Noise condition: exact expectation values.
- Scrambles: 5 fixed non-cyclic derangements per non-bias feature channel.
- Feature dimension/readout parameters: 61/61.

Summary:

- Positive overall settings: 11/12.
- Strict robust-positive overall settings: 11/12.
- Mean overall covariant gain: +31.87%.
- Largest overall gain: Advection_K8 with +96.82% ([+96.27%, +97.35%]).

Files:

- `rich_covariant_vs_noncovariant_overall.csv`: 12-row paired overall table.
- `rich_covariant_vs_noncovariant_by_train.csv`: 36-row train-size table.
- `rich_covariant_vs_noncovariant_paper_table.csv`: compact paper-facing table.
- `rich_covariant_model_summary.csv`: model-level NRMSE summary.
- `plots/fig-rich-covariant-control-12settings.*`: paper-style summary figure.
- Per-dataset folders contain full `exp4_*` trial/statistical files and fixed scramble plans.

Claim boundary: this is not a hardware or quantum-advantage experiment. It is a
matched observable-assignment control showing whether the symmetry-compatible
orbit order remains useful after feature count, Pauli content, locality,
Hamiltonian, and readout are held fixed.
