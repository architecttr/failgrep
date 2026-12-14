"""Framework-specific failure parsers.

Every parser is a pure function: text -> list[Failure].
No I/O, no dependencies, no network. Add a parser = add a fixture + tests.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Failure:
    framework: str
    name: str
    message: str = ""
    location: str = ""
    kind: str = "failure"  # failure | error | suite
    excerpt: str = ""

    def key(self):
        return (self.framework, self.name, self.message)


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
    failures = []
    for m in re.finditer(r"^(FAILED|ERROR)\s+(\S+)(?:\s+-\s+(.*))?$", text, re.M):
        kind, name, msg = m.group(1), m.group(2), (m.group(3) or "").strip()
        location = name.split("::")[0] if "::" in name else ""
        failures.append(Failure("pytest", name, msg, location,
                                "error" if kind == "ERROR" else "failure"))
    if failures:
        return _dedupe(failures)
    headers = list(re.finditer(r"^_{2,}\s+(.+?)\s+_{2,}$", text, re.M))
    for i, h in enumerate(headers):
        end = headers[i + 1].start() if i + 1 < len(headers) else len(text)
        block = text[h.end():end]
        emsg = re.findall(r"^E\s+(.+)$", block, re.M)
        msg = emsg[-1].strip() if emsg else ""
        loc = re.search(r"^(\S+\.py):(\d+):", block, re.M)
        failures.append(Failure("pytest", h.group(1), msg,
                                f"{loc.group(1)}:{loc.group(2)}" if loc else ""))
    return _dedupe(failures)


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


def parse_go(text: str):
    failures = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        m = re.match(r"^\s*--- FAIL: (\S+)", line)
        if not m:
            continue
        detail = []
        for follow in lines[i + 1:]:
            if follow.startswith((" ", "\t")) and follow.strip():
                detail.append(follow.strip())
            else:
                break
        msg = detail[0] if detail else ""
        loc = ""
        for d in detail:
            lm = re.match(r"(\S+\.go):(\d+):", d)
            if lm:
                loc = f"{lm.group(1)}:{lm.group(2)}"
                msg = d[lm.end():].strip() or msg
                break
        failures.append(Failure("go", m.group(1), msg, loc))
    if failures:
        return _dedupe(failures)
    for m in re.finditer(r"^FAIL\s+(\S+)\s", text, re.M):
        failures.append(Failure("go", m.group(1), "package failed", "", "suite"))
    return _dedupe(failures)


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
    for m in re.finditer(r"^(.+?)\((\d+),(\d+)\):\s+error\s+(TS\d+):\s+(.*)$", text, re.M):
        failures.append(Failure("tsc", m.group(4), m.group(5).strip(),
                                f"{m.group(1)}:{m.group(2)}"))
    return _dedupe(failures)


def parse_generic(text: str):
    failures = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith("Traceback (most recent call last):"):
            loc, exc = "", ""
            for follow in lines[i + 1:]:
                fm = re.search(r'File "([^"]+)", line (\d+)', follow)
                if fm:
                    loc = f"{fm.group(1)}:{fm.group(2)}"
                if follow.strip() and not follow.startswith((" ", "\t")):
                    exc = follow.strip()
                    break
            if exc:
                failures.append(Failure("generic", exc.split(":")[0], exc, loc, "error"))
    if failures:
        return _dedupe(failures)
    noise = re.compile(r"(?i)\b0 (failed|errors?)\b|=+ .*passed.* =+")
    hit = re.compile(r"(?i)\b(error|fatal|failed)\b")
    for line in lines:
        s = line.strip()
        if s and hit.search(s) and not noise.search(s):
            failures.append(Failure("generic", s[:120], "", "", "error"))
    return _dedupe(failures)


def parse_eslint(text: str):
    failures = []
    current = ""
    problem = re.compile(r"^\s+(\d+):(\d+)\s+(error|warning)\s+(.+?)\s{2,}([\w@/-]+)\s*$")
    seen = set()
    for line in text.splitlines():
        if not line.strip():
            continue
        m = problem.match(line)
        if m:
            ln, col, sev, msg, rule = m.groups()
            f = Failure("eslint", rule, msg.strip(),
                        f"{current}:{ln}" if current else "",
                        "error" if sev == "error" else "warning")
            k = (f.name, f.message, f.location)
            if k not in seen:
                seen.add(k); failures.append(f)
        elif not line[0].isspace() and "problem" not in line:
            current = line.strip()
    return failures


PARSERS = {
    "pytest": parse_pytest,
    "jest": parse_jest,
    "go": parse_go,
    "cargo": parse_cargo,
    "tsc": parse_tsc,
    "eslint": parse_eslint,
    "generic": parse_generic,
}
