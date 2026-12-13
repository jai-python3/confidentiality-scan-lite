# Engineering backlog

This register tracks proposed enhancements, known defects and engineering work. Priorities and release assignments are provisional. Detailed implementation and acceptance criteria may be tracked in GitHub Issues; link them here rather than duplicating them. No release assignment is implied.

| ID | Description | Type | Priority | Status | Issue |
|---|---|---|---|---|---|
| ENH-001 | Finding dispositions and reviewer approvals | Enhancement | High | Proposed | — |
| ENH-002 | Rule-specific allowlists with explicit review | Enhancement | High | Proposed | — |
| ENH-003 | Stable descriptive rule identifiers | Enhancement | Medium | Proposed | — |
| ENH-004 | Correlate duplicate findings across scan scopes | Enhancement | Medium | Proposed | — |
| ENH-005 | Human-readable Markdown reports | Enhancement | Medium | Proposed | — |
| ENH-006 | Improve progress display for zero-unit phases | Enhancement | Low | Proposed | — |
| ENH-007 | Report explicit scan coverage exclusions | Enhancement | High | Proposed | — |
| BUG-001 | Support repositories without commits | Defect | High | Open | — |
| BUG-002 | Support regex-only configurations | Defect | High | Open | — |
| TEST-001 | Expand regression tests and establish coverage baseline | Testing | High | Proposed | — |
| TECH-001 | Decompose monolithic CLI implementation | Technical debt | Medium | Proposed | — |
| DEV-001 | Establish standardized development commands and coverage reporting | Developer tooling | High | In progress | — |
| CI-001 | Establish GitHub Actions CI | CI/CD | High | Proposed | — |
| CI-002 | Support pre-commit integration | CI/CD | High | Proposed | — |

| REL-001 | Establish semantic version management using uv | Release engineering | High | In progress | — |
| REL-002 | Establish automated changelog generation and review | Release engineering | High | In progress | — |
| REL-003 | Establish Conventional Commit conventions | Release engineering | High | In progress | — |
| REL-004 | Establish release validation recipes | Release engineering | High | In progress | — |
| REL-005 | Establish GitHub Release automation | Release engineering | Medium | Proposed | — |
| REL-006 | Establish PyPI Trusted Publishing | Release engineering | Medium | Proposed | — |
| REL-007 | Establish release approval and confidentiality gates | Release engineering | High | In progress | — |

## Management conventions

- IDs are stable and never reused. BUG-001 replaces the previously proposed ENH-008.
- Status: Proposed, Open, In progress, Blocked, Done or Deferred. Mark Done only after acceptance checks pass.
- Priority: High (security, correctness or release readiness), Medium (maintainability or usability), Low (minor improvement).
- Record implementation evidence and issue links as work progresses. Record delivered user-facing changes in CHANGELOG.md.
- Do not include real confidential data, private rule definitions or sensitive findings in backlog entries or GitHub Issues.

## Coverage policy proposal

Measure the baseline first. Proposed eventual targets are 90% line coverage and 85% branch coverage overall, with full branch coverage for critical rule evaluation, configuration validation, report handling and error paths where practical. These are not enforced gates. Define independent measurements and approve thresholds before CI enforcement; combined coverage is not equivalent to separate line and branch thresholds.
