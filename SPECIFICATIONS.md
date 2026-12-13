# Specifications

- Preserve existing JSON configuration and case-insensitive line-based rules.
- Scan working tree, index, reachable commits, historical filenames, blobs and references.
- Report every evaluated rule, including zero findings; record configuration SHA-256 and version.
- Include definitions only with explicit opt-in; keep reports outside target repository with exclusive creation and mode 0600.
- Emit phase status to stdout and interactive Rich progress; no progress animation in redirected output.
- Return 0 for no findings/errors, 1 for findings, 2 for errors.
- Never rewrite history or push. Manual review is required.
