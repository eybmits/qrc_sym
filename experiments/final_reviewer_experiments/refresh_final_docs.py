from __future__ import annotations

from pathlib import Path

import pandas as pd

import datasets as cross


ROOT = Path(__file__).resolve().parent
EXP1 = ROOT / "exp1_symmetry_placement_factorial"
EXP2 = ROOT / "exp2_low_data_qrc_vs_esn"
EXP3 = ROOT / "exp3_quantum_feature_map_vs_cyclic_rf"
EXP4 = ROOT / "exp4_measurement_visible_symmetry"
EXP5 = ROOT / "exp5_dissipative_spin_ring_validation"
EXP4_HW = EXP4 / "hardware_ibm_advection_k6_train12_val6_test12_256"
EXP4_HW_REL = "exp4_measurement_visible_symmetry/hardware_ibm_advection_k6_train12_val6_test12_256"


def row_count(path: Path) -> int | None:
    if not path.exists() or path.suffix.lower() != ".csv":
        return None
    return int(len(pd.read_csv(path)))


def file_count(path: Path, pattern: str = "*") -> int | None:
    if not path.exists() or not path.is_dir():
        return None
    return int(len([p for p in path.glob(pattern) if p.is_file()]))


def fmt_count(value: int | None) -> str:
    return "" if value is None else str(int(value))


def fmt_pct(value: float) -> str:
    return f"{100.0 * float(value):+.2f}%"


def tex_escape_pct(text: str) -> str:
    return text.replace("%", r"\%")


def main_dataset_table() -> str:
    return "\n".join(f"- `{key}`" for key in cross.MAIN_DATASETS)


def write_exp1_full_symmetry_tables() -> None:
    stats = pd.read_csv(EXP1 / "exp1_full_symmetry_statistics.csv")
    factorial = pd.read_csv(EXP1 / "exp1_factorial_table.csv")
    by_train = pd.read_csv(EXP1 / "exp1_by_train_statistics.csv")

    baseline = factorial[factorial["EHOR"].astype(str).str.zfill(4) == "0000"][
        ["dataset_key", "mean_nrmse"]
    ].rename(columns={"mean_nrmse": "baseline_0000_mean_nrmse"})
    full = factorial[factorial["EHOR"].astype(str).str.zfill(4) == "1111"][
        ["dataset_key", "mean_nrmse", "feature_dim", "readout_params", "fixed_random_params", "seeds", "train_sizes"]
    ].rename(columns={"mean_nrmse": "full_symmetry_1111_mean_nrmse"})

    merged = stats.merge(baseline, on="dataset_key").merge(full, on="dataset_key")
    order = {key: idx for idx, key in enumerate(cross.MAIN_DATASETS)}
    merged["dataset_order"] = merged["dataset_key"].map(order)
    merged = merged.sort_values("dataset_order")
    merged["Task"] = merged.apply(lambda r: f"{r.dataset} K={int(r.K)}", axis=1)
    merged["Baseline NRMSE"] = merged["baseline_0000_mean_nrmse"].map(lambda x: f"{float(x):.4f}")
    merged["Full-sym NRMSE"] = merged["full_symmetry_1111_mean_nrmse"].map(lambda x: f"{float(x):.4f}")
    merged["Gain vs baseline"] = merged["relative_gain"].map(fmt_pct)
    merged["95% CI"] = merged.apply(
        lambda r: f"[{fmt_pct(r.relative_ci95_low)}, {fmt_pct(r.relative_ci95_high)}]",
        axis=1,
    )
    merged["Win rate"] = merged["win_rate"].map(lambda x: f"{100.0 * float(x):.0f}%")
    merged["q"] = merged["q_value"].map(lambda x: f"{float(x):.2e}")
    merged["Robust"] = merged["robust_positive"].map(lambda x: "yes" if bool(x) else "no")
    out_cols = [
        "Task",
        "dataset_key",
        "dataset",
        "K",
        "n_pairs",
        "seeds",
        "train_sizes",
        "Baseline NRMSE",
        "Full-sym NRMSE",
        "Gain vs baseline",
        "95% CI",
        "Win rate",
        "q",
        "cohen_dz",
        "Robust",
        "baseline_0000_mean_nrmse",
        "full_symmetry_1111_mean_nrmse",
        "relative_gain",
        "relative_ci95_low",
        "relative_ci95_high",
        "p_wilcoxon",
        "q_value",
        "robust_positive",
        "feature_dim",
        "readout_params",
        "fixed_random_params",
    ]
    merged[out_cols].to_csv(EXP1 / "exp1_full_symmetry_vs_baseline_all_tasks.csv", index=False)

    split = by_train[by_train["config_id"].astype(str).str.zfill(4) == "1111"].copy()
    split["dataset_order"] = split["dataset_key"].map(order)
    split = split.sort_values(["dataset_order", "train_size"])
    split["Task"] = split.apply(lambda r: f"{r.dataset} K={int(r.K)}", axis=1)
    split["Baseline NRMSE"] = split["baseline_mean_nrmse"].map(lambda x: f"{float(x):.4f}")
    split["Full-sym NRMSE"] = split["model_mean_nrmse"].map(lambda x: f"{float(x):.4f}")
    split["Gain vs baseline"] = split["relative_gain"].map(fmt_pct)
    split["95% CI"] = split.apply(
        lambda r: f"[{fmt_pct(r.relative_ci95_low)}, {fmt_pct(r.relative_ci95_high)}]",
        axis=1,
    )
    split["Win rate"] = split["win_rate"].map(lambda x: f"{100.0 * float(x):.0f}%")
    split["q"] = split["q_value"].map(lambda x: f"{float(x):.2e}")
    split["Robust"] = split["robust_positive"].map(lambda x: "yes" if bool(x) else "no")
    split_cols = [
        "Task",
        "dataset_key",
        "dataset",
        "K",
        "train_size",
        "n_pairs",
        "Baseline NRMSE",
        "Full-sym NRMSE",
        "Gain vs baseline",
        "95% CI",
        "Win rate",
        "q",
        "cohen_dz",
        "Robust",
        "baseline_mean_nrmse",
        "model_mean_nrmse",
        "relative_gain",
        "relative_ci95_low",
        "relative_ci95_high",
        "p_wilcoxon",
        "q_value",
        "robust_positive",
    ]
    split[split_cols].to_csv(EXP1 / "exp1_full_symmetry_vs_baseline_by_train.csv", index=False)

    tex_names = {
        "Lorenz-96": r"Lorenz--96",
        "Kuramoto-Sivashinsky": r"Kuramoto--Sivashinsky",
    }
    lines = [
        r"\begin{table}[t]",
        r"\centering",
        r"\caption{Full symmetry-placement effect in Experiment~1. The full E/H/O/R model (1111) is compared against the all-untied baseline (0000). Gains are relative NRMSE reductions; intervals are paired 95\% confidence intervals over 20 seeds and train sizes 100/200/400.}",
        r"\label{tab:exp1-full-symmetry-vs-baseline}",
        r"\begin{tabular}{lrrrr}",
        r"\toprule",
        r"Task & Baseline & Full sym. & Gain & 95\% CI \\",
        r"\midrule",
    ]
    for _, row in merged.iterrows():
        family = tex_names.get(str(row["dataset"]), str(row["dataset"]))
        task = rf"{family} $K={int(row['K'])}$"
        lines.append(
            f"{task} & {float(row['baseline_0000_mean_nrmse']):.4f} & "
            f"{float(row['full_symmetry_1111_mean_nrmse']):.4f} & "
            f"{tex_escape_pct(str(row['Gain vs baseline']))} & "
            f"{tex_escape_pct(str(row['95% CI']))} " + r"\\"
        )
    lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}"])
    (EXP1 / "exp1_full_symmetry_vs_baseline_all_tasks_table.tex").write_text("\n".join(lines) + "\n")


def write_manifest() -> None:
    rows = [
        ("Exp. 1", "exp1_symmetry_placement_factorial/exp1_trials.csv", "Raw EHOR factorial trials"),
        ("Exp. 1", "exp1_symmetry_placement_factorial/exp1_paired_statistics.csv", "Paired statistical tests for all non-baseline EHOR configurations"),
        ("Exp. 1", "exp1_symmetry_placement_factorial/exp1_by_train_statistics.csv", "Paired statistical tests split by train size"),
        ("Exp. 1", "exp1_symmetry_placement_factorial/exp1_full_symmetry_statistics.csv", "Full-symmetry summary with CI/q/win-rate"),
        ("Exp. 1", "exp1_symmetry_placement_factorial/exp1_full_symmetry_vs_baseline_all_tasks.csv", "Paper table: full symmetry versus all-untied baseline by task"),
        ("Exp. 1", "exp1_symmetry_placement_factorial/exp1_full_symmetry_vs_baseline_by_train.csv", "Appendix table: full symmetry versus baseline by train size"),
        ("Exp. 1", "exp1_symmetry_placement_factorial/exp1_factorial_table.csv", "Main EHOR table"),
        ("Exp. 1", "exp1_symmetry_placement_factorial/exp1_by_train.csv", "EHOR summary by train size"),
        ("Exp. 1", "exp1_symmetry_placement_factorial/plots/exp1_full_symmetry_gain_ci.png", "Full-symmetry gain plot with CI"),
        ("Exp. 2", "exp2_low_data_qrc_vs_esn/exp2_trials.csv", "Raw QRC/ESN low-data trials"),
        ("Exp. 2", "exp2_low_data_qrc_vs_esn/exp2_paired_vs_esn.csv", "Paired QRC-vs-ESN statistical tests"),
        ("Exp. 2", "exp2_low_data_qrc_vs_esn/exp2_best_esn.csv", "QRC vs best ESN per dataset/train size"),
        ("Exp. 2", "exp2_low_data_qrc_vs_esn/exp2_dataset_summary.csv", "Dataset-level low-data ESN summary"),
        ("Exp. 2", "exp2_low_data_qrc_vs_esn/plots", "Per-dataset gain-vs-best-ESN plots"),
        ("Exp. 2 Matched", "exp2_qrc_vs_matched_esn_ks_k8_longtrain/exp2_trials.csv", "Realistic-K KS K=8 QRC versus feature-matched ESN trials"),
        ("Exp. 2 Matched", "exp2_qrc_vs_matched_esn_ks_k8_longtrain/exp2_paired_vs_esn.csv", "Realistic-K KS K=8 paired QRC-vs-matched-ESN statistics"),
        ("Exp. 2 Matched", "exp2_qrc_vs_matched_esn_ks_k8_longtrain/exp2_best_esn.csv", "Realistic-K KS K=8 train-size matched-ESN summary"),
        ("Exp. 2 Matched", "exp2_qrc_vs_matched_esn_ks_k8_longtrain/exp2_dataset_summary.csv", "Realistic-K KS K=8 matched-ESN dataset summary"),
        ("Exp. 3", "exp3_quantum_feature_map_vs_cyclic_rf/exp3_trials.csv", "Raw quantum/RF horizon-train trials"),
        ("Exp. 3", "exp3_quantum_feature_map_vs_cyclic_rf/exp3_paired_vs_rf.csv", "Paired quantum-vs-RF statistical tests"),
        ("Exp. 3", "exp3_quantum_feature_map_vs_cyclic_rf/exp3_robust_positive_cells.csv", "Cells passing robust-positive criterion"),
        ("Exp. 3", "exp3_quantum_feature_map_vs_cyclic_rf/exp3_dataset_summary.csv", "Dataset-level quantum/RF summary"),
        ("Exp. 3", "exp3_quantum_feature_map_vs_cyclic_rf/exp3_summary.csv", "Aggregated NRMSE summary by dataset/horizon/train/model"),
        ("Exp. 3", "exp3_quantum_feature_map_vs_cyclic_rf/plots", "Per-dataset horizon/train gain heatmaps"),
        ("Exp. 4", "exp4_measurement_visible_symmetry/exp4_trials.csv", "Raw aligned and scrambled observable-assignment trials"),
        ("Exp. 4", "exp4_measurement_visible_symmetry/exp4_scrambled_mean_trials.csv", "Aligned rows plus mean-over-scrambles paired table input"),
        ("Exp. 4", "exp4_measurement_visible_symmetry/exp4_paired_aligned_vs_scrambled_mean.csv", "Main aligned-vs-scrambled-mean paired statistics"),
        ("Exp. 4", "exp4_measurement_visible_symmetry/exp4_by_train_statistics.csv", "Train-size-resolved aligned-vs-scrambled statistics"),
        ("Exp. 4", "exp4_measurement_visible_symmetry/exp4_per_scramble_statistics.csv", "Per-derangement aligned-vs-scrambled diagnostics"),
        ("Exp. 4", "exp4_measurement_visible_symmetry/exp4_summary.csv", "Aggregated aligned/scrambled NRMSE summary"),
        ("Exp. 4", "exp4_measurement_visible_symmetry/scramble_plans.json", "Fixed non-cyclic observable-assignment derangements"),
        ("Exp. 4", "exp4_measurement_visible_symmetry/plots", "Aligned-vs-scrambled simulated hardware-control plot"),
        ("Exp. 5", "exp5_dissipative_spin_ring_validation/exp5_trials.csv", "Raw dissipative spin-ring aligned/cyclic/scrambled trials"),
        ("Exp. 5", "exp5_dissipative_spin_ring_validation/exp5_aligned_vs_scrambled_summary.csv", "Cell-level aligned-vs-scrambled paired statistics"),
        ("Exp. 5", "exp5_dissipative_spin_ring_validation/exp5_dataset_summary.csv", "Dataset-level dissipative spin-ring supporting summary"),
        ("Exp. 5", "exp5_dissipative_spin_ring_validation/exp5_by_train_summary.csv", "Train-size-resolved dissipative spin-ring supporting summary"),
        ("Exp. 5", "exp5_dissipative_spin_ring_validation/exp5_train400_summary.csv", "Paper-facing fixed-train-400 dissipative spin-ring summary"),
        ("Exp. 5", "exp5_dissipative_spin_ring_validation/exp5_best_train_summary.csv", "Appendix audit: best-train diagnostic, not the paper-facing protocol"),
        ("Exp. 5", "exp5_dissipative_spin_ring_validation/manifest.json", "Dissipative spin-ring run configuration and claim boundary"),
        ("Exp. 5", "exp5_dissipative_spin_ring_validation/README.md", "Dissipative spin-ring supporting experiment readme"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/measurement_plan.json", "IBM pilot measurement groups, Pauli strings, feature tensor schema, and circuit count"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/observable_feature_map.csv", "IBM pilot observable-to-feature mapping"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/hardware_preflight.json", "IBM account label, backend selection, quota-relevant limits, and circuit budget"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/job_manifest.csv", "IBM Runtime job ids, chunk boundaries, shots, and timestamps"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/backend_metadata.json", "Backend configuration and coupling-map snapshot"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/backend_calibration_snapshot.json", "Selected-qubit calibration and fidelity snapshot at submission time"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/transpilation_metadata.json", "Transpiled depth, gate counts, layout, and used physical qubits/edges"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/counts.jsonl.gz", "Raw IBM Sampler counts, one JSON record per circuit"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/raw_expectations.npz", "Raw expectation tensor reconstructed from IBM counts"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/feature_tensors.npz", "Aligned, cyclic-shifted, and scrambled hardware feature tensors"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/hardware_trials.csv", "IBM pilot aligned/cyclic/scrambled readout-assignment results"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/aligned_vs_scrambled.csv", "IBM pilot aligned-vs-scrambled paired diagnostic over fixed scrambles"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/aligned_vs_cyclic_shifted.csv", "IBM pilot cyclic-shift sanity-control result"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/per_scramble.csv", "IBM pilot per-scramble diagnostics"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/hardware_result_summary.csv", "Compact IBM pilot result table"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/hardware_provenance_summary.csv", "Compact IBM pilot provenance table"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/plots/hardware_aligned_vs_scrambled.png", "IBM pilot NRMSE bar plot"),
        ("Exp. 4 Hardware", f"{EXP4_HW_REL}/plots/hardware_timeseries_site2.png", "IBM pilot prediction-trace plot"),
        ("Figures", "publication_figures", "Publication-ready PDF/PNG/PGF figures generated from final CSVs"),
        ("Figures", "publication_figures/FIGURE_REFERENCES.md", "Stable figure filenames, labels, captions, and re-render commands"),
        ("Figures", "publication_figures/fig-exp1.pdf", "Exp. 1 compact single-factor/full-placement summary"),
        ("Figures", "publication_figures/fig-exp1-realistic-k.pdf", "Exp. 1 realistic-K train-400 full-symmetry summary"),
        ("Figures", "publication_figures/fig-exp1-realistic-k-composite.pdf", "Exp. 1 realistic-K paper-facing symmetry-placement composite"),
        ("Figures", "publication_figures/fig-exp1-k6-extra-juicy.pdf", "Exp. 1 K=6 EHOR landscape plus baseline/full distributions"),
        ("Figures", "publication_figures/fig-exp2.pdf", "Exp. 2 low-data overview in compact 2x2 form"),
        ("Figures", "publication_figures/fig-exp2-overview-detail.pdf", "Exp. 2 overview plus Lorenz-96 K=6 ESN detail panel"),
        ("Figures", "publication_figures/fig-exp2-realistic-k-matched-esn.pdf", "Exp. 2 realistic-K KS K=8 matched feature-budget ESN support figure"),
        ("Figures", "publication_figures/fig-exp2b.pdf", "Exp. 2 all-dataset/K gain-curve backup figure"),
        ("Figures", "publication_figures/fig-exp3.pdf", "Exp. 3 representative matched-RF heatmaps"),
        ("Figures", "publication_figures/fig-exp3-lorenz96-k10-composite.pdf", "Exp. 3 Lorenz-96 K=10 heatmap/profile/detail composite"),
        ("Figures", "publication_figures/fig-timeseries.pdf", "Prediction-trace matched-style offset-ladder panel with signed delta errors from real final-pipeline predictions"),
        ("Figures", "publication_figures/fig-timeseries-column.pdf", "Prediction-trace QRC-vs-Sym-QRC column-width panel from real final-pipeline predictions"),
        ("Figures", "publication_figures/fig-timeseries-column-0-20.pdf", "Prediction-trace 20-step zoom variant from real final-pipeline predictions"),
        ("Figures", "publication_figures/fig-timeseries-style02-juicy.pdf", "Prediction-trace bold-and-juicy y-axis-free variant from real final-pipeline predictions"),
        ("Figures", "publication_figures/fig-timeseries-style03-minimal-accent.pdf", "Prediction-trace minimal grey/accent variant from real final-pipeline predictions"),
        ("Figures", "publication_figures/fig-exp4-timeseries-sim.pdf", "Exp. 4 simulated aligned-vs-scrambled prediction trace"),
        ("Figures", "publication_figures/fig-exp4-hardware-timeseries.pdf", "Exp. 4 IBM pilot aligned-vs-scrambled prediction trace"),
        ("Figures", "publication_figures/fig-exp5-dissipative-spin-ring-validation.pdf", "Exp. 5 dissipative spin-ring aligned-vs-scrambled supporting figure"),
        ("Figures", "publication_figures/fig-exp5-dissipative-spin-ring-realistic-k.pdf", "Exp. 5 realistic-K dissipative spin-ring train-400 bar summary with matched rows plus K=16 audit rows"),
        ("Docs", "REPRODUCE.md", "Human-facing quickstart for validating and reproducing final experiments"),
        ("Docs", "FINAL_REPORT.md", "Self-contained methods, baselines, statistical protocol, verdicts, and claim boundaries"),
        ("Docs", "validate_package.py", "Automated package validator for row counts, statistical columns, and plots"),
    ]
    out = []
    for experiment, rel, purpose in rows:
        path = ROOT / rel
        if experiment == "Exp. 4 Hardware" and not path.exists():
            continue
        out.append(
            {
                "experiment": experiment,
                "path": rel,
                "purpose": purpose,
                "exists": bool(path.exists()),
                "row_count": fmt_count(row_count(path)),
                "file_count": fmt_count(file_count(path, "*.png") if path.is_dir() else None),
            }
        )
    pd.DataFrame(out).to_csv(ROOT / "ARTIFACT_MANIFEST.csv", index=False)


def write_final_report() -> None:
    exp1_trials = pd.read_csv(EXP1 / "exp1_trials.csv")
    exp2_trials = pd.read_csv(EXP2 / "exp2_trials.csv")
    exp3_trials = pd.read_csv(EXP3 / "exp3_trials.csv")
    exp4_trials = pd.read_csv(EXP4 / "exp4_trials.csv")
    exp5_trials = pd.read_csv(EXP5 / "exp5_trials.csv")
    exp1 = pd.read_csv(EXP1 / "exp1_full_symmetry_statistics.csv")
    exp2 = pd.read_csv(EXP2 / "exp2_dataset_summary.csv")
    exp3 = pd.read_csv(EXP3 / "exp3_dataset_summary.csv")
    exp4 = pd.read_csv(EXP4 / "exp4_paired_aligned_vs_scrambled_mean.csv")
    exp4_train = pd.read_csv(EXP4 / "exp4_by_train_statistics.csv")
    exp5 = pd.read_csv(EXP5 / "exp5_dataset_summary.csv")
    exp5_train400 = pd.read_csv(EXP5 / "exp5_train400_summary.csv")

    report = [
        "# Final Reviewer Experiment Report\n\n",
        "This is the canonical report for the completed reviewer-strengthening experiment package under `experiments/final_reviewer_experiments/`.\n\n",
        "## Canonical Scope\n\n",
        "| Experiment | Folder | Scope | Completed rows |\n",
        "|---|---|---|---:|\n",
        f"| Exp. 1 | `exp1_symmetry_placement_factorial/` | Cross-dataset `2^4` E/H/O/R symmetry-placement factorial, {len(cross.MAIN_DATASETS)} dataset/K settings, 20 seeds, train `100/200/400` | {len(exp1_trials)} |\n",
        f"| Exp. 2 | `exp2_low_data_qrc_vs_esn/` | Cross-dataset low-data full-symmetry QRC vs ESN grid, {len(cross.MAIN_DATASETS)} dataset/K settings, 20 seeds, train `10..100` | {len(exp2_trials)} |\n",
        f"| Exp. 3 | `exp3_quantum_feature_map_vs_cyclic_rf/` | Cross-dataset horizon/train quantum feature-map vs matched cyclic RF, {len(cross.MAIN_DATASETS)} dataset/K settings, 20 seeds, horizons `1..30` | {len(exp3_trials)} |\n",
        f"| Exp. 4 | `exp4_measurement_visible_symmetry/` | Simulated hardware-style measurement-visible symmetry control, Advection `K=6`, 20 seeds, train `100/200/400`, exact/1024/4096-shot features, 5 fixed scrambled assignments; optional IBM hardware pilot in a provenance subfolder | {len(exp4_trials)} |\n",
        f"| Exp. 5 | `exp5_dissipative_spin_ring_validation/` | Supporting reset-based mean-field dissipative spin-ring QRC check, 12 dataset/K settings, 20 seeds, train `50/100/200/400`, gamma `0/0.03/0.08`, exact/1024/4096-shot feature noise, 5 fixed scrambled assignments | {len(exp5_trials)} |\n\n",
        "The final main grid uses three periodic task families across `K=6,8,10,12`: Lorenz--96, advection, and Kuramoto--Sivashinsky. Coupled map lattice is excluded from the main grid because it is a hard stress-test with poor absolute NRMSE, despite a positive relative symmetry-placement gain.\n\n",
        "## Dataset/K Settings\n\n",
        main_dataset_table(),
        "\n\n",
        "## Methods Details\n\n",
        "Lorenz-96 uses `F=8`, RK4 integration, `dt=0.01`, sample stride `5`, burn-in `1500`, and seed `123`. Periodic advection uses `64` grid points, Fourier-random initial conditions, transport speed `c=1`, `dt=0.04`, and equally spaced sensors. Kuramoto-Sivashinsky uses ETDRK4 on `64` grid points with `L=22`, `dt=0.10`, burn-in `900`, and equally spaced sensors.\n\n",
        "All data are normalized with the training-prefix mean and standard deviation. Validation and test windows are fixed after the largest training prefix. Final runs use `n_val=220` and `n_test=420`.\n\n",
        "Quantum feature maps use cyclic local patches with offsets `[-2,-1,0,1,2]`, depth-2 Hamiltonian reservoirs in Exp. 1/2, and validation-selected depths `1/2/3` in Exp. 3. All trainable parameters are classical ridge-readout weights, selected on validation data before test NRMSE is reported.\n\n",
        "Exp. 4 reuses a single full-symmetry Advection `K=6` Hamiltonian feature tensor and compares the aligned observable assignment to offline-scrambled non-cyclic site derangements of the same measured Pauli-orbit feature channels. Exact, 1024-shot, and 4096-shot Gaussian measurement simulations are generated before scrambling, so aligned and scrambled readouts share the same raw simulated measurements. The optional IBM pilot executes one symmetric Full-QRC circuit family and constructs aligned, cyclic-shifted, and non-cyclic scrambled assignments offline from the same raw counts.\n\n",
        "Exp. 5 repeats the aligned-versus-scrambled measurement-visible symmetry check in a second QRC implementation: a compact reset-based mean-field dissipative spin-ring feature map with shared cyclic X/Z fields, cyclic XX/ZZ couplings, 9 Pauli-family observables per site, Markovian dephasing factors, and finite-shot-style measurement noise in the observable channel. It covers the same 12 dataset/K settings as Exp. 1--3 and is a supporting simulation only, not a full Lindblad-master-equation or analog-hardware claim.\n\n",
        "## Statistical Reporting\n\n",
        "All main comparisons are paired by seed and split. Statistical CSVs report mean/std NRMSE, absolute and relative gain, standard error, bootstrap 95% confidence intervals, Wilcoxon signed-rank `p`, Benjamini-Hochberg `q`, paired win-rate, paired Cohen `dz`, and `robust_positive`. A robust-positive cell requires positive mean gain, positive lower CI, `q < 0.05`, and win-rate at least `0.70`.\n\n",
        "## Paper-Facing Interpretation\n\n",
        "Exp. 1 is the main symmetry-placement result: all 12 dataset/K settings show positive full-symmetry gains over the all-untied QRC baseline; 11 satisfy the strict robust-positive criterion, while Kuramoto--Sivashinsky `K=6` is borderline-positive under the conservative CI rule.\n\n",
        "Exp. 2 is the low-data sample-efficiency result: full-symmetry QRC is strongest on advection and remains broadly positive on Kuramoto--Sivashinsky, with Lorenz--96 showing a more mixed low-data regime.\n\n",
        "Exp. 3 is the matched-control quantum feature-map result: gains are localized rather than global, strongest on advection, and present only in bounded horizon/train cells for Lorenz--96. This is not a general quantum-advantage claim.\n\n",
        "Exp. 4 is a simulated hardware-control preparation: on Advection `K=6`, the aligned observable assignment strongly outperforms scrambled assignments built from the same simulated measurement pool, including finite-shot feature simulations. This supports the measurement-visible symmetry interpretation without changing circuit depth, shots, feature count, or hardware-noise exposure.\n\n",
        "Exp. 5 supports the broader design principle by showing that the aligned-versus-scrambled measurement-visible mechanism also appears in a reset-based mean-field dissipative spin-ring QRC. The paper-facing protocol fixes `train_size=400` for all 12 dataset/K settings; all 12 are robust-positive, and each is robust in all 9 gamma/noise cells. The full train/noise/gamma grid remains in CSVs for audit. This supports a bounded two-implementation story, not a universal quantum-advantage claim.\n\n",
        "The optional Exp. 4 IBM pilot records backend identity, account label, job ids, physical layout, selected-qubit calibration/fidelity data, transpilation depth/gate counts, measurement groups, raw counts, raw expectations, and feature tensors. It is a mechanistic hardware validation of measurement-visible symmetry, not a hardware quantum-advantage claim.\n\n",
        "## Result Verdicts\n\n",
        "### Exp. 1: Full-Symmetry Gain vs All-Untied Baseline\n\n",
        exp1[["dataset_key", "dataset", "K", "n_pairs", "full_symmetry_nrmse", "gain_pct", "ci95_pct", "win_rate", "q_value", "robust_positive"]].to_markdown(index=False),
        "\n\n### Exp. 2: Full-Symmetry QRC vs Best ESN by Dataset\n\n",
        exp2.to_markdown(index=False),
        "\n\n### Exp. 3: Quantum Feature Map vs Matched Cyclic RF by Dataset\n\n",
        exp3.to_markdown(index=False),
        "\n\n### Exp. 4: Aligned Observable Assignment vs Scrambled Assignment\n\n",
        exp4[["dataset_key", "dataset", "K", "noise_condition", "shots", "n_pairs", "baseline_mean_nrmse", "model_mean_nrmse", "gain_pct", "ci95_pct", "win_rate", "q_value", "robust_positive"]].to_markdown(index=False),
        "\n\n### Exp. 4: Train-Size Resolved Control\n\n",
        exp4_train[["dataset_key", "dataset", "K", "noise_condition", "train_size", "n_pairs", "baseline_mean_nrmse", "model_mean_nrmse", "gain_pct", "ci95_pct", "win_rate", "q_value", "robust_positive"]].to_markdown(index=False),
        "\n\n### Exp. 5: Dissipative Spin-Ring Full-Grid Aggregate\n\n",
        exp5[["dataset_key", "dataset_name", "K", "n_pairs", "baseline_mean_nrmse", "model_mean_nrmse", "relative_gain", "relative_ci95_low", "relative_ci95_high", "win_rate", "q_value", "robust_positive"]].to_markdown(index=False),
        "\n\n### Exp. 5: Fixed Train=400 Reporting Summary\n\n",
        exp5_train400[["dataset_key", "dataset_name", "K", "train_size", "n_pairs", "baseline_mean_nrmse", "model_mean_nrmse", "relative_gain", "relative_ci95_low", "relative_ci95_high", "win_rate", "q_value", "robust_positive_cells", "total_cells", "robust_positive"]].to_markdown(index=False),
    ]
    if EXP4_HW.exists():
        status_rows = []
        for rel in [
            "measurement_plan.json",
            "hardware_preflight.json",
            "backend_metadata.json",
            "backend_calibration_snapshot.json",
            "transpilation_metadata.json",
            "job_manifest.csv",
            "counts.jsonl.gz",
            "raw_expectations.npz",
            "feature_tensors.npz",
            "hardware_trials.csv",
            "aligned_vs_scrambled.csv",
            "aligned_vs_cyclic_shifted.csv",
            "per_scramble.csv",
            "hardware_result_summary.csv",
            "hardware_provenance_summary.csv",
            "plots/hardware_aligned_vs_scrambled.png",
            "plots/hardware_timeseries_site2.png",
        ]:
            path = EXP4_HW / rel
            status_rows.append({"artifact": rel, "exists": bool(path.exists())})
        report.extend(
            [
                "\n\n## Optional IBM Hardware Pilot Status\n\n",
                pd.DataFrame(status_rows).to_markdown(index=False),
            ]
        )
        hw_result = EXP4_HW / "hardware_result_summary.csv"
        if hw_result.exists():
            report.extend(
                [
                    "\n\n### Exp. 4 IBM Hardware Pilot Result\n\n",
                    pd.read_csv(hw_result).to_markdown(index=False),
                ]
            )
        hw_prov = EXP4_HW / "hardware_provenance_summary.csv"
        if hw_prov.exists():
            report.extend(
                [
                    "\n\n### Exp. 4 IBM Hardware Provenance Summary\n\n",
                    pd.read_csv(hw_prov).to_markdown(index=False),
                ]
            )
    report.extend(
        [
            "\n\n## Claim Boundary\n\n",
            "This package is primarily a simulation package, plus an optional IBM hardware pilot for Exp. 4 when the corresponding provenance folder is present. Exp. 1--3 use exact expectation-value quantum features. Exp. 4 additionally simulates finite-shot measurement features for a hardware-style control; the optional IBM pilot tests the same aligned-vs-scrambled mechanism with identical hardware counts. Exp. 5 is a supporting reset-based mean-field dissipative spin-ring simulation that shows the same measurement-visible symmetry mechanism in a second QRC implementation family across the same 12 dataset/K settings, using a fixed `train_size=400` paper-facing reporting protocol plus full-grid CSV evidence. The package supports a symmetry-placement design principle for QRC, bounded matched-control quantum feature-map gains in cells where paired statistics support them, and measurement-visible symmetry controls. It does not claim general quantum advantage, analog-hardware advantage, or full Lindblad robustness.\n",
        ]
    )
    (ROOT / "FINAL_REPORT.md").write_text("".join(report))


def main() -> None:
    write_exp1_full_symmetry_tables()
    write_manifest()
    write_final_report()
    print("refreshed final reviewer docs")


if __name__ == "__main__":
    main()
