# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.065637 | baseline       | --     |      9 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.063452 | +3.33%         | 1/1    |      5 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.06278  | +4.35%         | 1/1    |      4 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.065296 | +0.52%         | 1/1    |      8 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.073044 | -11.28%        | 0/1    |     13 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.064037 | +2.44%         | 1/1    |      6 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.064216 | +2.16%         | 1/1    |      7 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.072836 | -10.97%        | 0/1    |     12 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.067108 | -2.24%         | 0/1    |     10 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.073902 | -12.59%        | 0/1    |     14 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.074364 | -13.30%        | 0/1    |     15 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.05961  | +9.18%         | 1/1    |      3 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.070454 | -7.34%         | 0/1    |     11 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.057171 | +12.90%        | 1/1    |      2 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.075118 | -14.44%        | 0/1    |     16 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.015373 | +76.58%        | 1/1    |      1 |

## Metadata

- dataset: Advection_K10 (K=10)
- seeds: 20
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 154.1
