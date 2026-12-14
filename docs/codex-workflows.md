# Maintaining failgrep with Codex
Agent conventions live in [AGENTS.md](../AGENTS.md). Ready-to-run prompts:
[docs/codex-prompts.md](codex-prompts.md).

1. **Parser growth** — a "parser miss" issue with a sample log goes to Codex,
   which drafts `parse_<fw>()` + fixture + tests as a reviewable PR; a human
   reviews and merges. (Next up: the Gradle/Maven parser PR.)
2. **PR review** — Codex checks PRs against AGENTS.md (stdlib-only,
   fixture+tests, deterministic output, exit-code semantics).
3. **Releases** — Codex drafts notes from conventional commits; the Release
   workflow publishes to PyPI via trusted publishing.

Roadmap: opt-in `failgrep suggest` sends ONLY the distilled JSON to Codex for a
suggested fix diff; extraction stays local and deterministic.
