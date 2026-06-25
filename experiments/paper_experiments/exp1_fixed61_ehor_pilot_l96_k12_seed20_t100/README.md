# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.238955 | baseline       | --     |      9 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.238037 | +0.38%         | 1/1    |      7 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.239762 | -0.34%         | 0/1    |     10 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.230734 | +3.44%         | 1/1    |      6 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.241578 | -1.10%         | 0/1    |     16 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.238227 | +0.30%         | 1/1    |      8 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.22871  | +4.29%         | 1/1    |      4 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.241057 | -0.88%         | 0/1    |     14 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.230424 | +3.57%         | 1/1    |      5 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.241076 | -0.89%         | 0/1    |     15 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.23993  | -0.41%         | 0/1    |     11 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.228584 | +4.34%         | 1/1    |      3 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.240719 | -0.74%         | 0/1    |     13 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.223084 | +6.64%         | 1/1    |      2 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.240284 | -0.56%         | 0/1    |     12 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.206176 | +13.72%        | 1/1    |      1 |

## Metadata

- dataset: Lorenz96_K12 (K=12)
- seeds: 20
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 579.4
