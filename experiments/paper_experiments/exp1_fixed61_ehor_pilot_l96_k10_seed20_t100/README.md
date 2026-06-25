# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.224912 | baseline       | --     |      9 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.223757 | +0.51%         | 1/1    |      8 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.225516 | -0.27%         | 0/1    |     10 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.217171 | +3.44%         | 1/1    |      6 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.239096 | -6.31%         | 0/1    |     16 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.22157  | +1.49%         | 1/1    |      7 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.211506 | +5.96%         | 1/1    |      4 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.23687  | -5.32%         | 0/1    |     13 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.216828 | +3.59%         | 1/1    |      5 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.238863 | -6.20%         | 0/1    |     15 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.237163 | -5.45%         | 0/1    |     14 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.210471 | +6.42%         | 1/1    |      3 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.236094 | -4.97%         | 0/1    |     12 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.207891 | +7.57%         | 1/1    |      2 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.235346 | -4.64%         | 0/1    |     11 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.185488 | +17.53%        | 1/1    |      1 |

## Metadata

- dataset: Lorenz96_K10 (K=10)
- seeds: 20
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 156.5
