.PHONY: setup sample-data run test clean

PYTHON ?= python3
VENV ?= .venv
BIN := $(VENV)/bin

setup:
	$(PYTHON) -m venv $(VENV)
	$(BIN)/python -m pip install --upgrade pip
	$(BIN)/python -m pip install -e ".[dev]"

sample-data:
	$(BIN)/python scripts/create_sample_data.py

run:
	$(BIN)/vendor-etl --input data/raw --warehouse data/warehouse/vendor_metrics.db

test:
	$(BIN)/pytest -q

clean:
	rm -rf data/warehouse .pytest_cache
