BOOTSTRAP_PYTHON ?= python
ifeq ($(OS),Windows_NT)
PYTHON ?= .venv/Scripts/python.exe
else
PYTHON ?= .venv/bin/python
endif

.PHONY: install format format-check lint typecheck test validate-plan validate-datasets validate-evidence smoke all data-list data-status validate-data-contracts validate-data-fixtures test-data test-data-integration dataset-cards phase2-report validate-phase2 dataset-catalog validate-phase3

install:
	$(BOOTSTRAP_PYTHON) -m venv .venv
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -e ".[dev]"

format:
	$(PYTHON) -m ruff format src tests scripts
	$(PYTHON) -m ruff check --fix src tests scripts

format-check:
	$(PYTHON) -m ruff format --check src tests scripts

lint:
	$(PYTHON) -m ruff check src tests scripts

typecheck:
	$(PYTHON) -m mypy src

test:
	$(PYTHON) -m pytest

validate-plan:
	$(PYTHON) scripts/validate_master_plan.py
	$(PYTHON) scripts/render_master_plan.py --check

validate-datasets:
	$(PYTHON) scripts/validate_dataset_registry.py

validate-evidence:
	$(PYTHON) scripts/validate_evidence_matrix.py

smoke:
	$(PYTHON) -m pytest tests/test_smoke_graph.py -q

data-list:
	$(PYTHON) -m cetra_aml.data --offline list

data-status:
	$(PYTHON) -m cetra_aml.data --offline status

validate-data-contracts:
	$(PYTHON) scripts/validate_data_contracts.py

validate-data-fixtures:
	$(PYTHON) scripts/validate_data_fixtures.py

test-data:
	$(PYTHON) -m pytest tests/test_data_phase2.py -q

test-data-integration:
	$(PYTHON) -m pytest tests/test_data_integration.py -m data_integration -q

dataset-cards:
	$(PYTHON) scripts/validate_dataset_cards.py

phase2-report:
	$(PYTHON) scripts/validate_phase2_report.py

validate-phase2: validate-data-contracts validate-data-fixtures test-data dataset-cards phase2-report

dataset-catalog:
	$(PYTHON) scripts/generate_dataset_catalog.py --check

validate-phase3:
	$(PYTHON) scripts/validate_phase3.py

all: format-check lint typecheck test validate-plan validate-datasets validate-evidence validate-phase2 dataset-catalog validate-phase3 smoke
