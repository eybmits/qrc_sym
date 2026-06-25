# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.071141 | baseline       | --     |     11 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.063194 | +11.17%        | 1/1    |      7 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.068076 | +4.31%         | 1/1    |      8 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.071591 | -0.63%         | 0/1    |     12 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.075517 | -6.15%         | 0/1    |     16 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.062384 | +12.31%        | 1/1    |      5 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.06926  | +2.64%         | 1/1    |      9 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.071679 | -0.76%         | 0/1    |     13 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.06069  | +14.69%        | 1/1    |      4 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.073597 | -3.45%         | 0/1    |     14 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.070422 | +1.01%         | 1/1    |     10 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.059795 | +15.95%        | 1/1    |      3 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.062559 | +12.06%        | 1/1    |      6 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.054099 | +23.95%        | 1/1    |      2 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.073813 | -3.76%         | 0/1    |     15 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.00106  | +98.51%        | 1/1    |      1 |

## Metadata

- dataset: Advection_K8 (K=8)
- seeds: 3
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 5.0
