#!/usr/bin/env python3
"""consistency_check.py — Strukturelle Repo-Integritaet.

Library + CLI entry. Tier1-drift Check
(Spec §3.2). Pro `verification_tier: 1`-Skill prueft ob mindestens ein
workflow.yaml-Step Skill referenziert mit `completion.compound`-Sub-Check
`pointer_check`. Fehlt → WARN.

Other check-types in this module are placeholder for future migration of
`skills/consistency_check/REFERENCE.md` checks into Python.

Usage:
  python3 -m scripts.consistency_check --check tier1-drift
  python3 -m scripts.consistency_check --check tier1-drift \\
      --workflows-root <dir>
  python3 $FRAMEWORK_DIR/scripts/consistency_check.py --check brief-acceptance --brief <path>
      (run from the project root; compares the brief's approved-acceptance block
      with docs/tasks/<id>.yaml and checks its Serves line against the task and its spec)
  python3 $FRAMEWORK_DIR/scripts/consistency_check.py --check spine --spine <path>
      (run from the project root; checks an architecture spine's form, parent paths
      resolved from that root)
  python3 $FRAMEWORK_DIR/scripts/consistency_check.py --check doc-structure [--json]
      [--project-file PATH] [--write-baseline | --prune-baseline]
      (run from the project root; the document-structure ratchet, contract in scripts/doc_structure.py)
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML required.", file=sys.stderr)
    sys.exit(2)


try:
    from .stale_skill_wrappers import ScanIncomplete, stale_skill_wrappers
except ImportError:
    from stale_skill_wrappers import ScanIncomplete, stale_skill_wrappers


_FRAMEWORK_ROOT = Path(__file__).resolve().parent.parent

# Make the sibling _plan_engine package importable whether this module is run
# as `python3 -m scripts.consistency_check` (framework root on sys.path) or
# imported by plan_engine's shim (scripts/ already on sys.path). The autonomy
# consistency check (relocated here from plan_engine) returns ValidationIssue
# objects so the --validate pre-commit BLOCK keeps rendering them unchanged.
_SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from _plan_engine.core import ValidationIssue, spec_path_key, spec_ref_text  # noqa: E402
from user_scope import ENTRY_UNITS, STANDING_BLOCK_FILE, standing_block  # noqa: E402


def _read_skill_frontmatter(skill_md: Path) -> dict | None:
    try:
        text = skill_md.read_text(encoding="utf-8")
    except OSError:
        return None
    if not text.startswith("---"):
        return None
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None
    try:
        data = yaml.safe_load(parts[1])
    except yaml.YAMLError:
        return None
    if not isinstance(data, dict):
        return None
    return data


def collect_tier1_skills(skills_roots: list[Path]) -> dict[str, Path]:
    """Find all Skills with verification_tier: 1.

    Returns dict mapping skill-dir-name → SKILL.md path.
    """
    found: dict[str, Path] = {}
    for root in skills_roots:
        if not root.is_dir():
            continue
        for skill_md in root.glob("*/SKILL.md"):
            fm = _read_skill_frontmatter(skill_md)
            if fm and fm.get("verification_tier") == 1:
                found[skill_md.parent.name] = skill_md
    return found


def collect_workflow_steps(workflows_root: Path) -> list[tuple[Path, dict, dict]]:
    """Yield (workflow_path, workflow_data, step_data) for each step in each
    workflow.yaml under workflows_root.
    """
    out: list[tuple[Path, dict, dict]] = []
    if not workflows_root.is_dir():
        return out
    for wf_yaml in workflows_root.rglob("workflow.yaml"):
        try:
            data = yaml.safe_load(wf_yaml.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError):
            continue
        if not isinstance(data, dict):
            continue
        steps = data.get("steps", [])
        if not isinstance(steps, list):
            continue
        for step in steps:
            if isinstance(step, dict):
                out.append((wf_yaml, data, step))
    return out


def _step_has_pointer_check(step: dict) -> bool:
    """True wenn step.completion Spec §2.2 Convention erfuellt:
    `compound` mit `pointer_check` UND `manual` als sub-checks.

    pre-fix akzeptierte top-level pointer_check
    auch als "protected", obwohl Spec §2.2 explizit sagt "Convention bleibt
    aber `compound` mit `pointer_check VOR manual` fuer alle Tier-1-Reviewer-
    Steps damit Reviewer-Persona explizit manuell abschliessen muss."
    Pre-fix war damit Compensation-Bug — Drift-Check faengt Konvention-
    Verletzung NICHT mehr.
    """
    comp = step.get("completion", {})
    if not isinstance(comp, dict):
        return False
    ctype = comp.get("type")
    # Spec §2.2 enforces compound[pointer_check, manual] for Tier-1.
    if ctype != "compound":
        return False
    checks = comp.get("checks", [])
    if not isinstance(checks, list):
        return False
    sub_types = [s.get("type") for s in checks if isinstance(s, dict)]
    return "pointer_check" in sub_types and "manual" in sub_types


def _step_has_top_level_pointer_check(step: dict) -> bool:
    """True wenn step.completion direkt pointer_check ohne compound-wrapper
    ist. Spec §2.2 erlaubt das schema-permissiv (auto-complete-on-pass), aber
    Convention prefer compound. Separater WARN-Pfad fuer Drift-Check."""
    comp = step.get("completion", {})
    if not isinstance(comp, dict):
        return False
    return comp.get("type") == "pointer_check"


def _ref_points_at(ref: str, skill_dir_name: str) -> bool:
    if not isinstance(ref, str):
        return False
    return f"/{skill_dir_name}/" in ref or ref.endswith(f"/{skill_dir_name}/SKILL.md")


def _step_skill_ref_matches(step: dict, skill_dir_name: str) -> bool:
    """True wenn step.skill_ref ODER ein Eintrag in step.alternative_skill_refs
    auf skill_dir_name zeigt. alternative_skill_refs deklariert die weiteren
    Skills, die ein Routing-/Dispatch-Step fahren kann (z.B. review board-dispatch
    routet spec_board / sectional_deep_review / architecture_coherence_review) —
    sie teilen das pointer_check-completion dieses Steps, also zaehlen sie als
    Tier-1-backed."""
    if _ref_points_at(step.get("skill_ref", ""), skill_dir_name):
        return True
    alts = step.get("alternative_skill_refs") or []
    if isinstance(alts, list):
        return any(_ref_points_at(a, skill_dir_name) for a in alts)
    return False


def _step_tier1_exempt(step: dict) -> bool:
    """True when the step declares `tier1_pointer_exempt: <reason>`: its
    artifact has no engine-resolvable path (e.g. a <date>-<topic> council
    output, a conditional spec patch), so a pointer_check would create a
    stale-pointer class. The reason must be a non-empty string; a bare
    `true` does not count."""
    reason = step.get("tier1_pointer_exempt")
    return isinstance(reason, str) and bool(reason.strip())


def check_tier1_drift(
    skills_roots: list[Path] | None = None,
    workflows_root: Path | None = None,
) -> tuple[int, list[str]]:
    """Tier-1-Drift-Check (Spec 299 §3.2).

    Pro Tier-1-Skill: mindestens 1 workflow.yaml-Step muss skill referenzieren
    UND completion.compound mit pointer_check enthalten. Fehlt → WARN.

    Returns (exit_code, warnings). exit_code 0 wenn keine Drift, 1 sonst.
    """
    skills_roots = skills_roots or [
        _FRAMEWORK_ROOT / "skills",
        _FRAMEWORK_ROOT / "framework" / "skills",
    ]
    workflows_root = workflows_root or (_FRAMEWORK_ROOT / "workflows" / "runbooks")

    tier1 = collect_tier1_skills(skills_roots)
    if not tier1:
        return 0, ["INFO: no tier-1 skills found"]

    steps = collect_workflow_steps(workflows_root)

    warnings: list[str] = []
    for skill_name in sorted(tier1):
        # Find any step that refs this skill AND has pointer_check
        protected = False
        any_ref = False
        # Track top-level pointer_check refs separately (soft-WARN)
        top_level_only_steps: list[str] = []
        for _wf_path, _wf_data, step in steps:
            if _step_skill_ref_matches(step, skill_name):
                any_ref = True
                if _step_has_pointer_check(step) or _step_tier1_exempt(step):
                    protected = True
                    break
                if _step_has_top_level_pointer_check(step):
                    top_level_only_steps.append(step.get("id", "<no-id>"))
        if not any_ref:
            warnings.append(
                f"WARN tier1-drift: skill {skill_name!r} verification_tier: 1 "
                f"aber kein workflow.yaml-Step referenziert es."
            )
        elif not protected:
            warnings.append(
                f"WARN tier1-drift: skill {skill_name!r} verification_tier: 1 "
                f"aber kein referenzierender workflow.yaml-Step hat "
                f"completion.compound mit pointer_check + manual (Spec §2.2 "
                f"Convention)."
            )
        elif top_level_only_steps:
            # protected=True but ALSO has top-level-only refs — soft-WARN.
            warnings.append(
                f"INFO tier1-drift soft: skill {skill_name!r} hat top-level "
                f"pointer_check (steps: {', '.join(top_level_only_steps)}) — "
                f"schema-permissiv, aber Spec §2.2 prefer compound[pointer_check, manual]."
            )

    if warnings:
        return 1, warnings
    return 0, ["OK: alle tier-1 skills durch pointer_check-Steps geschuetzt"]


def check_tier1_multi_workflow_drift(
    skills_roots: list[Path] | None = None,
    workflows_root: Path | None = None,
) -> tuple[int, list[str]]:
    """ADV-TC-018 multi-workflow drift: pro Tier-1-Skill alle Workflows pruefen
    die ihn referenzieren. Wenn IRGENDEIN referenzierender Workflow KEIN
    pointer_check hat → WARN (nicht nur 'min 1 Workflow OK')."""
    skills_roots = skills_roots or [
        _FRAMEWORK_ROOT / "skills",
        _FRAMEWORK_ROOT / "framework" / "skills",
    ]
    workflows_root = workflows_root or (_FRAMEWORK_ROOT / "workflows" / "runbooks")

    tier1 = collect_tier1_skills(skills_roots)
    steps = collect_workflow_steps(workflows_root)

    warnings: list[str] = []
    for skill_name in sorted(tier1):
        # Per-workflow-file: hat dieser Workflow den Skill referenziert? Wenn
        # ja, hat min. einer dieser Refs pointer_check (compound + manual,
        # strikter)?
        per_wf: dict[Path, dict[str, bool]] = {}
        for wf_path, _wf, step in steps:
            if _step_skill_ref_matches(step, skill_name):
                d = per_wf.setdefault(wf_path, {"any": False, "protected": False})
                d["any"] = True
                if _step_has_pointer_check(step) or _step_tier1_exempt(step):
                    d["protected"] = True
        for wf_path, d in per_wf.items():
            if d["any"] and not d["protected"]:
                warnings.append(
                    f"WARN tier1-drift (multi-workflow): skill {skill_name!r} "
                    f"in workflow {wf_path.parent.name!r} referenziert ohne "
                    f"compound[pointer_check, manual] (Spec §2.2 Convention)."
                )

    if warnings:
        return 1, warnings
    return 0, ["OK: kein multi-workflow tier1-drift"]


_VALID_CLASSES = {"STRUCTURAL", "GATE", "WORKFLOW", "DISCIPLINE"}


def check_enforcement_registry(
    registry_path: Path | None = None,
) -> tuple[int, list[str]]:
    """Check 11: validate framework/enforcement-registry.md integrity.

    Every row of the Live table must (a) carry exactly one valid class
    tag and (b) name an artifact pointer that resolves on disk. A stale
    pointer is the phantom-enforcement failure class the registry exists
    to prevent → ERROR.
    """
    registry_path = registry_path or (
        _FRAMEWORK_ROOT / "framework" / "enforcement-registry.md"
    )
    if not registry_path.is_file():
        return 1, [f"ERROR enforcement-registry: not found at {registry_path}"]

    text = registry_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    # Slice the Live-mechanisms section (## Live ... until next ## ).
    in_live = False
    table_rows: list[str] = []
    for ln in lines:
        if ln.startswith("## "):
            in_live = ln.startswith("## Live")
            continue
        if in_live and ln.lstrip().startswith("|"):
            table_rows.append(ln.strip())

    if not table_rows:
        return 1, ["ERROR enforcement-registry: no Live table found"]

    errors: list[str] = []
    checked = 0
    for row in table_rows:
        cells = [c.strip() for c in row.strip("|").split("|")]
        if len(cells) < 5:
            continue
        mechanism, cls_raw, _sev, artifact_raw = cells[0], cells[1], cells[2], cells[3]
        # Skip header + separator rows.
        if mechanism.lower() == "mechanism" or set(mechanism) <= {"-", ":", " "}:
            continue
        checked += 1

        cls = cls_raw.strip("`[] ")
        if cls not in _VALID_CLASSES:
            errors.append(
                f"ERROR enforcement-registry: row {mechanism!r} has invalid "
                f"class {cls_raw!r} (must be one of {sorted(_VALID_CLASSES)})"
            )

        # Extract the first backticked token as the artifact path; strip a
        # trailing '§...' section suffix.
        m = re.search(r"`([^`]+)`", artifact_raw)
        if not m:
            errors.append(
                f"ERROR enforcement-registry: row {mechanism!r} has no "
                f"backticked artifact pointer (got {artifact_raw!r})"
            )
            continue
        path_token = m.group(1).split("§", 1)[0].strip()
        if not (_FRAMEWORK_ROOT / path_token).exists():
            errors.append(
                f"ERROR enforcement-registry: row {mechanism!r} artifact "
                f"{path_token!r} does not resolve on disk"
            )

    if errors:
        return 1, errors
    return 0, [f"OK: enforcement-registry — {checked} live rows resolve + tagged"]


# ---------------------------------------------------------------------------
# Autonomy Consistency (framework/agent-autonomy.md SoT)
# ---------------------------------------------------------------------------

# SoT-Datei der Autonomy-Regeln. Mirror-Check, Existenz-Check und Referenz-
# Integritaet werden gegen dieses Dokument gefahren.
# Framework-intern → _FRAMEWORK_ROOT.
AUTONOMY_SOT_PATH = _FRAMEWORK_ROOT / "framework" / "agent-autonomy.md"

# Dateien, in denen der Verweis auf framework/agent-autonomy.md existieren
# MUSS (Check 3, Referenz-Integritaet). Relativ zu _FRAMEWORK_ROOT.
AUTONOMY_REFERENCE_FILES = [
    "framework/invariants.md",
    "agents/buddy/operational.md",
    "agents/buddy/delegation.md",
    "workflows/runbooks/solve/WORKFLOW.md",
]


def _extract_sections_containing(text: str, needle: str) -> dict[str, str]:
    """Extrahiere alle `###`-Sektionen, deren Inhalt `needle` enthaelt.

    Rueckgabe: dict mapping `title_key → section_text` (inkl. Header-Zeile bis
    zum naechsten gleich- oder hoeherrangigen Header). Der `title_key` ist der
    Header-Text ohne Prefix-`### ` und ohne fuehrende Sektions-Nummer
    (`5. `, `5.1 `, etc.) — das erlaubt robustes Matching zwischen zwei
    Dateien, auch wenn die Nummerierung auseinanderlaeuft.

    Hintergrund: Der Mirror-Check darf nicht mehr an die feste
    Header-Nummer `### 5. Code-Delegation` gebunden sein. Stattdessen werden
    alle Sektionen gespiegelt, die den SoT-Pfad `framework/agent-autonomy.md`
    erwaehnen.
    """
    import re
    lines = text.split("\n")
    # Indizes der `###`-Header (und Ende bei `##` oder `#`).
    header_indices: list[int] = []
    for i, line in enumerate(lines):
        if line.startswith("### "):
            header_indices.append(i)
        elif line.startswith(("## ", "# ")):
            header_indices.append(i)  # Sentinel als Grenze
    # Fuer jeden `###`-Header die Sektion bis zum naechsten Header extrahieren.
    num_prefix_re = re.compile(r"^\d+(?:\.\d+)*\.?\s+")
    result: dict[str, str] = {}
    for idx, start in enumerate(header_indices):
        if not lines[start].startswith("### "):
            continue
        # Ende = naechster Header-Index (egal welche Ebene)
        end = len(lines)
        if idx + 1 < len(header_indices):
            end = header_indices[idx + 1]
        section = "\n".join(lines[start:end])
        if needle not in section:
            continue
        # Title-Key normalisieren: `### 5. Code-Delegation / Autonomy` →
        # `code-delegation / autonomy`
        header_line = lines[start][4:].strip()  # strip "### "
        title_key = num_prefix_re.sub("", header_line).strip().lower()
        # Kollisionen: bei Duplicate-Headern vermeiden wir Overwrite indem
        # wir nur den ersten behalten — Duplicate-Warnung ist out-of-scope.
        if title_key not in result:
            result[title_key] = section
    return result


def validate_autonomy_consistency() -> list[ValidationIssue]:
    """Autonomy-Consistency-Checks.

    Prueffaelle:
      Check 1 — single home: framework/invariants.md carries the autonomy anchor,
                no adapter repeats it (ERROR otherwise)
      Check 2 — Existenz-Check framework/agent-autonomy.md (ERROR bei Fehlern)
      Check 3 — Referenz-Integritaet in Konsumenten-Dateien (ERROR pro fehlendem Verweis)
    """
    import re
    issues: list[ValidationIssue] = []

    # Check 1: single home of the autonomy anchor. The framework-wide
    # invariants live once, in framework/invariants.md; its `###` sections that
    # name the SoT path are the Tier-0 anchor. CLAUDE.md and AGENTS.md keep the
    # forge repository's own rules and carry no second copy of such a section.
    unit_path = _FRAMEWORK_ROOT / "framework" / "invariants.md"
    if not unit_path.exists():
        issues.append(ValidationIssue(
            "AUTONOMY_MIRROR", "ERROR",
            detail="framework/invariants.md missing — no Tier-0 autonomy anchor"))
    elif not _extract_sections_containing(
            unit_path.read_text(encoding="utf-8"), "framework/agent-autonomy.md"):
        issues.append(ValidationIssue(
            "AUTONOMY_MIRROR", "ERROR",
            detail=("framework/invariants.md: no '###' section names "
                    "'framework/agent-autonomy.md' — Tier-0 anchor missing")))
    for adapter in ("CLAUDE.md", "AGENTS.md"):
        adapter_path = _FRAMEWORK_ROOT / adapter
        if not adapter_path.exists():
            continue
        copies = _extract_sections_containing(
            adapter_path.read_text(encoding="utf-8"), "framework/agent-autonomy.md")
        for title_key in copies:
            issues.append(ValidationIssue(
                "AUTONOMY_MIRROR", "ERROR",
                detail=(f"{adapter}: section '{title_key}' repeats the autonomy "
                        "anchor that lives in framework/invariants.md — keep one home")))

    # Check 2: Existenz-Check framework/agent-autonomy.md
    autonomy_text = ""
    if not AUTONOMY_SOT_PATH.exists():
        issues.append(ValidationIssue(
            "AUTONOMY_EXISTS", "ERROR",
            detail=f"{AUTONOMY_SOT_PATH.relative_to(_FRAMEWORK_ROOT)} fehlt — "
                   "SoT fuer Permission/Gate/Routing nicht vorhanden"))
    else:
        autonomy_text = AUTONOMY_SOT_PATH.read_text(encoding="utf-8")
        # Header "# Agent Autonomy"
        if not re.search(r"^# Agent Autonomy\s*$", autonomy_text, re.MULTILINE):
            issues.append(ValidationIssue(
                "AUTONOMY_EXISTS", "ERROR",
                detail=f"{AUTONOMY_SOT_PATH.relative_to(_FRAMEWORK_ROOT)}: "
                       "Header '# Agent Autonomy' fehlt"))
        # Section "## Tabelle — Artefakt-Typ → Autonomy" (DE) or
        # "## Table — artifact type -> autonomy" (EN).
        # Match either German or English header form.
        table_header_found = False
        for line in autonomy_text.split("\n"):
            if not line.startswith("## "):
                continue
            line_lower = line.lower()
            de_match = ("tabelle" in line_lower and "artefakt-typ" in line_lower)
            en_match = ("table" in line_lower and "artifact" in line_lower
                        and "type" in line_lower)
            if de_match or en_match:
                table_header_found = True
                break
        if not table_header_found:
            issues.append(ValidationIssue(
                "AUTONOMY_EXISTS", "ERROR",
                detail=f"{AUTONOMY_SOT_PATH.relative_to(_FRAMEWORK_ROOT)}: "
                       "section header with 'Tabelle'+'Artefakt-Typ' (DE) or "
                       "'Table'+'artifact'+'type' (EN) missing"))

    # Check 3: Referenz-Integritaet in Konsumenten-Dateien
    for rel_path in AUTONOMY_REFERENCE_FILES:
        file_path = _FRAMEWORK_ROOT / rel_path
        if not file_path.exists():
            issues.append(ValidationIssue(
                "AUTONOMY_REF", "ERROR",
                detail=f"{rel_path}: Datei fehlt, Referenz-Check nicht moeglich"))
            continue
        content = file_path.read_text(encoding="utf-8")
        # Als Pfad-String oder Markdown-Link. Suche nach dem Pfad-Fragment.
        if "framework/agent-autonomy.md" not in content:
            issues.append(ValidationIssue(
                "AUTONOMY_REF", "ERROR",
                detail=f"{rel_path}: kein Verweis auf "
                       "'framework/agent-autonomy.md' gefunden — Konsument "
                       "muss auf SoT verweisen"))

    return issues


# ---------------------------------------------------------------------------
# Instruction-unit size guard
# ---------------------------------------------------------------------------

# Strictest host budget: Claude Code restores a file after compaction only up to 5,000 tokens
# (about 13,900 bytes at the measured ratio); 12,000 leaves headroom, far below Codex's 10,000-token tool output.
INSTRUCTION_UNIT_BUDGET = 12_000

# Codex cuts tool output at 10,000 tokens: 28,000 bytes at the conservative 2.8 B/token; the largest lookup measured
# 6,503 o200k_base tokens (about 7,350 Codex tokens).
LOOKUP_READ_CEILING = 28_000

# Framework-relative globs whose files are read as instruction text at a step.
# OWNER_MARKER_ROOTS (section Owner markers) is a second root list, the instruction roots as globs.
# Not enumerated: top-level agents/*.md (sub-agent personas, injected by the host as a system prompt) and every
# workflow.yaml (engine data; the workflow engine prints one step's instruction).
INSTRUCTION_UNIT_GLOBS = (
    "agents/buddy/*.md",
    "agents/_protocols/*.md",
    "framework/**/*.md",
    "skills/**/*.md",
    "workflows/runbooks/**/*.md",
    "workflows/templates/*.yaml",
    "orchestrators/*/rules/*.md",
)
INSTRUCTION_UNIT_FILES = ("CLAUDE.md", "AGENTS.md")

# Lookup references: read for one entry at the step, so the binding limit is whole arrival at that read.
LOOKUP_REFERENCES: tuple[tuple[str, str], ...] = (
    ("framework/adopted-methods.md", "one adopted method's row"),
    ("framework/adopted-methods-superpowers.md", "one adopted method's row"),
    ("framework/enforcement-registry.md", "one rule's row"),
    ("skills/code_review_board/REFERENCE.md", "one row or schema per question"),
    ("skills/consistency_check/REFERENCE-drift.md", "one check's detail at that check"),
    ("skills/consistency_check/REFERENCE.md", "one check's detail at that check"),
    ("skills/navigation.md", "route index"),
    ("skills/testing/eval_patterns/fastapi.md", "one stack's patterns"),
    ("skills/testing/eval_patterns/postgres.md", "one stack's patterns"),
    ("workflows/templates/spec-board-convergence.yaml", "board mechanics by key"),
    ("workflows/templates/spec-board.yaml", "board mechanics by key"),
)


def required_units() -> list[str]:
    """Files that must exist: the boot entry list and the forge soul."""
    units = {unit.path for unit in ENTRY_UNITS}
    units.add("agents/buddy/soul.md")
    return sorted(units)


def instruction_units(root: Path | None = None) -> list[str]:
    """Framework-relative paths of every enumerated file that is not a listed lookup, sorted."""
    root = root or _FRAMEWORK_ROOT
    lookups = {rel for rel, _ in LOOKUP_REFERENCES}
    found = {
        path.relative_to(root).as_posix()
        for pattern in INSTRUCTION_UNIT_GLOBS
        for path in root.glob(pattern)
        if path.is_file()
    }
    found.update(rel for rel in INSTRUCTION_UNIT_FILES if (root / rel).is_file())
    return sorted(found - lookups)


def standing_block_violations(root: Path, shown: str = STANDING_BLOCK_FILE) -> list[str]:
    """The refusal of user_scope.standing_block(root) as one violation line, else none. `shown` names the file in
    the line in place of its path under `root` (a staged copy lives in a temporary directory)."""
    _, reason = standing_block(root)
    if reason is None:
        return []
    reason = reason.replace(str(Path(root) / STANDING_BLOCK_FILE), shown)
    return [f"{STANDING_BLOCK_FILE}: standing block not delivered: {reason}"]


def check_instruction_units(root: Path | None = None) -> tuple[int, list[str]]:
    """Every enumerated unit is at most INSTRUCTION_UNIT_BUDGET bytes, every listed lookup exists and is at most
    LOOKUP_READ_CEILING bytes, every required unit exists, and the standing block is one the boot handler delivers."""
    root = root or _FRAMEWORK_ROOT
    units = instruction_units(root)
    errors = [f"{rel}: missing" for rel in required_units() if not (root / rel).is_file()]
    for rel in units:
        size = (root / rel).stat().st_size
        if size > INSTRUCTION_UNIT_BUDGET:
            errors.append(f"{rel}: {size} bytes > {INSTRUCTION_UNIT_BUDGET} (unit)")
    for rel, _ in LOOKUP_REFERENCES:
        path = root / rel
        if not path.is_file():
            errors.append(f"{rel}: missing")
            continue
        size = path.stat().st_size
        if size > LOOKUP_READ_CEILING:
            errors.append(f"{rel}: {size} bytes > {LOOKUP_READ_CEILING} (lookup)")
    errors.extend(standing_block_violations(root))
    if errors:
        return 1, errors
    return 0, [
        f"OK: instruction-units — {len(units)} units within {INSTRUCTION_UNIT_BUDGET} bytes, "
        f"{len(LOOKUP_REFERENCES)} lookups within {LOOKUP_READ_CEILING} bytes"
    ]


def _glob_regex(pattern: str) -> re.Pattern[str]:
    """A repository-relative path regex for one INSTRUCTION_UNIT_GLOBS pattern, as Path.glob matches it."""
    parts = re.split(r"(\*\*/|\*)", pattern)
    body = "".join("(?:[^/]+/)*" if p == "**/" else "[^/]*" if p == "*" else re.escape(p) for p in parts)
    return re.compile(f"^{body}$")


_UNIT_GLOB_RES = tuple(_glob_regex(pattern) for pattern in INSTRUCTION_UNIT_GLOBS)


def _enumerated(rel: str) -> bool:
    """A repository-relative path that the size guard measures: a listed lookup or an enumerated unit."""
    return (rel in {r for r, _ in LOOKUP_REFERENCES} or rel in INSTRUCTION_UNIT_FILES
            or any(regex.match(rel) for regex in _UNIT_GLOB_RES))


def unit_size_violations(paths, size_of) -> list[str]:
    """Violations among repository-relative `paths`: a listed lookup over LOOKUP_READ_CEILING, any other enumerated
    unit over INSTRUCTION_UNIT_BUDGET. `size_of(rel)` gives a path's size in bytes; other paths are not measured."""
    lookups = {rel for rel, _ in LOOKUP_REFERENCES}
    errors = []
    for rel in paths:
        if rel in lookups:
            limit, kind = LOOKUP_READ_CEILING, "lookup"
        elif _enumerated(rel):
            limit, kind = INSTRUCTION_UNIT_BUDGET, "unit"
        else:
            continue
        size = size_of(rel)
        if size > limit:
            errors.append(f"{rel}: {size} bytes > {limit} ({kind})")
    return errors


def check_staged_instruction_units() -> tuple[int, list[str]]:
    """The staged blob of every staged added, modified or type-changed enumerated unit is within its limit and no
    such unit is a symlink; a staged framework/standing-block.md (deleted included) yields a block that
    user_scope.standing_block delivers. Run from the repository's top level; the pre-commit hook's
    INSTRUCTION-UNIT-SIZE check."""
    def git(*args: str) -> bytes:
        return subprocess.run(["git", "--no-replace-objects", *args], capture_output=True, check=True).stdout

    # --raw -z: ":<old mode> <new mode> <old sha> <new sha> <status>\0<path>\0" per entry.
    raw = git("diff", "--cached", "--raw", "--no-renames", "--diff-filter=AMT", "-z")
    fields = raw.decode("utf-8", "surrogateescape").split("\0")
    entries = [(fields[i].split()[1], fields[i + 1]) for i in range(0, len(fields) - 1, 2) if fields[i]]
    paths = [rel for _, rel in entries]
    errors = [f"{rel}: an instruction unit is a symlink" for mode, rel in entries
              if mode == "120000" and _enumerated(rel)]
    links = {rel for mode, rel in entries if mode == "120000"}
    errors += unit_size_violations([rel for rel in paths if rel not in links],
                                   lambda rel: int(git("cat-file", "-s", f":{rel}")))
    if git("diff", "--cached", "--name-only", "--no-renames", "-z", "--", STANDING_BLOCK_FILE):
        with tempfile.TemporaryDirectory() as tmp:
            staged = Path(tmp) / STANDING_BLOCK_FILE
            staged.parent.mkdir(parents=True)
            listed = git("ls-files", "-s", "-z", "--", STANDING_BLOCK_FILE).decode("utf-8", "surrogateescape")
            if listed.startswith("100"):  # a regular file in the index; deleted or a symlink: nothing written
                staged.write_bytes(git("cat-file", "blob", f":{STANDING_BLOCK_FILE}"))
            errors += standing_block_violations(Path(tmp), f":{STANDING_BLOCK_FILE} (staged)")
    if errors:
        return 1, errors
    return 0, [f"OK: instruction-units --staged — {len(paths)} staged paths, none over its limit"]


# ---------------------------------------------------------------------------
# Brief acceptance copy (contract: skills/_protocols/approved-acceptance.md §The check)
# ---------------------------------------------------------------------------

BRIEF_ACCEPTANCE_TITLE = "Approved acceptance (read-only)"
BRIEF_ACCEPTANCE_KEYS = ("task", "acceptance_criteria", "out_of_scope", "approved_by")
_FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+(.+?)\s*#*\s*$")


class _BriefAcceptanceError(Exception):
    """One reason the brief's copy cannot be established as an exact match."""


class _UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader that rejects a mapping key given twice or a key that cannot be a mapping key."""

    def construct_mapping(self, node, deep=False):
        self.flatten_mapping(node)
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            try:
                hash(key)
            except TypeError:
                raise _BriefAcceptanceError(
                    f"unhashable YAML mapping key {key!r} (line {key_node.start_mark.line + 1})"
                ) from None
            if key in result:
                raise _BriefAcceptanceError(f"duplicate YAML key {key!r} (line {key_node.start_mark.line + 1})")
            result[key] = self.construct_object(value_node, deep=deep)
        return result


def _load_unique_yaml(text: str, where: str):
    try:
        return yaml.load(text, Loader=_UniqueKeyLoader)  # noqa: S506 - SafeLoader subclass
    except _BriefAcceptanceError as exc:
        raise _BriefAcceptanceError(f"{where}: {exc}") from None
    except yaml.YAMLError as exc:
        detail = " ".join(str(exc).split())
        raise _BriefAcceptanceError(f"{where}: invalid YAML ({detail})") from None
    except RecursionError:
        raise _BriefAcceptanceError(f"{where}: YAML nested too deeply to parse") from None


def _fence_closes(line: str, fence: tuple[str, int]) -> bool:
    return re.fullmatch(rf" {{0,3}}{re.escape(fence[0])}{{{fence[1]},}}\s*", line) is not None


def _acceptance_section(lines: list[str]) -> list[tuple[int, str]]:
    """Body lines (1-based number, text) of the one level-2 acceptance section, headings inside fences ignored."""
    sections: list[list[tuple[int, str]]] = []
    current: list[tuple[int, str]] | None = None
    fence: tuple[str, int] | None = None
    fence_line = 0
    for number, line in enumerate(lines, start=1):
        if fence:
            if current is not None:
                current.append((number, line))
            if _fence_closes(line, fence):
                fence = None
            continue
        marker = _FENCE_OPEN_RE.match(line)
        if marker:
            fence = (marker[1][0], len(marker[1]))
            fence_line = number
        else:
            heading = _HEADING_RE.match(line)
            if heading and len(heading[1]) <= 2:
                current = None
                if len(heading[1]) == 2 and heading[2].removeprefix("§").strip() == BRIEF_ACCEPTANCE_TITLE:
                    current = []
                    sections.append(current)
                continue
        if current is not None:
            current.append((number, line))
    if fence:
        raise _BriefAcceptanceError(f"unterminated code fence opened at line {fence_line}")
    if not sections:
        raise _BriefAcceptanceError(f"missing block: no '## {BRIEF_ACCEPTANCE_TITLE}' section")
    if len(sections) > 1:
        raise _BriefAcceptanceError(f"{len(sections)} '## {BRIEF_ACCEPTANCE_TITLE}' sections; exactly one allowed")
    return sections[0]


def _acceptance_yaml(body: list[tuple[int, str]]) -> str:
    """Text of the one yaml/yml fenced block directly in the section body."""
    payloads: list[list[str]] = []
    block: list[str] | None = None
    fence: tuple[str, int] | None = None
    for _number, line in body:
        if fence:
            if _fence_closes(line, fence):
                if block is not None:
                    payloads.append(block)
                fence, block = None, None
            elif block is not None:
                block.append(line)
            continue
        marker = _FENCE_OPEN_RE.match(line)
        if marker:
            fence = (marker[1][0], len(marker[1]))
            block = [] if marker[2].strip().lower() in {"yaml", "yml"} else None
    if len(payloads) != 1:
        raise _BriefAcceptanceError(
            f"the '{BRIEF_ACCEPTANCE_TITLE}' section needs exactly one ```yaml block, found {len(payloads)}"
        )
    return "\n".join(payloads[0])


def _string_list(value, where: str) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise _BriefAcceptanceError(f"{where} must be a list of strings")
    return value


def _task_id(value, where: str) -> int:
    if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
        return value
    if isinstance(value, str) and value.isascii() and value.isdigit():
        return int(value)
    raise _BriefAcceptanceError(f"{where} must be a task number (got {value!r})")


def _read_block(brief: Path) -> dict:
    try:
        text = brief.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise _BriefAcceptanceError(f"cannot read brief {brief}: {exc}") from None
    payload = _load_unique_yaml(_acceptance_yaml(_acceptance_section(text.splitlines())), "block")
    if not isinstance(payload, dict):
        raise _BriefAcceptanceError("block: the YAML must be a mapping")
    keys = set(payload)
    if keys != set(BRIEF_ACCEPTANCE_KEYS):
        missing = sorted(set(BRIEF_ACCEPTANCE_KEYS) - keys)
        unknown = sorted(str(k) for k in keys - set(BRIEF_ACCEPTANCE_KEYS))
        raise _BriefAcceptanceError(
            f"block: keys must be exactly {', '.join(BRIEF_ACCEPTANCE_KEYS)} "
            f"(missing: {missing or 'none'}; unknown: {unknown or 'none'})"
        )
    approved_by = payload["approved_by"]
    if not isinstance(approved_by, str) or not approved_by.strip():
        raise _BriefAcceptanceError("block: approved_by must be a nonblank string")
    return {
        "text": text,
        "task": _task_id(payload["task"], "block: task"),
        "acceptance_criteria": _string_list(payload["acceptance_criteria"], "block: acceptance_criteria"),
        "out_of_scope": _string_list(payload["out_of_scope"], "block: out_of_scope"),
    }


def _find_task_file(task: int, project_root: Path) -> Path:
    tasks = project_root / "docs" / "tasks"
    names = dict.fromkeys((f"{task}.yaml", f"{task:03d}.yaml"))
    for directory in (tasks, tasks / "archive"):
        for name in names:
            candidate = directory / name
            if candidate.is_file():
                return candidate
    raise _BriefAcceptanceError(f"task file not found for task {task} under {tasks} (archive included)")


def _list_differences(name: str, task_items: list[str], brief_items: list[str], task_label: str) -> list[str]:
    out: list[str] = []
    if len(task_items) != len(brief_items):
        out.append(f"{name}: {task_label} has {len(task_items)} items, the brief has {len(brief_items)}")
    for index in range(max(len(task_items), len(brief_items))):
        in_task = task_items[index] if index < len(task_items) else None
        in_brief = brief_items[index] if index < len(brief_items) else None
        if in_task == in_brief:
            continue
        if in_brief is None:
            out.append(f"{name}[{index}] missing from the brief; {task_label}: {in_task!r}")
        elif in_task is None:
            out.append(f"{name}[{index}] extra in the brief: {in_brief!r}; {task_label} has no item {index}")
        else:
            out.append(f"{name}[{index}] differs; {task_label}: {in_task!r}; brief: {in_brief!r}")
    return out


# The Serves line: the line a brief names what it serves with (skills/_protocols/approved-acceptance.md
# §The block). Read forms of an acceptance reference: `AC-<n>`, several of them, and a range `AC-<a> to AC-<b>`
# (also `through`, an en or em dash, `-` or `..` between the two). Any other token that starts like one (`AC-1ff`,
# `AC1`, `AC-1 to 4`) is refused as unreadable, never passed silently.
_SERVES_RE = re.compile(r"^ {0,3}Serves:(.*)$")
_AC_RANGE_RE = re.compile(r"(?<![\w-])AC-(\d+)\s*(?:to|through|–|—|-|\.\.)\s*AC-(\d+)(?![\w-])")
_AC_DANGLING_RE = re.compile(r"(?<![\w-])AC-(\d+)\s*(?:to|through|–|—|\.\.)\s*(\d+)(?![\w-])")
_AC_ONE_RE = re.compile(r"(?<![\w-])AC-(\d+)(?![\w-])")
_AC_LOOSE_RE = re.compile(r"(?<![\w-])AC-?\d\S*|(?<![\w-])AC-\S*")
_AC_LEAD_RE = re.compile(r"\s*AC-(\d+)(?![\w-])")
_NO_SPEC_RE = re.compile(r"\bno spec governs\b", re.IGNORECASE)
_SERVES_PLACEHOLDER_RE = re.compile(r"<[^<>]*>")
_SERVES_TOKEN_RE = re.compile(r"[^\s,;()\[\]`'\"]+")


def _serves_lines(text: str) -> list[tuple[int, str]]:
    """(1-based line number, value) of every `Serves:` line outside code fences."""
    out = []
    fence: tuple[str, int] | None = None
    for number, line in enumerate(text.splitlines(), start=1):
        if fence:
            if _fence_closes(line, fence):
                fence = None
            continue
        marker = _FENCE_OPEN_RE.match(line)
        if marker:
            fence = (marker[1][0], len(marker[1]))
            continue
        match = _SERVES_RE.match(line)
        if match:
            out.append((number, match[1].strip()))
    return out


def _serves_criteria(value: str) -> tuple[list[int], list[str]]:
    """(criterion numbers the value names, tokens it names in a form this check cannot read)."""
    numbers: list[int] = []
    unreadable: list[str] = []
    taken: list[tuple[int, int]] = []

    def free(match) -> bool:
        return not any(start < match.end() and match.start() < end for start, end in taken)

    for match in _AC_RANGE_RE.finditer(value):
        low, high = int(match[1]), int(match[2])
        taken.append(match.span())
        if low <= high:
            numbers.extend(range(low, high + 1))
        else:
            unreadable.append(f"{match[0]!r} (a range runs from the lower to the higher number)")
    for match in _AC_DANGLING_RE.finditer(value):
        if free(match):
            taken.append(match.span())
            unreadable.append(f"{match[0]!r} (write a range as 'AC-{match[1]} to AC-{match[2]}')")
    for match in _AC_ONE_RE.finditer(value):
        if free(match):
            taken.append(match.span())
            numbers.append(int(match[1]))
    for match in _AC_LOOSE_RE.finditer(value):
        if free(match):
            unreadable.append(f"{match[0]!r} (write a criterion as 'AC-<n>', several as a list or 'AC-<a> to AC-<b>')")
    return numbers, unreadable


def _task_criterion_numbers(criteria: list[str]) -> tuple[list[int], str]:
    """The criterion numbers a task has: the leading `AC-<n>` of its items, or their positions when none carries one."""
    lead = [int(m[1]) for m in (_AC_LEAD_RE.match(item) for item in criteria) if m]
    if lead:
        return lead, "the leading AC-<n> of its acceptance_criteria"
    return list(range(1, len(criteria) + 1)), "the positions of its acceptance_criteria (no item starts with AC-<n>)"


def _spec_rules(spec_key: str, project_root: Path) -> tuple[str, dict | None, re.Pattern | None]:
    """(spec path, its rules by ID or None when it marks none, the rule-ID pattern). Reads the markers through
    scripts/spec_coverage.py, the one reader of them; imported here because it imports plan_engine."""
    try:
        import spec_coverage as sc  # noqa: PLC0415
    except (ImportError, SystemExit) as exc:
        raise _BriefAcceptanceError(f"cannot load scripts/spec_coverage.py to read the spec's rules: {exc}") from None
    snap = sc.WorktreeSnapshot(project_root)
    path = sc.SPECS_DIR + spec_key
    try:
        cfg = sc.load_config(snap)
    except (sc.UsageError, OSError) as exc:
        raise _BriefAcceptanceError(f"cannot read {sc.CONFIG_PATH}: {exc}") from None
    name = sc.spec_name(path, cfg)
    if name is None:
        return path, None, None
    try:
        raw = snap.read(path)
        if raw is None:
            raise _BriefAcceptanceError(f"the task's spec_ref names {path}, which is not a file")
        parsed = sc.parse_spec(name, raw.decode("utf-8"), cfg["id_re"])
    except (OSError, UnicodeDecodeError) as exc:
        raise _BriefAcceptanceError(f"cannot read spec {path}: {exc}") from None
    return path, (parsed.rules if parsed.marked else None), cfg["id_re"]


def _check_serves(block: dict, brief: Path, task_data: dict, task_label: str, task_criteria: list[str],
                  project_root: Path) -> tuple[list[str], list[str]]:
    """(refusals, notes) for the brief's Serves line against the task file and the task's spec."""
    lines = _serves_lines(block["text"])
    if not lines:
        return [f"{brief}: no 'Serves:' line outside code blocks; the brief names what it serves in one line "
                "'Serves: <spec rule> and <acceptance line>' or 'Serves: no spec governs <component>'"], []
    if len(lines) > 1:
        where = ", ".join(str(number) for number, _value in lines)
        return [f"{brief}: 'Serves:' given {len(lines)} times (lines {where}); exactly one allowed"], []
    number, value = lines[0]
    at = f"{brief}:{number}"
    errors: list[str] = []
    notes: list[str] = []
    placeholder = _SERVES_PLACEHOLDER_RE.search(value)
    if not value or placeholder:
        what = "is empty" if not value else f"holds the template placeholder {placeholder[0]!r}"
        return [f"{at}: the Serves line {what}; name the spec rule and acceptance line, or 'no spec governs "
                "<component>'"], []

    named, unreadable = _serves_criteria(value)
    errors += [f"{at}: the Serves line names {token}, a form this check cannot read" for token in unreadable]
    have, source = _task_criterion_numbers(task_criteria)
    missing = sorted(set(named) - set(have))
    if missing:
        errors.append(f"{at}: the Serves line names {', '.join(f'AC-{n}' for n in missing)}; {task_label} has "
                      f"{', '.join(f'AC-{n}' for n in have) or 'no criteria'} ({source})")
    elif not named and not unreadable:
        notes.append(f"{at}: the Serves line names no acceptance line (AC-<n>); none compared")

    spec_ref = spec_ref_text(task_data.get("spec_ref"))
    no_spec = _NO_SPEC_RE.search(value) is not None
    if spec_ref is None:
        if not no_spec:
            notes.append(f"{at}: {task_label} has no spec_ref; the spec rule the line names was not verified")
        return errors, notes
    if no_spec:
        errors.append(f"{at}: the Serves line says 'no spec governs'; {task_label} has spec_ref {spec_ref!r}")
        return errors, notes
    spec_key = spec_path_key(spec_ref)
    if spec_key is None:
        notes.append(f"{at}: {task_label} spec_ref {spec_ref!r} names no spec file; the spec rule was not verified")
        return errors, notes
    spec_path, rules, id_re = _spec_rules(spec_key, project_root)
    if rules is None:
        notes.append(f"{at}: {spec_path} does not mark its rules (or is not a spec scripts/spec_coverage.py reads); "
                     "the spec or section the line names was not verified")
        return errors, notes
    # Tokens of the line that the project's id_pattern matches whole (spec_coverage applies it with fullmatch);
    # a criterion reference is never a rule ID.
    tokens = (t.rstrip(".:!?") for t in _SERVES_TOKEN_RE.findall(value))
    ids = [t for t in tokens if t and id_re.fullmatch(t) and not _AC_ONE_RE.fullmatch(t)]
    if not ids:
        errors.append(f"{at}: {spec_path} marks its rules ({', '.join(rules)}); the Serves line names none of "
                      "them by ID")
    unknown = [rid for rid in dict.fromkeys(ids) if rid not in rules]
    if unknown:
        errors.append(f"{at}: the Serves line names {', '.join(unknown)}; {spec_path} has the rules "
                      f"{', '.join(rules) or 'none'} (read through scripts/spec_coverage.py)")
    return errors, notes


def check_brief_acceptance(brief: Path, project_root: Path | None = None) -> tuple[int, list[str]]:
    """The brief's `## Approved acceptance (read-only)` block equals the task file's acceptance_criteria and
    out_of_scope item by item, and its one `Serves:` line names criteria the task has and, for a task whose spec marks
    its rules, rule IDs that spec has (_check_serves). The task file is read, never written. Fails closed on any input
    it cannot read."""
    project_root = Path.cwd() if project_root is None else project_root
    brief = Path(brief)
    prefix = "ERROR brief-acceptance:"
    try:
        block = _read_block(brief)
        task_file = _find_task_file(block["task"], project_root)
        try:
            task_text = task_file.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise _BriefAcceptanceError(f"cannot read task file {task_file}: {exc}") from None
        task_label = (Path("docs/tasks") / task_file.relative_to(project_root / "docs" / "tasks")).as_posix()
        task_data = _load_unique_yaml(task_text, task_label)
        if not isinstance(task_data, dict):
            raise _BriefAcceptanceError(f"{task_label}: not a mapping")
        if "id" not in task_data or _task_id(task_data["id"], f"{task_label}: id") != block["task"]:
            raise _BriefAcceptanceError(
                f"{task_label}: id {task_data.get('id')!r} does not match the block's task {block['task']}"
            )
        task_criteria = _string_list(task_data.get("acceptance_criteria"), f"{task_label}: acceptance_criteria")
        exclusions = task_data.get("out_of_scope")
        task_exclusions = [] if exclusions is None else _string_list(exclusions, f"{task_label}: out_of_scope")
        serves_errors, serves_notes = _check_serves(block, brief, task_data, task_label, task_criteria,
                                                    project_root)
    except _BriefAcceptanceError as exc:
        return 1, [f"{prefix} {brief}: {exc}"]

    errors = _list_differences("acceptance_criteria", task_criteria, block["acceptance_criteria"], task_label)
    errors += _list_differences("out_of_scope", task_exclusions, block["out_of_scope"], task_label)
    out: list[str] = []
    if errors:
        out = [f"{prefix} {brief}: the block differs from {task_label}"] + [f"{prefix} {e}" for e in errors]
    out += [f"{prefix} {e}" for e in serves_errors]
    if out:
        return 1, out
    return 0, [
        f"OK: brief-acceptance — {brief} matches {task_label} "
        f"({len(task_criteria)} criteria, {len(task_exclusions)} exclusions)"
    ] + [f"NOTE brief-acceptance: {n}" for n in serves_notes]


# ---------------------------------------------------------------------------
# Architecture spine form (contract: skills/_protocols/architecture-spine.md §Format)
# ---------------------------------------------------------------------------

SPINE_ALTITUDES = ("initiative", "feature", "unit")
SPINE_REQUIRED_FIELDS = ("Binds", "Prevents", "Rule", "Settled")
SPINE_DEFERRED_REASONS = ("one unit", "readable", "no trade-off", "can wait")
_SPINE_AD_RE = re.compile(r"AD-(\d+)\b")
_SPINE_FIELD_RE = re.compile(r"^\s*-\s+\*\*([A-Za-z]+):\*\*\s*(.*)$")
_SPINE_DEFERRED_RE = re.compile(
    r"^-\s+\S.*?\s+—\s+(" + "|".join(re.escape(r) for r in SPINE_DEFERRED_REASONS) + r"):\s*\S"
)
_SPINE_INHERITED_RE = re.compile(r"^AD-(\d+)\s+\(([^()]+)\)$")
_SPINE_PLACEHOLDER_RE = re.compile(r"(?<![\w-])(?:TBD|TODO|FIXME)(?![\w-])|(?<!\w)<[a-z][^<>]*>")


def _spine_lines(text: str) -> list[tuple[int, str]]:
    """(1-based number, text) of every line outside code fences; an unterminated fence is an error."""
    out: list[tuple[int, str]] = []
    fence: tuple[str, int] | None = None
    fence_line = 0
    for number, line in enumerate(text.splitlines(), start=1):
        if fence:
            if _fence_closes(line, fence):
                fence = None
            continue
        marker = _FENCE_OPEN_RE.match(line)
        if marker:
            fence = (marker[1][0], len(marker[1]))
            fence_line = number
            continue
        out.append((number, line))
    if fence:
        raise _BriefAcceptanceError(f"unterminated code fence opened at line {fence_line}")
    return out


def _spine_sections(lines: list[tuple[int, str]]) -> tuple[list[tuple[int, str]], dict, list[str]]:
    """The lines before the first level-2 heading, the body of each level-2 section, and errors."""
    head: list[tuple[int, str]] = []
    sections: dict[str, list[tuple[int, str]]] = {}
    errors: list[str] = []
    current = head
    for number, line in lines:
        heading = _HEADING_RE.match(line)
        if heading and len(heading[1]) == 2:
            name = heading[2].strip()
            if name in sections:
                errors.append(f"line {number}: second '## {name}' section")
            current = sections.setdefault(name, [])
            continue
        current.append((number, line))
    return head, sections, errors


def _spine_ad_ids(path: Path) -> set[int]:
    """AD numbers declared as level-3 headings in another spine (fails closed when unreadable)."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise _BriefAcceptanceError(f"cannot read parent spine {path}: {exc}") from None
    _head, sections, _errors = _spine_sections(_spine_lines(text))
    ids = set()
    for _number, line in sections.get("Decisions", []):
        heading = _HEADING_RE.match(line)
        if heading and len(heading[1]) == 3:
            match = _SPINE_AD_RE.match(heading[2])
            if match:
                ids.add(int(match[1]))
    return ids


def _spine_decisions(body: list[tuple[int, str]]) -> tuple[int, list[str]]:
    errors: list[str] = []
    blocks: list[tuple[int, int, dict[str, str]]] = []
    for number, line in body:
        heading = _HEADING_RE.match(line)
        if heading:
            match = _SPINE_AD_RE.match(heading[2]) if len(heading[1]) == 3 else None
            if not match:
                errors.append(f"line {number}: '{line.strip()}' is not an '### AD-<n> — <decision>' heading")
                continue
            blocks.append((number, int(match[1]), {}))
            continue
        field = _SPINE_FIELD_RE.match(line)
        if field and blocks:
            fields = blocks[-1][2]
            if field[1] in fields:
                errors.append(f"line {number}: AD-{blocks[-1][1]} gives {field[1]} twice")
            fields[field[1]] = field[2].strip()
        elif line.strip() and not blocks:
            errors.append(f"line {number}: text in '## Decisions' before the first AD heading")
    previous = 0
    for number, ad, fields in blocks:
        if ad <= previous:
            errors.append(f"line {number}: AD-{ad} does not ascend (follows AD-{previous}); IDs are never reused")
        previous = max(previous, ad)
        for name in SPINE_REQUIRED_FIELDS:
            if not fields.get(name):
                errors.append(f"line {number}: AD-{ad} has no nonblank {name}")
        settled = fields.get("Settled", "")
        if settled and not re.match(r"proposed\b|(asked|adopted):\s*\S", settled):
            errors.append(f"line {number}: AD-{ad} Settled must be 'proposed', 'asked: …' or 'adopted: …'")
    return len(blocks), errors


def _spine_deferred(body: list[tuple[int, str]]) -> tuple[int, list[str]]:
    items: list[tuple[int, str]] = []
    for number, line in body:
        if items and line[:1].isspace() and line.strip():
            items[-1] = (items[-1][0], f"{items[-1][1]} {line.strip()}")
        elif line.strip():
            items.append((number, line.strip()))
    if not items:
        return 0, ["'## Deferred' has no entry; with nothing left write '- none'"]
    if [text for _n, text in items] == ["- none"]:
        return 0, []
    errors = []
    for number, text in items:
        if not _SPINE_DEFERRED_RE.match(text):
            errors.append(
                f"line {number}: Deferred entry needs '- <candidate> — <reason>: <detail>' with a reason of "
                f"{', '.join(SPINE_DEFERRED_REASONS)}: {text!r}"
            )
    return len(items), errors


def _spine_inherited(body: list[tuple[int, str]], project_root: Path, parent: str) -> tuple[int, list[str]]:
    errors: list[str] = []
    rows = 0
    ids: set[int] | None = None
    if [line.strip() for _n, line in body if line.strip()] == ["- none"]:
        return 0, []
    for number, line in body:
        text = line.strip()
        if not text:
            continue
        if not text.startswith("|"):
            errors.append(f"line {number}: '## Inherited' holds only its table")
            continue
        cells = [c.strip() for c in text.strip("|").split("|")]
        if set(text) <= set("|-: ") or cells[0] == "Parent decision":
            continue
        rows += 1
        match = _SPINE_INHERITED_RE.match(cells[0].strip("`"))
        if not match or len(cells) < 2 or not cells[1]:
            errors.append(f"line {number}: inherited row needs 'AD-<n> (<parent spine path>) | <binds here>'")
            continue
        if match[2].strip("`") != parent:
            errors.append(f"line {number}: inherited row cites {match[2]}, not the Parent {parent}")
            continue
        if ids is None:
            try:
                ids = _spine_ad_ids(project_root / parent)
            except _BriefAcceptanceError as exc:
                errors.append(f"line {number}: {exc}")
                ids = set()
                continue
        if int(match[1]) not in ids:
            errors.append(f"line {number}: AD-{match[1]} is not a decision of {match[2]}")
    if not rows:
        errors.append("'## Inherited' has no row; write '- none' when no parent decision binds here")
    return rows, errors


def check_spine(spine: Path, project_root: Path | None = None) -> tuple[int, list[str]]:
    """An architecture spine has the form of skills/_protocols/architecture-spine.md §Format: header lines, the
    sections, ascending AD IDs with their fields, Deferred reasons, inherited IDs that exist in the parent, no
    placeholders. Form only; the substance is the architect lenses'. Fails closed on any input it cannot read."""
    project_root = Path.cwd() if project_root is None else project_root
    spine = Path(spine)
    prefix = "ERROR spine:"
    try:
        try:
            text = spine.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise _BriefAcceptanceError(f"cannot read spine: {exc}") from None
        lines = _spine_lines(text)
    except _BriefAcceptanceError as exc:
        return 1, [f"{prefix} {spine}: {exc}"]

    head, sections, errors = _spine_sections(lines)
    titles = [line for _n, line in head if (h := _HEADING_RE.match(line)) and len(h[1]) == 1]
    if not titles or not _HEADING_RE.match(titles[0])[2].startswith("Architecture spine"):
        errors.append("missing title '# Architecture spine — <scope>'")
    header: dict[str, str] = {}
    for _number, line in head:
        match = re.match(r"^(Altitude|Governs|Parent):\s*(.*)$", line.strip())
        if match:
            header[match[1]] = match[2].strip()
    for name in ("Altitude", "Governs", "Parent"):
        if not header.get(name):
            errors.append(f"missing header line '{name}: …'")
    if header.get("Altitude") and header["Altitude"] not in SPINE_ALTITUDES:
        errors.append(f"Altitude must be one of {', '.join(SPINE_ALTITUDES)} (got {header['Altitude']!r})")
    parent = header.get("Parent", "")
    for name in ("Decisions", "Deferred"):
        if name not in sections:
            errors.append(f"missing section '## {name}'")
    for name in sections:
        if name not in ("Inherited", "Decisions", "Deferred"):
            errors.append(f"unknown section '## {name}'")
    inherited = 0
    if parent and parent != "none":
        if not (project_root / parent.strip("`")).is_file():
            errors.append(f"Parent {parent} is not a file under {project_root}")
        if "Inherited" not in sections:
            errors.append("missing section '## Inherited' (Parent names a spine)")
    elif "Inherited" in sections:
        errors.append("'## Inherited' present but Parent is none")
    if "Inherited" in sections and parent and parent != "none":
        inherited, found = _spine_inherited(sections["Inherited"], project_root, parent.strip("`"))
        errors += found
    decisions, found = _spine_decisions(sections.get("Decisions", []))
    errors += found
    deferred, found = _spine_deferred(sections["Deferred"]) if "Deferred" in sections else (0, [])
    errors += found
    for number, line in lines:
        hit = _SPINE_PLACEHOLDER_RE.search(re.sub(r"`[^`]*`", "", line))
        if hit:
            errors.append(f"line {number}: placeholder {hit[0]!r}")

    if errors:
        return 1, [f"{prefix} {spine}: {e}" for e in errors]
    return 0, [f"OK: spine — {spine} ({decisions} decisions, {inherited} inherited, {deferred} deferred)"]


# ---------------------------------------------------------------------------
# Owner markers: every `(owner: …)` statement against its owner
# ---------------------------------------------------------------------------

# Reported by --check dead-references: the result never changes its exit code. Not covered: step text the
# workflow engine prints from a script's string literals (scripts/workflow_engine.py); a script is code, not an
# instruction unit under the roots.
OWNER_MARKER_ROOTS = (
    "agents/**/*",
    "framework/**/*",
    "skills/**/*",
    "workflows/**/*",
    "orchestrators/*/rules/**/*",
    "CLAUDE.md",
    "AGENTS.md",
)
_OWNER_PATH_RE = re.compile(r"^`?([^\s`]+\.(?:md|yaml))`?(?:\s+(.*))?$")
_OWNER_ANY_PATH_RE = re.compile(r"^`?([^\s`]+)`?")
_QUALIFIER_OWNER_RE = re.compile(r"§|\.(?:md|yaml)\b")
_QUALIFIER_OWNER = "qualifier contains a section or owner"
_TARGET_NUMBER_RE = re.compile(r"^(\d+(?:\.\d+)*[a-z]?)\.?(?:\s+|$)(.*)$")
_LABEL_RE = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)?\*\*(.+?)\*\*")
_SECTION_RANGE_RE = re.compile(r"^(\d+(?:\.\d+)*[a-z]?)[–-](\d+(?:\.\d+)*[a-z]?)$")


def _raise(error: OSError) -> None:
    raise error


def owner_marker_files(root: Path | None = None) -> list[str]:
    """Framework-relative paths of the `.md` and `.yaml` files under OWNER_MARKER_ROOTS, sorted. Raises OSError on
    an unreadable directory or a dangling symlink under the roots."""
    root = root or _FRAMEWORK_ROOT
    regexes = [_glob_regex(pattern) for pattern in OWNER_MARKER_ROOTS]
    found = set()
    for top in sorted({pattern.split("/")[0] for pattern in OWNER_MARKER_ROOTS}):
        start = root / top
        if not start.exists() and not start.is_symlink():
            continue
        walked = os.walk(start, onerror=_raise) if start.is_dir() else [(str(root), [], [top])]
        for directory, _, names in walked:
            for name in names:
                path = Path(directory) / name
                rel = path.relative_to(root).as_posix()
                if not any(regex.match(rel) for regex in regexes):
                    continue
                if not path.exists():
                    raise OSError(f"dangling symlink under the roots: {rel}")
                if path.suffix in (".md", ".yaml") and path.is_file():
                    found.add(rel)
    return sorted(found)


def _owner_markers(text: str) -> list[tuple[int, str | None]]:
    """(line of `(owner:`, body with whitespace runs as one space) per marker, fenced ones included; body None when
    no `)` closes it."""
    markers = []
    for match in re.finditer(r"\(owner:", text):
        line = text.count("\n", 0, match.start()) + 1
        depth, end = 1, None
        for index in range(match.end(), len(text)):
            if text[index] == "(":
                depth += 1
            elif text[index] == ")":
                depth -= 1
                if depth == 0:
                    end = index
                    break
        body = None if end is None else " ".join(text[match.end():end].split())
        markers.append((line, body))
    return markers


def _clean_target(text: str) -> str:
    text = text.strip()
    if len(text) > 1 and text.startswith("`") and text.endswith("`"):
        text = text[1:-1].strip()
    return text.rstrip(".:").strip()


def _owner_targets(text: str) -> tuple[set[str], set[str]]:
    """(numbers, texts) of an `.md` owner's headings and bold run-in labels, fenced lines and HTML comment blocks
    ignored."""
    numbers: set[str] = set()
    texts: set[str] = set()
    fence: tuple[str, int] | None = None
    comment = False
    for line in text.splitlines():
        if comment:
            comment = "-->" not in line
            continue
        if fence:
            if _fence_closes(line, fence):
                fence = None
            continue
        marker = _FENCE_OPEN_RE.match(line)
        if marker:
            fence = (marker[1][0], len(marker[1]))
            continue
        if "<!--" in line and "-->" not in line.rsplit("<!--", 1)[1]:
            comment = True
        heading = _HEADING_RE.match(line)
        label = None if heading else _LABEL_RE.match(line)
        raw = heading[2] if heading else label[1] if label else None
        if raw is None:
            continue
        raw = raw.strip()
        number = _TARGET_NUMBER_RE.match(raw)
        if number:
            numbers.add(number[1])
            raw = number[2]
        cleaned = _clean_target(raw)
        if cleaned:
            texts.add(cleaned)
    return numbers, texts


def _resolve_section(section: str, numbers: set[str], texts: set[str]) -> tuple[bool, str | None]:
    """(resolved, qualifier): rules (a) to (d) of the owner-marker grammar; the qualifier is rule (d)'s remainder
    after the longest target text it starts with, and it starts with `and ` or `for `."""
    wanted = _clean_target(section) or section
    if wanted in numbers:
        return True, None
    span = _SECTION_RANGE_RE.match(wanted)
    if span and span[1] in numbers and span[2] in numbers:
        return True, None
    for target in texts:
        if target == wanted or (target.startswith(wanted) and target[len(wanted)] in " ():.,"):
            return True, None
    longest = max((t for t in texts if section.startswith(t + " ")), key=len, default=None)
    if longest is not None:
        qualifier = section[len(longest):].strip()
        if _QUALIFIER_OWNER_RE.search(qualifier) or qualifier.startswith(("and ", "for ")):
            return True, qualifier
    return False, None


def check_owner_markers(root: Path | None = None) -> tuple[int, list[str]]:
    """Every `(owner: …)` marker in the instruction roots names owner paths that exist and `.md` sections that
    resolve to a heading or bold label there. Raises OSError or UnicodeDecodeError on an unreadable unit or owner;
    the caller reports that as could-not-run."""
    root = root or _FRAMEWORK_ROOT
    targets: dict[Path, tuple[set[str], set[str]]] = {}
    unresolved: list[str] = []
    rest: list[str] = []
    markers = bad = 0
    for rel in owner_marker_files(root):
        for line, body in _owner_markers((root / rel).read_text(encoding="utf-8")):
            markers += 1
            where = f"{rel}:{line}"
            if body is None:
                unresolved.append(f"UNRESOLVED {where} -> (owner: not closed by ')'")
                bad += 1
                continue
            failed = False
            for part in (p.strip() for p in body.split(";")):
                if "<" in part:
                    rest.append(f"PLACEHOLDER {where}")
                    continue
                match = _OWNER_PATH_RE.match(part)
                if not match:
                    named = _OWNER_ANY_PATH_RE.match(part)
                    other = named is not None and any(
                        (base / named[1]).is_file() for base in (root, (root / rel).parent))
                    unresolved.append(f"UNRESOLVED {where} -> {part}: "
                                      f"{'unsupported owner type' if other else 'path missing'}")
                    failed = True
                    continue
                path_text, tail = match[1], (match[2] or "").strip()
                owner = root / path_text
                if not owner.is_file():
                    owner = (root / rel).parent / path_text
                sections = [s.strip() for s in tail[1:].split(", §")] if tail.startswith("§") else []
                if not owner.is_file():
                    shown = [f" §{s}" for s in sections] or [f" {tail}" if tail else ""]
                    unresolved += [f"UNRESOLVED {where} -> {path_text}{s}: path missing" for s in shown]
                    failed = True
                    continue
                if tail and not sections:
                    if _QUALIFIER_OWNER_RE.search(tail):
                        unresolved.append(f"UNRESOLVED {where} -> {path_text} {tail}: {_QUALIFIER_OWNER}")
                        failed = True
                    else:
                        rest.append(f"NOTE {where} -> {path_text} {tail}: unchecked qualifier")
                    continue
                if not sections:
                    rest.append(f"OK {where} -> {path_text}")
                    continue
                if owner.suffix != ".md":
                    unresolved += [f"UNRESOLVED {where} -> {path_text} §{s}: section not checkable" for s in sections]
                    failed = True
                    continue
                key = owner.resolve()
                if key not in targets:
                    targets[key] = _owner_targets(owner.read_text(encoding="utf-8"))
                for section in sections:
                    resolved, qualifier = _resolve_section(section, *targets[key])
                    if not resolved or (qualifier and _QUALIFIER_OWNER_RE.search(qualifier)):
                        reason = "section missing" if not resolved else _QUALIFIER_OWNER
                        unresolved.append(f"UNRESOLVED {where} -> {path_text} §{section}: {reason}")
                        failed = True
                    elif qualifier:
                        named = section[: len(section) - len(qualifier)].rstrip()
                        rest.append(f"NOTE {where} -> {path_text} §{named} {qualifier}: unchecked qualifier")
                    else:
                        rest.append(f"OK {where} -> {path_text} §{section}")
            bad += failed
    summary = f"owner-markers: {markers} markers, {bad} unresolved"
    return (1 if bad else 0), [*unresolved, summary, *rest]


def _main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="consistency_check — Repo-Integritaet.",
    )
    parser.add_argument(
        "--check",
        choices=(
            "tier1-drift", "tier1-multi-workflow-drift", "enforcement-registry",
            "instruction-units", "brief-acceptance", "spine", "dead-references", "doc-structure",
        ),
        required=True,
        help="Welcher Check ausgefuehrt werden soll.",
    )
    parser.add_argument(
        "--workflows-root", default=None,
        help="Override workflows-runbooks-root (default framework workflows/runbooks).",
    )
    parser.add_argument(
        "--staged", action="store_true",
        help="instruction-units only: measure the staged blobs of the staged added or modified paths.",
    )
    parser.add_argument(
        "--brief", default=None,
        help="Brief to check (required for and only used by --check brief-acceptance).",
    )
    parser.add_argument(
        "--spine", default=None,
        help="Architecture spine to check (required for and only used by --check spine).",
    )
    parser.add_argument("--json", action="store_true", help="doc-structure only: print the JSON report.")
    parser.add_argument("--project-file", default=None,
                        help="doc-structure only: project file (default docs/doc-structure.json).")
    parser.add_argument("--write-baseline", action="store_true",
                        help="doc-structure only: write the initial baseline (refused once a baseline key exists, [] included).")
    parser.add_argument("--prune-baseline", action="store_true",
                        help="doc-structure only: drop fixed entries from the baseline; never adds one.")

    args = parser.parse_args(argv)
    if args.check == "brief-acceptance" and not args.brief:
        parser.error("--check brief-acceptance requires --brief PATH")
    if args.check != "brief-acceptance" and args.brief:
        parser.error("--brief is only used by --check brief-acceptance")
    if args.staged and args.check != "instruction-units":
        parser.error("--staged is only used by --check instruction-units")
    if args.check == "spine" and not args.spine:
        parser.error("--check spine requires --spine PATH")
    if args.check != "spine" and args.spine:
        parser.error("--spine is only used by --check spine")
    ds_flags = [f for f, on in (("--json", args.json), ("--project-file", args.project_file),
                                ("--write-baseline", args.write_baseline),
                                ("--prune-baseline", args.prune_baseline)) if on]
    if ds_flags and args.check != "doc-structure":
        parser.error(f"{ds_flags[0]} is only used by --check doc-structure")
    if args.write_baseline and args.prune_baseline:
        parser.error("--write-baseline and --prune-baseline exclude each other")
    if args.json and (args.write_baseline or args.prune_baseline):
        parser.error("--json does not combine with --write-baseline or --prune-baseline")

    if args.check == "doc-structure":
        # Imported here only: the hook and plan_engine import this module, and must not depend on this check.
        try:
            from . import doc_structure as ds
        except ImportError:
            import doc_structure as ds
        root = Path.cwd()
        try:
            if args.write_baseline:
                count, path = ds.write_baseline(root, args.project_file)
                print(f"doc-structure: baseline written, {count} entries ({os.path.relpath(path, root)})")
                return 0
            report = (ds.prune_baseline if args.prune_baseline else ds.build_report)(root, args.project_file)
        except ds.DocStructureError as exc:
            print(f"ERROR doc-structure: {exc}", file=sys.stderr)
            return 2
        print(ds.render_json(report) if args.json else ds.render_text(report))
        return ds.exit_code(report)

    workflows_root = Path(args.workflows_root) if args.workflows_root else None

    if args.check == "tier1-drift":
        exit_code, warnings = check_tier1_drift(workflows_root=workflows_root)
    elif args.check == "tier1-multi-workflow-drift":
        exit_code, warnings = check_tier1_multi_workflow_drift(
            workflows_root=workflows_root,
        )
    elif args.check == "enforcement-registry":
        exit_code, warnings = check_enforcement_registry()
    elif args.check == "instruction-units" and args.staged:
        try:
            exit_code, warnings = check_staged_instruction_units()
        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
            exit_code, warnings = 2, [f"ERROR: staged blobs not readable: {exc}"]
    elif args.check == "instruction-units":
        exit_code, warnings = check_instruction_units()
    elif args.check == "brief-acceptance":
        exit_code, warnings = check_brief_acceptance(Path(args.brief))
    elif args.check == "spine":
        exit_code, warnings = check_spine(Path(args.spine))
    elif args.check == "dead-references":
        try:
            warnings = [
                f"ERROR: {entry['path']}: dead reference to {entry['target']}"
                for entry in stale_skill_wrappers(Path.cwd())
            ]
        except ScanIncomplete as exc:  # an uninspected skill root is not a pass
            warnings = [f"ERROR: {problem}" for problem in exc.problems]
        exit_code = int(bool(warnings))
        # Owner markers are a report: unresolved ones are listed with the count, the exit code stays the wrapper
        # scan's.
        try:
            unresolved, lines = check_owner_markers(Path.cwd())
            if unresolved:
                warnings += [line for line in lines if line.startswith(("UNRESOLVED ", "owner-markers: "))]
        except (OSError, UnicodeDecodeError) as exc:
            warnings.append(f"NOTE: owner markers not read: {exc}")
    else:
        print(f"ERROR: unknown check {args.check!r}", file=sys.stderr)
        return 2

    out = sys.stderr if exit_code != 0 else sys.stdout
    for w in warnings:
        print(w, file=out)

    return exit_code


if __name__ == "__main__":
    sys.exit(_main())
