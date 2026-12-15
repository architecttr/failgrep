<p align="center">
  <img src="assets/logo.svg" alt="FailGrep" width="720">
</p>

<p align="center">
  <a href="https://github.com/architecttr/failgrep/actions/workflows/ci.yml"><img src="https://github.com/architecttr/failgrep/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://pypi.org/project/failgrep/"><img src="https://img.shields.io/pypi/v/failgrep?color=blue" alt="PyPI"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-blue" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/dependencies-0-brightgreen" alt="Zero dependencies">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT"></a>
  <img src="https://img.shields.io/badge/PRs-welcome-brightgreen" alt="PRs welcome">
  <a href="https://www.buymeacoffee.com/auralabshub"><img src="https://github.com/architecttr/failgrep/raw/refs/heads/main/assets/bmc-donate-yellow.svg" alt="BMAC"></a>
</p>

<p align="center"><b>10,000 lines of CI noise → the 8 lines that matter.</b><br>
For humans <i>and</i> AI coding agents · zero dependencies · deterministic · 100% local.</p>

<p align="center"><img src="assets/demo.svg" alt="failgrep demo" width="820"></p>

## ⚡ Quick start

```bash
pip install failgrep
pytest 2>&1 | failgrep
```

CI logs are 99% noise. Humans scroll forever; AI agents (Codex, Claude Code, …) burn context and tokens on `PASSED` lines. **failgrep** extracts just the failures — test name, `file:line`, and the real error — as **text**, **Markdown**, or **JSON**.

- 🪶 **Zero dependencies** — Python stdlib only.
- 🔒 **100% local** — no network, no telemetry; logs never leave your machine.
- 🎯 **Deterministic** — pure regex parsers, no LLM needed to extract.
- 🤖 **Agent-ready** — `--format json` = compact failure context for coding agents.
- 🔁 **CI-ready** — meaningful exit codes, ANSI stripping, GitHub Action.

## 🧰 Supported frameworks

| Framework | Status | Extracts |
|---|---|---|
| pytest | ✅ | FAILED/ERROR entries, assertion messages, file:line |
| Jest / Vitest | ✅ (partial) | failure blocks, suite failures, file:line |
| go test | ✅ | `--- FAIL:` tests, file:line, package failures |
| cargo test | ✅ | FAILED tests, panic location + message |
| TypeScript (tsc) | ✅ | `error TSxxxx` diagnostics, file:line |
| ESLint (stylish) | ✅ | rule id, message, file:line, error/warning |
| generic | ✅ (heuristic) | Python tracebacks, explicit error/fatal lines |
| Maven/Gradle · .NET · RSpec · PHPUnit | 🗺️ [roadmap](ROADMAP.md) | help wanted! |

Auto-detection is conservative; force a parser with `--framework`.

## 🛠 Usage

```bash
pytest 2>&1 | failgrep                 # stdin
failgrep ci.log                        # file
failgrep ci.log --format md            # Markdown -> $GITHUB_STEP_SUMMARY
failgrep ci.log --format json          # structured context for an AI agent
failgrep ci.log --framework eslint     # force parser (default: auto)
failgrep ci.log --max-failures 50      # default cap 20
failgrep ci.log --exit-zero            # never fail the pipeline
```

**Exit codes:** `0` clean · `1` failures found · `2` usage/IO error.

## 🤖 GitHub Action

```yaml
- name: Run tests
  run: pytest 2>&1 | tee pytest.log

- name: Distill failures into the job summary
  if: always()
  uses: architecttr/failgrep@v0.1.3
  with:
    log-path: pytest.log
```

Full example: [`examples/ci-summary.yml`](examples/ci-summary.yml).

## 🧠 For AI coding agents

Don't paste a raw CI log into an agent — distill it first:

```bash
failgrep ci.log --format json > failures.json   # hand this to your agent
```

On the [roadmap](ROADMAP.md): `failgrep suggest` — an **opt-in** Codex command that turns distilled failures into a suggested fix diff. Extraction stays local; only the small summary is ever sent, only if you ask.

## 🧭 Maintained with Codex

Applying to [Codex for Open Source](https://openai.com/form/codex-for-oss/). How we actually use Codex:
- 📄 [docs/codex-workflows.md](docs/codex-workflows.md) — parser growth, PR review, releases.
- 🧾 [docs/codex-prompts.md](docs/codex-prompts.md) — ready-to-run prompts.
- 🤖 [AGENTS.md](AGENTS.md) — agent conventions Codex reads.

## 🗺 Roadmap & 🤝 Contributing

Early but working (v0.1.2): **7 parsers, 23 tests**, CI, GitHub Action, live on PyPI. Adding a framework parser is a self-contained **good first issue** — see [CONTRIBUTING.md](CONTRIBUTING.md) and [ROADMAP.md](ROADMAP.md).

## 🧩 Agent Skill (Codex / Claude Code)

failgrep ships as an [Agent Skill](https://agentskills.io). Codex auto-discovers it from `.agents/skills/` in this repo; Claude Code from `.claude/skills/`.

Install for all your projects (personal skill):

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.agents\skills\failgrep" | Out-Null
Copy-Item .agents\skills\failgrep\SKILL.md "$env:USERPROFILE\.agents\skills\failgrep\SKILL.md"
```

Then in Codex: `$failgrep` (or `/skills`) - or let it activate automatically when a build fails.

## 🧰 Additional frameworks (v0.2.0)

| Framework | Status | Example fixture |
|---|---|---|
| gradle | ✅ v0.2 | see tests/fixtures/gradle.log |
| maven | ✅ v0.2 | see tests/fixtures/maven.log |
| javac | ✅ v0.2 | see tests/fixtures/javac.log |
| dotnet | ✅ v0.2 | see tests/fixtures/dotnet.log |
| phpunit | ✅ v0.2 | see tests/fixtures/phpunit.log |
| rspec | ✅ v0.2 | see tests/fixtures/rspec.log |
| php | ✅ v0.2 | see tests/fixtures/php.log |
| nginx | ✅ v0.2 | see tests/fixtures/nginx.log |
| gcc | ✅ v0.2 | see tests/fixtures/gcc.log |

Test any of them one by one:

```powershell
failgrep tests/fixtures/gradle.log --framework gradle
failgrep tests/fixtures/nginx.log --framework nginx
```

## 📄 License

[MIT](LICENSE)
