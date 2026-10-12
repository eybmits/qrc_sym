.DEFAULT_GOAL := help
.PHONY: help setup setup-weather setup-hardware check reproduce figures validate checksums clean

help:
	@echo "Scientific handoff targets"
	@echo "  setup           install the core paper environment"
	@echo "  setup-weather   install core plus WeatherBench dependencies"
	@echo "  setup-hardware  install core plus IBM hardware dependencies"
	@echo "  check           recompute saved results and simulate one paper seed"
	@echo "  reproduce       regenerate tables and build all four PDFs"
	@echo "  figures         regenerate Figs. 2-5 and the table without paper compilation"
	@echo "  validate        validate artifacts, portability, claims, and PDFs"
	@echo "  checksums       refresh the scientific artifact checksum ledger"
	@echo "  clean           remove ignored caches and build intermediates"

setup:
	python3 -m pip install -r requirements.txt

setup-weather:
	python3 -m pip install -r requirements-weather.txt

setup-hardware:
	python3 -m pip install -r requirements-hardware.txt

reproduce:
	python3 reproduce_all.py

check:
	python3 scripts/check_reproduction.py

figures:
	python3 reproduce_all.py --figures --no-pdf

validate:
	python3 scripts/validate_handoff.py

checksums:
	python3 scripts/write_artifact_checksums.py

clean:
	find paper/qai2026 -maxdepth 1 -type f \
		\( -name '*.aux' -o -name '*.bbl' -o -name '*.blg' -o -name '*.fdb_latexmk' \
		-o -name '*.fls' -o -name '*.log' -o -name '*.out' -o -name '*.synctex.gz' \) \
		-delete
	find . -path ./.git -prune -o -name '.DS_Store' -type f -exec rm -f {} +
	find . -path ./.git -prune -o -name '__pycache__' -type d -prune -exec rm -rf {} +
	rm -rf tmp experiments/paper_experiments/publication_figures
