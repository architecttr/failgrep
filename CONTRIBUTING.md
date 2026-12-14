# Contributing to failgrep

Thanks for helping make CI logs readable for everyone!

## Dev setup

```bash
git clone https://github.com/architecttr/failgrep
cd failgrep
pip install -e .
pip install pytest
pytest
```

## The golden rule: add a parser = add a fixture + tests

Every parser is a **pure function** `text -> list[Failure]` in `src/failgrep/parsers.py`.
No I/O, no third-party dependencies, no network. To add a framework:

1. Save a realistic (anonymized!) log to `tests/fixtures/<framework>.log`.
2. Write `parse_<framework>(text)` and register it in `PARSERS`.
3. Add a detection rule in `core.detect_framework` (keep it conservative).
4. Add tests: detection, failure count, names, messages, locations.
5. Update the framework table in `README.md` and `CHANGELOG.md`.

## Style

- Python 3.9+, stdlib only at runtime.
- Deterministic output; no timestamps or random ordering.
- Conventional commits (`feat:`, `fix:`, `docs:`, `test:`...).
- Be kind. See CODE_OF_CONDUCT.md.

## Reporting a miss

If failgrep missed a failure in your log, open a **New framework / parser miss** issue and attach a minimal anonymized log. Logs are the single most valuable contribution — they become regression fixtures.
