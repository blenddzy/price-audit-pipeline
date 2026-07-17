.PHONY: fetch generate pipeline dashboard test all setup clean

PYTHON = python
PIP = pip

setup:
	$(PIP) install -e .

fetch:
	$(PYTHON) scripts/fetch_online_data.py

generate:
	$(PYTHON) scripts/generate_supplier_data.py
	$(PYTHON) scripts/generate_catalog.py

pipeline:
	$(PYTHON) -m src.pipeline

dashboard:
	streamlit run src/dashboard/app.py

test:
	pytest tests/ -v

all: fetch generate pipeline

clean:
	rm -rf data/raw/* data/processed/* data/reports/*
