import json
import subprocess

from typer.testing import CliRunner

from confidentiality_scan_lite.cli import app


def test_report(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()

    def git(*args):
        subprocess.run(
            ["git", "--no-pager", "-C", str(repo), *args],
            check=True,
            capture_output=True,
        )

    git("init")
    git("config", "user.name", "Example")
    git("config", "user.email", "example@example.com")
    (repo / "a.txt").write_text("restrictedword\n")
    git("add", "a.txt")
    git("commit", "-m", "initial")
    (repo / "a.txt").write_text("clean\n")
    config = tmp_path / "rules.json"
    config.write_text(
        json.dumps(
            {"literal_terms": ["restrictedword"], "regex_patterns": ["nevermatch"]}
        )
    )
    for detailed in (False, True):
        report = tmp_path / f"{detailed}.json"
        args = [
            str(repo),
            "--config",
            str(config),
            "--report",
            str(report),
            "--no-progress",
        ]
        if detailed:
            args.append("--include-rule-definitions")
        result = CliRunner().invoke(app, args)
        assert result.exit_code == 1, result.output
        data = json.loads(report.read_text())
        assert data["rules"]["literal-1"]["findings"] > 0
        assert data["rules"]["regex-1"]["findings"] == 0
        assert ("definition" in data["rules"]["literal-1"]) == detailed
        assert data["rules"]["regex-1"]["status"] == "completed"
        assert len(data["configuration_sha256"]) == 64
        assert report.stat().st_mode & 0o777 == 0o600
        assert "STATUS:" in result.output
