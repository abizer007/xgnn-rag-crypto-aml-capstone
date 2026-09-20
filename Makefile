BOOTSTRAP_PYTHON ?= python
ifeq ($(OS),Windows_NT)
PYTHON ?= .venv/Scripts/python.exe
else
PYTHON ?= .venv/bin/python
endif

.PHONY: install format format-check lint typecheck test validate-plan validate-datasets validate-evidence smoke all data-list data-status validate-data-contracts validate-data-fixtures test-data test-data-integration dataset-cards phase2-report validate-phase2 phase2-check dataset-catalog validate-phase3 test-phase3 phase3-check phase3-amlsim validate-phase4 test-phase4 phase4-smoke validate-phase5 test-phase5 phase5-check phase5-amlsim validate-phase6 test-phase6 phase6-check phase6-amlsim validate-phase7 test-phase7 phase7-check phase7-amlsim validate-phase8 test-phase8 phase8-check phase8-amlsim validate-multidata-a multidata-a-check multidata-a-local validate-multidata-b test-multidata-b multidata-b-check multidata-b-local validate-multidata-c test-multidata-c multidata-c-check multidata-c-freeze validate-multidata-d test-multidata-d multidata-d-check validate-phase9a test-phase9a phase9a-check validate-mda-e test-mda-e mda-e-check

install:
	$(BOOTSTRAP_PYTHON) -m venv .venv
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -e ".[dev,phase4,phase5,phase6,phase7,phase8]"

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

validate-phase8:
	$(PYTHON) scripts/validate_phase8.py

test-phase8:
	$(PYTHON) -m pytest tests/test_phase8.py -q

phase8-check: format-check lint typecheck test validate-plan validate-datasets validate-evidence validate-phase2 dataset-catalog validate-phase3 validate-phase4 validate-phase5 validate-phase6 validate-phase7 validate-phase8 smoke

phase8-amlsim:
	$(PYTHON) -m cetra_aml.models train-suite --phase 8 --profile development --mode development
	$(PYTHON) -m cetra_aml.models freeze-phase8
	$(PYTHON) -m cetra_aml.models phase8-synthesis-realism
	$(PYTHON) -m cetra_aml.models train-suite --phase 8 --profile canonical --mode canonical
	$(PYTHON) -m cetra_aml.models freeze-phase8-scarcity
	$(PYTHON) -m cetra_aml.models phase8-scarcity
	$(PYTHON) scripts/freeze_phase8_evidence.py
	$(PYTHON) scripts/validate_phase8.py

validate-multidata-a:
	$(PYTHON) scripts/validate_multi_dataset_activation_a.py

multidata-a-check: format-check lint typecheck test validate-plan validate-datasets validate-evidence validate-phase2 dataset-catalog validate-phase3 validate-phase4 validate-phase5 validate-phase6 validate-phase7 validate-phase8 validate-multidata-a smoke

multidata-a-local:
	$(PYTHON) scripts/validate_multi_dataset_activation_a.py --real-local

validate-multidata-b:
	$(PYTHON) scripts/validate_multi_dataset_activation_b.py

test-multidata-b:
	$(PYTHON) -m pytest tests/test_mda_b.py -q

multidata-b-check: format-check lint typecheck test validate-plan validate-datasets validate-evidence validate-phase2 dataset-catalog validate-phase3 validate-phase4 validate-phase5 validate-phase6 validate-phase7 validate-phase8 validate-multidata-a validate-multidata-b smoke

multidata-b-local:
	$(PYTHON) scripts/validate_multi_dataset_activation_b.py --real-local

validate-multidata-c:
	$(PYTHON) scripts/validate_multi_dataset_activation_c.py

test-multidata-c:
	$(PYTHON) -m pytest tests/test_mda_c.py -q

multidata-c-check: format-check lint typecheck test validate-plan validate-datasets validate-evidence validate-phase2 dataset-catalog validate-phase3 validate-phase4 validate-phase5 validate-phase6 validate-phase7 validate-phase8 validate-multidata-a validate-multidata-b validate-multidata-c smoke

multidata-c-freeze:
	$(PYTHON) scripts/freeze_mda_c_evidence.py
	$(PYTHON) scripts/validate_multi_dataset_activation_c.py

validate-multidata-d:
	$(PYTHON) scripts/validate_multi_dataset_activation_d.py

test-multidata-d:
	$(PYTHON) -m pytest tests/test_mda_d.py -q

multidata-d-check: format-check lint typecheck test validate-plan validate-datasets validate-evidence validate-phase2 dataset-catalog validate-phase3 validate-phase4 validate-phase5 validate-phase6 validate-phase7 validate-phase8 validate-multidata-a validate-multidata-b validate-multidata-c validate-multidata-d smoke

validate-phase9a:
	$(PYTHON) scripts/validate_phase9a.py

validate-mda-e:
	$(PYTHON) scripts/validate_mda_e.py

test-mda-e:
	$(PYTHON) -m pytest tests/test_mda_e.py -q

test-phase9a:
	$(PYTHON) -m pytest tests/test_phase9a.py -q

phase9a-check: format-check lint typecheck test validate-plan validate-datasets validate-evidence validate-phase2 dataset-catalog validate-phase3 validate-phase4 validate-phase5 validate-phase6 validate-phase7 validate-phase8 validate-multidata-a validate-multidata-b validate-multidata-c validate-multidata-d validate-phase9a smoke

mda-e-check: format-check lint typecheck test validate-plan validate-datasets validate-evidence validate-phase2 dataset-catalog validate-phase3 validate-phase4 validate-phase5 validate-phase6 validate-phase7 validate-phase8 validate-multidata-a validate-multidata-b validate-multidata-c validate-multidata-d validate-phase9a validate-mda-e test-mda-e smoke

validate-mda-f:
	$(PYTHON) scripts/validate_mda_f.py

test-mda-f:
	$(PYTHON) -m pytest tests/test_mda_f.py -q

mda-f-check: mda-e-check validate-mda-f test-mda-f

all: mda-f-check

.PHONY: validate-phase20 test-phase20 dashboard-phase20
validate-phase20:
	$(PYTHON) scripts/validate_phase20.py

test-phase20:
	$(PYTHON) -m pytest tests/test_phase20.py tests/test_phase20_app.py -q

dashboard-phase20:
	$(PYTHON) scripts/run_phase20_dashboard.py --real-local
