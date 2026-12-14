"""Framework detection + extraction pipeline."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List

from .parsers import PARSERS, Failure, strip_ansi


@dataclass
class Result:
    framework: str
    failures: List[Failure] = field(default_factory=list)
    lines_scanned: int = 0
    truncated: bool = False


def detect_framework(text: str) -> str:
    if "== test session starts ==" in text or "short test summary info" in text \
            or re.search(r"^=+ FAILURES =+$", text, re.M):
        return "pytest"
    if re.search(r"error TS\d+:", text, re.M):
        return "tsc"
    if "--- FAIL:" in text or "=== RUN" in text:
        return "go"
    if "test result:" in text and re.search(r"running \d+ tests?", text):
        return "cargo"
    if "Test Suites:" in text or "\u25cf " in text or re.search(r"^\s*FAIL\s+\S+", text, re.M):
        return "jest"
    if "\u2716" in text and "problem" in text:
        return "eslint"
    if re.search(r"^\s+\d+:\d+\s+(error|warning)\s+.+\s{2,}[\w@/-]+\s*$", text, re.M):
        return "eslint"
    return "generic"


def extract(text: str, framework: str = "auto", max_failures: int = 20) -> Result:
    text = strip_ansi(text)
    lines = text.splitlines()
    fw = detect_framework(text) if framework == "auto" else framework
    if fw not in PARSERS:
        raise ValueError(f"unknown framework: {fw}")
    failures = PARSERS[fw](text)
    truncated = len(failures) > max_failures
    return Result(fw, failures[:max_failures], len(lines), truncated)
