# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.237005 | baseline       | --     |      8 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.235173 | +0.77%         | 1/1    |      7 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.240252 | -1.37%         | 0/1    |     13 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.230258 | +2.85%         | 1/1    |      5 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.241268 | -1.80%         | 0/1    |     16 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.23929  | -0.96%         | 0/1    |      9 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.223979 | +5.50%         | 1/1    |      3 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.239961 | -1.25%         | 0/1    |     11 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.232821 | +1.77%         | 1/1    |      6 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.241121 | -1.74%         | 0/1    |     15 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.239939 | -1.24%         | 0/1    |     10 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.22824  | +3.70%         | 1/1    |      4 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.240751 | -1.58%         | 0/1    |     14 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.21921  | +7.51%         | 1/1    |      2 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.240178 | -1.34%         | 0/1    |     12 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.207208 | +12.57%        | 1/1    |      1 |

## Metadata

- dataset: Lorenz96_K12 (K=12)
- seeds: 3
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 204.9
