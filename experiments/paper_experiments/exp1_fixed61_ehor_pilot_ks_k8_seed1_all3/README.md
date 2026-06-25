# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.024268 | baseline       | --     |      9 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.024244 | +0.10%         | 1/1    |      8 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.027715 | -14.20%        | 0/1    |     13 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.021873 | +9.87%         | 1/1    |      7 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.020059 | +17.34%        | 1/1    |      5 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.02787  | -14.84%        | 0/1    |     14 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.024277 | -0.04%         | 0/1    |     10 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.025562 | -5.33%         | 0/1    |     12 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.025098 | -3.42%         | 0/1    |     11 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.036712 | -51.28%        | 0/1    |     16 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.020165 | +16.91%        | 1/1    |      6 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.032064 | -32.12%        | 0/1    |     15 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.019901 | +17.99%        | 1/1    |      3 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.019827 | +18.30%        | 1/1    |      2 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.01951  | +19.60%        | 1/1    |      1 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.020022 | +17.50%        | 1/1    |      4 |

## Metadata

- dataset: KuramotoSivashinsky_K8 (K=8)
- seeds: 1
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 3.0
