# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.067655 | baseline       | --     |      9 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.066503 | +1.70%         | 1/1    |      7 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.065902 | +2.59%         | 1/1    |      6 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.068572 | -1.36%         | 0/1    |     11 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.074911 | -10.73%        | 0/1    |     16 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.064816 | +4.20%         | 1/1    |      4 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.068027 | -0.55%         | 0/1    |     10 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.071283 | -5.36%         | 0/1    |     12 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.065332 | +3.43%         | 1/1    |      5 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.074762 | -10.51%        | 0/1    |     15 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.073207 | -8.21%         | 0/1    |     13 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.064677 | +4.40%         | 1/1    |      3 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.066962 | +1.02%         | 1/1    |      8 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.055865 | +17.43%        | 1/1    |      2 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.074043 | -9.44%         | 0/1    |     14 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.001452 | +97.85%        | 1/1    |      1 |

## Metadata

- dataset: Advection_K8 (K=8)
- seeds: 20
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 21.0
