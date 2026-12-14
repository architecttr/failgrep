# Changelog

All notable changes to this project are documented here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow [SemVer](https://semver.org/).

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
