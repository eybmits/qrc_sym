# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.282435 | baseline       | --     |     12 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.27073  | +4.14%         | 1/1    |      7 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.260363 | +7.81%         | 1/1    |      4 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.282741 | -0.11%         | 0/1    |     13 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.282822 | -0.14%         | 0/1    |     14 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.27782  | +1.63%         | 1/1    |     11 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.262798 | +6.95%         | 1/1    |      5 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.298537 | -5.70%         | 0/1    |     16 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.245091 | +13.22%        | 1/1    |      1 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.271578 | +3.84%         | 1/1    |      8 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.285181 | -0.97%         | 0/1    |     15 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.257867 | +8.70%         | 1/1    |      3 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.26283  | +6.94%         | 1/1    |      6 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.275402 | +2.49%         | 1/1    |     10 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.274091 | +2.95%         | 1/1    |      9 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.246935 | +12.57%        | 1/1    |      2 |

## Metadata

- dataset: Lorenz96_K8 (K=8)
- seeds: 1
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 3.4
