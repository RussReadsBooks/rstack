"""Check the repo before a release. Run from anywhere: python3 scripts/check.py

It fails when:
- a committed skill's SKILL.md has no frontmatter, a name that differs from its folder, or no description
- the README does not link a committed skill
- the plugin manifests disagree on the version, or CHANGELOG.md has no heading for it
- a relative link or image in a Markdown file points at a file that does not exist

Only skills committed to git count, so a skill still in progress does not fail the check.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFESTS = [".claude-plugin/plugin.json", ".cursor-plugin/plugin.json", "gemini-extension.json"]
errors = []
# Links inside made-up examples, which point at files a user's project would have.
EXAMPLE_LINKS = {"docs/references/keith-2025.pdf"}


def tracked(pattern):
    out = subprocess.run(["git", "ls-files", pattern], cwd=ROOT, capture_output=True, text=True, check=True)
    return [ROOT / line for line in out.stdout.splitlines()]


# Skills
readme = (ROOT / "README.md").read_text()
for skill_md in tracked("skills/*/SKILL.md"):
    folder = skill_md.parent.name
    text = skill_md.read_text()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        errors.append(f"{skill_md.relative_to(ROOT)}: no frontmatter")
        continue
    front = m.group(1)
    name = re.search(r"^name:\s*(\S+)", front, re.M)
    if not name or name.group(1) != folder:
        errors.append(f"{skill_md.relative_to(ROOT)}: name should be {folder!r}")
    if not re.search(r"^description:", front, re.M):
        errors.append(f"{skill_md.relative_to(ROOT)}: no description")
    if f"skills/{folder}/SKILL.md" not in readme:
        errors.append(f"README.md: no row links skills/{folder}/SKILL.md")

# Versions
versions = {}
for rel in MANIFESTS:
    path = ROOT / rel
    if path.exists():
        versions[rel] = json.loads(path.read_text()).get("version")
if len(set(versions.values())) > 1:
    errors.append("manifest versions differ: " + ", ".join(f"{k} {v}" for k, v in versions.items()))
version = next(iter(versions.values()), None)
changelog = (ROOT / "CHANGELOG.md").read_text() if (ROOT / "CHANGELOG.md").exists() else ""
if version and not re.search(rf"^## {re.escape(version)}\b", changelog, re.M):
    errors.append(f"CHANGELOG.md: no '## {version}' heading")

# Relative links and images
link = re.compile(r"\]\(([^)\s]+)\)|src=\"([^\"]+)\"")
for md in tracked("*.md"):
    if "examples" in md.parts and md.name != "README.md":
        continue
    for m in link.finditer(md.read_text()):
        target = (m.group(1) or m.group(2)).split("#")[0]
        if not target or target in EXAMPLE_LINKS or re.match(r"[a-z]+:", target):
            continue
        if not (md.parent / target).exists():
            errors.append(f"{md.relative_to(ROOT)}: broken link {target}")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"ok: {len(tracked('skills/*/SKILL.md'))} skills, version {version}")
