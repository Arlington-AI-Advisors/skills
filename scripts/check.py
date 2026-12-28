#!/usr/bin/env python3
"""Checks the skills and their website entries. Standard library only.

    python3 scripts/check.py                 check the files
    python3 scripts/check.py origin/main     also check that no published address was removed
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = ("name", "tagline", "summary", "for", "stepsTitle")
PAIRS = ("steps", "know")
FIELDS = {*TEXT, *PAIRS, "label", "added", "prompts"}


def is_text(v):
    return isinstance(v, str) and v.strip() != ""


def check_entry(file):
    try:
        s = json.loads(file.read_text(encoding="utf-8"))
    except ValueError as e:
        return [f"not valid JSON: {e}"]
    if not isinstance(s, dict):
        return ["must be an object"]
    out = [f"missing {k}" for k in sorted(FIELDS - s.keys())] + [f"unknown field {k}" for k in sorted(s.keys() - FIELDS)]
    out += [f"{k} must be text" for k in TEXT if k in s and not is_text(s[k])]
    for k in PAIRS:
        v = s.get(k, [["a", "b"]])
        if not (isinstance(v, list) and v and all(isinstance(p, list) and len(p) == 2 and all(map(is_text, p)) for p in v)):
            out.append(f"{k} must be a list of [heading, text] pairs")
    for k, most in (("label", 2), ("prompts", 99)):
        v = s.get(k, ["a"])
        if not (isinstance(v, list) and 1 <= len(v) <= most and all(map(is_text, v))):
            out.append(f"{k} must be a list of text" + (" with one or two lines" if k == "label" else ""))
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(s.get("added", "2026-01-01"))):
        out.append("added must look like 2026-12-28")
    if not (ROOT / "skills" / file.stem / "SKILL.md").is_file():
        out.append(f"skills/{file.stem}/SKILL.md doesn't exist")
    return out


def main():
    problems = []
    listed = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    listed = {Path(p).name for plugin in listed["plugins"] for p in plugin["skills"]}
    for folder in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
        where, doc = f"skills/{folder.name}", folder / "SKILL.md"
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", folder.name):
            problems.append(f"{where}: use lowercase letters, numbers and dashes for the folder name")
        if not doc.is_file():
            problems.append(f"{where}: SKILL.md is missing")
        elif not re.search(rf"^name: *{re.escape(folder.name)} *$", doc.read_text(encoding="utf-8").split("\n---", 1)[0], re.M):
            problems.append(f"{where}/SKILL.md: name must match the folder")
        if folder.name not in listed:
            problems.append(f"{where}: not listed in .claude-plugin/marketplace.json")
    for file in sorted((ROOT / "catalog").glob("*.json")):
        problems += [f"catalog/{file.name}: {p}" for p in check_entry(file)]
    if len(sys.argv) > 1:
        old = subprocess.run(["git", "ls-tree", "--name-only", sys.argv[1], "catalog/"], cwd=ROOT, check=True, capture_output=True, text=True).stdout
        problems += [f"{f}: was removed or renamed, which breaks the disks that link to it" for f in old.split() if f.endswith(".json") and not (ROOT / f).is_file()]
    for p in problems:
        print(f"::error::{p}")
    print(f"{len(problems)} problem(s) found")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
