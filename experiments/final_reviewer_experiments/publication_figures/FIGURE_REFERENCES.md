# Publication figure references

This file records the current publication-ready figure files and suggested
LaTeX labels/captions so the final plots can be referenced consistently later.

All files live in:

`experiments/final_reviewer_experiments/publication_figures/`

## Canonical figures

| Suggested label | PDF file | Source function | Paper role |
|---|---|---|---|
| `fig:exp1_symmetry_placement` | `fig-exp1.pdf` | `plot_exp1_single_factor_vs_full()` | Exp. 1 symmetry-placement summary. |
| `fig:exp1_realistic_k` | `fig-exp1-realistic-k-composite.pdf` | `plot_exp1_realistic_k_composite()` | Paper-facing realistic-K digital symmetry-placement composite. |
| `fig:exp1_k6_ehor_distributions` | `fig-exp1-k6-extra-juicy.pdf` | `plot_exp1_k6_ehor_distributions()` | Exp. 1 K=6 EHOR landscape plus baseline/full trial distributions. |
| `fig:exp2_lowdata_overview_detail` | `fig-exp2-overview-detail.pdf` | `plot_exp2_gain_overview_with_detail()` | Exp. 2 low-data overview plus Lorenz-96 K=6 ESN detail. |
| `fig:exp2_realistic_k_matched_esn` | `fig-exp2-realistic-k-matched-esn.pdf` | `plot_exp2_realistic_k_matched_esn()` | Paper-facing KS K=8 QRC versus feature-matched ESN support figure. |
| `fig:exp2_lowdata_all_curves` | `fig-exp2b.pdf` | `plot_exp2_lowdata_gain_curves_b()` | Exp. 2 compact all-dataset/K gain curves. |
| `fig:exp3_lorenz96_k10_composite` | `fig-exp3-lorenz96-k10-composite.pdf` | `plot_exp3_lorenz96_k10_composite()` | Exp. 3 Lorenz-96 K=10 heatmap/profile/detail composite. |
| `fig:exp3_matched_rf_heatmaps` | `fig-exp3.pdf` | `plot_heatmap_cards_2x2()` | Exp. 3 representative matched RF heatmaps. |
| `fig:exp5_spin_ring_support` | `fig-exp5-dissipative-spin-ring-validation.pdf` | `run_exp5_dissipative_spin_ring_validation.py` | Exp. 5 supporting dissipative spin-ring QRC aligned-vs-scrambled check. |
| `fig:exp5_spin_ring_realistic_k` | `fig-exp5-dissipative-spin-ring-realistic-k.pdf` | `plot_exp5_realistic_k()` | Paper-facing realistic-K dissipative spin-ring train-400 bar summary, with matched rows plus K=16 audit rows. |
| `fig:prediction_traces` | `fig-timeseries.pdf` | `plot_prediction_traces_offset_ladder(..., output_name="fig-timeseries")` | Paper-facing representative one-step forecast traces with matched-ESN-style boxed axes, offset lanes, and signed delta-error panels. |
| `fig:timeseries_qrc_sym_juicy` | `fig-timeseries-style02-juicy.pdf` | `plot_prediction_traces_style02_juicy()` | Real final-pipeline QRC-vs-Sym-QRC prediction traces, bold y-axis-free variant. |
| `fig:timeseries_qrc_sym_minimal` | `fig-timeseries-style03-minimal-accent.pdf` | `plot_prediction_traces_style03_minimal_accent()` | Real final-pipeline QRC-vs-Sym-QRC prediction traces, minimal grey/accent variant. |
| `fig:timeseries_qrc_sym_lanes` | `fig-timeseries-radical-02-model-lanes.pdf` | `plot_prediction_traces_model_lanes()` | Current selected prediction-trace figure: separated truth, QRC, and Sym-QRC lanes with a delta panel. |
| `fig:timeseries_qrc_sym_column` | `fig-timeseries-column.pdf` | `plot_prediction_traces_column()` | Column-width QRC-vs-Sym-QRC prediction-trace backup. |

## LaTeX snippets

```latex
\begin{figure*}[t]
    \centering
    \includegraphics[width=\textwidth]{gfx/fig-exp1-realistic-k-composite.pdf}
    \caption{Realistic-\(K\) digital symmetry-placement ablation. Panels (a)--(c) show representative E/H/O/R factorial landscapes and paired NRMSE distributions for Lorenz--96 \(K=10\), advection \(K=8\), and Kuramoto--Sivashinsky \(K=8\). Panel (d) summarizes the individual E, H, O, R switches and the full E+H+O+R model across all non-\(K=6\) digital settings up to \(K=12\); error bars are 95\% confidence intervals.}
    \label{fig:exp1_realistic_k}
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
    \includegraphics[width=\columnwidth]{gfx/fig-exp2-realistic-k-matched-esn.pdf}
    \caption{Realistic-\(K\) matched-ESN support on Kuramoto--Sivashinsky \(K=8\). Panel (a) compares mean NRMSE for the full-symmetry QRC and feature-matched ESN across 40 paired seeds; ribbons denote 95\% confidence intervals. Panel (b) shows paired relative QRC gain over the ESN; black dots mark robust-positive train sizes, and the open dot marks the positive train-600 cell that misses the win-rate robustness criterion.}
    \label{fig:exp2_realistic_k_matched_esn}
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
    \includegraphics[width=\columnwidth]{gfx/fig-exp5-dissipative-spin-ring-realistic-k.pdf}
    \caption{Matched realistic-\(K\) dissipative spin-ring QRC support. Bars report aligned-over-scrambled relative NRMSE gain for the core matched dataset/\(K\) subset plus spin-only \(K=16\) audit rows at the fixed 400-sample reporting point.}
    \label{fig:exp5_spin_ring_realistic_k}
\end{figure}
```

```latex
\begin{figure*}[t]
    \centering
    \begin{minipage}{0.96\textwidth}
        \centering
        \includegraphics[width=\linewidth]{gfx/fig-timeseries.pdf}
        \caption{Representative one-step forecast traces from the final prediction pipeline. Curves are vertically offset only for visual separation; lower subpanels show signed prediction error relative to the target.}
        \label{fig:prediction_traces}
    \end{minipage}
\end{figure*}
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

PYTHONPATH=experiments/final_reviewer_experiments \
python3 experiments/final_reviewer_experiments/sync_paper_figures.py
```

The renderers write PDF, PNG, and PGF variants where supported. Use the PDF in
the main paper unless the target venue specifically prefers PGF.
