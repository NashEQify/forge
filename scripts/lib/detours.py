"""The detour record of a run: parsing, counting of review rounds (docs/specs/374-close-retro.md §3).

Pure functions over text and state dicts; the engine reads the files and formats the answer.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from scripts.lib.evidence_pointers import _FENCE_RE

PREDICATE = "detours-answered"
WORKFLOWS = frozenset({"build", "fix", "solve"})
KEYS = ("repair-returned", "work-discarded", "found-after-done", "user-corrected")
# The review steps that look at the built result, per workflow.
REVIEW_STEPS = {"build": "code-review-board", "fix": "code-review", "solve": "validate"}
# The step at which a run begins building; an abort after it answers the questions first.
BUILD_STEPS = {"build": "mca-implementation", "fix": "fix-execute", "solve": "write-artifact"}
SUB_ROUTES = frozenset({"sub-build", "sub-fix"})
ROUND_LIMIT = 3

_END_RE = re.compile(r"^#{1,2}(?:\s|$)")
_ANSWER_RE = re.compile(r"^ {0,3}- (" + "|".join(KEYS) + r"):(.*)$")
_ENTRY_RE = re.compile(r"^[0-9]+\. ")
_NONE_RE = re.compile(r"^ {0,3}(?:- )?none:(.*)$")
_MOMENT_RE = re.compile(r"(?<![A-Za-z])Moment:(?:\*\*)?(.*)$")
_PLACEHOLDER_RE = re.compile(r"<[^<>]*>")


def _meaningful(text: str) -> bool:
    """False when only whitespace, punctuation and `<...>` placeholders are in it."""
    return any(c.isalnum() for c in _PLACEHOLDER_RE.sub("", text))


def _lines_outside_fences(text: str) -> list[str]:
    lines, fence = [], ""
    for line in text.splitlines():
        match = _FENCE_RE.match(line)
        if fence:
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = ""
        elif match:
            fence = match[1]
        else:
            lines.append(line)
    return lines


def _sections(lines: list[str], heading: str) -> list[list[str]]:
    found: list[list[str]] = []
    current: list[str] | None = None
    for line in lines:
        if line.rstrip() == heading:
            current = []
            found.append(current)
        elif _END_RE.match(line):
            current = None
        elif current is not None:
            current.append(line)
    return found


def _one_section(lines: list[str], name: str, run_id: str, gaps: list[str]) -> list[str] | None:
    heading = f"## {name} {run_id}"
    found = _sections(lines, heading)
    if len(found) == 1:
        return found[0]
    gaps.append(f"section `{heading}` is {'absent' if not found else 'there ' + str(len(found)) + ' times'}")
    return None


def _check_proposals(lines: list[str], gaps: list[str]) -> None:
    entries: list[list[str]] = []
    for line in lines:
        if _ENTRY_RE.match(line):
            entries.append([line])
        elif entries:
            entries[-1].append(line)
    if not entries:
        if not any((m := _NONE_RE.match(line)) and _meaningful(m[1]) for line in lines):
            gaps.append("Proposals holds neither one to three numbered entries nor `none: <reason>`")
        return
    if len(entries) > 3:
        gaps.append(f"Proposals holds {len(entries)} entries; at most three")
    for number, entry in enumerate(entries, 1):
        if not any((m := _MOMENT_RE.search(line)) and _meaningful(m[1]) for line in entry):
            gaps.append(f"proposal entry {number} has no non-empty `Moment:`")


def check_record(text: str, run_id: str, rounds: int) -> list[str]:
    """Every gap of this run's record; an empty list passes."""
    gaps: list[str] = []
    lines = _lines_outside_fences(text)
    section = _one_section(lines, "Detours", run_id, gaps)
    if section is None:
        return gaps
    answers: dict[str, list[str]] = {key: [] for key in KEYS}
    for line in section:
        if match := _ANSWER_RE.match(line):
            answers[match[1]].append(match[2].strip())
    for key, values in answers.items():
        if len(values) != 1:
            gaps.append(f"answer `{key}` is {'missing' if not values else 'there ' + str(len(values)) + ' times'}")
            continue
        word, colon, rest = values[0].partition(":")
        if not (values[0] == "no" or (colon and word in ("no", "yes") and _meaningful(rest))):
            gaps.append(f"answer `{key}` is not `no`, `no: <reason>` or `yes: <place>`: `{values[0]}`")
    if rounds >= ROUND_LIMIT and answers["repair-returned"] == ["no"]:
        gaps.append(f"{rounds} review rounds: `repair-returned: no` needs a reason (`no: <reason>`)")
    if any(value.startswith("yes") for values in answers.values() for value in values):
        proposals = _one_section(lines, "Proposals", run_id, gaps)
        if proposals is not None:
            _check_proposals(proposals, gaps)
    return gaps


def _step(state: dict[str, Any], step_id: str | None) -> dict[str, Any]:
    steps = state.get("steps")
    step = steps.get(step_id) if isinstance(steps, dict) else None
    return step if isinstance(step, dict) else {}


def step_rounds(state: dict[str, Any], step_id: str | None) -> int:
    """`iterations`; absent means 1 for a step that started, 0 for one that never did."""
    step = _step(state, step_id)
    if type(step.get("iterations")) is int:
        return step["iterations"]
    return 1 if "started_at" in step or step.get("status") in ("in_progress", "complete") else 0


def review_rounds(state: dict[str, Any]) -> int:
    return step_rounds(state, REVIEW_STEPS.get(state.get("workflow")))


def retry_reasons(state: dict[str, Any], step_id: str | None) -> list[str]:
    history = _step(state, step_id).get("retry_history")
    return [str(entry.get("reason", "")) for entry in history if isinstance(entry, dict)] if isinstance(history, list) else []


def _started(state: dict[str, Any]) -> datetime | None:
    try:
        return datetime.fromisoformat(str(state.get("started")).replace("Z", "+00:00"))
    except ValueError:
        return None


def _same_task(state: dict[str, Any], other: dict[str, Any]) -> bool:
    return state.get("task_id") is not None and str(other.get("task_id")) == str(state["task_id"])


def _is_sub_run(state: dict[str, Any], other: dict[str, Any]) -> bool:
    if other.get("parent_workflow_id") == state.get("workflow_id"):
        return True
    own, theirs = _started(state), _started(other)
    return (_same_task(state, other) and other.get("selected_route") in SUB_ROUTES
            and own is not None and theirs is not None and theirs >= own)


def split_runs(state: dict[str, Any], others: list[dict[str, Any]]) -> tuple[list, list]:
    """(sub-runs of this run, further runs of the same task); `others` may repeat or hold this run."""
    seen = {state.get("workflow_id")}
    subs, same_task = [], []
    for other in others:
        wid = other.get("workflow_id")
        if not isinstance(wid, str) or wid in seen:
            continue
        seen.add(wid)
        if _is_sub_run(state, other):
            subs.append(other)
        elif _same_task(state, other):
            same_task.append(other)
    return subs, same_task


def highest_rounds(state: dict[str, Any], others: list[dict[str, Any]]) -> int:
    return max(review_rounds(run) for run in [state, *split_runs(state, others)[0]])
