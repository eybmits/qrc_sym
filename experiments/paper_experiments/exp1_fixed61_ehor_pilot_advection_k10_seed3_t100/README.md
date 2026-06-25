# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.067443 | baseline       | --     |      9 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.064156 | +4.87%         | 1/1    |      7 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.059699 | +11.48%        | 1/1    |      3 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.064432 | +4.47%         | 1/1    |      8 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.071483 | -5.99%         | 0/1    |     13 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.06347  | +5.89%         | 1/1    |      6 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.069003 | -2.31%         | 0/1    |     11 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.071121 | -5.45%         | 0/1    |     12 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.062551 | +7.25%         | 1/1    |      5 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.072825 | -7.98%         | 0/1    |     14 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.074117 | -9.90%         | 0/1    |     15 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.060263 | +10.65%        | 1/1    |      4 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.068623 | -1.75%         | 0/1    |     10 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.054889 | +18.61%        | 1/1    |      2 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.075603 | -12.10%        | 0/1    |     16 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.014995 | +77.77%        | 1/1    |      1 |

## Metadata

- dataset: Advection_K10 (K=10)
- seeds: 3
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 82.6
