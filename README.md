# FailGrep

**Find the failures, skip the noise.** Distill 10,000-line CI logs down to the 20 lines that matter — for humans *and* AI coding agents.

[![CI](https://github.com/architecttr/failgrep/actions/workflows/ci.yml/badge.svg)](https://github.com/architecttr/failgrep/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](pyproject.toml)

```bash
pytest 2>&1 | failgrep
```

CI logs are 99% noise. Humans scroll forever; AI coding agents (Codex, Claude Code, …) burn context windows and tokens on `PASSED` lines and setup chatter. **failgrep** extracts just the failures — test name, file:line, and the actual error — as plain text, Markdown, or JSON.

- **Zero dependencies.** Python stdlib only. No network, no telemetry — logs never leave your machine.
- **Deterministic.** Pure regex parsers, no LLM required for extraction. Same log in, same output out.
- **Agent-ready.** `--format json` gives coding agents a compact, structured failure context instead of a wall of noise.
- **CI-ready.** Meaningful exit codes, ANSI-color stripping, and a GitHub Action that writes a failure summary to your job page.

## Demo

A 120-line pytest log becomes this:

```text
$ failgrep tests/fixtures/pytest.log
failgrep: 3 failure(s) [pytest] from 120 log lines

 1. [FAILURE] tests/test_auth.py::test_login_expired_token  (tests/test_auth.py)
    AssertionError: assert 401 == 200
 2. [FAILURE] tests/test_billing.py::test_invoice_rounding  (tests/test_billing.py)
    assert 19.99 == 20.0
 3. [ERROR] tests/test_billing.py::test_refund_webhook  (tests/test_billing.py)
    fixture 'stripe_client' not found
```

## Install

```bash
pip install failgrep            # once published to PyPI (v0.1.0 pending)
# or, right now:
pip install git+https://github.com/architecttr/failgrep
```

## Usage

```bash
pytest 2>&1 | failgrep                 # read from stdin
failgrep ci.log                        # read a file
failgrep ci.log --format md            # Markdown (great for $GITHUB_STEP_SUMMARY)
failgrep ci.log --format json          # structured context for an AI agent
failgrep ci.log --framework go         # force a parser (default: auto-detect)
failgrep ci.log --max-failures 50      # default cap is 20
failgrep ci.log --exit-zero            # never fail the pipeline
```

**Exit codes:** `0` = no failures found · `1` = failures found · `2` = usage/IO error.

JSON output (real example):

```json
{
  "framework": "go",
  "lines_scanned": 8,
  "failure_count": 1,
  "truncated": false,
  "failures": [
    {
      "framework": "go",
      "name": "TestConnectRetry",
      "message": "expected 3 retries, got 1",
      "location": "client_test.go:41",
      "kind": "failure",
      "excerpt": ""
    }
  ]
}
```

## Supported frameworks

| Framework | Status | Extracts |
|---|---|---|
| pytest | ✅ v0.1 | FAILED/ERROR entries, assertion messages, file:line |
| Jest / Vitest | ✅ v0.1 (partial) | failure blocks, suite failures, file:line |
| go test | ✅ v0.1 | `--- FAIL:` tests, file:line, package failures |
| cargo test | ✅ v0.1 | FAILED tests, panic location + message |
| TypeScript (tsc) | ✅ v0.1 | `error TSxxxx` diagnostics, file:line |
| generic | ✅ v0.1 (heuristic) | Python tracebacks, explicit error/fatal lines |
| ESLint, Maven/Gradle, .NET, RSpec, PHPUnit | 🗺️ [roadmap](ROADMAP.md) | help wanted! |

Auto-detection is conservative; when in doubt it falls back to `generic`. You can always force `--framework`.

## GitHub Action

```yaml
- name: Run tests
  run: pytest 2>&1 | tee pytest.log

- name: Distill failures into the job summary
  if: always()
  uses: architecttr/failgrep@v0.1.0
  with:
    log-path: pytest.log
```

See [`examples/ci-summary.yml`](examples/ci-summary.yml) for a complete workflow.

## failgrep + AI coding agents

Pasting a raw CI log into an agent wastes most of its context on noise. Pipe it through failgrep first:

```bash
failgrep ci.log --format json > failures.json   # then hand failures.json to your agent
```

On the [roadmap](ROADMAP.md): `failgrep suggest` — an **opt-in** Codex-powered command that turns the distilled failures into a suggested fix diff. Extraction stays local and deterministic; only the small distilled summary is ever sent, and only if you ask.

## Maintaining this repo with Codex

This project is applying to the [Codex for Open Source](https://openai.com/form/codex-for-oss/) program. Planned maintainer workflows (see [ROADMAP.md](ROADMAP.md)):

1. **Parser growth:** Codex drafts new framework parsers from sample logs submitted in issues, with fixtures + tests, opened as reviewable PRs.
2. **PR review & issue triage:** Codex reviews parser PRs against [AGENTS.md](AGENTS.md) conventions and reproduces reported misses from attached logs.
3. **Release workflow:** Codex drafts release notes and bumps versions from conventional commits.

## Project status

Early but working: v0.1.0 ships 6 parsers, 21 tests, CI, and a GitHub Action. APIs may evolve before 1.0. Contributions are very welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and the **good first issues** in the roadmap (adding a framework parser is a self-contained, well-specified task).

## License

[MIT](LICENSE)
