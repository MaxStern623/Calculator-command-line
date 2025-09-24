Calculator Command-line

Simple command-line calculator scaffold.

This repository contains a minimal, safe Python calculator that can be run from the terminal or used as a library. It demonstrates a small project layout, a REPL-style CLI, a safe expression evaluator (uses the `ast` module), and a basic test.

Quick start
```
# create a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate
pip install -e .

# run the calculator REPL
python -m calculator

# evaluate a single expression
python -m calculator -e "2 * (3 + 4) / 7"

# run tests
pytest -q
```

Note
```
CI enforces 100% test coverage for the `calculator` package. Use the CLI or pytest locally to verify coverage before pushing:

`python -m calculator --coverage`  # runs pytest with coverage and fails if <100%
or
`pytest -q --cov=calculator --cov-fail-under=100`
```

Coverage
```
# run tests with coverage
pytest -q --cov=calculator --cov-report=term-missing
```

CLI coverage command (enforces 100% coverage)
```
# from the calculator package CLI (runs pytest --cov and fails if coverage < 100%)
python -m calculator --coverage
```

Badge (placeholder)
```
![coverage](https://img.shields.io/badge/coverage-100%25-brightgreen)
```

Project layout
- `pyproject.toml` - minimal project metadata and entry-point
- `.gitignore` - ignores common Python artifacts
- `calculator/` - package source
	- `core.py` - safe expression evaluator
	- `cli.py` - command-line interface and REPL
	- `__main__.py` - module entry for `python -m calculator`
- `tests/` - basic tests for the evaluator

Goals
- Provide a focused, safe evaluator for common arithmetic operations
- Be easy to run and extend

Next steps
- Add more functions (sin, cos, etc.) behind a safe whitelist
- Improve REPL (history, multi-line input)
This is a test to make sure that the repository is connected properly