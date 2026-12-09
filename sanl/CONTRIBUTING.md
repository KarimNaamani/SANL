# Contributing to SANL

Thank you for your interest in SANL.

SANL is a community-driven open-source project focused on stability, readability and long-term maintainability. Before contributing, please read the guidelines below.

## Project philosophy

SANL is considered **feature-complete** for version 1.x.

Contributions are welcome for:

* Bug fixes
* Documentation improvements
* Test coverage
* Performance optimizations
* Internationalization (FR/EN)

Large language changes or incompatible syntax proposals should be discussed before implementation.

## Development environment

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

Install the project in editable mode:

```bash
pip install -e .
```

Run the complete test suite:

```bash
pytest
```

All tests must pass before submitting a pull request.

## Coding standards

* Python 3.11+
* Follow PEP 8
* Prefer explicit, readable code over clever implementations.
* Public classes and functions must include docstrings.
* Keep SANL terminology consistent across the project.

## Tests

Every functional modification must include appropriate tests.

The project contains:

* Unit tests
* Integration tests
* Scribus publication tests
* Non-regression tests

Avoid introducing changes that break existing editorial rendering.

## Pull requests

Please ensure that:

1. The branch is up to date.
2. All tests pass.
3. The pull request has a clear description.
4. New behavior is documented when applicable.

## Reporting issues

When reporting a bug, include:

* SANL version
* Operating system
* Python version
* Minimal reproducible SANL document
* Expected vs actual behavior

Thank you for helping improve SANL.
