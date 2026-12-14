# Claude Skills

A collection of [Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) for software development with Claude Code and Claude.ai.

Each skill is a folder with a `SKILL.md` (instructions + metadata) and optional `references/` and `scripts/`. Claude loads a skill automatically when a task matches its description.

## Skills

| Skill | What it does |
|---|---|
| [quality-software](skills/quality-software/SKILL.md) | Measures test coverage, finds the riskiest untested code (weighted by git churn), writes the missing tests — in parallel across modules — and delivers a before/after quality report with lint, review and a minimal security triage. Stack-agnostic: JS/TS, Python, Go, Java/Kotlin, C#, Rust, Ruby, PHP. |
| [feature-brief](skills/feature-brief/SKILL.md) | Run `/feature-brief` to define a feature through a short conversation before building it: it finds the gaps, asks one specific, **neutral** question at a time (usually three at most; structural calls such as where code runs or where data lives are always yours, never pre-decided), records every decision with its source, then hands Claude a structured implementation spec and builds exactly that — stopping to ask if a new decision comes up. |

## Third-party skills

Skills by other authors that I use and recommend. Their code is **not copied** here:
[`third-party/skills.json`](third-party/skills.json) pins each one to an exact repository, folder and commit,
and an installer downloads that exact version from its author. Details in [third-party/README.md](third-party/README.md).

| Skill | Author | What it does |
|---|---|---|
| [ui-ux-pro-max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/5b829a25718a9156c809403bc09d259ca87e89b7/.claude/skills/ui-ux-pro-max) | [Next Level Builder](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) (MIT) | UI/UX design intelligence: a local, searchable database of styles, palettes, font pairings, UX guidelines, GSAP motion presets, charts and stack-specific rules, queried by Python scripts while designing or reviewing an interface. It won my "AI design showdown" against 7 other design skills. |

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

Third-party skills are installed with the bundled installer, which skips anything already installed:

```bash
python scripts/install_third_party.py          # install the pinned third-party skills
python scripts/install_third_party.py --check  # show what is installed
```

### Claude.ai

Zip the skill folder and upload it under **Settings → Capabilities → Skills**.

## Repository layout

```
skills/                  # the skills (English)
  quality-software/
    SKILL.md
    references/
    scripts/
  feature-brief/
translations/pt-BR/      # Brazilian Portuguese versions
third-party/             # skills by other authors: pinned references, no copied code
  skills.json
  README.md
scripts/
  install_third_party.py # installs the pinned third-party skills
```

Install only one language version of a skill — both share the same `name`.

## Requirements

Bundled scripts use Python 3.8+ with the standard library only. Each skill runs the target project's own tooling (test runner, coverage tool, linter).

## License

[MIT](LICENSE) © Matheus Carneiro.

Third-party skills are not part of this repository; each keeps the license and copyright of its
original authors (see its repository).
