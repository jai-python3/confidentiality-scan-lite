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

# Preview a major, minor or patch increment without changing files.
bump-preview part:
    case {{quote(part)}} in major|minor|patch) uv version --bump {{quote(part)}} --dry-run ;; *) echo 'Expected major, minor or patch' >&2; exit 2 ;; esac

# Increment patch version and refresh lock metadata.
bump-patch:
    uv version --bump patch --no-sync
    uv lock --check

# Increment minor version and refresh lock metadata.
bump-minor:
    uv version --bump minor --no-sync
    uv lock --check

# Increment major version and refresh lock metadata.
bump-major:
    uv version --bump major --no-sync
    uv lock --check

# Preview generated changelog on stdout.
changelog-preview:
    uv run --locked git-changelog

# Generate a private candidate changelog for manual review (does not overwrite CHANGELOG.md).
changelog:
    @candidate=$(mktemp /tmp/confidentiality-changelog.XXXXXXXX); if uv run --locked git-changelog --convention conventional --template keepachangelog --output "$candidate"; then printf 'Candidate: %s\nReview and merge into CHANGELOG.md manually.\n' "$candidate"; else rm -f -- "$candidate"; exit 1; fi

# Run quality and packaging checks; does not authorize publication.
release-check: check check-build
    git --no-pager status --short
    uv version
