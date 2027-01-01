"""Framework detection + extraction pipeline."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List

from .parsers import ESLINT_PROBLEM_RE, GO_PACKAGE_RE, PARSERS, Failure, strip_ansi


@dataclass
class Result:
    framework: str
    failures: List[Failure] = field(default_factory=list)
    lines_scanned: int = 0
    truncated: bool = False
    total_failures: int = 0

    def __post_init__(self):
        self.total_failures = max(self.total_failures, len(self.failures))


def detect_framework(text: str) -> str:
    if "== test session starts ==" in text or "short test summary info" in text \
            or re.search(r"^=+ FAILURES =+$", text, re.M):
        return "pytest"
    if re.search(r"error TS\d+:", text, re.M):
        return "tsc"
    if "--- FAIL:" in text or "=== RUN" in text or GO_PACKAGE_RE.search(text):
        return "go"
    if "test result:" in text and re.search(r"running \d+ tests?", text):
        return "cargo"
    if "Test Suites:" in text or "\u25cf " in text or re.search(r"^[ \t]*FAIL[ \t]+\S+", text, re.M):
        return "jest"
    if "\u2716" in text and "problem" in text:
        return "eslint"
    if ESLINT_PROBLEM_RE.search(text):
        return "eslint"
    if (("FAILURE: Build failed" in text and "* What went wrong:" in text)
            or ("> Task " in text and ("BUILD FAILED" in text or "FAILURE: Build failed" in text))
            or re.search(r"^(?:e: (?:file://|.*\.kts?:\d+:\d+)|> Task \S+ FAILED$)", text, re.M)):
        return "gradle"
    if re.search(r"^\[ERROR\]", text, re.M) and any(marker in text for marker in (
        "BUILD FAILURE", "Failed to execute goal", "Non-resolvable parent POM",
        "Could not resolve dependencies",
    )):
        return "maven"
    if re.search(r"\.java:\d+: error:", text):
        return "javac"
    if re.search(r"error CS\d+:", text):
        return "dotnet"
    if "PHPUnit" in text and any(s in text for s in ("There were", "There was 1", "FAILURES!", "ERRORS!")):
        return "phpunit"
    if "Failure/Error:" in text and re.search(r"^[ \t]*\d+\)", text, re.M):
        return "rspec"
    if re.search(r"PHP (Fatal error|Parse error|Warning|Notice|Deprecated):", text):
        return "php"
    if re.search(r"\[(error|crit|emerg|warn|alert)\] \d+#", text):
        return "nginx"
    if (re.search(r"\.(?:c|h|cc|cpp|cxx|hpp):\d+:\d+: (?:fatal )?error:", text)
            or re.search(r"^make(?:\[\d+\])?: \*\*\* ", text, re.M)):
        return "gcc"
    return "generic"


def extract(text: str, framework: str = "auto", max_failures: int = 20) -> Result:
    if max_failures < 1:
        raise ValueError("max_failures must be positive")
    # Files use universal newlines. Give piped logs and Python callers the same semantics.
    text = strip_ansi(text).replace("\r\n", "\n").replace("\r", "\n")
    fw = detect_framework(text) if framework == "auto" else framework
    if fw not in PARSERS:
        raise ValueError(f"unknown framework: {fw}")
    failures = PARSERS[fw](text)
    return Result(
        framework=fw,
        failures=failures[:max_failures],
        lines_scanned=len(text.splitlines()),
        truncated=len(failures) > max_failures,
        total_failures=len(failures),
    )
