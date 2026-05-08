# Lorenz-96 prediction ladder plot

This diagnostic visualizes one held-out Lorenz-96 K=6 test window through the four-stage symmetry-placement ladder.
The plot is not an additional statistical test; it is a qualitative companion to the paired 20-seed CSV tables.

## Stages

|   stage | model                       | label                         |    nrmse |   feature_dim |   readout_params |
|--------:|:----------------------------|:------------------------------|---------:|--------------:|-----------------:|
|       1 | local_untied_qrc            | Local untied readouts         | 0.269621 |            25 |              150 |
|       2 | readout_shared_sym_qrc      | Shared cyclic readout         | 0.262667 |            25 |               25 |
|       3 | ham_cyclic_pairs_qrc        | Cyclic H + pair orbit         | 0.227306 |            16 |               16 |
|       4 | ham_cyclic_rich_context_qrc | Cyclic H + rich/context orbit | 0.209033 |            61 |               61 |

## Files

- Figure: `lorenz96_prediction_ladder_K6_seed0_train400_stage.png`
- Full time-series CSV: `lorenz96_prediction_ladder_K6_seed0_train400_stage.csv`
- Metrics CSV: `lorenz96_prediction_ladder_metrics_K6_seed0_train400_stage.csv`
