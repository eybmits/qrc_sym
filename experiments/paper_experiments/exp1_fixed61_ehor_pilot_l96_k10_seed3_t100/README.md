# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.226009 | baseline       | --     |     10 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.221908 | +1.81%         | 1/1    |      8 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.223037 | +1.32%         | 1/1    |      9 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.215229 | +4.77%         | 1/1    |      6 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.240871 | -6.58%         | 0/1    |     16 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.221453 | +2.02%         | 1/1    |      7 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.200629 | +11.23%        | 1/1    |      2 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.236984 | -4.86%         | 0/1    |     14 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.20741  | +8.23%         | 1/1    |      4 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.238103 | -5.35%         | 0/1    |     15 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.236642 | -4.70%         | 0/1    |     13 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.214523 | +5.08%         | 1/1    |      5 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.235249 | -4.09%         | 0/1    |     12 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.206164 | +8.78%         | 1/1    |      3 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.22746  | -0.64%         | 0/1    |     11 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.187463 | +17.06%        | 1/1    |      1 |

## Metadata

- dataset: Lorenz96_K10 (K=10)
- seeds: 3
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 83.1
