# Fixed-61 EHOR pilot

Every EHOR row uses 61 features/site. O=1 keeps the observable-orbit assignment; O=0 reuses the same 61 feature channels but applies a non-cyclic site scramble per channel.

## 16-row table

|   EHOR | Active   | Measurement   |   Feat./site | Readout   |    NRMSE | Gain vs 0000   | Pos.   |   Rank |
|-------:|:---------|:--------------|-------------:|:----------|---------:|:---------------|:-------|-------:|
|   0000 | none     | scrambled-61  |           61 | site-wise | 0.270801 | baseline       | --     |      7 |
|   1000 | E        | scrambled-61  |           61 | site-wise | 0.280478 | -3.57%         | 0/1    |     10 |
|   0100 | H        | scrambled-61  |           61 | site-wise | 0.262851 | +2.94%         | 1/1    |      4 |
|   0010 | O        | orbit-61      |           61 | site-wise | 0.269294 | +0.56%         | 1/1    |      6 |
|   0001 | R        | scrambled-61  |           61 | shared    | 0.280503 | -3.58%         | 0/1    |     11 |
|   1100 | E+H      | scrambled-61  |           61 | site-wise | 0.272617 | -0.67%         | 0/1    |      9 |
|   1010 | E+O      | orbit-61      |           61 | site-wise | 0.285789 | -5.53%         | 0/1    |     15 |
|   1001 | E+R      | scrambled-61  |           61 | shared    | 0.295394 | -9.08%         | 0/1    |     16 |
|   0110 | H+O      | orbit-61      |           61 | site-wise | 0.259593 | +4.14%         | 1/1    |      2 |
|   0101 | H+R      | scrambled-61  |           61 | shared    | 0.280939 | -3.74%         | 0/1    |     12 |
|   0011 | O+R      | orbit-61      |           61 | shared    | 0.2812   | -3.84%         | 0/1    |     13 |
|   1110 | E+H+O    | orbit-61      |           61 | site-wise | 0.259619 | +4.13%         | 1/1    |      3 |
|   1101 | E+H+R    | scrambled-61  |           61 | shared    | 0.271589 | -0.29%         | 0/1    |      8 |
|   1011 | E+O+R    | orbit-61      |           61 | shared    | 0.265145 | +2.09%         | 1/1    |      5 |
|   0111 | H+O+R    | orbit-61      |           61 | shared    | 0.284535 | -5.07%         | 0/1    |     14 |
|   1111 | E+H+O+R  | orbit-61      |           61 | shared    | 0.255365 | +5.70%         | 1/1    |      1 |

## Metadata

- dataset: Lorenz96_K8 (K=8)
- seeds: 3
- train sizes: [100]
- validation/test: 80/160
- elapsed seconds: 5.5
