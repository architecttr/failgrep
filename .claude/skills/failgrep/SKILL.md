---
name: failgrep
description: Extract failures from local build, test and CI logs as JSON. Use for pytest, Jest, Go, Cargo, TypeScript, ESLint, Gradle, Maven, javac, .NET, PHPUnit, RSpec, PHP, nginx, GCC, Make or generic logs.
license: MIT
compatibility: Requires Python 3.9+ and pip install failgrep. No network access needed.
---

# failgrep - find the failures, skip the noise

## When to use
- A build/test command failed and produced a long log.
- Before pasting any CI/build output into your context.
- Triaging GitHub Actions / Gradle / pytest / Jest failures.

## Setup (once)
Use `python -m pip install failgrep` or `python -m pip install -e .` from a checkout. Check the available parsers with `failgrep --list-frameworks` (v0.2.1+).

## Workflow
1. Capture the log while running the command:
   - bash: `pytest 2>&1 | tee test.log`
   - PowerShell: `.\gradlew.bat assembleDebug 2>&1 | Tee-Object build.log`
2. Distill: `failgrep test.log --format json`
3. Read ONLY the JSON failures (name, message, location). Fix code. Rerun.

## Reference
- Formats: `--format json` (agents) | `md` (summaries) | `text` (humans)
- The default is `auto`. Force one parser with `--framework` followed by `pytest`, `jest`, `go`, `cargo`, `tsc`, `eslint`, `gradle`, `maven`, `javac`, `dotnet`, `phpunit`, `rspec`, `php`, `nginx`, `gcc` or `generic`.
- For Android builds use `failgrep build.log --framework gradle --format json`. For Maven use `--framework maven`.
- `--max-failures N` accepts a positive integer and defaults to 20. When `truncated` is true, `total_failures` gives the full distinct count and `failure_count` gives the returned count.
- Exit codes are 0 for clean, 1 for findings and 2 for usage or I/O errors. `--exit-zero` suppresses only exit code 1.

## Rules
- Never paste the raw log when the distilled JSON suffices.
- failgrep is deterministic and local; it never sends logs anywhere.
