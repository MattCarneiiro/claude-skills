#!/usr/bin/env python3
"""Install the third-party skills listed in third-party/skills.json.

Each skill is pinned to an exact GitHub repository, folder and commit. The installer
downloads that commit's archive from GitHub, extracts only the skill's folder and copies
it to the skills directory (default: ~/.claude/skills). Skills already installed are
skipped.

Usage:
  python scripts/install_third_party.py [--check] [--update] [--force]
                                        [--only NAME ...] [--dest DIR]

  --check   only report status, install nothing
  --update  reinstall skills installed by this script from a different commit
  --force   reinstall even if already installed (including copies of unknown origin)
  --only    limit to the named skills
  --dest    skills directory (default: ~/.claude/skills)

Standard library only (Python 3.8+).
"""
import argparse
import io
import json
import os
import re
import shutil
import sys
import tarfile
import tempfile
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "third-party", "skills.json")
MARKER = ".installed-from.json"
GITHUB = re.compile(r"^https://github\.com/([\w.-]+)/([\w.-]+?)(?:\.git)?/?$")
SHA = re.compile(r"^[0-9a-f]{40}$")


def load_manifest():
    with open(MANIFEST, encoding="utf-8") as f:
        skills = json.load(f)["skills"]
    for s in skills:
        if not GITHUB.match(s["repository"]):
            sys.exit(f"{s['name']}: only https://github.com/<owner>/<repo> repositories are supported")
        if not SHA.match(s["commit"]):
            sys.exit(f"{s['name']}: 'commit' must be a full 40-character SHA, got {s['commit']!r}")
        if not re.match(r"^[\w.-]+$", s["name"]):
            sys.exit(f"invalid skill name: {s['name']!r}")
    return skills


def status(skill, dest):
    """Returns (state, installed_commit). state: missing | pinned | other-commit | unknown-origin."""
    target = os.path.join(dest, skill["name"])
    if not os.path.isfile(os.path.join(target, "SKILL.md")):
        return "missing", None
    marker = os.path.join(target, MARKER)
    if not os.path.isfile(marker):
        return "unknown-origin", None
    with open(marker, encoding="utf-8") as f:
        info = json.load(f)
    if info.get("commit") == skill["commit"] and info.get("repository") == skill["repository"]:
        return "pinned", info.get("commit")
    return "other-commit", info.get("commit")


def download(skill):
    owner, repo = GITHUB.match(skill["repository"]).groups()
    url = f"https://codeload.github.com/{owner}/{repo}/tar.gz/{skill['commit']}"
    req = urllib.request.Request(url, headers={"User-Agent": "claude-skills-installer"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def extract_skill(archive, skill, workdir):
    """Extracts only skill['path'] from the archive into workdir/<name>. Returns that folder."""
    prefix_path = skill["path"].strip("/")
    out = os.path.join(workdir, skill["name"])
    count = 0
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as tar:
        for m in tar.getmembers():
            parts = m.name.split("/", 1)          # drop the "<repo>-<sha>/" top folder
            if len(parts) < 2:
                continue
            rel = parts[1]
            if rel != prefix_path and not rel.startswith(prefix_path + "/"):
                continue
            inner = rel[len(prefix_path):].lstrip("/")
            if not inner:
                continue
            if inner.startswith("/") or ".." in inner.split("/"):
                sys.exit(f"{skill['name']}: unsafe path in archive: {m.name}")
            if m.issym() or m.islnk() or m.isdev():
                print(f"  skipping link/device entry: {inner}")
                continue
            path = os.path.join(out, *inner.split("/"))
            if m.isdir():
                os.makedirs(path, exist_ok=True)
            elif m.isfile():
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with tar.extractfile(m) as src, open(path, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                count += 1
    if not os.path.isfile(os.path.join(out, "SKILL.md")):
        sys.exit(f"{skill['name']}: no SKILL.md at '{prefix_path}' in commit {skill['commit'][:7]}")
    return out, count


def install(skill, dest):
    print(f"- {skill['name']}: downloading {skill['repository']} @ {skill['commit'][:7]} ...")
    archive = download(skill)
    with tempfile.TemporaryDirectory() as tmp:
        src, count = extract_skill(archive, skill, tmp)
        with open(os.path.join(src, MARKER), "w", encoding="utf-8") as f:
            json.dump({k: skill[k] for k in ("name", "repository", "path", "commit", "license")},
                      f, indent=2)
        target = os.path.join(dest, skill["name"])
        os.makedirs(dest, exist_ok=True)
        backup = None
        if os.path.exists(target):
            backup = target + ".old"
            shutil.rmtree(backup, ignore_errors=True)
            os.rename(target, backup)
        try:
            shutil.copytree(src, target)
        except Exception:
            if backup:
                shutil.rmtree(target, ignore_errors=True)
                os.rename(backup, target)
            raise
        if backup:
            shutil.rmtree(backup, ignore_errors=True)
    print(f"  installed {count} files into {target}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", nargs="+")
    ap.add_argument("--dest", default=os.path.join(os.path.expanduser("~"), ".claude", "skills"))
    a = ap.parse_args()
    dest = os.path.abspath(a.dest)

    skills = load_manifest()
    if a.only:
        unknown = set(a.only) - {s["name"] for s in skills}
        if unknown:
            sys.exit(f"not in skills.json: {', '.join(sorted(unknown))}")
        skills = [s for s in skills if s["name"] in a.only]

    print(f"Skills directory: {dest}")
    failures = 0
    for s in skills:
        state, installed = status(s, dest)
        pin = s["commit"][:7]
        if a.check:
            msg = {"missing": "not installed",
                   "pinned": f"installed at pinned commit {pin}",
                   "other-commit": f"installed at {str(installed)[:7]}, pinned is {pin} (run --update)",
                   "unknown-origin": "installed, origin unknown (copied manually; --force reinstalls the pinned commit)"}[state]
            print(f"- {s['name']}: {msg}")
            continue
        if state == "pinned" and not a.force:
            print(f"- {s['name']}: already installed at {pin}, skipping")
            continue
        if state == "unknown-origin" and not a.force:
            print(f"- {s['name']}: already installed (origin unknown), skipping; use --force to reinstall {pin}")
            continue
        if state == "other-commit" and not (a.update or a.force):
            print(f"- {s['name']}: installed at {str(installed)[:7]}, pinned is {pin}; use --update")
            continue
        try:
            install(s, dest)
        except (OSError, tarfile.TarError) as e:
            failures += 1
            print(f"  failed: {e}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
