BOOTSTRAP_PYTHON ?= python
ifeq ($(OS),Windows_NT)
PYTHON ?= .venv/Scripts/python.exe
else
PYTHON ?= .venv/bin/python
endif

.PHONY: install format format-check lint typecheck test validate-plan validate-datasets validate-evidence smoke all data-list data-status validate-data-contracts validate-data-fixtures test-data test-data-integration dataset-cards phase2-report validate-phase2 phase2-check dataset-catalog validate-phase3 test-phase3 phase3-check phase3-amlsim validate-phase4 test-phase4 phase4-smoke validate-phase5 test-phase5 phase5-check phase5-amlsim validate-phase6 test-phase6 phase6-check phase6-amlsim validate-phase7 test-phase7 phase7-check phase7-amlsim

install:
	$(BOOTSTRAP_PYTHON) -m venv .venv
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -e ".[dev,phase4,phase5,phase6,phase7]"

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

phase2-check: format-check lint typecheck test validate-plan validate-datasets validate-evidence validate-phase2 dataset-catalog smoke

dataset-catalog:
	$(PYTHON) scripts/generate_dataset_catalog.py --check

validate-phase3:
	$(PYTHON) scripts/validate_phase3.py

test-phase3:
	$(PYTHON) -m pytest tests/test_phase3.py -q

phase3-check: format-check lint typecheck test validate-plan validate-datasets validate-evidence validate-phase2 dataset-catalog validate-phase3 validate-phase4 smoke

phase3-amlsim:
	$(PYTHON) -m cetra_aml.data prepare --dataset amlsim
	$(PYTHON) -m cetra_aml.data build-splits --dataset amlsim
	$(PYTHON) -m cetra_aml.data build-graph --dataset amlsim
	$(PYTHON) -m cetra_aml.data build-structural-features --dataset amlsim
	$(PYTHON) -m cetra_aml.data build-temporal-features --dataset amlsim
	$(PYTHON) -m cetra_aml.data detect-motifs --dataset amlsim
	$(PYTHON) -m cetra_aml.data validate-splits --dataset amlsim
	$(PYTHON) -m cetra_aml.data audit-splits --dataset amlsim

validate-phase4:
	$(PYTHON) scripts/validate_phase4.py

test-phase4:
	$(PYTHON) -m pytest tests/test_phase4.py -q

phase4-smoke:
	$(PYTHON) -m cetra_aml.evaluation run-suite --profile smoke

validate-phase5:
	$(PYTHON) scripts/validate_phase5.py

test-phase5:
	$(PYTHON) -m pytest tests/test_phase5.py -q

phase5-check: format-check lint typecheck test validate-plan validate-datasets validate-evidence validate-phase2 dataset-catalog validate-phase3 validate-phase4 validate-phase5 smoke

phase5-amlsim:
	$(PYTHON) -m cetra_aml.models train-suite --profile full
	$(PYTHON) scripts/freeze_phase5_evidence.py
	$(PYTHON) scripts/validate_phase5.py

validate-phase6:
	$(PYTHON) scripts/validate_phase6.py

test-phase6:
	$(PYTHON) -m pytest tests/test_phase6.py -q

phase6-check: format-check lint typecheck test validate-plan validate-datasets validate-evidence validate-phase2 dataset-catalog validate-phase3 validate-phase4 validate-phase5 validate-phase6 smoke

phase6-amlsim:
	$(PYTHON) -m cetra_aml.models train-suite --phase 6 --profile full
	$(PYTHON) scripts/freeze_phase6_evidence.py
	$(PYTHON) scripts/validate_phase6.py

validate-phase7:
	$(PYTHON) scripts/validate_phase7.py

test-phase7:
	$(PYTHON) -m pytest tests/test_phase7.py -q

phase7-check: format-check lint typecheck test validate-plan validate-datasets validate-evidence validate-phase2 dataset-catalog validate-phase3 validate-phase4 validate-phase5 validate-phase6 validate-phase7 smoke

phase7-amlsim:
	$(PYTHON) -m cetra_aml.models build-subgraphs --dataset amlsim
	$(PYTHON) -m cetra_aml.models train-suite --phase 7 --profile development --mode development
	$(PYTHON) -m cetra_aml.models freeze-phase7
	$(PYTHON) -m cetra_aml.models train-suite --phase 7 --profile full --mode canonical
	$(PYTHON) -m cetra_aml.models typology-stress
	$(PYTHON) scripts/freeze_phase7_evidence.py
	$(PYTHON) scripts/validate_phase7.py

all: format-check lint typecheck test validate-plan validate-datasets validate-evidence validate-phase2 dataset-catalog validate-phase3 validate-phase4 validate-phase5 validate-phase6 validate-phase7 smoke
