# confidentiality-scan-lite

Local heuristic screening of Git working trees, staged blobs, reachable history, commit metadata, filenames and references. Not a guarantee of confidentiality or a production security boundary.

## Install

Requires Python 3.11+, Git and uv. From the project directory:

```sh
uv sync
uv run confidentiality-scan-lite --help
```

## Configure

Copy `examples/rules.json` to a private directory outside the target repository, set permissions to 0600, and replace placeholders. `literal_terms` contains case-insensitive substring matches; `regex_patterns` contains Python regular expressions evaluated case-insensitively per line. At least one literal is required. Do not commit real rules.

## Run

```sh
uv run confidentiality-scan-lite ~/projects/ai-alignment-instructions \
  --config ~/.local/share/confidentiality-scan/confidentiality-rules.json \
  --include-rule-definitions
```

Use `--report PATH` for an explicit new report outside the target repository; otherwise a timestamped JSON report is created beside the configuration. Use `--no-progress` to disable the Rich display. Phase status and findings remain on stdout. Interactive progress is automatically disabled when stdout is redirected.

Reports contain scanner version, configuration SHA-256, phase counts, rule types and evaluation counts, findings, errors and exit status. `--include-rule-definitions` includes actual literals and regexes (including built-ins). Reports are private (0600), never overwritten, and may contain sensitive filenames and rule definitions. Rule status is conservative: partial if any scan error occurred, not_evaluated if no lines were checked, otherwise completed. Counts represent line/rule evaluations, not distinct secrets. Historical and current findings can duplicate.

Exit codes: 0 no findings/errors; 1 findings; 2 scan/report errors. CLI usage errors also return nonzero. Review findings manually. Public URLs and intentional author identities may be acceptable.

## Limitations

Line-based UTF-8 scanning; binary files, unsupported encodings, symlinks and submodules may be reported as unscanned. No semantic analysis, archive expansion, regex timeout, automatic remediation or approval workflow. Scans all local reachable refs, not just the intended push. Not hardened against concurrent filesystem changes or hostile Git configuration. No history modification or network access is intended. Git subprocesses disable the pager. Keep reports and rules private. The report is not a certification of confidentiality.

## Development

### Install development tools

Install Git, Python 3.11 or newer, and [uv](https://docs.astral.sh/uv/getting-started/installation/).
The repository pins its preferred development Python in `.python-version`.
Install [Just](https://just.systems/man/en/) on Ubuntu or WSL2:

```bash
sudo apt update
sudo apt install just
just --version
```

If Just is unavailable in your Ubuntu package repository, use an installation method from the official Just documentation. Just is a separate executable, not a Python dependency.

From the repository root, run `uv lock` once after changing dependencies, review the lockfile changes, and commit `uv.lock`. For normal development use:

```bash
just sync
just help
```

### Development commands

`just`, `just help`, and `just --list` display available recipes. `just --show coverage` displays a recipe's implementation; `just --dry-run check` previews the quality checks.

| Command | Purpose |
|---|---|
| `just sync` | Synchronize locked development dependencies |
| `just lock-check` | Verify lockfile consistency |
| `just test` | Run tests without coverage |
| `just coverage` | Run tests with branch coverage and terminal, HTML and XML reports |
| `just lint` | Check lint rules |
| `just format` | Format source files |
| `just format-check` | Check formatting without changing files |
| `just fix` | Apply safe lint fixes and formatting |
| `just check` | Run lock, formatting, lint and coverage checks |
| `just build` | Build fresh wheel and source distributions |
| `just check-build` | Build and validate distributions with Twine |
| `just version` | Display project version |
| `just status` | Display Git status |
| `just clean` | Remove generated build, coverage and cache artifacts |

### Testing and coverage

```bash
just test
just coverage
```

Equivalent commands without Just:

```bash
uv run --locked pytest -v
uv run --locked pytest -v --cov --cov-report=term-missing --cov-report=html --cov-report=xml
```

Coverage configuration is in `pyproject.toml`. Branch coverage is enabled. The terminal report lists missing lines; open `htmlcov/index.html` in a browser for detailed results. `coverage.xml` supports CI integrations, and `.coverage` contains raw data. These generated files are ignored by Git. Each coverage run starts fresh. No minimum threshold is enforced until a baseline is measured and a gate is approved. Coverage does not prove security correctness.

### Before committing

Run `just check` and inspect the staged diff. Run a confidentiality self-scan after committing and before pushing; manually review all findings. Keep real rules and reports outside the repository. See `AGENTS.md` for engineering constraints and `BACKLOG.md` for planned work. Publishing and release tagging are intentionally manual.

## Versioning and releases

The authoritative version is `[project].version` in `pyproject.toml`. The package follows [Semantic Versioning](https://semver.org/); during 0.x development the API is not considered stable. The initial planned release remains 0.1.0. Git tags use `vMAJOR.MINOR.PATCH`.

After installing this development update, run `uv lock` and `just sync` to resolve the added git-changelog development dependency. Review and commit the lockfile.

| Command | Purpose |
|---|---|
| `just version` | Display current package version |
| `just bump-preview patch` | Preview a patch bump (also accepts minor or major) |
| `just bump-patch` | Increment patch version |
| `just bump-minor` | Increment minor version |
| `just bump-major` | Increment major version |
| `just changelog-preview` | Render generated changelog to stdout |
| `just changelog` | Generate a private temporary candidate changelog |
| `just release-check` | Run quality and packaging validation |

Version bumps update package metadata and refresh the lockfile; inspect both changes. No recipe commits, tags, pushes or publishes. Do not bump the initial version merely for unreleased development changes.

Use [Conventional Commits](https://www.conventionalcommits.org/) so [git-changelog](https://pawamoy.github.io/git-changelog/) can categorize committed changes. The generator does not see uncommitted changes. Before the first tag, generated version headings may differ from the planned version. Review the candidate, merge relevant entries into `CHANGELOG.md`, preserve manual notes and delete the temporary file when finished. The tracked changelog is not overwritten automatically. Generated output can contain sensitive commit messages; keep it private until reviewed.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development and release workflow. GitHub Actions release automation and PyPI Trusted Publishing are planned, not configured.
