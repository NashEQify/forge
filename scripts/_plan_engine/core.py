"""_plan_engine.core — dependency-free data leaf.

Pure data model + shared constants for the plan engine. Imports nothing from
the rest of the package, so compute / validation / rendering / loading can all
depend on it one-directionally without an import cycle.

Split out of the former monolithic scripts/plan_engine.py; the public surface
is re-exported from scripts/plan_engine.py.
"""

from __future__ import annotations

import re
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    # GateCondition carries subprocess/file IO (.check) and therefore lives in
    # loading, not this pure-data leaf. Milestone.gate is annotated with it, but
    # `from __future__ import annotations` keeps that annotation a lazy string,
    # so no runtime import (and no cycle) is created — the import is for static
    # checkers only.
    from _plan_engine.loading import GateCondition


# FRAMEWORK_ROOT — where the framework checkout lives. This module sits at
# scripts/_plan_engine/core.py, so the framework root is THREE parents up
# (core.py -> _plan_engine -> scripts -> <framework-root>), one deeper than the
# former top-level scripts/plan_engine.py which used .parent.parent.
FRAMEWORK_ROOT = Path(__file__).resolve().parent.parent.parent


def _emit_warn(msg: str, stacklevel: int = 3) -> None:
    """zentraler Wrapper fuer warnings.warn mit konsistentem
    stacklevel (B028 ruff-clean). Caller ruft mit stacklevel=2 wenn er
    direkt aus User-Code-Pfad warnt; default 3 reflektiert Aufrufer-Stack."""
    warnings.warn(msg, stacklevel=stacklevel)


EFFORT_WEIGHTS = {"XS": 1, "S": 1, "M": 3, "L": 8, "XL": 20}
DEFAULT_EFFORT_WEIGHT = 3  # M equivalent

TERMINAL_STATUSES = {"done", "superseded", "wontfix", "absorbed"}
# The full sanctioned task-status vocabulary (task_status_update SKILL §enum).
# The critical-path / next-actions core keys on the literal `pending`, so a
# status outside this set is silently treated as non-pending and drops off the
# live frontier with no signal — KNOWN_TASK_STATUSES lets validate() flag it.
NONTERMINAL_STATUSES = {"pending", "in_progress", "blocked"}
KNOWN_TASK_STATUSES = TERMINAL_STATUSES | NONTERMINAL_STATUSES

SPEC_PHASE_ENUM = {"raw", "reviewing", "fixing", "ready"}
SPEC_PHASE_TRANSITIONS: dict[str, set[str]] = {
    "raw": {"reviewing"},
    "reviewing": {"fixing", "ready"},
    "fixing": {"reviewing"},
    "ready": set(),
}


@dataclass
class Task:
    id: int
    title: str
    status: str
    milestone: str
    blocked_by: list = field(default_factory=list)  # list[int] (single-repo) or list[TaskKey] (aggregate)
    effort: str = "M"
    area: str = ""
    assignee: str = ""
    spec_ref: str = ""
    feature: str = ""  # docs/plan.yaml `features` key (framework/task-format.md §Features)
    board_result: str = ""
    readiness: str = ""
    summary: str = ""
    blocked_by_external: list = field(default_factory=list)
    created: str = ""
    updated: str = ""
    intent_chain: dict = field(default_factory=dict)
    notes: str = ""
    note: str = ""
    blocking_note: str = ""
    sub_tasks: list = field(default_factory=list)
    parent_task: int = 0
    deploy_gate: str = ""
    closed: str = ""
    workflow_template: str = ""
    ac_schema_validation: str = ""
    spec_version: str = ""
    spec_states: dict[str, dict] = field(default_factory=dict)
    # Namespace marker for aggregate-mode. Empty string in single-repo.
    _repo: str = ""
    # Tracks unresolved blocked_by_external entries that couldn't be
    # resolved in aggregate-mode (repo missing or task not found). Used as an
    # additional "permanently blocked" signal alongside legacy simple-list entries.
    _unresolved_external: list = field(default_factory=list)
    # Sub-Tags fuer POST-MVP Mass-Migration.
    # legacy_milestone_key: Pre-Greenfield-Key, behalten zur Re-Klassifizierung.
    # migration_note: Menschenlesbarer Migrations-Audit-Trail.
    legacy_milestone_key: str = ""
    migration_note: str = ""

    @property
    def effort_weight(self) -> int:
        return EFFORT_WEIGHTS.get(self.effort, DEFAULT_EFFORT_WEIGHT)

    @classmethod
    def from_dict(cls, data: dict) -> Task | None:
        """Task built from a yaml-loaded dict; the one constructor body is loading._construct_task_from_dict."""
        from .loading import _construct_task_from_dict
        return _construct_task_from_dict(data)[1]

    @property
    def is_done(self) -> bool:
        return self.status == "done"

    @property
    def is_terminal(self) -> bool:
        return self.status in TERMINAL_STATUSES

    @property
    def has_external_deps(self) -> bool:
        """True if task has unresolved external deps that block it.

        In single-repo mode: any non-empty blocked_by_external entry blocks
        (both legacy simple-list and new dict-form entries are treated as
        unresolved).

        In aggregate mode: only entries that couldn't be resolved (stored in
        _unresolved_external) count as blockers. Resolved dict-form entries
        have been merged into blocked_by during load and are handled by the
        normal dep-resolution path.
        """
        if self._repo:
            # Aggregate mode: only unresolved externals still block. Legacy
            # simple-list entries are always unresolved (no resolution semantics
            # for strings), so they stay in _unresolved_external.
            return bool(self._unresolved_external)
        return bool(self.blocked_by_external)

    @property
    def key(self):
        """Canonical dict key. Int in single-repo, str '<repo>#<id>' in aggregate."""
        if self._repo:
            return f"{self._repo}#{self.id:03d}"
        return self.id


# TaskKey = int | str (single-repo uses int, aggregate uses '<repo>#<id>').
# Keeping as type alias for readability; Python's dicts handle mixed transparently.
TaskKey = object  # documentation alias only


def spec_ref_text(spec_ref: object) -> str | None:
    """The spec_ref when it is a string with non-whitespace content; any other value means no spec_ref.

    The one predicate for "does this task carry a spec_ref": workflow_engine routes on it
    (standard vs standard-implementation-only) and fmt_boot's sizing line prints the same route.
    """
    return spec_ref if isinstance(spec_ref, str) and spec_ref.strip() else None


def spec_path_key(text: object) -> str | None:
    """The spec file a spec reference names, or None when it names no file.

    The one derivation of the per-spec grouping key, applied to a task's free-text `spec_ref` and to a
    feature's `spec`. The key is the path relative to the specs folder: "docs/specs/x.md §3", "`specs/x.md`"
    and "x.md" all give "x.md"; prose such as "to-be-authored — later" or "TBD." gives None.
    """
    ref = spec_ref_text(text)
    if ref is None:
        return None
    token = ref.split()[0].strip("\"'`[]()")
    token = re.split(r"[§#:]", token, maxsplit=1)[0].rstrip(",;:.)")
    token = token.removeprefix("./")
    for prefix in ("docs/specs/", "specs/"):
        if token.startswith(prefix):
            token = token[len(prefix):]
            break
    return token if re.search(r"\.[A-Za-z0-9]{2,5}$", token) else None


def _format_tid(t: Task) -> str:
    """Render task ID. Prefixes with '<repo>#' in aggregate mode."""
    if t._repo:
        return f"{t._repo}#{t.id:03d}"
    return f"{t.id:03d}"


def _parse_external_entry(entry) -> tuple[str, int] | None:
    """Parse a blocked_by_external entry.

    Returns (repo, id) tuple if entry is a dict with 'repo' + 'id' keys
    (new schema), None if it's legacy simple-list form (string/placeholder).
    """
    if isinstance(entry, dict) and "repo" in entry and "id" in entry:
        try:
            return (str(entry["repo"]), int(entry["id"]))
        except (TypeError, ValueError):
            return None
    return None


@dataclass
class Phase:
    """A plan phase — grouping concept for milestones (view-only, no gates)."""
    key: str
    title: str
    desc: str = ""
    investor_desc: str = ""  # Fallback: desc
    order: int = 0


@dataclass
class PhaseProgress:
    """Aggregated progress over all milestones belonging to a phase."""
    pct: int                    # 0-100
    tasks_done: int
    tasks_total: int
    remaining_effort: int       # Sum of effort_weight for all non-done tasks


@dataclass(frozen=True)
class _GateObservation:
    """One analysis result; permission to proceed is distinct from success."""
    passed: bool
    detail: str
    evaluated: bool
    allows_progress: bool


@dataclass
class Milestone:
    key: str
    title: str = ""
    desc: str = ""
    type: str = "milestone"  # milestone or group
    gate: list[GateCondition] = field(default_factory=list)
    requires: list[str] = field(default_factory=list)
    phases: list[str] = field(default_factory=list)       # from plan.yaml
    # Computed
    status: str = ""
    gate_results: list[_GateObservation] = field(default_factory=list, init=False, repr=False)
    tasks: list = field(default_factory=list)
    dependents: list[str] = field(default_factory=list)    # inverted requires
    # 13 Optional-Felder direkt typisiert in Dataclass mit Default-Werten.
    # KEIN extra-dict, KEIN Hybrid.
    # Plus: id (Synthetic-IDs M1=2100 etc., Doku-only — kein Code-Konsument iteriert per id).
    id: int = 0
    name: str = ""
    feature: str = ""
    capabilities: list[str] = field(default_factory=list)
    specs: list[str] = field(default_factory=list)
    fallback_strategy: list[str] = field(default_factory=list)
    cross_cutting: list[str] = field(default_factory=list)
    parallel_to: list[str] = field(default_factory=list)
    frontend_components: list[str] = field(default_factory=list)
    backend_refactor_components: list[str] = field(default_factory=list)
    app_status_post_milestone: str = ""
    sysadmin_methodology_import: str = ""        # M1.5-only
    infra_audit: str = ""                 # M1.5-only
    gap_ownership_anchor_task: int | None = None  # M1.5-only

    def _observed_gates(self):
        for index, gate in enumerate(self.gate):
            result = (self.gate_results[index] if index < len(self.gate_results)
                      else _GateObservation(False, "UNEVALUATED: analysis not computed", False, False))
            yield gate, result

    @property
    def _gates_allow_progress(self) -> bool:
        return all(result.allows_progress for _, result in self._observed_gates())

    @property
    def is_group(self) -> bool:
        return self.type == "group"


@dataclass
class Feature:
    """A capability built by one or more tasks (docs/plan.yaml `features:`). No stored status: it is done
    when all its tasks are terminal (framework/task-format.md §Features)."""
    key: str
    title: str = ""
    spec: str = ""
    sections: list[str] = field(default_factory=list)


@dataclass
class ValidationIssue:
    check: str
    severity: str  # ERROR or WARN
    task_id: int | None = None
    milestone_key: str | None = None
    detail: str = ""


@dataclass
class PlanResult:
    """Return type for load_plan(). Backward-compatible with tuple unpacking."""
    milestones: dict[str, Milestone]
    target: str
    north_star: str
    operational_intent: dict
    phases: list[Phase] = field(default_factory=list)
    # Outside __iter__: the 4-tuple unpacking of existing callers stays unchanged.
    features: dict[str, Feature] = field(default_factory=dict)

    def __iter__(self):
        """Backward-compatible tuple unpacking for existing callers."""
        return iter((self.milestones, self.target, self.north_star, self.operational_intent))


