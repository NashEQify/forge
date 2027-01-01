"""YAML loading + schema validation for workflow definitions."""

from __future__ import annotations

import sys
from pathlib import Path  # noqa: TC003 — used at runtime
from typing import Any

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML required. pip install pyyaml", file=sys.stderr)
    sys.exit(1)

from scripts.lib import FRAMEWORK_ROOT, detours
from scripts.lib.review_adoption import validate_adoption_options

# ---------------------------------------------------------------------------
# YAML Discovery
# ---------------------------------------------------------------------------
#
# Workflow YAML definitions live inside the framework tree, so discovery is
# always rooted at FRAMEWORK_ROOT regardless of which project is currently
# active. Post repo-split this resolves to the framework repo checkout.

WORKFLOW_SEARCH_PATHS = [
    FRAMEWORK_ROOT / "workflows" / "runbooks",
    FRAMEWORK_ROOT / "skills",
]


def discover_workflow_yaml(name: str) -> Path | None:
    """Find workflow.yaml for a given workflow name."""
    for base in WORKFLOW_SEARCH_PATHS:
        candidate = base / name / "workflow.yaml"
        if candidate.exists():
            return candidate
    return None


def list_available_workflows() -> list[str]:
    """Return names of all available workflow definitions."""
    names: list[str] = []
    for base in WORKFLOW_SEARCH_PATHS:
        if not base.exists():
            continue
        for child in sorted(base.iterdir()):
            if child.is_dir() and (child / "workflow.yaml").exists():
                names.append(child.name)
    return names


# ---------------------------------------------------------------------------
# Schema Validation
# ---------------------------------------------------------------------------

REQUIRED_WORKFLOW_FIELDS = {"name", "steps"}
REQUIRED_STEP_FIELDS = {"id", "name", "category", "instruction"}
VALID_CATEGORIES = {"deterministic", "classification", "content", "gate"}
# "gate" — hold step waiting for an external decision (user approval,
# external review). Distinct from "content" because no LLM content is
# produced; distinct from "deterministic" because it never auto-completes
# (completion: manual only). The engine does not special-case "gate" —
# it falls through the standard manual-completion path.
VALID_COMPLETION_TYPES = {
    "file_modified_after", "file_created_matching", "file_content_check",
    "named_predicate", "compound", "manual", "brief_check",
    # Spec 299: pointer_check sub-Check fuer Source-Verifikation.
    # Pflichtfeld: source_file. Validation-Mechanik im Engine-Check
    # (workflow_engine.py check_completion) gegen Schema-SoT
    # skills/_protocols/evidence-pointer-schema.md.
    "pointer_check",
}
VALID_GUARD_TYPES = {
    "file_exists", "step_status", "route_active", "named_predicate", "always_skip",
}
VALID_ON_FAIL = {"block", "warn", "skip", "escalate"}


class SchemaError(Exception):
    """Raised when a workflow YAML fails schema validation."""


def _validate_completion(comp: dict[str, Any], step_id: str, workflow_name: str | None = None) -> list[str]:
    """Validate a completion definition. Returns list of errors."""
    errors: list[str] = []
    ctype = comp.get("type")
    if not ctype:
        errors.append(f"step '{step_id}': completion missing 'type'")
        return errors
    if ctype not in VALID_COMPLETION_TYPES:
        errors.append(f"step '{step_id}': unknown completion type '{ctype}'")
        return errors

    if ctype == "brief_check":
        if not isinstance(comp.get("path"), str) or not comp["path"].strip():
            errors.append(f"step '{step_id}': brief_check requires nonblank string 'path'")
    elif ctype == "file_modified_after":
        if not comp.get("path"):
            errors.append(f"step '{step_id}': file_modified_after requires 'path'")
    elif ctype == "file_created_matching":
        if not comp.get("pattern"):
            errors.append(f"step '{step_id}': file_created_matching requires 'pattern'")
    elif ctype == "file_content_check":
        if not comp.get("path"):
            errors.append(f"step '{step_id}': file_content_check requires 'path'")
        if comp.get("condition") not in ("has_match", "no_match"):
            errors.append(f"step '{step_id}': file_content_check condition must be 'has_match' or 'no_match'")
        if not comp.get("pattern"):
            errors.append(f"step '{step_id}': file_content_check requires 'pattern'")
    elif ctype == "named_predicate":
        if comp.get("name") == detours.PREDICATE:
            if workflow_name not in detours.WORKFLOWS or "." in step_id or set(comp) != {"type", "name"}:
                errors.append(f"step '{step_id}': {detours.PREDICATE} must be the own completion of a "
                              "Build, Fix or Solve step and accepts no arguments")
        elif comp.get("name") == "solve-closed":
            if workflow_name != "solve" or "task_id" in comp:
                errors.append(f"step '{step_id}': solve-closed requires Solve and accepts no task_id")
        elif comp.get("name") == "solve-validated":
            if workflow_name != "solve" or step_id != "validate" or set(comp) != {"type", "name"}:
                errors.append(f"step '{step_id}': solve-validated requires top-level Solve Validate and accepts no arguments")
        elif comp.get("name") not in {"council-needed", "task-yaml-ok", "task-status-done"} or not comp.get("task_id"):
            errors.append(f"step '{step_id}': invalid named_predicate name/task_id")
    elif ctype == "compound":
        checks = comp.get("checks")
        if not checks or not isinstance(checks, list):
            errors.append(f"step '{step_id}': compound requires 'checks' list")
        else:
            for i, sub in enumerate(checks):
                if isinstance(sub, dict):
                    errors.extend(_validate_completion(sub, f"{step_id}.compound[{i}]", workflow_name))
                else:
                    errors.append(f"step '{step_id}': compound child must be a mapping")
            # Spec 299 §2.2 — Reihenfolge-Pflicht: pointer_check
            # MUSS vor manual stehen (Race-Mitigation: File muss existieren
            # bevor manual-complete erlaubt). Reverse-order ist Race-Bug-Konfig.
            sub_types = [
                sub.get("type") for sub in checks if isinstance(sub, dict)
            ]
            if "pointer_check" in sub_types and "manual" in sub_types:
                pc_idx = sub_types.index("pointer_check")
                m_idx = sub_types.index("manual")
                if m_idx < pc_idx:
                    errors.append(
                        f"step '{step_id}': compound order violation — "
                        f"pointer_check MUST precede manual (race-mitigation "
                        f"per Spec 299 §2.2). Got manual before pointer_check."
                    )
    elif ctype == "pointer_check":
        errors.extend(f"step '{step_id}': {message}" for message in validate_adoption_options(comp))
        # Spec 299 §2.1 — pointer_check braucht source_file Pflichtfeld.
        # Top-level pointer_check ist permissiv akzeptiert (Engine-Check
        # check_completion handelt es als auto-complete-on-pass; siehe
        # Spec §2.2 Note).
        if not comp.get("source_file"):
            errors.append(
                f"step '{step_id}': pointer_check requires 'source_file' "
                f"(Spec 299 §2.1)"
            )
        # Optional: source_file_fallback (used when source_file stays
        # unresolved) and min_schema_version (refuses legacy sources).
        fallback = comp.get("source_file_fallback")
        if fallback is not None and (not isinstance(fallback, str) or not fallback.strip()):
            errors.append(
                f"step '{step_id}': pointer_check 'source_file_fallback' must be "
                f"a non-empty string"
            )
        min_sv = comp.get("min_schema_version")
        if min_sv is not None and (
            isinstance(min_sv, bool) or not isinstance(min_sv, int) or min_sv < 0
        ):
            errors.append(
                f"step '{step_id}': pointer_check 'min_schema_version' must be "
                f"a non-negative integer"
            )
    # manual: no extra fields needed
    return errors


def _validate_guard(guard: dict[str, Any], step_id: str) -> list[str]:
    """Validate a guard definition. Returns list of errors."""
    errors: list[str] = []
    gtype = guard.get("type")
    if not gtype:
        errors.append(f"step '{step_id}': guard missing 'type'")
        return errors
    if gtype not in VALID_GUARD_TYPES:
        errors.append(f"step '{step_id}': unknown guard type '{gtype}'")
        return errors

    if gtype == "file_exists":
        if not guard.get("path"):
            errors.append(f"step '{step_id}': file_exists guard requires 'path'")
    elif gtype == "step_status":
        if not guard.get("step_id"):
            errors.append(f"step '{step_id}': step_status guard requires 'step_id'")
        if not guard.get("expected"):
            errors.append(f"step '{step_id}': step_status guard requires 'expected'")
    elif gtype == "route_active":
        if not guard.get("step_id"):
            errors.append(f"step '{step_id}': route_active guard requires 'step_id'")
        if not guard.get("route"):
            errors.append(f"step '{step_id}': route_active guard requires 'route'")
    elif gtype == "named_predicate":
        if guard.get("name") not in {"council-needed", "task-yaml-ok"} or not guard.get("task_id"):
            errors.append(f"step '{step_id}': invalid guard named_predicate {guard.get('name')!r}/task_id")
    # always_skip: no extra fields
    return errors


def validate_workflow_schema(data: dict[str, Any]) -> list[str]:
    """Validate a workflow definition dict. Returns list of error strings."""
    errors: list[str] = []

    # Top-level required fields
    for f in REQUIRED_WORKFLOW_FIELDS:
        if f not in data:
            errors.append(f"missing required field '{f}'")

    steps = data.get("steps")
    if not isinstance(steps, list):
        errors.append("'steps' must be a list")
        return errors

    step_ids: set[str] = set()
    all_route_step_ids: set[str] = set()  # steps referenced in any route

    for step in steps:
        if not isinstance(step, dict):
            errors.append("each step must be a mapping")
            continue

        sid = step.get("id", "<missing>")

        # Required fields
        for f in REQUIRED_STEP_FIELDS:
            if f not in step:
                errors.append(f"step '{sid}': missing required field '{f}'")

        # Unique ID
        if sid in step_ids:
            errors.append(f"duplicate step id '{sid}'")
        step_ids.add(sid)

        # Explicit evidence is an invocation requirement, not semantic proof.
        if "evidence_required" in step and type(step["evidence_required"]) is not bool:
            errors.append(f"step '{sid}': evidence_required must be a boolean")

        # Category validation
        cat = step.get("category")
        if cat and cat not in VALID_CATEGORIES:
            errors.append(f"step '{sid}': invalid category '{cat}'")

        # Classification + routes consistency
        routes = step.get("routes")
        if cat == "classification":
            if not routes:
                errors.append(f"step '{sid}': classification step must have 'routes'")
            elif isinstance(routes, dict):
                for _route_key, route_steps in routes.items():
                    if isinstance(route_steps, list):
                        all_route_step_ids.update(route_steps)
        elif routes:
            errors.append(f"step '{sid}': only classification steps may have 'routes'")

        # Completion
        comp = step.get("completion")
        if comp and isinstance(comp, dict):
            errors.extend(_validate_completion(comp, sid, data.get("name")))
            if (comp.get("name") == "solve-validated"
                    and (step.get("evidence_required") is not True or step.get("on_fail", "block") != "block")):
                errors.append(f"step '{sid}': solve-validated requires evidence_required: true and on_fail: block")

        if (isinstance(comp, dict) and comp.get("name") == detours.PREDICATE
                and (step.get("required", True) is False or "guard" in step
                     or step.get("on_fail", "block") != "block")):
            errors.append(f"step '{sid}': {detours.PREDICATE} requires a required step without guard and on_fail: block")

        # Guard
        guard = step.get("guard")
        if guard and isinstance(guard, dict):
            errors.extend(_validate_guard(guard, sid))

        # on_fail
        on_fail = step.get("on_fail")
        if on_fail and on_fail not in VALID_ON_FAIL:
            errors.append(f"step '{sid}': invalid on_fail '{on_fail}'")

    # Top-level path-routes (build/fix): validate shape + fold the referenced
    # step-ids into the existence check below. Previously only classification-
    # step routes were checked, so a typo in a top-level `routes:` entry was a
    # silent dangling reference.
    top_routes = data.get("routes")
    if top_routes is not None:
        if not isinstance(top_routes, dict) or not top_routes:
            errors.append("top-level 'routes' must be a non-empty mapping")
        else:
            for route_key, route_steps in top_routes.items():
                if not isinstance(route_steps, list):
                    errors.append(
                        f"top-level route '{route_key}' must be a list of step ids"
                    )
                    continue
                all_route_step_ids.update(route_steps)

    # depends_on: check references exist
    for step in steps:
        if not isinstance(step, dict):
            continue
        sid = step.get("id", "<missing>")
        deps = step.get("depends_on", [])
        if isinstance(deps, list):
            for dep in deps:
                if dep not in step_ids:
                    errors.append(f"step '{sid}': depends_on references unknown step '{dep}'")

    # Route step references: check they exist
    for ref_id in all_route_step_ids:
        if ref_id not in step_ids:
            errors.append(f"route references unknown step '{ref_id}'")

    # Cycle detection in depends_on
    errors.extend(_detect_cycles(steps))

    return errors


def _detect_cycles(steps: list[dict[str, Any]]) -> list[str]:
    """Detect cycles in depends_on graph using DFS."""
    errors: list[str] = []
    adj: dict[str, list[str]] = {}
    for step in steps:
        if not isinstance(step, dict):
            continue
        sid = step.get("id", "")
        deps = step.get("depends_on", [])
        adj[sid] = deps if isinstance(deps, list) else []

    _white, _gray, _black = 0, 1, 2
    color: dict[str, int] = dict.fromkeys(adj, _white)

    def dfs(node: str) -> bool:
        color[node] = _gray
        for nbr in adj.get(node, []):
            if nbr not in color:
                continue
            if color[nbr] == _gray:
                errors.append(f"dependency cycle detected involving '{nbr}'")
                return True
            if color[nbr] == _white and dfs(nbr):
                return True
        color[node] = _black
        return False

    for sid in adj:
        if color[sid] == _white:
            dfs(sid)

    return errors


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------

def load_workflow_yaml(path: Path) -> dict[str, Any]:
    """Load and validate a workflow YAML file. Raises SchemaError on failure."""
    if not path.exists():
        raise SchemaError(f"File not found: {path}")
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise SchemaError(f"YAML parse error in {path}: {e}") from e

    if not isinstance(data, dict):
        raise SchemaError(f"{path}: expected a mapping at top level")

    errors = validate_workflow_schema(data)
    if errors:
        msg = f"Schema errors in {path.name}:\n" + "\n".join(f"  - {e}" for e in errors)
        raise SchemaError(msg)

    return data


def resolve_task_id(task_arg: str | int | None) -> int | None:
    """Resolve a task ID argument to int, or None."""
    if task_arg is None:
        return None
    try:
        return int(task_arg)
    except (ValueError, TypeError):
        return None
