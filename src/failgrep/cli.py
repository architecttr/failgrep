"""Command-line interface. Exit codes: 0 = clean, 1 = failures found, 2 = usage error."""
from __future__ import annotations

import argparse
import sys

from . import __version__
from .core import extract
from .render import RENDERERS

# Windows konsol/boru hatlarinda Unicode (emoji) cikisini garanti et
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="failgrep",
        description="Distill noisy CI/test logs down to the failures that matter. "
                    "For humans and AI coding agents.",
        epilog="examples:\n"
               "  pytest 2>&1 | failgrep\n"
               "  failgrep ci.log --format md >> $GITHUB_STEP_SUMMARY\n"
               "  failgrep ci.log --format json   # compact context for an AI agent\n",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("file", nargs="?", help="log file (default: stdin)")
    p.add_argument("--format", choices=sorted(RENDERERS), default="text")
    p.add_argument("--framework", default="auto",
                   choices=["auto", "pytest", "jest", "go", "cargo", "tsc", "eslint", "generic", "gradle", "maven", "javac", "dotnet", "phpunit", "rspec", "php", "nginx", "gcc"])
    p.add_argument("--max-failures", type=int, default=20)
    p.add_argument("--exit-zero", action="store_true",
                   help="always exit 0 (useful in CI summaries)")
    p.add_argument("--version", action="version", version=f"failgrep {__version__}")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.file:
            with open(args.file, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        else:
            text = sys.stdin.read()
    except OSError as e:
        print(f"failgrep: {e}", file=sys.stderr)
        return 2
    result = extract(text, args.framework, args.max_failures)
    print(RENDERERS[args.format](result))
    if args.exit_zero or not result.failures:
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
