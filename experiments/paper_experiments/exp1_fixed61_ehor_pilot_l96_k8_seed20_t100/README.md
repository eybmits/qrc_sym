# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.271366 | baseline       | --     |      6 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.272975 | -0.59%         | 0/1    |      7 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.27487  | -1.29%         | 0/1    |     11 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.270157 | +0.45%         | 1/1    |      4 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.27558  | -1.55%         | 0/1    |     12 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.27347  | -0.78%         | 0/1    |      8 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.274162 | -1.03%         | 0/1    |      9 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.278415 | -2.60%         | 0/1    |     15 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.268203 | +1.17%         | 1/1    |      1 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.276843 | -2.02%         | 0/1    |     13 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.278389 | -2.59%         | 0/1    |     14 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.26965  | +0.63%         | 1/1    |      3 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.282482 | -4.10%         | 0/1    |     16 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.270665 | +0.26%         | 1/1    |      5 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.274784 | -1.26%         | 0/1    |     10 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.269012 | +0.87%         | 1/1    |      2 |

## Metadata

- dataset: Lorenz96_K8 (K=8)
- seeds: 20
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 20.9
