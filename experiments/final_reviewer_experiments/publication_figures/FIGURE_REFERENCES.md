# Publication figure references

This file records the current publication-ready figure files and suggested
LaTeX labels/captions so the final plots can be referenced consistently later.

All files live in:

`experiments/final_reviewer_experiments/publication_figures/`

## Canonical figures

| Suggested label | PDF file | Source function | Paper role |
|---|---|---|---|
| `fig:exp1_symmetry_placement` | `fig-exp1.pdf` | `plot_exp1_single_factor_vs_full()` | Exp. 1 symmetry-placement summary. |
| `fig:exp1_k6_ehor_distributions` | `fig-exp1-k6-extra-juicy.pdf` | `plot_exp1_k6_ehor_distributions()` | Exp. 1 K=6 EHOR landscape plus baseline/full trial distributions. |
| `fig:exp2_lowdata_overview_detail` | `fig-exp2-overview-detail.pdf` | `plot_exp2_gain_overview_with_detail()` | Exp. 2 low-data overview plus Lorenz-96 K=6 ESN detail. |
| `fig:exp2_lowdata_all_curves` | `fig-exp2b.pdf` | `plot_exp2_lowdata_gain_curves_b()` | Exp. 2 compact all-dataset/K gain curves. |
| `fig:exp3_lorenz96_k10_composite` | `fig-exp3-lorenz96-k10-composite.pdf` | `plot_exp3_lorenz96_k10_composite()` | Exp. 3 Lorenz-96 K=10 heatmap/profile/detail composite. |
| `fig:exp3_matched_rf_heatmaps` | `fig-exp3.pdf` | `plot_heatmap_cards_2x2()` | Exp. 3 representative matched RF heatmaps. |
| `fig:timeseries_qrc_sym_juicy` | `fig-timeseries-style02-juicy.pdf` | `plot_prediction_traces_style02_juicy()` | Real final-pipeline QRC-vs-Sym-QRC prediction traces, bold y-axis-free variant. |
| `fig:timeseries_qrc_sym_minimal` | `fig-timeseries-style03-minimal-accent.pdf` | `plot_prediction_traces_style03_minimal_accent()` | Real final-pipeline QRC-vs-Sym-QRC prediction traces, minimal grey/accent variant. |
| `fig:timeseries_qrc_sym_lanes` | `fig-timeseries-radical-02-model-lanes.pdf` | `plot_prediction_traces_model_lanes()` | Current selected prediction-trace figure: separated truth, QRC, and Sym-QRC lanes with a delta panel. |
| `fig:timeseries_qrc_sym_column` | `fig-timeseries-column.pdf` | `plot_prediction_traces_column()` | Column-width QRC-vs-Sym-QRC prediction-trace backup. |

## LaTeX snippets

```latex
\begin{figure*}[t]
    \centering
    \includegraphics[width=\textwidth]{gfx/fig-exp1-k6-extra-juicy.pdf}
    \caption{Experiment 1 K=6 symmetry-placement landscapes. Top row: relative NRMSE gains of all 16 E/H/O/R configurations against the all-untied baseline; brackets group single, pair, and triple symmetry placements, and the dark green bar marks the best observed EHOR configuration in each dataset. Bottom row: paired trial-level NRMSE distributions for the all-untied baseline and full-symmetry model across 20 seeds and three training sizes.}
    \label{fig:exp1_k6_ehor_distributions}
\end{figure*}
```

```latex
\begin{figure}[t]
    \centering
    \includegraphics[width=\columnwidth]{gfx/fig-exp2-overview-detail.pdf}
    \caption{Experiment 2 low-data comparison. Left: relative NRMSE gain of full-symmetry QRC over the best ESN for each dataset/K setting. Positive values favor QRC. Right: Lorenz--96 \(K=6\) detail showing the full-symmetry QRC NRMSE curve against all ESN reservoir-size baselines; blue/red background regions indicate training sizes where QRC or the best ESN has lower mean NRMSE.}
    \label{fig:exp2_lowdata_overview_detail}
\end{figure}
```

```latex
\begin{figure}[t]
    \centering
    \includegraphics[width=\columnwidth]{gfx/fig-exp3-lorenz96-k10-composite.pdf}
    \caption{Experiment 3 matched-control quantum feature-map diagnostics for Lorenz--96 \(K=10\). Panel A shows the horizon-by-train heatmap of relative QRC gain against the matched cyclic random-feature baseline, with black dots marking robust-positive cells. Panel B summarizes the best quantum gain over training size as a function of forecast horizon. Panels C and D expand representative horizons, showing mean test NRMSE for QRC and RF across training sizes.}
    \label{fig:exp3_lorenz96_k10_composite}
\end{figure}
```

```latex
\begin{figure}[t]
    \centering
    \includegraphics[width=\columnwidth]{gfx/fig-timeseries-radical-02-model-lanes.pdf}
    \caption{Representative prediction traces shown as separated model lanes. The same ground-truth trajectory is repeated with QRC and symmetry-aligned QRC outputs to make local deviations visually explicit; lower panels show the delta-error structure.}
    \label{fig:timeseries_qrc_sym_lanes}
\end{figure}
```

```latex
\begin{figure}[t]
    \centering
    \includegraphics[width=\columnwidth]{gfx/fig-timeseries-style02-juicy.pdf}
    \caption{Representative prediction traces for the plain QRC and symmetry-aligned QRC variants. Curves are generated from the final data/model pipeline, not from redrawn illustrative trajectories. Lower panels show absolute prediction error.}
    \label{fig:timeseries_qrc_sym_juicy}
\end{figure}
```

## Re-render command

```bash
PYTHONPATH=experiments/final_reviewer_experiments \
python3 experiments/final_reviewer_experiments/plot_publication_figures.py

PYTHONPATH=experiments/final_reviewer_experiments \
python3 experiments/final_reviewer_experiments/plot_prediction_traces.py
```

The renderers write PDF, PNG, and PGF variants where supported. Use the PDF in
the main paper unless the target venue specifically prefers PGF.
