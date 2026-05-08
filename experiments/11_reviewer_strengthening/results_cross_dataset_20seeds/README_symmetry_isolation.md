# Symmetry isolation table

All rows use 20 paired seeds, train sizes `100,200,400`, and noise conditions `exact`, `gaussian64`, and `gate_nominal`. The table separates three effects:

- `readout_vs_local`: readout-only sharing/data pooling against non-shared local readouts.
- `ham_vs_readout`: Hamiltonian-level rich observable model against readout-only sharing.
- `ham_vs_local`: full HamRich stack against the non-shared local baseline.

## Aggregate diagnosis

| Dataset | K | Seeds | readout vs local | HamRich vs readout | HamRich vs local | Interpretation |
|---|---:|---:|---:|---:|---:|---|
| Lorenz-96 | 6 | 20 | +4.14% (9/9) | +12.87% (9/9) | +16.52% (9/9) | clean symmetry-stack support |
| Lorenz-96 | 8 | 20 | -0.03% (4/9) | +3.30% (9/9) | +3.28% (9/9) | clean symmetry-stack support |
| Coupled Map Lattice | 6 | 20 | +7.74% (9/9) | +17.03% (9/9) | +23.45% (9/9) | clean symmetry-stack support |
| Advection | 6 | 20 | +6.65% (4/9) | +41.10% (9/9) | +45.37% (9/9) | clean symmetry-stack support |
| Burgers | 6 | 20 | +87.25% (9/9) | -10.86% (1/9) | +86.95% (9/9) | readout symmetry helps, HamRich does not add over shared |
| Kuramoto-Sivashinsky | 8 | 20 | +10.62% (9/9) | +2.78% (9/9) | +13.23% (9/9) | clean symmetry-stack support |
| Mackey-Glass wrong cyclic | 8 | 20 | -74.98% (0/9) | +4.48% (5/9) | -65.90% (0/9) | wrong-symmetry control: local_untied wins; apparent HamRich gain is only vs bad shared baseline |

## Training-split detail

| Dataset | K | Train | Seeds | readout vs local exact/gauss/gate | HamRich vs readout exact/gauss/gate | HamRich vs local exact/gauss/gate |
|---|---:|---:|---:|---:|---:|---:|
| Lorenz-96 | 6 | 100 | 20 | +6.18% / +5.47% / +5.48% | +15.91% / +11.51% / +10.37% | +21.19% / +16.41% / +15.33% |
| Lorenz-96 | 6 | 200 | 20 | +4.52% / +4.00% / +3.97% | +16.30% / +11.77% / +11.04% | +20.12% / +15.35% / +14.60% |
| Lorenz-96 | 6 | 400 | 20 | +2.65% / +2.45% / +2.51% | +16.03% / +11.82% / +11.10% | +18.29% / +14.02% / +13.37% |
| Lorenz-96 | 8 | 100 | 20 | -0.47% / -0.18% / -0.28% | +3.03% / +2.19% / +2.13% | +2.59% / +2.03% / +1.86% |
| Lorenz-96 | 8 | 200 | 20 | +0.39% / +0.18% / -0.16% | +1.90% / +2.14% / +1.82% | +2.28% / +2.34% / +1.69% |
| Lorenz-96 | 8 | 400 | 20 | +0.04% / +0.26% / -0.07% | +6.61% / +5.09% / +4.83% | +6.65% / +5.35% / +4.76% |
| Coupled Map Lattice | 6 | 100 | 20 | +10.12% / +9.58% / +8.82% | +20.36% / +15.48% / +14.16% | +28.40% / +23.55% / +21.78% |
| Coupled Map Lattice | 6 | 200 | 20 | +8.48% / +8.16% / +7.60% | +21.52% / +16.13% / +14.89% | +28.20% / +22.98% / +21.36% |
| Coupled Map Lattice | 6 | 400 | 20 | +5.96% / +5.66% / +5.31% | +20.85% / +15.58% / +14.33% | +25.56% / +20.37% / +18.87% |
| Advection | 6 | 100 | 20 | +38.85% / +26.97% / +24.25% | +68.41% / +29.41% / +23.77% | +80.98% / +48.70% / +42.46% |
| Advection | 6 | 200 | 20 | -11.39% / -0.55% / +0.05% | +68.46% / +30.33% / +24.79% | +64.71% / +29.93% / +24.83% |
| Advection | 6 | 400 | 20 | -13.12% / -3.00% / -2.17% | +68.67% / +30.70% / +25.32% | +64.41% / +28.61% / +23.68% |
| Burgers | 6 | 100 | 20 | +88.43% / +88.21% / +89.35% | +0.55% / -0.45% / -2.65% | +89.22% / +88.69% / +89.40% |
| Burgers | 6 | 200 | 20 | +91.59% / +92.32% / +91.01% | -3.76% / -9.69% / -5.86% | +91.79% / +91.89% / +91.31% |
| Burgers | 6 | 400 | 20 | +83.57% / +81.46% / +79.34% | -31.45% / -21.13% / -23.29% | +80.12% / +80.21% / +79.91% |
| Kuramoto-Sivashinsky | 8 | 100 | 20 | +23.15% / +23.04% / +22.90% | +1.35% / +0.96% / +1.71% | +24.22% / +23.78% / +24.23% |
| Kuramoto-Sivashinsky | 8 | 200 | 20 | +5.25% / +5.25% / +5.14% | +3.24% / +2.80% / +2.53% | +8.36% / +7.94% / +7.57% |
| Kuramoto-Sivashinsky | 8 | 400 | 20 | +3.90% / +3.61% / +3.34% | +5.08% / +4.08% / +3.25% | +8.88% / +7.59% / +6.54% |
| Mackey-Glass wrong cyclic | 8 | 100 | 20 | -86.88% / -53.36% / -48.92% | +11.71% / -0.40% / -1.14% | -65.57% / -54.23% / -50.80% |
| Mackey-Glass wrong cyclic | 8 | 200 | 20 | -109.60% / -63.12% / -56.64% | +14.47% / +0.46% / -0.96% | -79.97% / -62.64% / -58.41% |
| Mackey-Glass wrong cyclic | 8 | 400 | 20 | -124.34% / -69.39% / -62.54% | +15.70% / +0.97% / -0.46% | -89.94% / -68.01% / -63.55% |
