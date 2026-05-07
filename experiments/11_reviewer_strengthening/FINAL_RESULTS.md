# Final reviewer-strengthening results

This file is the compact source-of-truth summary for the reviewer-strengthening
package. The current final result directory is:

`experiments/11_reviewer_strengthening/results_journal_scaling_20seeds/`

## Manuscript-level claim

The supported claim is an architecture/mechanism claim:

> Hamiltonian-level cyclic QRC improves over readout-level cyclic sharing when
> the quantum feature map is paired with expressive covariant Pauli-observable
> orbits and invariant context measurements.

This is not a hardware-independent quantum-advantage claim. The result is framed
as a structured equivariant quantum random-feature mechanism with explicit
measurement and resource accounting.

## Final 20-seed Lorenz-96 scaling result

The final scaling profile uses `K=8`, `K=10`, and `K=12`, with 20 paired
reservoir seeds for each K, train sizes `100,200,400`, and noise conditions
`exact`, `gaussian64`, and `gate_nominal`.

Mean relative gain of `ham_cyclic_rich_context_qrc` over
`readout_shared_sym_qrc`, aggregated over train sizes:

| K | exact | gaussian64 | gate_nominal | mean win rate | CI-positive settings |
|---:|---:|---:|---:|---:|---:|
| 8 | 3.85% | 3.14% | 2.93% | 75.0% | 2/3, 2/3, 2/3 |
| 10 | 10.94% | 9.74% | 8.73% | 85.0%-88.3% | 3/3, 3/3, 3/3 |
| 12 | 9.26% | 8.05% | 7.24% | 85.0% | 3/3, 3/3, 3/3 |

CSV:

- `results_journal_scaling_20seeds/journal_scaling_hamrich_aggregate.csv`
- `results_journal_scaling_20seeds/journal_scaling_hamrich_summary.csv`

## Noise interpretation

The gain remains positive under all saved noise conditions:

- `exact`: noiseless expectation values.
- `gaussian64`: Gaussian finite-shot surrogate at 64 shots.
- `gate_nominal`: gate-level effective model with depolarizing factors,
  amplitude/phase damping surrogates, readout confusion, and optional
  nearest-neighbor crosstalk.

The gate-level model weakens the effect, but does not remove it. The aggregate
gain range over K and noise is 2.9%-10.9%.

CSV/figure:

- `results_journal_scaling_20seeds/noise_trials.csv`
- `results_journal_scaling_20seeds/noise_paired_vs_shared.csv`
- `results_journal_scaling_20seeds/noise_sensitivity.png`

## Measurement grouping and resources

For the rich-context observable set, the feature dimension stays fixed at 61.
The Pauli-basis grouping and depth estimates are:

| K | feature_dim | measurement_groups | native RZZ depth | CNOT depth | 1q gates | native 2q gates | readouts |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 61 | 13 | 22 | 42 | 72 | 24 | 78 |
| 8 | 61 | 11 | 20 | 36 | 96 | 32 | 88 |
| 10 | 61 | 13 | 22 | 42 | 120 | 40 | 130 |
| 12 | 61 | 11 | 20 | 36 | 144 | 48 | 132 |

Files:

- `results_journal_scaling_20seeds/measurement_groups.json`
- `results_journal_scaling_20seeds/resource_estimates.csv`
- `results_journal_scaling_20seeds/resource_report.md`

## Cross-dataset evidence classification

The cross-dataset story is deliberately separated into evidence classes:

- Statistically strong: `Lorenz96_K6_10seeds`,
  `CoupledMapLattice_K6_10seeds`, `Burgers_K6_17seeds`.
- Directional positive: `Lorenz96_K8_4seeds`, `Advection_K6_5seeds`,
  `KuramotoSivashinsky_K8_4seeds`.
- Negative/no systematic gain: `MackeyGlass_wrongCyclic_negative_K8_4seeds`.

CSV:

- `results_journal_scaling_20seeds/cross_dataset_evidence_classification.csv`

## Reproducibility commands

Smoke test:

```bash
python3 experiments/11_reviewer_strengthening/reviewer_strengthening_experiments.py \
  --profile smoke \
  --out_dir /tmp/symqrc_reviewer_smoke
```

Final 20-seed scaling profile:

```bash
python3 experiments/11_reviewer_strengthening/reviewer_strengthening_experiments.py \
  --profile journal_scaling_20seeds \
  --skip_hxo \
  --out_dir experiments/11_reviewer_strengthening/results_journal_scaling_20seeds
```

Checks:

```bash
python3 -m compileall -q experiments/11_reviewer_strengthening
python3 experiments/11_reviewer_strengthening/reviewer_strengthening_experiments.py \
  --check_only \
  --out_dir experiments/11_reviewer_strengthening/results_journal_scaling_20seeds
```

## Manuscript insertion status

Updated in this release:

- `paper/v3_final/symqrc_paper_v3/txt/0_Abstract.tex`
- `paper/v3_final/symqrc_paper_v3/txt/1_Introduction.tex`
- `paper/v3_final/symqrc_paper_v3/txt/5_Experimental-Setup.tex`
- `paper/v3_final/symqrc_paper_v3/txt/6_Evaluation.tex`
- `paper/v3_final/symqrc_paper_v3/txt/7_Discussion.tex`
- `paper/v3_final/symqrc_paper_v3/txt/8_Conclusion.tex`
