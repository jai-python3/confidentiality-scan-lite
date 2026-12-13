#!/usr/bin/env python3
"""Local, read-only heuristic scanner for Git repositories."""

import hashlib
from importlib.metadata import PackageNotFoundError, version
from types import SimpleNamespace
from typing import Annotated

import typer
from rich.console import Console
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
)

try:
    VERSION = version("confidentiality-scan-lite")
except PackageNotFoundError:
    VERSION = "0.1.0"
app = typer.Typer(add_completion=False, pretty_exceptions_enable=False)
import ipaddress
import json
import os
import re
import stat
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

RULES = {
    "email": r"\b[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}\b",
    "private-key": r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----",
    "credential-assignment": r"""\b(?:password|passwd|secret|api[_-]?key|access[_-]?token|client[_-]?secret)\s*["']?\s*[:=]\s*["']?[^\s"'<>]{8,}""",
    "token": r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|(?:AKIA|ASIA)[A-Z0-9]{16})\b",
    "internal-url": r'https?://[^\s/<>"\']*(?:\.internal|\.local|\.corp|\.lan|\.gov)(?=[:/\s<>"\']|$)',
    "personal-path": r"(?:/home/|/Users/|[A-Z]:\\Users\\)[^\s/\\]+",
    "ipv4": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
    "possible-sensitive-id": r"\b\d{3}-\d{2}-\d{4}\b",
}


@app.command()
def main(
    repository: Annotated[Path, typer.Argument(help="Git repository")],
    config: Annotated[Path, typer.Option(help="Private JSON rules outside repository")],
    report: Annotated[
        Path | None, typer.Option(help="New JSON report outside repository")
    ] = None,
    include_rule_definitions: Annotated[
        bool, typer.Option(help="Include sensitive rule definitions in report")
    ] = False,
    progress: Annotated[
        bool, typer.Option(help="Enable Rich terminal progress")
    ] = True,
):
    """Scan local Git assets and write a private coverage report."""
    with Progress(
        SpinnerColumn(),
        TextColumn("{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        console=Console(),
        disable=not progress or not sys.stdout.isatty(),
    ) as display:
        code = scan_repository(
            SimpleNamespace(
                repository=repository,
                config=config,
                report=report,
                include_rule_definitions=include_rule_definitions,
            ),
            display,
        )
    raise typer.Exit(code)


def scan_repository(a, display):
    started = datetime.now(UTC)
    report_path = (
        a.report
        or a.config.resolve().parent / f"scan-report-{started:%Y%m%dT%H%M%S%fZ}.json"
    )
    report = {
        "started_utc": started.isoformat(),
        "scanner_version": VERSION,
        "configuration_sha256": None,
        "rule_counts": {},
        "phases": {},
        "rules": {},
        "findings": [],
        "errors": [],
    }
    phase = None
    task = None
    console = display.console
    report_file = None

    def status(message):
        console.print("STATUS: " + message, markup=False, highlight=False)

    def begin(name):
        nonlocal phase, task
        if phase is not None:
            finish()
        phase = name
        task = display.add_task(name, total=None)
        report["phases"][name] = {
            "status": "running",
            "scanned_units": 0,
            "findings": 0,
            "errors": 0,
        }
        status("Starting " + name)

    def finish(aborted=False):
        if phase is None:
            return
        entry = report["phases"][phase]
        if task is not None:
            if not aborted and not entry["errors"]:
                display.update(
                    task, total=entry["scanned_units"], completed=entry["scanned_units"]
                )
            display.stop_task(task)
        entry["status"] = (
            "aborted"
            if aborted
            else "completed_with_errors"
            if entry["errors"]
            else "completed"
        )
        status(
            f"{phase}: {entry['status']}; units={entry['scanned_units']}; findings={entry['findings']}; errors={entry['errors']}"
        )

    def error(message, location=None):
        nonlocal errors
        errors += 1
        if phase is not None:
            report["phases"][phase]["errors"] += 1
        report["errors"].append(
            {"phase": phase, "reason": message, "location": location}
        )
        print(message, ascii(location) if location is not None else "", flush=True)

    findings = errors = scanned = 0
    env = dict(
        os.environ,
        GIT_OPTIONAL_LOCKS="0",
        GIT_NO_REPLACE_OBJECTS="1",
        GIT_NO_LAZY_FETCH="1",
        GIT_TERMINAL_PROMPT="0",
    )

    def git(*args):
        return subprocess.check_output(
            ["git", "--no-pager", "-C", str(a.repository), *args],
            env=env,
            stderr=subprocess.PIPE,
        )

    def scan(data, location):
        nonlocal findings, errors, scanned
        if b"\0" in data:
            error("UNSCANNED binary:", location)
            return
        try:
            content = data.decode("utf-8-sig")
        except UnicodeError:
            error("UNSCANNED encoding:", location)
            return
        scanned += 1
        display.advance(task)
        report["phases"][phase]["scanned_units"] += 1
        for name, _ in rules:
            report["rules"][name]["scanned_units"] += 1
        for n, line in enumerate(content.splitlines(), 1):
            for name, pattern in rules:
                report["rules"][name]["lines_checked"] += 1
                matches = pattern.finditer(line)
                if name == "ipv4":
                    matched = any(valid_ip(m.group()) for m in matches)
                else:
                    matched = next(matches, None) is not None
                if matched:
                    findings += 1
                    report["phases"][phase]["findings"] += 1
                    report["rules"][name]["findings"] += 1
                    report["findings"].append(
                        {"phase": phase, "location": location, "line": n, "rule": name}
                    )
                    console.print(
                        f"FINDING {location!a}:{n} [{name}]",
                        markup=False,
                        highlight=False,
                    )

    def valid_ip(value):
        try:
            ipaddress.IPv4Address(value)
            return True
        except ValueError:
            return False

    try:
        root = Path(
            os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\n"))
        ).resolve()
        a.repository = root
        if a.config.resolve().is_relative_to(root):
            raise ValueError("Configuration must be outside repository")
        if report_path.resolve().is_relative_to(root):
            raise ValueError("Report must be outside repository")
        report_file = os.fdopen(
            os.open(report_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600),
            "w",
            encoding="utf-8",
        )
        begin("configuration validation")
        raw_config = a.config.read_bytes()
        report["configuration_sha256"] = hashlib.sha256(raw_config).hexdigest()
        config = json.loads(raw_config.decode("utf-8"))
        literals, regexes = config["literal_terms"], config["regex_patterns"]
        if (
            not isinstance(literals, list)
            or not isinstance(regexes, list)
            or not literals
        ):
            raise ValueError("Provide at least one literal term and a regex list")
        if any(not isinstance(x, str) or not x.strip() for x in literals + regexes):
            raise ValueError("Invalid empty or non-string rule")
        rules = [(k, re.compile(v, re.IGNORECASE)) for k, v in RULES.items()]
        rules += [
            (f"literal-{i}", re.compile(re.escape(v), re.IGNORECASE))
            for i, v in enumerate(literals, 1)
        ]
        rules += [
            (f"regex-{i}", re.compile(v, re.IGNORECASE))
            for i, v in enumerate(regexes, 1)
        ]
        report["rule_counts"] = {
            "builtin": len(RULES),
            "literal": len(literals),
            "regex": len(regexes),
        }
        definitions = (
            dict(RULES)
            | {f"literal-{i}": v for i, v in enumerate(literals, 1)}
            | {f"regex-{i}": v for i, v in enumerate(regexes, 1)}
        )
        for name, _ in rules:
            entry = {
                "type": "builtin" if name in RULES else name.split("-")[0],
                "case_sensitive": False,
                "scanned_units": 0,
                "lines_checked": 0,
                "findings": 0,
            }
            if a.include_rule_definitions:
                entry["definition"] = definitions[name]
            report["rules"][name] = entry
            status("Enabled rule: " + name)
        begin("working tree filenames and contents")
        paths = set(
            git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split(
                b"\0"
            )
        ) - {b""}
        display.update(task, total=2 * len(paths))
        for raw in sorted(paths):
            name = os.fsdecode(raw)
            path = root / name
            scan(raw, "working-tree filename")
            try:
                if (
                    not path.resolve().is_relative_to(root)
                    or path.is_symlink()
                    or not stat.S_ISREG(path.lstat().st_mode)
                ):
                    raise ValueError("Not a regular in-repository file")
                scan(path.read_bytes(), "working-tree:" + name)
            except (OSError, ValueError):
                error("UNSCANNED path:", name)
        # Scan staged blobs separately, including staged-only content.
        begin("staged blobs")
        seen = set()

        def blob(oid, name):
            key = (oid, name)
            if key not in seen:
                seen.add(key)
                scan(git("cat-file", "blob", oid), "blob:" + oid[:12] + ":" + name)

        for entry in git("ls-files", "--stage", "-z").split(b"\0"):
            if not entry:
                continue
            meta, raw = entry.split(b"\t", 1)
            mode, oid, stage = meta.decode().split()
            if mode == "160000" or stage != "0":
                error("UNSCANNED submodule or conflict:", os.fsdecode(raw))
                continue
            blob(oid, os.fsdecode(raw))
        # All local refs plus HEAD; inspect full trees, not only diffs.
        begin("reachable commit metadata, historical filenames and blobs")
        commits = git("rev-list", "--all", "HEAD").decode().splitlines()
        for commit in commits:
            status("Checking commit " + commit[:12])
            scan(git("cat-file", "commit", commit), "commit:" + commit[:12])
            for entry in git("ls-tree", "-r", "-z", commit).split(b"\0"):
                if not entry:
                    continue
                meta, raw = entry.split(b"\t", 1)
                mode, kind, oid = meta.decode().split()
                name = os.fsdecode(raw)
                scan(raw, "historical filename:" + commit[:12])
                if kind != "blob":
                    error("UNSCANNED historical submodule:", name)
                    continue
                blob(oid, name)
        begin("reference names and annotated tags")
        for ref in (
            git("for-each-ref", "--format=%(refname) %(objecttype) %(objectname)")
            .decode()
            .splitlines()
        ):
            name, kind, oid = ref.split(" ", 2)
            scan(name.encode(), "ref name")
            if kind == "tag":
                scan(git("cat-file", "tag", oid), "tag:" + oid[:12])
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        re.error,
        subprocess.CalledProcessError,
    ) as exc:
        error("SCAN ERROR: " + type(exc).__name__)
        finish(aborted=True)
    else:
        finish()
    for entry in report["rules"].values():
        entry["status"] = (
            ("partial" if errors else "completed")
            if entry["lines_checked"]
            else "not_evaluated"
        )
    report["rule_counts"]["evaluated"] = sum(
        bool(e["lines_checked"]) for e in report["rules"].values()
    )
    report["rule_counts"]["not_evaluated"] = (
        len(report["rules"]) - report["rule_counts"]["evaluated"]
    )
    report["finished_utc"] = datetime.now(UTC).isoformat()
    report["summary"] = {
        "scanned_units": scanned,
        "findings": findings,
        "errors": errors,
        "exit_code": 2 if errors else 1 if findings else 0,
    }
    if report_file is not None:
        try:
            with report_file:
                json.dump(report, report_file, indent=2, ensure_ascii=True)
                report_file.write("\n")
            status("Report written: " + ascii(str(report_path)))
        except OSError:
            error("SCAN ERROR: unable to write report")
    else:
        status("Report not created")
    print(f"Scanned units: {scanned}; findings: {findings}; errors: {errors}")
    return 2 if errors else 1 if findings else 0


if __name__ == "__main__":
    app()
