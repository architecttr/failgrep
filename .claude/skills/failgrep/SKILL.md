---
name: failgrep
description: Distill noisy build/test/CI logs into just the failures. Use whenever a build or test command fails (pytest, Jest, go test, cargo, tsc, ESLint, Gradle/generic) or before reading or pasting long logs - extracts test names, file:line and error messages as compact JSON so you fix code instead of scrolling noise.
license: MIT
compatibility: Requires Python 3.9+ and pip install failgrep. No network access needed.
---

# failgrep - find the failures, skip the noise

## When to use
- A build/test command failed and produced a long log.
- Before pasting any CI/build output into your context.
- Triaging GitHub Actions / Gradle / pytest / Jest failures.

## Setup (once)
pip install failgrep

## Workflow
1. Capture the log while running the command:
   - bash: `pytest 2>&1 | tee test.log`
   - PowerShell: `.\gradlew.bat assembleDebug 2>&1 | Tee-Object build.log`
2. Distill: `failgrep test.log --format json`
3. Read ONLY the JSON failures (name, message, location). Fix code. Rerun.

## Reference
- Formats: `--format json` (agents) | `md` (summaries) | `text` (humans)
- Force parser: `--framework pytest|jest|go|cargo|tsc|eslint|generic` (default: auto)
- Cap: `--max-failures N` (default 20); `--exit-zero` for CI summaries
- Exit codes: 0 = clean, 1 = failures found, 2 = usage error
- Gradle/Maven: no dedicated parser yet -> use `--framework generic` (heuristic)

## Rules
- Never paste the raw log when the distilled JSON suffices.
- failgrep is deterministic and local; it never sends logs anywhere.
