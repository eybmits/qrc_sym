# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.026379 | baseline       | --     |     14 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.025825 | +2.10%         | 1/1    |     13 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.027028 | -2.46%         | 0/1    |     16 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.024351 | +7.69%         | 1/1    |      9 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.017204 | +34.78%        | 1/1    |      1 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.026929 | -2.09%         | 0/1    |     15 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.024857 | +5.77%         | 1/1    |     10 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.018722 | +29.03%        | 1/1    |      8 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.024967 | +5.35%         | 1/1    |     12 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.017386 | +34.09%        | 1/1    |      3 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.01757  | +33.39%        | 1/1    |      6 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.024927 | +5.50%         | 1/1    |     11 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.017557 | +33.44%        | 1/1    |      5 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.017407 | +34.01%        | 1/1    |      4 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.017382 | +34.11%        | 1/1    |      2 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.018544 | +29.70%        | 1/1    |      7 |

## Metadata

- dataset: KuramotoSivashinsky_K12 (K=12)
- seeds: 20
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 588.6
