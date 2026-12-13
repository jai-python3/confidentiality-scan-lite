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

```sh
uv run pytest
uv run ruff check
uv run ruff format --check
```

Generate and commit `uv.lock` using `uv lock` if not supplied. Review the proposed MIT license before publishing.
