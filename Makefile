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

.PHONY: certify preprint
certify:
	$(PYTHON) -S chord/verify.py
	$(PYTHON) -S chord/quotas.py
	$(PYTHON) -S chord/stress.py
	$(PYTHON) -S chord/crosscheck.py
	$(PYTHON) -S chord/tables.py

preprint: certify
	$(PYTHON) chord/figures.py
	cd chord && pdflatex -interaction=nonstopmode -halt-on-error fixed-target.tex
	cd chord && pdflatex -interaction=nonstopmode -halt-on-error fixed-target.tex

.PHONY: midpoint midpoint-paper midpoint-challenge
midpoint:
	$(PYTHON) -S midpoint/finite.py
	$(PYTHON) -S midpoint/paths.py
	$(PYTHON) -S midpoint/solve.py
	$(PYTHON) -S midpoint/replay.py

midpoint-paper: midpoint
	$(PYTHON) midpoint/plot.py
	cd midpoint && pdflatex -interaction=nonstopmode -halt-on-error midpoint.tex
	cd midpoint && pdflatex -interaction=nonstopmode -halt-on-error midpoint.tex

midpoint-challenge:
	$(PYTHON) midpoint/challenge.py

.PHONY: asymmetric asymmetric-challenge asymmetric-paper
asymmetric:
	$(PYTHON) -S asymmetric/short.py
	$(PYTHON) -S asymmetric/results.py
	$(PYTHON) -S asymmetric/replay.py

asymmetric-challenge:
	$(PYTHON) asymmetric/challenge.py

asymmetric-paper: asymmetric
	$(PYTHON) asymmetric/plot.py
	cd asymmetric && pdflatex -interaction=nonstopmode -halt-on-error asymmetric.tex
	cd asymmetric && pdflatex -interaction=nonstopmode -halt-on-error asymmetric.tex

.PHONY: prices prices-paper prices-algebra
prices:
	$(PYTHON) -S prices/batch.py
	$(PYTHON) -S prices/check.py
	$(PYTHON) -S prices/adversary.py
	$(PYTHON) -S prices/precision.py
	$(PYTHON) -S prices/replay_gap.py
	$(PYTHON) -S prices/exact_rounds.py
	$(PYTHON) -S prices/three.py
	$(PYTHON) -S prices/check_three.py
	$(PYTHON) -S prices/replay_information.py
	$(PYTHON) -S prices/application_check.py
	$(PYTHON) -S prices/audit.py

prices-algebra:
	$(PYTHON) prices/algebra.py

prices-paper: prices
	$(PYTHON) prices/figures.py
	cd prices && pdflatex -interaction=nonstopmode -halt-on-error prices.tex
	cd prices && pdflatex -interaction=nonstopmode -halt-on-error prices.tex

.PHONY: decay decay-paper decay-lean
decay:
	$(PYTHON) -S decay/check.py
	$(PYTHON) -S decay/test_search.py

decay-paper: decay
	cd decay && pdflatex -interaction=nonstopmode -halt-on-error decay.tex
	cd decay && pdflatex -interaction=nonstopmode -halt-on-error decay.tex

decay-lean:
	cd formal && lake env lean -DwarningAsError=true ../decay/Pivot.lean
