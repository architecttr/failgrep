# Roadmap

## v0.1.0 — shipped 🎉
- pytest, Jest/Vitest (partial), go test, cargo test, tsc, generic (tracebacks + heuristic) parsers
- text / markdown / json output, ANSI stripping, auto-detection, exit codes, GitHub Action, CI

## v0.2 — parser coverage (help wanted!)
- [x] ESLint stylish output (v0.1.2)
- [x] Maven and Gradle build errors, javac and C# compiler diagnostics
- [x] RSpec, PHPUnit, PHP, nginx and GCC/Make
- [x] Installed parser listing and full counts for capped reports (v0.2.1)
- [ ] Gradle JUnit console results and Maven Surefire summaries
- [ ] dotnet test / xUnit
- [ ] Vitest-specific formats (beyond Jest compatibility)
- [ ] `--include-excerpt` for richer failure context blocks

## v0.3 — CI ergonomics
- [ ] Publish action to GitHub Marketplace
- [ ] Sticky PR comment example via `workflow_run`
- [ ] SARIF output for code-scanning integrations

## v0.4 — Codex integration (opt-in)
- [ ] `failgrep suggest`: send only the distilled JSON to Codex, get a suggested fix diff
- [ ] Maintainer automation: Codex drafts parsers from logs attached to issues (fixture + tests + PR)
- [ ] Codex-assisted PR review against AGENTS.md conventions

## v0.5 — ecosystem
- [ ] Plugin entry points (`failgrep.parsers` group) for third-party parsers
- [ ] Stable JSON schema (versioned)
- [ ] Pre-commit hook / npm wrapper for JS-only repos

## Good first issues
- Add a parser (pick one from v0.2, attach a fixture)
- Improve generic-mode heuristics to reduce false positives
- Windows path handling in location extraction
