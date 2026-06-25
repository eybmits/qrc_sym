# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.026943 | baseline       | --     |     10 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.027041 | -0.37%         | 0/1    |     11 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.025743 | +4.45%         | 1/1    |      9 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.027313 | -1.38%         | 0/1    |     13 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.020303 | +24.64%        | 1/1    |      1 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.027371 | -1.59%         | 0/1    |     14 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.027554 | -2.27%         | 0/1    |     15 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.020907 | +22.40%        | 1/1    |      4 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.027053 | -0.41%         | 0/1    |     12 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.021797 | +19.10%        | 1/1    |      7 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.020875 | +22.52%        | 1/1    |      3 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.028128 | -4.40%         | 0/1    |     16 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.020825 | +22.71%        | 1/1    |      2 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.022257 | +17.39%        | 1/1    |      8 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.020978 | +22.14%        | 1/1    |      5 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.021441 | +20.42%        | 1/1    |      6 |

## Metadata

- dataset: KuramotoSivashinsky_K8 (K=8)
- seeds: 20
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 20.6
