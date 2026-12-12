"""Exercise the Windows publisher offline in disposable repositories."""
import os
from pathlib import Path
import shutil
import subprocess

import pytest


PROJECT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skipif(
    os.name != "nt" or not shutil.which("git") or not shutil.which("powershell.exe"),
    reason="The publisher requires Windows PowerShell and Git",
)


@pytest.fixture
def repo(tmp_path, monkeypatch):
    for name in list(os.environ):
        if name.startswith("GIT_") or name == "DI_PUBLISH_REPO_URL":
            monkeypatch.delenv(name)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.chdir(tmp_path)
    subprocess.run(["git", "init", "-q"], check=True)
    shutil.copyfile(PROJECT / "subir_repo.bat", "subir_repo.bat")
    (tmp_path / "docs").mkdir()
    return tmp_path


def check_upload():
    return subprocess.run(
        ["cmd.exe", "/d", "/c", "subir_repo.bat", "check"],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, errors="replace", timeout=30,
    )


def test_exact_csv_exceptions_are_staged_without_changing_the_launcher(repo):
    (repo / ".gitignore").write_text("*.csv\n!docs/report.csv\n!tests/fixtures/*.csv\n")
    (repo / "docs/.gitignore").write_text("!/review.csv\n")
    allowed = {"docs/report.csv", "docs/review.csv", "tests/fixtures/sample.csv"}
    for name in allowed | {"docs/export.csv", "docs/sub/review.csv"}:
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("sample\n")
    result = check_upload()
    assert result.returncode == 0, result.stdout
    staged = subprocess.check_output(["git", "ls-files", "*.csv"], text=True)
    assert set(staged.splitlines()) == allowed


def test_wildcards_and_later_exceptions_do_not_authorize_an_earlier_export(repo):
    (repo / ".gitignore").write_text("*.csv\n!docs/*.csv\n")
    (repo / "docs/export.csv").write_text("sample\n")
    result = check_upload()
    assert result.returncode != 0 and "CSV no autorizado: docs/export.csv" in result.stdout
    subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
         "commit", "-qm", "Fixture with an unauthorized CSV"], check=True,
    )
    (repo / "docs/.gitignore").write_text("!/export.csv\n")
    subprocess.run(["git", "add", "docs/.gitignore"], check=True)
    result = check_upload()
    assert result.returncode != 0 and "Revisar la historia pendiente" in result.stdout
    assert "CSV no autorizado: docs/export.csv" in result.stdout
