# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.064032 | baseline       | --     |      5 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.06465  | -0.97%         | 0/1    |      7 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.063313 | +1.12%         | 1/1    |      4 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.065668 | -2.56%         | 0/1    |     10 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.074379 | -16.16%        | 0/1    |     14 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.064078 | -0.07%         | 0/1    |      6 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.064884 | -1.33%         | 0/1    |      8 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.074054 | -15.65%        | 0/1    |     13 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.06523  | -1.87%         | 0/1    |      9 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.074754 | -16.74%        | 0/1    |     15 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.073268 | -14.42%        | 0/1    |     12 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.060377 | +5.71%         | 1/1    |      3 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.071904 | -12.29%        | 0/1    |     11 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.055468 | +13.37%        | 1/1    |      2 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.075472 | -17.87%        | 0/1    |     16 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.012648 | +80.25%        | 1/1    |      1 |

## Metadata

- dataset: Advection_K12 (K=12)
- seeds: 20
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 574.7
