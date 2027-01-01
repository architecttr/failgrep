"""Framework-specific failure parsers.

Every parser is a pure function: text -> list[Failure].
No I/O, no dependencies, no network. Add a parser = add a fixture + tests.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import unquote


@dataclass
class Failure:
    framework: str
    name: str
    message: str = ""
    location: str = ""
    kind: str = "failure"  # failure | error | warning | suite
    excerpt: str = ""

    def key(self):
        return (self.framework, self.name, self.message, self.location, self.kind)


ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def strip_ansi(text: str) -> str:
    return ANSI_RE.sub("", text)


def _dedupe(failures):
    seen, out = set(), []
    for f in failures:
        k = f.key()
        if k not in seen:
            seen.add(k)
            out.append(f)
    return out


def parse_pytest(text: str):
    # Summary lines have full node IDs. Detailed blocks carry the line numbers.
    blocks, summary, locations = [], [], {}
    current = None
    in_summary = not re.search(r"^=+ short test summary info", text, re.M)
    for line in text.splitlines():
        if line.startswith("__") and line.endswith("__"):
            name = line.strip("_").strip()
            if name:
                current = Failure("pytest", name)
                blocks.append(current)
            continue
        if line.startswith("=="):
            current = None
            if "short test summary info" in line:
                in_summary = True
        if current:
            if line.startswith("E "):
                current.message = line[1:].strip()
            loc = re.match(r"^(.+\.py):(\d+):", line)
            if loc and not current.location:
                current.location = f"{loc[1]}:{loc[2]}"
                locations[(loc[1], current.name)] = current.location
        if not in_summary:
            continue
        m = re.match(r"^(FAILED|ERROR)[ \t]+(.+)$", line)
        if not m:
            continue
        entry = m[2].strip()
        split = entry.find(" - ")
        # A parametrized ID can itself contain a space-delimited dash.
        if split >= 0 and entry.rfind("[", 0, split) > entry.rfind("]", 0, split):
            end = entry.find("]", split)
            if end >= 0:
                split = entry.find(" - ", end)
        name, msg = (entry[:split], entry[split + 3:]) if split >= 0 else (entry, "")
        path, sep, node = name.partition("::")
        # Pytest live logging also emits ERROR lines in successful test runs.
        if not sep and not path.endswith(".py") and re.search(r"\s", name):
            continue
        location = locations.get((path, node.replace("::", ".")), path if sep else "")
        summary.append(Failure("pytest", name, msg, location,
                               "error" if m[1] == "ERROR" else "failure"))
    return _dedupe(summary or blocks)


def parse_jest(text: str):
    failures = []
    blocks = list(re.finditer(r"^\s*\u25cf\s+(?!Console)(.+)$", text, re.M))
    for i, b in enumerate(blocks):
        end = blocks[i + 1].start() if i + 1 < len(blocks) else len(text)
        body = text[b.end():end].strip("\n")
        msg_lines = []
        for line in body.splitlines():
            s = line.strip()
            if not s:
                if msg_lines:
                    break
                continue
            if s.startswith("at "):
                break
            msg_lines.append(s)
            if len(msg_lines) >= 3:
                break
        loc = re.search(r"at .*?\(?(([^\s()]+\.[jt]sx?):(\d+):(\d+))\)?", body)
        failures.append(Failure("jest", b.group(1).strip(),
                                " / ".join(msg_lines),
                                f"{loc.group(2)}:{loc.group(3)}" if loc else "",
                                "failure"))
    if failures:
        return _dedupe(failures)
    for m in re.finditer(r"^\s*FAIL\s+(\S+)$", text, re.M):
        failures.append(Failure("jest", m.group(1), "test suite failed", "", "suite"))
    return _dedupe(failures)


GO_PACKAGE_RE = re.compile(
    r"^FAIL[ \t]+(\S+)[ \t]+(?:\[((?:build|setup) failed)\]|\d+(?:\.\d+)?s)[ \t]*\r?$", re.M
)


def parse_go(text: str):
    failures, packages = [], []
    current = None
    for line in text.splitlines():
        m = re.match(r"^\s*--- FAIL: (\S+)", line)
        if m:
            current = Failure("go", m[1])
            failures.append(current)
            continue
        if current and line.startswith((" ", "\t")) and line.strip():
            detail = line.strip()
            if not current.message:
                current.message = detail
            loc = re.match(r"(\S+\.go:\d+):", detail)
            if loc:
                current.location = loc[1]
                current.message = detail[loc.end():].strip() or current.message
                current = None
            continue
        current = None
        m = GO_PACKAGE_RE.match(line)
        if m:
            package = Failure("go", m[1], m[2] or "package failed", kind="suite")
            if m[2]:
                failures.append(package)
            else:
                packages.append(package)
    return _dedupe(failures or packages)


def parse_cargo(text: str):
    failures = []
    stdout_blocks = {}
    for m in re.finditer(r"^---- (\S+) stdout ----\n(.*?)(?=\n---- |\nfailures:|\Z)",
                         text, re.M | re.S):
        stdout_blocks[m.group(1)] = m.group(2).strip()
    for m in re.finditer(r"^test (\S+) \.\.\. FAILED$", text, re.M):
        name = m.group(1)
        block = stdout_blocks.get(name, "")
        msg, loc = "", ""
        pm = re.search(r"panicked at ([^:]+):(\d+):\d+:?\s*\n?(.*)", block)
        if pm:
            loc = f"{pm.group(1)}:{pm.group(2)}"
            msg = (pm.group(3) or "").strip().splitlines()[0] if pm.group(3).strip() else "panicked"
        failures.append(Failure("cargo", name, msg or "panicked", loc, "failure",
                                block[:400]))
    return _dedupe(failures)


def parse_tsc(text: str):
    failures = []
    for line in text.splitlines():
        m = re.match(r"^(?:(.+?)\((\d+),\d+\):\s+|(.+?):(\d+):\d+ - )?error\s+(TS\d+):\s*(.*)$", line)
        if m:
            path, ln = m[1] or m[3], m[2] or m[4]
            failures.append(Failure("tsc", m[5], m[6].strip(), f"{path}:{ln}" if path else ""))
    return _dedupe(failures)


def parse_generic(text: str):
    failures = []
    lines = text.splitlines()
    loc = None
    for line in lines:
        if line.strip().startswith("Traceback (most recent call last):"):
            loc = ""
        elif loc is not None:
            fm = re.search(r'File "([^"]+)", line (\d+)', line)
            if fm:
                loc = f"{fm[1]}:{fm[2]}"
            if line.strip() and not line.startswith((" ", "\t")):
                exc = line.strip()
                failures.append(Failure("generic", exc.partition(":")[0], exc, loc, "error"))
                loc = None
    if failures:
        return _dedupe(failures)
    noise = re.compile(r"(?i)\b0 (failed|errors?)\b|=+ .*passed.* =+")
    hit = re.compile(r"(?i)\b(error|fatal|failed)\b")
    for line in lines:
        s = line.strip()
        if s and hit.search(s) and not noise.search(s):
            failures.append(Failure("generic", s[:120], "", "", "error"))
    return _dedupe(failures)


ESLINT_PROBLEM_RE = re.compile(
    r"^[ \t]+(\d+):\d+[ \t]+(error|warning)[ \t]+(\S.*\S|\S)[ \t]{2,}([\w@/-]+)[ \t]*\r?$", re.M
)


def parse_eslint(text: str):
    failures = []
    current = ""
    for line in text.splitlines():
        if not line.strip():
            continue
        m = ESLINT_PROBLEM_RE.match(line)
        if m:
            ln, severity, msg, rule = m.groups()
            failures.append(Failure("eslint", rule, msg, f"{current}:{ln}" if current else "", severity))
        elif not line[0].isspace() and not line.startswith("\u2716"):
            current = line.strip()
    return _dedupe(failures)


def _base(path):
    return path.replace("\\", "/").split("/")[-1]


def _javac_failure(line, framework):
    m = re.match(r"^(.*\.java):(\d+): error: (.*)$", line)
    if m:
        path, ln, msg = m.groups()
        return Failure(framework, f"{_base(path)}:{ln}", msg, f"{path}:{ln}")


def parse_gradle(text):
    failures = []
    want_reason = False
    for line in text.splitlines():
        if line.strip() == "* What went wrong:":
            want_reason = True
            continue
        if want_reason and line.strip():
            failures.append(Failure("gradle", "what-went-wrong", line.strip()))
            want_reason = False
        m = re.match(r"^e:\s+(.+?):(\d+):\d+:?\s+(.+)$", line)
        if m:
            path, ln, msg = m.groups()
            if path.startswith("file://"):
                path = unquote(path[len("file://"):])
                if re.match(r"^/[A-Za-z]:/", path):
                    path = path[1:]
            failures.append(Failure("gradle", f"{_base(path)}:{ln}", msg, f"{path}:{ln}"))
            continue
        m = re.match(r"^> Task (\S+) FAILED\s*$", line)
        if m:
            failures.append(Failure("gradle", m[1], "task failed"))
            continue
        java = _javac_failure(line, "gradle")
        if java:
            failures.append(java)
            continue
        m = re.match(r"^\s*> Could not resolve (.*)$", line)
        if m:
            failures.append(Failure("gradle", "dependency", m[1]))
    return _dedupe(failures)


def parse_maven(text):
    failures, other_errors = [], []
    for line in text.splitlines():
        if not line.startswith("[ERROR]"):
            continue
        detail = line[len("[ERROR]"):].strip()
        m = re.match(r"^(.*\.java):\[(\d+),\d+\] (.*)$", detail)
        if m:
            path, ln, msg = m.groups()
            failures.append(Failure("maven", f"{_base(path)}:{ln}", msg, f"{path}:{ln}"))
        elif detail.startswith("Failed to execute goal "):
            failures.append(Failure("maven", "goal", detail))
        elif detail and not detail.startswith(("To see the full stack trace", "Re-run Maven",
                                               "For more information", "[Help ", "-> [Help ")):
            other_errors.append(Failure("maven", "maven", detail))
    return _dedupe(failures or other_errors)


def parse_javac(text):
    failures = []
    for line in text.splitlines():
        failure = _javac_failure(line, "javac")
        if failure:
            failures.append(failure)
    return _dedupe(failures)


def parse_dotnet(text):
    failures = []
    for line in text.splitlines():
        m = re.match(r"^(.*)\((\d+),(\d+)\): error (CS\d+): (.*?)(?: \[.*\])?$", line)
        if m:
            path, ln, col, code, msg = m.groups()
            failures.append(Failure("dotnet", code, msg, f"{path}:{ln}", "failure"))
    return _dedupe(failures)


def parse_phpunit(text):
    failures = []
    current = None
    kind = "failure"
    for line in text.splitlines():
        section = re.match(r"^There (?:was|were) \d+ (error|failure)s?:", line)
        if section:
            kind = section[1]
            current = None
            continue
        m = re.match(r"^\d+\) (.+)$", line)
        if m:
            current = Failure("phpunit", m[1].strip(), kind=kind)
            failures.append(current)
            continue
        if current:
            s = line.strip()
            if not current.message and s and not s.startswith("#"):
                current.message = s
            loc = re.match(r"^(?:#\d+ )?(.+\.php:\d+)", s)
            if loc and not current.location:
                current.location = loc[1]
    return _dedupe(failures)


def parse_rspec(text):
    failures = []
    current = None
    for line in text.splitlines():
        m = re.match(r"^\s*\d+\) (.+)$", line)
        if m:
            current = Failure("rspec", m[1].strip())
            failures.append(current)
            continue
        if current:
            s = line.strip()
            if s.startswith("Failure/Error:") and not current.message:
                current.message = s[len("Failure/Error:"):].strip()
            loc = re.search(r"# (\S+\.rb:\d+)", s)
            if loc and not current.location:
                current.location = loc[1]
    return _dedupe(failures)


def parse_php(text):
    failures = []
    for line in text.splitlines():
        m = re.search(r"PHP (Fatal error|Parse error|Warning|Notice|Deprecated):\s+(.*)$", line)
        if not m:
            continue
        sev, msg = m.group(1), m.group(2)
        loc = ""
        lm = re.search(r"in (.*\.php)(?::| on line )(\d+)", msg)
        if lm:
            loc = f"{lm.group(1)}:{lm.group(2)}"
        kind = "warning" if sev in ("Warning", "Notice", "Deprecated") else "error"
        failures.append(Failure("php", sev, msg, loc, kind))
    return _dedupe(failures)


def parse_nginx(text):
    failures = []
    for line in text.splitlines():
        m = re.match(r"^\S+ \S+ \[(error|crit|emerg|warn|alert)\] (.*)$", line)
        if m:
            lvl, rest = m.group(1), m.group(2)
            kind = "warning" if lvl == "warn" else "failure"
            failures.append(Failure("nginx", lvl, rest[:200], "", kind))
    return _dedupe(failures)


def parse_gcc(text):
    failures = []
    for line in text.splitlines():
        m = re.match(r"^(.*\.(?:c|h|cc|cpp|cxx|hpp)):(\d+):\d+: (?:fatal )?error: (.*)$", line)
        if m:
            path, ln, msg = m.groups()
            failures.append(Failure("gcc", f"{_base(path)}:{ln}", msg, f"{path}:{ln}"))
            continue
        m = re.match(r"^make(?:\[\d+\])?: \*\*\* (.+)$", line)
        if m:
            failures.append(Failure("gcc", "make", m[1]))
    return _dedupe(failures)


PARSERS = {
    "pytest": parse_pytest,
    "jest": parse_jest,
    "go": parse_go,
    "cargo": parse_cargo,
    "tsc": parse_tsc,
    "eslint": parse_eslint,
    "gradle": parse_gradle,
    "maven": parse_maven,
    "javac": parse_javac,
    "dotnet": parse_dotnet,
    "phpunit": parse_phpunit,
    "rspec": parse_rspec,
    "php": parse_php,
    "nginx": parse_nginx,
    "gcc": parse_gcc,
    "generic": parse_generic,
}
