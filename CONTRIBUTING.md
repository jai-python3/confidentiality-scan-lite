# Contributing

## Development workflow

Install Git, uv and Just as described in README.md. Run `just sync` and `just help` from the repository root. Use Python 3.11 or newer and the preferred development version in `.python-version`.

Review ARCHITECTURE.md, SPECIFICATIONS.md, BACKLOG.md and AGENTS.md before changing behavior. Keep changes focused, add regression tests and use synthetic data only. Run `just test`, `just coverage` and `just check`; use `just check-build` for packaging changes. Review the staged diff and lockfile. Do not weaken checks to pass them. Coverage thresholds remain provisional.

## Commit conventions

Use Conventional Commits, for example `feat(scanner): add rule-specific allowlists` or `fix(git): support repositories without commits`. Use `docs`, `test`, `refactor`, `perf`, `build`, `ci`, `chore` or `style` as appropriate. Mark breaking changes with `!` or a `BREAKING CHANGE:` footer. Do not include confidential data in messages. Use `git --no-pager` for Git commands.

## Version policy

`pyproject.toml` is the authoritative version source. Use `just version` and `just bump-preview patch` (or minor/major) before an approved increment. Use `just bump-patch`, `just bump-minor` or `just bump-major` to apply it; review `pyproject.toml` and `uv.lock`. Do not independently edit runtime version constants. Runtime metadata should derive from the installed distribution. Before 1.0.0, explicitly decide how breaking changes are versioned; do not automatically promote to 1.0.0. The initial release is planned as 0.1.0, without a bump.

## Changelog

Maintain notable changes under Unreleased. `just changelog-preview` renders committed history and `just changelog` writes a temporary candidate. Inspect it for confidential content and reconcile it with existing manual entries. Delete the candidate after review. The generator may infer different version headings from untagged history; the approved package version and actual release state govern the tracked changelog. Do not overwrite manually maintained notes blindly.

## Release preparation and approval

1. Confirm the intended version, clean starting working tree and release scope. Apply an approved bump only if needed.
2. Generate and review the changelog candidate. Move approved Unreleased notes into the selected version section with the actual release date when preparing the release. Preserve earlier releases.
3. Run `just release-check`. Review wheel and source archive contents, dependency changes, and all validation results. Do not publish stale artifacts.
4. Review staged changes and run a confidentiality scan of the repository. Resolve errors and obtain human disposition of findings. Separately inspect distribution artifacts; repository scanning does not certify their contents.
5. With explicit approval, create the release commit. Verify the resulting commit and repeat the confidentiality scan before any push. Confirm the release version matches package metadata and the changelog.
6. With explicit approval, create an annotated tag `vMAJOR.MINOR.PATCH` on the validated release commit. Review the tag and scan again before pushing it. Push only approved refs, not all tags. Never force-push as part of routine release preparation.
7. Create the GitHub Release and publish the validated distributions only after separate authorization and successful release checks. Verify the published version and artifacts. GitHub Actions and PyPI Trusted Publishing are planned; no publishing automation is currently enabled.

If any check fails, stop and report the failure. Do not bypass CI, suppress errors, or automatically commit, tag, push or publish. Report limitations and unexecuted checks.
