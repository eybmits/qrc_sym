# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.065978 | baseline       | --     |      7 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.064226 | +2.66%         | 1/1    |      6 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.06394  | +3.09%         | 1/1    |      4 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.066199 | -0.34%         | 0/1    |      8 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.07294  | -10.55%        | 0/1    |     14 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.066211 | -0.35%         | 0/1    |      9 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.068338 | -3.58%         | 0/1    |     10 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.072201 | -9.43%         | 0/1    |     13 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.063951 | +3.07%         | 1/1    |      5 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.076889 | -16.54%        | 0/1    |     16 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.07077  | -7.26%         | 0/1    |     12 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.056953 | +13.68%        | 1/1    |      2 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.069973 | -6.06%         | 0/1    |     11 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.057622 | +12.66%        | 1/1    |      3 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.074963 | -13.62%        | 0/1    |     15 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.011549 | +82.50%        | 1/1    |      1 |

## Metadata

- dataset: Advection_K12 (K=12)
- seeds: 3
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 205.7
