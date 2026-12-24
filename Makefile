PYTHON ?= python
export OPENBLAS_NUM_THREADS = 1
export OMP_NUM_THREADS = 4

.PHONY: audit reports paper train

audit:
	$(PYTHON) verify.py
	$(PYTHON) check_pivots.py

reports:
	$(PYTHON) report.py
	$(PYTHON) report.py --extra
	$(PYTHON) vision.py --report
	$(PYTHON) sensitivity.py --report
	$(PYTHON) gate.py --report
	$(PYTHON) extension.py --report
	$(PYTHON) figures.py

paper: reports
	pdflatex -interaction=nonstopmode -halt-on-error equal-slope.tex
	pdflatex -interaction=nonstopmode -halt-on-error equal-slope.tex

train:
	$(PYTHON) language.py
	$(PYTHON) extra.py
	$(PYTHON) vision.py
	$(PYTHON) sensitivity.py
	$(PYTHON) gate.py
	$(PYTHON) extension.py
	$(MAKE) reports
