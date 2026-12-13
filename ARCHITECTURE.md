# Architecture

Initial modular CLI: Typer parses arguments; Rich renders progress; the scan engine enumerates Git assets and evaluates compiled rules; JSON reporting records coverage and findings. The existing scanner is retained in one module for this initial migration. Separate engine, Git adapter and reporting modules are future refactoring candidates. No repository writes or remediation are intended.
