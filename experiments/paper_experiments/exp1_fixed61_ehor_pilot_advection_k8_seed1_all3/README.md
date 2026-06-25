# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.067546 | baseline       | --     |      7 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.053457 | +20.86%        | 1/1    |      2 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.070072 | -3.74%         | 0/1    |     12 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.069006 | -2.16%         | 0/1    |      9 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.076312 | -12.98%        | 0/1    |     16 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.067645 | -0.15%         | 0/1    |      8 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.069143 | -2.37%         | 0/1    |     10 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.06996  | -3.57%         | 0/1    |     11 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.057307 | +15.16%        | 1/1    |      5 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.076045 | -12.58%        | 0/1    |     15 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.073563 | -8.91%         | 0/1    |     14 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.054466 | +19.36%        | 1/1    |      3 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.062297 | +7.77%         | 1/1    |      6 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.056664 | +16.11%        | 1/1    |      4 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.070835 | -4.87%         | 0/1    |     13 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.000787 | +98.84%        | 1/1    |      1 |

## Metadata

- dataset: Advection_K8 (K=8)
- seeds: 1
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 3.0
