# AGENTS.md — instructions for AI coding agents (Codex et al.)

## What this repo is

failgrep distills CI/test logs down to failures. Runtime code is **Python 3.9+ stdlib only**.

## Commands

- Install: `pip install -e .`
- Test: `pytest` (pytest config sets `pythonpath = ["src"]`)
- Try it: `python -m failgrep tests/fixtures/pytest.log --format json`

## Layout

- `src/failgrep/parsers.py` — one pure function per framework: `text -> list[Failure]`
- `src/failgrep/core.py` — framework auto-detection + `extract()` pipeline
- `src/failgrep/render.py` — text / markdown / json renderers
- `src/failgrep/cli.py` — argparse CLI; exit codes 0/1/2
- `tests/fixtures/*.log` — realistic sample logs (also used as regression fixtures)

## Rules for changes

1. Never add runtime dependencies. Dev-only tools are fine in CI.
2. Every parser change needs a fixture + tests (counts, names, messages, locations).
3. Keep output deterministic and capped (`max_failures`); parsers must be linear-time-ish — avoid nested unbounded quantifiers in regexes (ReDoS).
4. Do not weaken exit-code semantics (0 clean / 1 failures / 2 usage error).
5. Update README framework table + CHANGELOG when adding a parser.
6. Conventional commits; small, reviewable PRs.
