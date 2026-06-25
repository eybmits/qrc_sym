# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.027176 | baseline       | --     |     13 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.025151 | +7.45%         | 1/1    |      9 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.025468 | +6.28%         | 1/1    |     11 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.028697 | -5.60%         | 0/1    |     15 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.01927  | +29.09%        | 1/1    |      5 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.027062 | +0.42%         | 1/1    |     12 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.025264 | +7.03%         | 1/1    |     10 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.019935 | +26.64%        | 1/1    |      6 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.030069 | -10.65%        | 0/1    |     16 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.017886 | +34.18%        | 1/1    |      2 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.017827 | +34.40%        | 1/1    |      1 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.027866 | -2.54%         | 0/1    |     14 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.020142 | +25.88%        | 1/1    |      7 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.023429 | +13.79%        | 1/1    |      8 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.018123 | +33.31%        | 1/1    |      4 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.01799  | +33.80%        | 1/1    |      3 |

## Metadata

- dataset: KuramotoSivashinsky_K10 (K=10)
- seeds: 3
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 82.7
