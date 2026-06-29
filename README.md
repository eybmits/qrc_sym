# Exploiting Symmetry in Quantum Reservoir Computing

Paper-facing reproducibility package for:

> Exploiting Symmetry in Quantum Reservoir Computing

The repository contains the manuscript source, the built 8-page PDF, checked
experiment outputs, deterministic figure/table renderers, hardware metadata,
manifests, checksums, and validators needed to audit the reported results from
saved CSVs and metadata.

## Repository Layout

- `paper/qai2026/`: IEEE/QAI manuscript source, bibliography, TikZ source,
  synced paper figures, and built `main.pdf`.
- `experiments/paper_experiments/`: authoritative experiment package used by
  the manuscript.
- `experiments/paper_experiments/publication_figures/`: generated figure
  sources and publication figure outputs.
- `reproduce_all.py`: one-command rebuild of paper-facing figures, generated
  tables, checksum ledger, package validation, and PDF.
- `MANIFEST.txt`: tracked repository inventory.

Legacy and audit outputs that remain under `experiments/paper_experiments/`
are documented as retained audit material in that directory. The active paper
pipeline is the package under `experiments/paper_experiments/`.

## Quick Reproduction

Install dependencies with either `requirements.txt` or `environment.yml`, then
run from the repository root:

```bash
python3 reproduce_all.py
```

Expected validator output:

```text
package validation passed
```

The command regenerates paper-facing figures and generated tables from checked
CSV summaries, syncs selected figures into `paper/qai2026/gfx/`, rebuilds
`paper/qai2026/main.pdf`, writes `PACKAGE_CHECKSUMS.sha256`, and validates the
package manifest.

## Manual Rebuild

```bash
python3 experiments/paper_experiments/plot_prediction_traces.py
python3 experiments/paper_experiments/plot_publication_figures.py
python3 experiments/paper_experiments/sync_paper_figures.py
python3 experiments/paper_experiments/make_paper_tables.py
python3 experiments/paper_experiments/write_package_checksums.py
python3 experiments/paper_experiments/validate_package.py

cd paper/qai2026
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Detailed source maps, rerun commands, and checked row counts are in
`experiments/paper_experiments/REPRODUCE.md`.

## External Data And Hardware Notes

- WeatherBench2/ERA5 Z500 stress-test outputs are checked into the package, but
  rerunning the stress test requires an external prepared NetCDF cache.
- IBM hardware validation metadata, circuit manifests, count archives, and
  aggregate results are checked in for audit. A live hardware rerun requires IBM
  credentials and currently available backends.
- The repository supports auditability of the reported results; it does not
  claim hardware quantum advantage.

## Validation Status

The package validator is expected to pass on a publication-ready checkout:

```text
package validation passed
```

Use `python3 reproduce_all.py` for the full paper-facing rebuild and validation
before submitting or archiving a release.

## Citation

Please cite the accompanying paper and repository metadata in `CITATION.cff`.

## License

Code in this repository is released under the MIT License; see `LICENSE`.
Paper text, figures, and checked experimental outputs are provided for
scientific reproducibility and should be cited via `CITATION.cff`.
