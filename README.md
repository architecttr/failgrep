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

Version 0.2.1 includes 16 parsers. Run `failgrep --list-frameworks` to see the names available in your installation.

| Framework | Status | Extracts |
|---|---|---|
| `pytest` | ✅ | FAILED/ERROR entries, parametrized IDs, assertion messages and available line numbers |
| `jest` | ✅ (partial Vitest) | failure blocks, suite failures, file:line |
| `go` | ✅ | failed tests and subtests, file:line, package build and setup errors |
| `cargo` | ✅ | failed tests, panic location and message |
| `tsc` | ✅ | TypeScript compiler diagnostics in plain and pretty formats, including configuration errors |
| `eslint` | ✅ | stylish output, rule ID, message, file:line and severity |
| `gradle` | ✅ | failed tasks, Kotlin and Java compiler errors, build failure reasons |
| `maven` | ✅ | Java compiler errors, failed goals, dependency and project errors |
| `javac` | ✅ | Java compiler messages and file:line |
| `dotnet` | ✅ | C# compiler codes, messages and file:line |
| `phpunit` | ✅ | numbered failures and errors, test name, message and file:line |
| `rspec` | ✅ | failing examples, Failure/Error expressions and Ruby locations |
| `php` | ✅ | fatal and parse errors, warnings, notices and deprecations |
| `nginx` | ✅ | error log severity and message |
| `gcc` | ✅ | C/C++ compiler errors, fatal errors and Make failures |
| `generic` | ✅ (heuristic) | Python tracebacks and explicit error/fatal lines |

Auto-detection chooses one parser per log. Use `--framework` to select one explicitly.

## 🛠 Usage

```bash
pytest 2>&1 | failgrep                 # stdin
failgrep ci.log                        # file
failgrep ci.log --format md            # Markdown -> $GITHUB_STEP_SUMMARY
failgrep ci.log --format json          # structured context for an AI agent
failgrep ci.log --framework eslint     # force parser (default: auto)
failgrep ci.log --framework gradle     # Gradle task and compiler errors
failgrep --list-frameworks             # one parser name per line
failgrep ci.log --max-failures 50      # default cap 20
failgrep ci.log --exit-zero            # allow findings in a summary step
```

**Exit codes** are `0` for no findings, `1` for findings (including reported warnings) and `2` for usage or I/O errors. `--exit-zero` only changes exit code `1` to `0`.

`--max-failures` takes a positive integer. Repeated findings with the same name, message, location and severity are counted once. The first 20 distinct findings are shown by default. JSON keeps `failure_count` equal to the length of `failures`. For a log with 25 distinct findings, the default output has `failure_count` of 20, `total_failures` of 25 and `truncated` set to `true`.

## 🤖 GitHub Action

```yaml
- name: Run tests
  shell: bash
  run: pytest 2>&1 | tee pytest.log

- name: Distill failures into the job summary
  if: always()
  uses: architecttr/failgrep@v0.2.1
  with:
    log-path: pytest.log
```

The action reports the full count through `failure-count` and includes up to 20 entries in the job summary. The test step determines the job status. See the [full workflow](examples/ci-summary.yml).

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

New parser contributions are welcome. Include an anonymized log and tests for the extracted names, messages and locations. See [CONTRIBUTING.md](CONTRIBUTING.md) and [ROADMAP.md](ROADMAP.md).

## 🧩 Agent Skill (Codex / Claude Code)

failgrep ships as an [Agent Skill](https://agentskills.io). Codex auto-discovers it from `.agents/skills/` in this repo; Claude Code from `.claude/skills/`.

Install for all your projects (personal skill):

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.agents\skills\failgrep" | Out-Null
Copy-Item .agents\skills\failgrep\SKILL.md "$env:USERPROFILE\.agents\skills\failgrep\SKILL.md"
```

Then in Codex: `$failgrep` (or `/skills`) - or let it activate automatically when a build fails.

## 📄 License

[MIT](LICENSE)
