import json
import os
import pathlib
import subprocess
import sys

import pytest

from failgrep.parsers import PARSERS

FIX = pathlib.Path(__file__).parent / "fixtures"

def run(*args):
    return subprocess.run([sys.executable, "-m", "failgrep", *args],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")

def test_json_exit_code_on_failures():
    p = run(str(FIX / "pytest.log"), "--format", "json")
    assert p.returncode == 1
    data = json.loads(p.stdout)
    assert data["framework"] == "pytest"
    assert data["failure_count"] == 3

def test_clean_exit_zero():
    p = run(str(FIX / "clean.log"))
    assert p.returncode == 0
    assert "no failures" in p.stdout

def test_exit_zero_flag():
    p = run(str(FIX / "pytest.log"), "--exit-zero")
    assert p.returncode == 0

def test_markdown_output():
    p = run(str(FIX / "go.log"), "--format", "md")
    assert "### " in p.stdout and "TestConnectRetry" in p.stdout

def test_missing_file():
    p = run("/nonexistent/nope.log")
    assert p.returncode == 2

def test_stdin():
    p = subprocess.run([sys.executable, "-m", "failgrep", "--framework", "tsc"],
                       input=(FIX / "tsc.log").read_text(encoding="utf-8"),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert p.returncode == 1 and "TS2345" in p.stdout


@pytest.mark.parametrize("fixture", ["jest.log", "cargo.log"])
def test_utf8_pipe_matches_file_input_on_legacy_console(fixture):
    log = FIX / fixture
    windows_text = log.read_text(encoding="utf-8").replace("\n", "\r\n")
    p = subprocess.run([sys.executable, "-m", "failgrep", "--format", "json"],
                       input=windows_text.encode("utf-8"), capture_output=True,
                       env=dict(os.environ, PYTHONIOENCODING="cp1254"))
    assert p.returncode == 1
    assert json.loads(p.stdout) == json.loads(run(str(log), "--format", "json").stdout)


@pytest.mark.parametrize("limit", ["0", "-1"])
def test_invalid_limit_is_usage_error_even_with_exit_zero(limit):
    p = run(str(FIX / "pytest.log"), "--max-failures", limit, "--exit-zero")
    assert p.returncode == 2
    assert "--max-failures" in p.stderr


@pytest.mark.parametrize("fixture", [
    "go-build", "make", "maven-dependency", "tsc-config", "gradle-kotlin",
])
def test_build_failures_exit_one(fixture):
    p = run(str(FIX / (fixture + ".log")), "--format", "json")
    assert p.returncode == 1
    assert json.loads(p.stdout)["failure_count"] > 0


def test_list_frameworks_matches_installed_parsers():
    p = run("--list-frameworks")
    assert p.returncode == 0
    assert p.stdout.splitlines() == sorted(PARSERS)


def test_json_reports_total_before_limit_and_after_deduplication():
    p = run(str(FIX / "dotnet-repeated.log"), "--max-failures", "1", "--format", "json")
    assert p.returncode == 1
    data = json.loads(p.stdout)
    assert data["failure_count"] == len(data["failures"]) == 1
    assert data["total_failures"] == 2
    assert data["truncated"] is True


@pytest.mark.parametrize("fmt", ["text", "md"])
def test_truncation_indicates_total(fmt):
    p = run(str(FIX / "pytest.log"), "--max-failures", "1", "--format", fmt)
    assert p.returncode == 1
    assert "1 of 3" in p.stdout
    assert "test_invoice_rounding" not in p.stdout
