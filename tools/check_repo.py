#!/usr/bin/env python3
"""The checks `make check` runs on this repository (VibeQM Level 2).

- every JSON manifest parses;
- the plugin's version is the same in its three manifests and the Claude Code catalog;
- the four skills use the installed vibeqm-check, run no script and download nothing,
  and each has a name and description;
- the plugin holds only file types the plugin directory takes from everyone;
Exit 1 with one line per problem.
"""
import json, re, subprocess, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
problems = []

manifests = [
    ".claude-plugin/marketplace.json",
    ".agents/plugins/marketplace.json",
    "plugins/vibeqm/plugin.json",
    "plugins/vibeqm/.claude-plugin/plugin.json",
    "plugins/vibeqm/.codex-plugin/plugin.json",
]
data = {}
for m in manifests:
    try:
        parsed = json.loads((root / m).read_text())
        if isinstance(parsed, dict):
            data[m] = parsed
        else:
            problems.append(f"{m}: manifest must be a JSON object")
    except Exception as e:  # noqa: BLE001 — any failure is a problem to report
        problems.append(f"{m}: not valid JSON ({e})")

versions = {m: data[m].get("version") for m in manifests[2:] if m in data}
cat = data.get(".claude-plugin/marketplace.json", {})
plugins = cat.get("plugins", []) if isinstance(cat.get("plugins"), list) else []
entry = next((p for p in plugins if isinstance(p, dict) and p.get("name") == "vibeqm"), None)
if entry is None:
    problems.append(".claude-plugin/marketplace.json: no vibeqm plugin entry")
else:
    versions[".claude-plugin/marketplace.json"] = entry.get("version")
for m, v in versions.items():
    if not isinstance(v, str) or not v.strip():
        problems.append(f"{m}: no version")
if len(set(versions.values())) > 1:
    problems.append(f"plugin versions differ: {versions}")

skills = 0
for skill in sorted((root / "plugins/vibeqm/skills").glob("*/SKILL.md")):
    text = skill.read_text()
    rel = skill.relative_to(root)
    front = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not front or not re.search(r"^name:\s*\S", front.group(1), re.M) or not re.search(r"^description:\s*\S", front.group(1), re.M):
        problems.append(f"{rel}: front matter needs name and description")
    skills += 1
    if re.search(r"\b(npx|bunx|npm (i|ci|install|exec)|(pnpm|yarn|bun) (add|dlx|install))\b", text):
        problems.append(f"{rel}: runs or installs a downloaded package; use the installed vibeqm-check")
    if re.search(r'\bnode +(["\'./<$]|\S+\.[cm]?js\b)', text):
        problems.append(f"{rel}: runs a script; the skills use the installed vibeqm-check")
    if "command -v vibeqm-check" not in text:
        problems.append(f"{rel}: does not check that vibeqm-check is installed")
# The plugin directory takes only these file types from an organization that isn't Verified.
tracked = subprocess.run(["git", "ls-files", "--", "plugins/vibeqm"], cwd=root, capture_output=True, text=True, check=True).stdout.split("\n")
for f in filter(None, tracked):
    name = f.rsplit("/", 1)[-1]
    if name in ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md") or not re.search(r"\.(md|txt|json|ya?ml|png|jpe?g|gif|webp|ico)$", name):
        problems.append(f"{f}: a file the plugin directory refuses")
try:
    tested = json.loads((root / "package.json").read_text())["devDependencies"]["vibeqm-check"]
except Exception as e:  # noqa: BLE001
    tested = "?"
    problems.append(f"package.json: no vibeqm-check version recorded ({e})")
if skills != 4:
    problems.append(f"expected 4 skills, found {skills}")

for problem in problems:
    print(f"✗ {problem}")
if problems:
    sys.exit(1)
print(f"✓ manifests valid, plugin {next(iter(set(versions.values())), '?')}, skills use the installed vibeqm-check (tested with {tested})")
