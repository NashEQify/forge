#!/usr/bin/env python3
"""
board-depth.py — Mechanischer Tiefenmodus-Check für Spec Board Reviews.

Findet Hinweise auf Deep; es entscheidet skills/spec_board/depth-and-team.md §1.0 (Untergrenzen).
Ein Cross-Layer-Konsument oder ein internes Interface allein ist keine Untergrenze.

Usage:
  python3 scripts/board-depth.py my-spec
  python3 scripts/board-depth.py docs/specs/my-spec.md
  python3 scripts/board-depth.py --project-root /path/to/project my-spec
  python3 scripts/board-depth.py --project-file docs/doc-structure.json my-spec

The register is the one the project declares (scripts/doc_structure.py: the project file's
`register`, else the intent's `## Context`, else docs/specs/SPEC-MAP.md). A spec is a member when
a row's first cell names its path (a link, or a bare name as <register folder>/<name>.md):
register_members, the one membership doc-structure's rule (a) uses. The interface type names come from the register's
line `**Interface types:** NameA, NameB`; without that line the type marker is not checked.

Exit-Codes:
  0 = QUICK
  1 = DEEP
  2 = Error
"""

import argparse
import os
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML not installed", file=sys.stderr)
    sys.exit(2)

from doc_structure import DocStructureError, cell_path, declared_register, register_members

# Path resolution
#
# board-depth.py reads exclusively from project data (docs/specs/,
# docs/tasks/, the register), so it only needs PROJECT_ROOT. Derived from
# --project-root flag, BUDDY_PROJECT_ROOT env-var, or Path.cwd(). Post
# repo-split the script lives in the framework repo but must still target
# the active project for spec analysis.
#
PROJECT_ROOT = Path(os.environ.get("BUDDY_PROJECT_ROOT", Path.cwd())).resolve()
SPECS_DIR = PROJECT_ROOT / "docs" / "specs"
TASKS_DIR = PROJECT_ROOT / "docs" / "tasks"


def spec_rel(text: str) -> str:
    """A spec argument or spec_ref as a root-relative path: a path as given, a bare name under docs/specs/."""
    if os.path.isabs(text):
        text = os.path.relpath(text, PROJECT_ROOT)
    rel = text if "/" in text else f"docs/specs/{text}"
    return os.path.normpath(rel if rel.endswith(".md") else rel + ".md")


def check_cross_layer(spec: str, register: Path) -> tuple[bool, str]:
    """Check 1: Consumers in different layer than spec? Membership and layer come from the register's members."""
    members = register_members(PROJECT_ROOT, register)
    layers = {path: row["section"] for path, row in members.items()}
    member = members.get(spec)
    if member is None:
        return False, "spec not found in register"
    spec_layer = member["section"]
    if not spec_layer:
        return False, "in register; register has no layer sections"

    # Consumers is the last column (4th or 6th depending on table)
    consumers_col = member["cells"][-1] if len(member["cells"]) >= 4 else ""
    consumers = [] if consumers_col in ("", "—", "--") else [c.strip() for c in consumers_col.split(",")]
    cross = []
    for c in consumers:
        c_layer = layers.get(cell_path(PROJECT_ROOT, register, c) or "", "")
        if c_layer and c_layer != spec_layer:
            cross.append(f"{c} ({c_layer})")

    if cross:
        return True, f"spec={spec_layer}, cross-layer consumers: {', '.join(cross)}"
    return False, f"all consumers in same layer ({spec_layer})"


def parse_interface_types(register: Path) -> list[str]:
    """Interface type names from the first `**Interface types:**` line in the register."""
    if not register.exists():
        return []
    for line in register.read_text(encoding="utf-8").splitlines():
        m = re.match(r'\s*(?:[-*>]\s*)?\*\*Interface types(?::\*\*|\*\*:)\s*(.*)', line, re.IGNORECASE)
        if m:
            names = (n.strip().strip("`").strip() for n in m.group(1).split(","))
            return [n for n in names if n]
    return []


def check_interface(spec_path: Path, register: Path) -> tuple[bool, str]:
    """Check 2: Defines API, Pydantic Model, Schema?"""
    if not spec_path.exists():
        return False, "spec file not found"
    text = spec_path.read_text(encoding="utf-8")
    markers = []
    if re.search(r'class \w+.*(?:BaseModel|Protocol|TypedDict)', text):
        markers.append("Pydantic/Protocol")
    if re.search(r'async def \w+\(', text):
        markers.append("async API")
    if re.search(r'CREATE TABLE|CREATE INDEX|ALTER TABLE', text, re.IGNORECASE):
        markers.append("DDL")
    type_names = parse_interface_types(register)
    if type_names and re.search("|".join(re.escape(n) for n in type_names), text):
        markers.append("Interface type")

    if markers:
        return True, f"defines: {', '.join(markers)}"
    return False, "no interface markers found"


def check_full_path(spec: str) -> tuple[bool, str]:
    """Check 3: Any task with dev_path: full referencing this spec?"""
    for yaml_path in TASKS_DIR.glob("*.yaml"):
        if yaml_path.name.endswith("-gates.yaml"):
            continue
        try:
            data = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, dict):
            continue
        sr = data.get("spec_ref") or ""
        if isinstance(sr, str) and sr and spec_rel(sr) == spec:
            if data.get("dev_path") == "full":
                return True, f"task {data.get('id')} has dev_path: full"
    return False, "no full-path task"


def check_security(spec_path: Path) -> tuple[bool, str]:
    """Check 4: Security-relevant content?"""
    if not spec_path.exists():
        return False, "spec file not found"
    text = spec_path.read_text(encoding="utf-8").lower()
    markers = []
    if "auth" in text and ("user_id" in text or "token" in text):
        markers.append("auth")
    if "consent" in text:
        markers.append("consent")
    if "encrypt" in text or "crypto" in text:
        markers.append("crypto")
    if "user_id" in text and ("filter" in text or "isolat" in text):
        markers.append("user-isolation")

    if markers:
        return True, f"security markers: {', '.join(markers)}"
    return False, "no security markers"


def main():
    parser = argparse.ArgumentParser(
        description="Mechanischer Tiefenmodus-Check für Spec Board Reviews.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "spec",
        help="Spec name (e.g. my-spec) or path (docs/specs/my-spec.md)",
    )
    parser.add_argument(
        "--project-root",
        type=str,
        default=None,
        help="Override PROJECT_ROOT (where docs/specs + docs/tasks live). "
             "Takes precedence over BUDDY_PROJECT_ROOT env-var.",
    )
    parser.add_argument(
        "--project-file", default=None,
        help="doc-structure project file naming the register (relative to the project root; "
             "default docs/doc-structure.json).",
    )
    args = parser.parse_args()

    # explicit --project-root override rebinds the
    # module-level data dirs so every check resolves against the new root.
    if args.project_root:
        global PROJECT_ROOT, SPECS_DIR, TASKS_DIR
        PROJECT_ROOT = Path(args.project_root).resolve()
        SPECS_DIR = PROJECT_ROOT / "docs" / "specs"
        TASKS_DIR = PROJECT_ROOT / "docs" / "tasks"

    # Normalize: accept "my-spec" or "docs/specs/my-spec.md"; the spec's identity is its root-relative path.
    spec = spec_rel(args.spec)
    spec_path = PROJECT_ROOT / spec
    try:
        register = declared_register(PROJECT_ROOT, args.project_file)
        cross_layer = check_cross_layer(spec, register)
    except DocStructureError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)

    checks = [
        ("Cross-Layer", cross_layer),
        ("Interface", check_interface(spec_path, register)),
        ("Full-Path", check_full_path(spec)),
        ("Security", check_security(spec_path)),
    ]

    deep = False
    for name, (triggered, detail) in checks:
        mark = "→ DEEP" if triggered else "  ok"
        print(f"  {mark}  {name}: {detail}")
        if triggered:
            deep = True

    mode = "DEEP" if deep else "QUICK"
    print(f"\n  Result: {mode}")
    print("  Hint only: skills/spec_board/depth-and-team.md §1.0 decides (safety floors)")
    sys.exit(1 if deep else 0)


if __name__ == "__main__":
    main()
