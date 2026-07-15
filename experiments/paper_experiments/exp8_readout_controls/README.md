# Exp. 8: readout controls (dense readout, rotation augmentation)

Answers two questions the factorial audit leaves open, seed-paired with the
audit (`anchor_0000/1101/1111` rerun bit-identically; see
`run_exp8_readout_controls.py`):

1. **Dense readout** (`dense_aligned`, `dense_scrambled`): every sensor
   regresses on all K*61 channels. It is invariant to the scrambled
   assignment by construction (verified: max |dNRMSE| 5e-08 between the two)
   and reaches +11.85% mean gain vs the untied baseline, against +39.75% for
   the aligned shared readout. The scrambled channels are recoverable in
   principle but not at 100 training steps.
2. **Rotation augmentation** (`aug_untied_0000`, `aug_shared_0000`): the
   untied baseline trained on all K cyclic rotations of the training series
   (K-fold reservoir cost). +37.95% mean; matches alignment on advection and
   Kuramoto-Sivashinsky, stays 5-9% behind on every Lorenz-96 setting
   (BH-adjusted q <= 3.2e-05), and does not repair the shared readout on
   misaligned channels (+7.91%).

3. **Repository checks** (`make_classical_ridge_control.py`): oracle
   reindexing of the scrambled channels reproduces the aligned features
   exactly (asserted per setting), and a shared cyclic ridge on the raw
   five-site patches (six parameters, identical protocol) is written to
   `classical_cyclic_ridge.csv` - competitive on the chaotic tasks,
   73-98% behind the aligned model on advection.

Files: `exp8_trials.csv` (6300 rows: 9 settings x 100 seeds x 7 models),
`exp8_summary.csv` (paired statistics vs the untied baseline and vs the
aligned model, Wilcoxon + Benjamini-Hochberg as in the paper). During a rerun,
the script may create an ignored `exp8_checkpoint.jsonl` scratch file for
resumption. That checkpoint is not part of the archived package because the
merged per-seed rows are committed in `exp8_trials.csv`. Rerun with
`python3 run_exp8_readout_controls.py` from this directory. The defaults
reproduce the committed grid.
