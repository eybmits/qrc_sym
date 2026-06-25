# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.024954 | baseline       | --     |     10 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.028239 | -13.16%        | 0/1    |     16 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.02374  | +4.86%         | 1/1    |      8 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.027187 | -8.95%         | 0/1    |     13 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.019964 | +20.00%        | 1/1    |      2 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.026717 | -7.06%         | 0/1    |     12 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.027445 | -9.98%         | 0/1    |     14 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.022954 | +8.01%         | 1/1    |      7 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.024324 | +2.52%         | 1/1    |      9 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.025285 | -1.33%         | 0/1    |     11 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.020027 | +19.75%        | 1/1    |      4 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.027855 | -11.63%        | 0/1    |     15 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.020026 | +19.75%        | 1/1    |      3 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.022264 | +10.78%        | 1/1    |      6 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.019716 | +20.99%        | 1/1    |      1 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.020659 | +17.21%        | 1/1    |      5 |

## Metadata

- dataset: KuramotoSivashinsky_K8 (K=8)
- seeds: 3
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 5.2
