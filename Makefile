# make reproduce  -> regenerates results/results.json and all CSV tables
# make test       -> fast tests;  make test-all -> including the slow full regression
PY ?= python3

reproduce:
	$(PY) src/make_results.py
	cd results && PYTHONPATH=../src $(PY) ../src/methods.py    > methods_output.txt
	cd results && PYTHONPATH=../src $(PY) ../src/b3_sweep.py   > b3_output.txt
	cd results && PYTHONPATH=../src $(PY) ../src/false_alarm.py > false_alarm_output.txt
	cd results && PYTHONPATH=../src $(PY) ../src/mirror.py     > mirror_check_output.txt
	cd results && PYTHONPATH=../src $(PY) ../src/b1_check.py   > b1_check_output.txt
	cd results && PYTHONPATH=../src $(PY) ../src/b2_check.py   > b2_check_output.txt
	cd results && PYTHONPATH=../src $(PY) ../src/extra_snapshot_checks.py > extra_snapshot_checks_output.txt
	cd results && PYTHONPATH=../src $(PY) ../src/reproduce_paper.py > reproduce_paper_output.txt

test:
	$(PY) -m pytest -q -m "not slow"

test-all:
	$(PY) -m pytest -q

.PHONY: reproduce test test-all
