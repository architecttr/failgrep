# Codex prompts for maintaining failgrep
Ready-to-run prompts (Codex CLI / ChatGPT-Codex, repo root). Conventions: AGENTS.md.
Process: docs/codex-workflows.md.

## Add the next parser -> create a REAL Codex PR
```text
Read AGENTS.md and src/failgrep/parsers.py. Add a Gradle/Maven (JUnit-style) parser:
1) tests/fixtures/gradle.log: realistic console output with a failed test
   (e.g. "com.acme.AppTest > testFoo FAILED" + assertion) and a
   "X tests completed, Y failed" summary.
2) parse_gradle(text) -> list[Failure]: test name, message, file:line if present.
   Register in PARSERS. Stdlib only.
3) Conservative detection in core.detect_framework -> "gradle".
4) Add "gradle" to cli --framework choices.
5) Tests: detection, count, names/messages/locations.
6) Update README framework table + CHANGELOG.
Run pytest (all pass). Open PR "feat: Gradle/Maven parser".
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
