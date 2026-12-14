# Third-party skills

Skills by other authors that I use and recommend. They are **not copied** into this repository: [`skills.json`](skills.json) records the exact repository, folder and commit of each one, and the installer downloads that exact version from its author.

Pinning a commit (instead of looking a skill up by name or tracking the latest version) means you always get the code that was reviewed and tested — skills can run scripts on your machine, so an unreviewed update or a look-alike repository is a real risk.

| Skill | Author | License | Pinned commit | Why |
|---|---|---|---|---|
| ui-ux-pro-max | [Next Level Builder](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | MIT | [`5b829a2`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/5b829a25718a9156c809403bc09d259ca87e89b7/.claude/skills/ui-ux-pro-max) | UI/UX design intelligence: a local, searchable database of styles, palettes, font pairings, UX guidelines, motion presets, charts and stack-specific rules. Won my "AI design showdown" against 7 other design skills. |

## Install

```bash
python scripts/install_third_party.py            # install every skill that isn't installed yet
python scripts/install_third_party.py --check    # only show what is installed and at which commit
python scripts/install_third_party.py --update   # reinstall skills whose pinned commit changed
python scripts/install_third_party.py --only ui-ux-pro-max
python scripts/install_third_party.py --dest .claude/skills   # install into a project instead of ~/.claude/skills
```

A skill that is already installed is skipped. Each installed skill gets a `.installed-from.json` file recording where it came from, so the installer can tell when the pinned commit has changed.

## Adding or updating a skill

1. Review the skill's code at the commit you want to pin.
2. Add or edit its entry in `skills.json` (`repository`, `path` inside the repository, full 40-character `commit`, `license`).
3. Run `python scripts/install_third_party.py --update`.

Each skill keeps its original license and copyright; see its repository.
