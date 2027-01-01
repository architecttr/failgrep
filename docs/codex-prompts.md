# Codex prompts for maintaining failgrep
Ready-to-run prompts (Codex CLI / ChatGPT-Codex, repo root). Conventions: AGENTS.md.
Process: docs/codex-workflows.md.

## Extend the Gradle parser
```text
Read AGENTS.md and src/failgrep/parsers.py. Add JUnit-style Gradle test results.
1) Create tests/fixtures/gradle-junit.log with a failed test
   (e.g. "com.acme.AppTest > testFoo FAILED" + assertion) and a
   "X tests completed, Y failed" summary.
2) Test detection, count, names, messages and locations.
3) Extend parse_gradle(text) and preserve existing task and compiler errors.
4) Update the README framework table and CHANGELOG.
Run pytest and report the results.
```

## PR review
```text
Review this PR against AGENTS.md: stdlib-only runtime, fixture+tests present,
deterministic output, exit-code semantics unchanged, README/CHANGELOG updated.
List concrete issues and suggest fixes.
```

## Release notes
```text
Draft release notes for the next version from the conventional commits since the
last tag. Group into Added/Fixed/Changed. Keep it short.
```
