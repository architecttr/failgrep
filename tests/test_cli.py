import json
import pathlib
import subprocess
import sys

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
                       input=(FIX / "tsc.log").read_text(),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert p.returncode == 1 and "TS2345" in p.stdout
