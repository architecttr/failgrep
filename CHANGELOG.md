# Changelog

All notable changes to this project are documented here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow [SemVer](https://semver.org/).

## [0.1.3] - 2026-12-15

### Added
- Agent Skill: .agents/skills/failgrep (Codex) + .claude/skills/failgrep (Claude Code), following the open Agent Skills standard.

## [0.2.0] - 2026-12-15

### Added
- 9 new parsers: gradle, maven, javac, dotnet, phpunit, rspec, php, nginx, gcc (16 total).
- Fixtures + tests for each; --framework accepts all.

## [0.1.2] - 2026-12-15

### Added
- ESLint (stylish) parser: rule id, message, file:line, error/warning severity.
- docs/codex-prompts.md + docs/codex-workflows.md (Codex maintainer workflows).

### Changed
- README refreshed (7 parsers, live PyPI install, Codex docs links).

## [0.1.1] - 2026-12-15

### Added
- Visual README with logo + terminal demo (SVG).
- PyPI release workflow (trusted publishing) + GitHub Release automation.

### Fixed
- Windows cp1254 console/fixture encoding (UTF-8 everywhere).
- CI matrix: drop EOL Python 3.9 (unavailable on ubuntu-latest).

## [0.1.0] - 2026-12-14

### Added
- Initial release: pytest, Jest/Vitest (partial), go test, cargo test, tsc, and generic parsers.
- CLI with stdin/file input, `--format text|md|json`, `--framework`, `--max-failures`, `--exit-zero`.
- ANSI escape stripping and conservative framework auto-detection.
- Exit codes: 0 clean, 1 failures found, 2 usage error.
- Composite GitHub Action writing a Markdown summary to the job page.
- 21 tests with realistic log fixtures; CI matrix (Python 3.9-3.13).
