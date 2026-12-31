#!/usr/bin/env python3
"""Remove the skill links an earlier Forge version installed in ~/.agents/skills once nothing needs them.

The plugin's session start runs it (orchestrators/claude-code/hooks/buddy-boot-inject.sh), so a machine cleans
itself after a plugin update. Purpose: Codex lists a skill twice, with an old description beside the new one, while
the old link lies next to the plugin.

It removes a link only when all of these hold; everything else stays:
- the ownership list `.forge-managed.json` in that folder names it, and its bytes still have the recorded sha256
- it carries the generator's marker and names one absolute target
- Codex has the Forge plugin enabled and the plugin copy Codex uses lists the skill (read with Python 3.11 or newer),
  or the target is gone from a Forge checkout that is still there; a missing checkout may be an unmounted disk
A list that is unreadable, a symlink in the path or any other doubt changes nothing. The links are generated files:
`generate_skill_wrappers.py --framework-root <checkout> --output-root ~/.agents/skills --tool-label Codex` writes them again.

CLI: clean_installed_wrappers.py [--dry-run]; prints one removed name per line, exit 0 also when nothing was removed.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

try:
    from .managed_install import InstallConflict, InstallPlan, digest, json_bytes, read_file, read_manifest
except ImportError:
    from managed_install import InstallConflict, InstallPlan, digest, json_bytes, read_file, read_manifest

MARKER = "<!-- generated-by: scripts/generate_skill_wrappers.py (do not hand-edit) -->"
NAME = re.compile(r"([a-z0-9][a-z0-9-]*)/SKILL\.md")
TARGET = re.compile(r"^\*\*SoT:\*\* `(/[^\x00`\n]+)`$", re.M)


def codex_skills(codex_home: Path) -> frozenset[str]:
    """The link names of the skills Codex lists from an enabled Forge plugin; empty when that is not certain."""
    try:
        import tomllib

        config = tomllib.loads((codex_home / "config.toml").read_text(encoding="utf-8"))
        if config["plugins"]["forge@forge"]["enabled"] is not True:
            return frozenset()
        copies = [p for p in (codex_home / "plugins/cache/forge/forge").iterdir() if p.is_dir()]
        if len(copies) != 1:
            return frozenset()
        skills = json.loads((copies[0] / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["skills"]
        return frozenset(Path(rel).name.replace("_", "-") for rel in skills
                         if (copies[0] / rel / "SKILL.md").is_file())
    except (ImportError, OSError, ValueError, KeyError, TypeError):
        return frozenset()


def _gone(target: Path) -> bool:
    """True only when the target does not exist while its Forge checkout does (an unreadable path is not gone)."""
    try:
        target.stat()
    except (FileNotFoundError, NotADirectoryError):
        return any((parent / "agents/buddy/boot.md").is_file() for parent in target.parents)
    except OSError:
        return False
    return False


def clean(root: Path, listed: frozenset[str], dry_run: bool = False) -> list[str]:
    """Remove the owned links nothing needs; returns their names. Raises InstallConflict or OSError on doubt."""
    manifest, raw, owned = read_manifest(root)
    if raw is None:
        return []
    plan, removed, stale = InstallPlan(), [], []
    for name, recorded in sorted(owned.items()):
        match = NAME.fullmatch(name)
        try:
            data = read_file(root / name) if match else None
        except InstallConflict:
            continue  # a symlink or special file in its place: not ours
        if match and data is None:
            stale.append(name)  # already deleted (an interrupted run, the user): only the list still names it
            continue
        if data is None or digest(data) != recorded:
            continue
        text = data.decode("utf-8", "replace")
        targets = TARGET.findall(text)
        if MARKER not in text or len(targets) != 1:
            continue
        if match[1] in listed or _gone(Path(targets[0])):
            plan.add(root / name, None, expected=data)
            removed.append(name)
    if not (removed or stale) or dry_run:
        return [Path(name).parent.name for name in removed]
    rest = {name: value for name, value in owned.items() if name not in {*removed, *stale}}
    plan.add(manifest, json_bytes({"version": 1, "files": rest}) if rest else None, expected=raw)
    plan.apply()
    for name in [*removed, *stale]:
        try:
            (root / name).parent.rmdir()
        except OSError:
            pass  # the user keeps something else in the folder
    return [Path(name).parent.name for name in removed]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="print what would go, remove nothing")
    args = parser.parse_args(argv)
    codex_home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
    try:
        for name in clean(Path.home() / ".agents/skills", codex_skills(codex_home), args.dry_run):
            print(name)
    except (InstallConflict, OSError) as exc:
        print(f"clean_installed_wrappers: nothing certain to remove: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
