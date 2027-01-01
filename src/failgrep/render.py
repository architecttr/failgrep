"""Output renderers: text (humans), markdown (PR comments), json (agents)."""
from __future__ import annotations

import json
from dataclasses import asdict

from .core import Result


def _count(result: Result) -> str:
    shown = len(result.failures)
    return f"{shown} of {result.total_failures}" if result.truncated else str(shown)


def render_text(result: Result) -> str:
    if not result.failures:
        return f"failgrep: no failures found ({result.lines_scanned} lines scanned, {result.framework})"
    out = [f"failgrep: {_count(result)} failure(s) [{result.framework}] "
           f"from {result.lines_scanned} log lines", ""]
    for i, f in enumerate(result.failures, 1):
        loc = f"  ({f.location})" if f.location else ""
        out.append(f"{i:>2}. [{f.kind.upper()}] {f.name}{loc}")
        if f.message:
            out.append(f"    {f.message}")
    if result.truncated:
        out.append("")
        out.append("(output truncated; raise --max-failures to see more)")
    return "\n".join(out)


def render_markdown(result: Result) -> str:
    if not result.failures:
        return f"### \u2705 failgrep: no failures found\n\nScanned {result.lines_scanned} log lines (`{result.framework}`)."
    out = [f"### \u274c failgrep: {_count(result)} failure(s) \u2014 `{result.framework}`",
           "", f"Distilled from **{result.lines_scanned}** log lines.", ""]
    for f in result.failures:
        loc = f" \u2014 `{f.location}`" if f.location else ""
        out.append(f"- **{f.kind.upper()}** `{f.name}`{loc}")
        if f.message:
            out.append(f"  - {f.message}")
    if result.truncated:
        out.append("")
        out.append("_Output truncated; raise `--max-failures` to see more._")
    return "\n".join(out)


def render_json(result: Result) -> str:
    return json.dumps(
        {
            "framework": result.framework,
            "lines_scanned": result.lines_scanned,
            "failure_count": len(result.failures),
            "total_failures": result.total_failures,
            "truncated": result.truncated,
            "failures": [asdict(f) for f in result.failures],
        },
        indent=2,
        ensure_ascii=False,
    )


RENDERERS = {"text": render_text, "md": render_markdown, "json": render_json}
