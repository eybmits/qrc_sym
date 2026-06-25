# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.024978 | baseline       | --     |     12 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.027721 | -10.98%        | 0/1    |     15 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.028327 | -13.41%        | 0/1    |     16 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.023315 | +6.66%         | 1/1    |      9 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.017183 | +31.21%        | 1/1    |      2 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.027308 | -9.33%         | 0/1    |     14 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.023719 | +5.04%         | 1/1    |     10 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.018603 | +25.52%        | 1/1    |      8 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.023794 | +4.74%         | 1/1    |     11 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.017486 | +29.99%        | 1/1    |      7 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.017455 | +30.12%        | 1/1    |      6 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.025555 | -2.31%         | 0/1    |     13 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.017209 | +31.10%        | 1/1    |      3 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.017241 | +30.97%        | 1/1    |      4 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.017287 | +30.79%        | 1/1    |      5 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.016774 | +32.85%        | 1/1    |      1 |

## Metadata

- dataset: KuramotoSivashinsky_K12 (K=12)
- seeds: 3
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 205.4
