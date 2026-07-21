.PHONY: install test lint demo

install:
	python -m pip install -e .[dev]

test:
	pytest -q

lint:
	ruff check src tests scripts

demo:
	python scripts/run_mvp_demo.py --input examples/design_request.json
