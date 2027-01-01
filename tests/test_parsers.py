import json
import pathlib
import pytest
from failgrep.core import Result, extract, detect_framework
from failgrep.parsers import Failure, strip_ansi
from failgrep.render import render_json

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
    assert r.failures[0].location == "tests/test_auth.py:88"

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
    assert "assertion" in f.message
    assert extract(load("cargo.log").replace("\n", "\r\n")) == r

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


def test_result_created_by_library_caller_counts_its_entries():
    r = Result("go", [Failure("go", "TestConnectRetry")])
    assert json.loads(render_json(r))["total_failures"] == 1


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
    task, first, second, reason = r.failures
    assert (task.name, task.message) == (":app:compileDebugKotlin", "task failed")
    assert first.name == "MainActivity.kt:42"
    assert first.message == "Unresolved reference: viewModelScope"
    assert first.location.startswith("C:/projeler/") and first.location.endswith("/MainActivity.kt:42")
    assert second.name == "MainActivity.kt:57"
    assert "Execution failed for task" in reason.message

def test_maven_detection():
    assert detect_framework(load("maven.log")) == "maven"

def test_maven():
    r = extract(load("maven.log"))
    assert r.framework == "maven"
    assert len(r.failures) == 3
    assert r.failures[0].name == "App.java:12"
    assert r.failures[0].message == "cannot find symbol"
    assert r.failures[0].location == "/src/main/java/com/example/App.java:12"
    assert r.failures[2].name == "goal"

def test_javac_detection():
    assert detect_framework(load("javac.log")) == "javac"

def test_javac():
    r = extract(load("javac.log"))
    assert r.framework == "javac"
    assert len(r.failures) == 2
    assert r.failures[0].name == "App.java:12"
    assert r.failures[0].message == "cannot find symbol"
    assert r.failures[0].location == "App.java:12"

def test_dotnet_detection():
    assert detect_framework(load("dotnet.log")) == "dotnet"

def test_dotnet():
    r = extract(load("dotnet.log"))
    assert r.framework == "dotnet"
    assert len(r.failures) == 2
    assert r.failures[0].name == "CS0103"
    assert r.failures[0].message == "The name 'foo' does not exist in the current context"
    assert r.failures[0].location == "/src/App/Program.cs:12"

def test_phpunit_detection():
    assert detect_framework(load("phpunit.log")) == "phpunit"

def test_phpunit():
    r = extract(load("phpunit.log"))
    assert r.framework == "phpunit"
    assert len(r.failures) == 2
    assert r.failures[0].name == r"Tests\UserTest::testLogin"
    assert r.failures[0].message == "Failed asserting that false is true."
    assert r.failures[0].location == "/src/tests/UserTest.php:25"
    assert r.failures[1].location == "/src/tests/UserTest.php:40"

def test_rspec_detection():
    assert detect_framework(load("rspec.log")) == "rspec"

def test_rspec():
    r = extract(load("rspec.log"))
    assert r.framework == "rspec"
    assert len(r.failures) == 2
    assert r.failures[0].name == "User#login returns true"
    assert r.failures[0].message == "expect(subject.login).to be true"
    assert r.failures[0].location == "./spec/user_spec.rb:25"
    assert r.failures[1].location == "./spec/user_spec.rb:40"

def test_php_detection():
    assert detect_framework(load("php.log")) == "php"

def test_php():
    r = extract(load("php.log"))
    assert r.framework == "php"
    assert len(r.failures) == 3
    assert r.failures[0].name == "Fatal error"
    assert "Call to undefined function foo()" in r.failures[0].message
    assert r.failures[0].location == "/var/www/app/index.php:12"
    assert r.failures[2].kind == "warning"

def test_nginx_detection():
    assert detect_framework(load("nginx.log")) == "nginx"

def test_nginx():
    r = extract(load("nginx.log"))
    assert r.framework == "nginx"
    assert len(r.failures) == 4
    assert r.failures[0].name == "error"
    assert "favicon.ico" in r.failures[0].message
    assert r.failures[0].location == ""
    assert r.failures[3].kind == "warning"

def test_gcc_detection():
    assert detect_framework(load("gcc.log")) == "gcc"

def test_gcc():
    r = extract(load("gcc.log"))
    assert r.framework == "gcc"
    assert len(r.failures) == 3
    assert r.failures[0].name == "main.c:12"
    assert "implicit declaration" in r.failures[0].message
    assert r.failures[0].location == "main.c:12"
    assert r.failures[2].message == "[Makefile:10: main.o] Error 1"


@pytest.mark.parametrize("fixture,framework,name,message,location", [
    ("go-build", "go", "example.com/app/pkg", "build failed", ""),
    ("make", "gcc", "make", "No rule to make target 'build'.  Stop.", ""),
    ("gradle-settings", "gradle", "what-went-wrong",
     "Could not compile settings file '/work/settings.gradle'.", ""),
    ("gcc-fatal", "gcc", "main.c:1", "missing.h: No such file or directory", "src/main.c:1"),
    ("maven-dependency", "maven", "maven", "Non-resolvable parent POM for com.example:app:1.0", ""),
    ("tsc-config", "tsc", "TS5058", "The specified path does not exist: 'tsconfig.json'.", ""),
    ("phpunit-error", "phpunit", r"Tests\UserTest::testLogin", "TypeError: Invalid response",
     "/src/tests/UserTest.php:42"),
])
def test_standalone_errors(fixture, framework, name, message, location):
    text = load(fixture + ".log")
    assert detect_framework(text) == framework
    for mode in ("auto", framework):
        result = extract(text, mode)
        assert len(result.failures) == 1
        f = result.failures[0]
        assert (f.name, f.message, f.location) == (name, message, location)


def test_gradle_kotlin_colon_and_file_uri():
    r = extract(load("gradle-kotlin.log"))
    assert r.framework == "gradle"
    assert [(f.name, f.message, f.location) for f in r.failures] == [
        ("App.kt:15", "Unresolved reference: xyz", "C:/work/My App/src/App.kt:15"),
        ("Main.kt:8", "Type mismatch: expected Int", "/src/Main.kt:8"),
    ]


def test_gradle_keeps_javac_diagnostics():
    r = extract(load("gradle-java.log"))
    assert r.framework == "gradle"
    assert [(f.name, f.message, f.location) for f in r.failures] == [
        (":compileJava", "task failed", ""),
        ("App.java:8", "cannot find symbol", "/src/App.java:8"),
    ]


def test_go_nested_failure_does_not_take_child_detail():
    r = extract(load("go-nested.log"))
    assert [(f.name, f.message, f.location) for f in r.failures] == [
        ("TestClient", "", ""),
        ("TestClient/timeout", "wanted timeout", "client_test.go:75"),
    ]


@pytest.mark.parametrize("fixture,framework,name,message,locations", [
    ("dotnet-repeated", "dotnet", "CS1002", "; expected", ["src/A.cs:1", "src/B.cs:7"]),
    ("tsc-pretty", "tsc", "TS2304", "Cannot find name 'item'.", ["src/app.ts:4", "src/main.ts:4"]),
    ("tracebacks", "generic", "ValueError", "ValueError: invalid", ["app/first.py:4", "app/second.py:7"]),
])
def test_distinct_locations_survive_deduplication(fixture, framework, name, message, locations):
    r = extract(load(fixture + ".log"))
    assert r.framework == framework
    assert [f.location for f in r.failures] == locations
    assert all((f.name, f.message) == (name, message) for f in r.failures)


def test_pytest_parameter_spaces_and_dashes():
    r = extract(load("pytest-params.log"))
    assert [(f.name, f.message) for f in r.failures] == [
        ("test_items.py::test_label[one two]", "assert 1 == 2"),
        ("test_items.py::test_label[three - four]", "AssertionError: x - y"),
        ("test_items.py::test_label[abc]", "assert [1] == [2]"),
        ("test_items.py::test_create", "fixture 'db' not found"),
    ]
    assert r.failures[0].location == "test_items.py"


@pytest.mark.parametrize("value", [0, -1])
def test_non_positive_limit_is_invalid(value):
    with pytest.raises(ValueError, match="max_failures"):
        extract(load("pytest.log"), max_failures=value)


def test_go_package_errors_with_crlf():
    r = extract(load("go-setup.log").replace("\n", "\r\n"))
    assert r.framework == "go"
    assert [(f.name, f.message, f.location) for f in r.failures] == [
        ("example.com/first", "setup failed", ""),
        ("example.com/second", "build failed", ""),
    ]


def test_eslint_preserves_path_containing_problem_and_distinct_severity():
    r = extract(load("eslint-severity.log"))
    assert [(f.name, f.message, f.location, f.kind) for f in r.failures] == [
        ("no-console", "Unexpected console statement", "/src/problems/example.js:3", "warning"),
        ("no-console", "Unexpected console statement", "/src/problems/example.js:3", "error"),
    ]


def test_phpunit_classifies_error_section():
    assert extract(load("phpunit-error.log")).failures[0].kind == "error"
