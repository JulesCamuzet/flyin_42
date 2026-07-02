REQUIREMENTS=requirements.txt
VENV=venv
MAIN=fly_in.py
PYTHON=python3
PY=$(VENV)/bin/python
PIP=$(VENV)/bin/pip
FLAKE8=$(VENV)/bin/flake8
MYPY=$(VENV)/bin/mypy

$(VENV):
	$(PYTHON) -m venv $(VENV)

install: $(VENV)
	$(PIP) install -r $(REQUIREMENTS)

run: install
	$(PY) $(MAIN) $(FLAGS) $(INPUT)

lint: install
	$(FLAKE8) .
	$(MYPY) . --warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs \

lint-strict: install
	$(FLAKE8) .
	$(MYPY) --strict .

clean:
	find . -name __pycache__ -exec rm -rf {} +
	find . -name .mypy_cache -exec rm -rf {} +
	find . -name .DS_Store -type f -delete
	rm -rf $(VENV)

debug: install
	$(PY) -m pdb $(MAIN) $(FLAGS) $(INPUT)
