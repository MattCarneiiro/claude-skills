# Claude Skills

A collection of [Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) for software development with Claude Code and Claude.ai.

Each skill is a folder with a `SKILL.md` (instructions + metadata) and optional `references/` and `scripts/`. Claude loads a skill automatically when a task matches its description.

## Skills

| Skill | What it does |
|---|---|
| [quality-software](skills/quality-software/SKILL.md) | Measures test coverage, finds the riskiest untested code (weighted by git churn), writes the missing tests — in parallel across modules — and delivers a before/after quality report with lint, review and a minimal security triage. Stack-agnostic: JS/TS, Python, Go, Java/Kotlin, C#, Rust, Ruby, PHP. |

## Installation

### Claude Code

Copy the skill folder into your personal skills directory:

```bash
# macOS / Linux
cp -r skills/quality-software ~/.claude/skills/

# Windows (PowerShell)
Copy-Item -Recurse skills\quality-software $HOME\.claude\skills\
```

Or into a project's `.claude/skills/` to share it with everyone working on that repository.

### Claude.ai

Zip the skill folder and upload it under **Settings → Capabilities → Skills**.

## Repository layout

```
skills/                  # the skills (English)
  quality-software/
    SKILL.md
    references/
    scripts/
translations/pt-BR/      # Brazilian Portuguese versions
```

Install only one language version of a skill — both share the same `name`.

## Requirements

Bundled scripts use Python 3.8+ with the standard library only. Each skill runs the target project's own tooling (test runner, coverage tool, linter).

## License

[MIT](LICENSE) © Matheus Carneiro
