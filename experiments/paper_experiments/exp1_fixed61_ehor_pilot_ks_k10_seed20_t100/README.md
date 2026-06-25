# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.02511  | baseline       | --     |      9 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.025976 | -3.45%         | 0/1    |     11 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.026653 | -6.14%         | 0/1    |     14 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.026665 | -6.19%         | 0/1    |     15 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.019226 | +23.43%        | 1/1    |      7 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.026014 | -3.60%         | 0/1    |     12 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.025218 | -0.43%         | 0/1    |     10 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.018653 | +25.72%        | 1/1    |      6 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.027762 | -10.56%        | 0/1    |     16 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.018065 | +28.06%        | 1/1    |      2 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.018054 | +28.10%        | 1/1    |      1 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.026186 | -4.29%         | 0/1    |     13 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.018474 | +26.43%        | 1/1    |      4 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.01944  | +22.58%        | 1/1    |      8 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.018115 | +27.86%        | 1/1    |      3 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.018623 | +25.83%        | 1/1    |      5 |

## Metadata

- dataset: KuramotoSivashinsky_K10 (K=10)
- seeds: 20
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 155.8
