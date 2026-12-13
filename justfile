# Development commands for confidentiality-scan-lite (Bash / Linux / WSL2).
set shell := ["bash", "-eu", "-o", "pipefail", "-c"]

# Display usage and available recipes (default).
default: help

# Display usage and available recipes.
help:
    @printf '%s\n' 'Usage: just <recipe>' '       just --show <recipe>' '       just --dry-run <recipe>' ''
    @just --list

# Synchronize locked development dependencies.
sync:
    uv sync --locked --group dev

# Check dependency lockfile consistency.
lock-check:
    uv lock --check

# Run automated tests.
test:
    uv run --locked pytest -v

# Run tests with branch coverage and generate reports.
coverage:
    uv run --locked pytest -v --cov --cov-report=term-missing --cov-report=html --cov-report=xml

# Check lint rules.
lint:
    uv run --locked ruff check .

# Format source files.
format:
    uv run --locked ruff format .

# Check formatting without modifying files.
format-check:
    uv run --locked ruff format --check .

# Apply safe lint fixes and format files.
fix:
    uv run --locked ruff check --fix .
    uv run --locked ruff format .

# Run all local quality checks.
check: lock-check format-check lint coverage

# Build fresh distributions (removes previous dist output).
build:
    rm -rf -- dist
    uv build --no-sources

# Build and validate distribution metadata.
check-build: build
    uv run --locked twine check dist/*.whl dist/*.tar.gz

# Display project version.
version:
    uv version

# Remove generated artifacts only.
clean:
    rm -rf -- build dist htmlcov .pytest_cache .ruff_cache .mypy_cache
    rm -f -- .coverage .coverage.* coverage.xml

# Display Git status.
status:
    git --no-pager status
