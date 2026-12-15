import pathlib
import pytest
from failgrep.core import extract, detect_framework
from failgrep.parsers import strip_ansi

FIX = pathlib.Path(__file__).parent / "fixtures"

def load(name):
    return (FIX / name).read_text(encoding="utf-8")

@pytest.mark.parametrize("fixture,expected", [
    ("pytest.log", "pytest"),
    ("jest.log", "jest"),
    ("go.log", "go"),
    ("cargo.log", "cargo"),
    ("tsc.log", "tsc"),
    ("traceback.log", "generic"),
    ("eslint.log", "eslint"),
])
def test_detection(fixture, expected):
    assert detect_framework(load(fixture)) == expected

def test_pytest_failures_and_error():
    r = extract(load("pytest.log"))
    assert r.framework == "pytest"
    assert len(r.failures) == 3
    names = [f.name for f in r.failures]
    assert "tests/test_auth.py::test_login_expired_token" in names
    assert any(f.kind == "error" for f in r.failures)
    assert "assert 401 == 200" in r.failures[0].message

def test_jest():
    r = extract(load("jest.log"))
    assert len(r.failures) == 2
    assert "refreshes token before expiry" in r.failures[0].name
    assert r.failures[0].location == "src/auth/session.test.js:42"

def test_go():
    r = extract(load("go.log"))
    assert len(r.failures) == 1
    f = r.failures[0]
    assert f.name == "TestConnectRetry"
    assert f.location == "client_test.go:41"
    assert "expected 3 retries" in f.message

def test_cargo():
    r = extract(load("cargo.log"))
    assert len(r.failures) == 1
    f = r.failures[0]
    assert f.name == "parser::tests::parses_header"
    assert f.location == "src/parser.rs:88"

def test_tsc():
    r = extract(load("tsc.log"))
    assert len(r.failures) == 2
    assert r.failures[0].name == "TS2345"
    assert r.failures[0].location == "src/server.ts:18"

def test_clean_log():
    r = extract(load("clean.log"))
    assert r.failures == []

def test_traceback():
    r = extract(load("traceback.log"))
    assert len(r.failures) == 1
    assert r.failures[0].name == "ValueError"
    assert r.failures[0].location == "app/codec.py:12"

def test_ansi_stripped():
    colored = "\x1b[31mFAILED tests/test_x.py::test_a - boom\x1b[0m\n== test session starts =="
    r = extract(colored)
    assert r.framework == "pytest"
    assert r.failures[0].message == "boom"

def test_truncation():
    many = "== test session starts ==\n" + "\n".join(
        f"FAILED tests/t.py::test_{i} - err" for i in range(30))
    r = extract(many, max_failures=5)
    assert len(r.failures) == 5 and r.truncated


def test_eslint():
    r = extract(load("eslint.log"))
    assert r.framework == "eslint"
    assert len(r.failures) == 3
    assert sum(f.kind == "error" for f in r.failures) == 2
    assert sum(f.kind == "warning" for f in r.failures) == 1
    assert r.failures[0].name == "no-undef"
    assert r.failures[0].location.endswith(":12")
    assert "'foo' is not defined" in r.failures[0].message


def test_gradle_detection():
    assert detect_framework(load("gradle.log")) == "gradle"

def test_gradle():
    r = extract(load("gradle.log"))
    assert r.framework == "gradle"
    assert len(r.failures) == 4

def test_maven_detection():
    assert detect_framework(load("maven.log")) == "maven"

def test_maven():
    r = extract(load("maven.log"))
    assert r.framework == "maven"
    assert len(r.failures) == 3

def test_javac_detection():
    assert detect_framework(load("javac.log")) == "javac"

def test_javac():
    r = extract(load("javac.log"))
    assert r.framework == "javac"
    assert len(r.failures) == 2

def test_dotnet_detection():
    assert detect_framework(load("dotnet.log")) == "dotnet"

def test_dotnet():
    r = extract(load("dotnet.log"))
    assert r.framework == "dotnet"
    assert len(r.failures) == 2

def test_phpunit_detection():
    assert detect_framework(load("phpunit.log")) == "phpunit"

def test_phpunit():
    r = extract(load("phpunit.log"))
    assert r.framework == "phpunit"
    assert len(r.failures) == 2

def test_rspec_detection():
    assert detect_framework(load("rspec.log")) == "rspec"

def test_rspec():
    r = extract(load("rspec.log"))
    assert r.framework == "rspec"
    assert len(r.failures) == 2

def test_php_detection():
    assert detect_framework(load("php.log")) == "php"

def test_php():
    r = extract(load("php.log"))
    assert r.framework == "php"
    assert len(r.failures) == 3

def test_nginx_detection():
    assert detect_framework(load("nginx.log")) == "nginx"

def test_nginx():
    r = extract(load("nginx.log"))
    assert r.framework == "nginx"
    assert len(r.failures) == 4

def test_gcc_detection():
    assert detect_framework(load("gcc.log")) == "gcc"

def test_gcc():
    r = extract(load("gcc.log"))
    assert r.framework == "gcc"
    assert len(r.failures) == 3
