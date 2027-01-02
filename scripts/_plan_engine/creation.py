"""_plan_engine.creation — `plan_engine.py --new-task`: number and write a task with required slots.

The shell path for filing a task (skills/task_creation/SKILL.md §4). It takes the next ID over docs/tasks/ and
docs/tasks/archive/, writes `<NNN>.yaml` and `<NNN>.md` with each value the author has to decide left as a slot
(`<FILL: …>`), and returns the block of rules each slot needs, which the CLI prints at the moment of writing. An
unfilled slot of an open task is ERROR TASK_SLOT_UNFILLED in `--validate` (validation.slot_issues), so the
PLAN-VALIDATE commit check is the backstop, not the carrier.

Writes nothing on error: every input is checked first, both files are created exclusively (an existing file is a
refusal), and the first is removed again when the second cannot be written.
"""

from __future__ import annotations

import contextlib
import datetime
import os
import re
import sys
from pathlib import Path

import yaml

from _plan_engine.loading import load_plan

# The slot marker. A slot is unfilled while `<FILL: …>` stands in a task file outside backticks
# (validation.slot_issues reads the same pattern).
SLOT_RE = re.compile(r"<FILL:[^>\n]*>")


class CreationError(Exception):
    """A refusal: nothing was written."""


def _q(text: str) -> str:
    """A YAML single-quoted scalar."""
    return "'" + text.replace("'", "''") + "'"


def _numeric_ids(directory: Path) -> set[int]:
    ids = set()
    if directory.is_dir():
        for p in directory.iterdir():
            if p.suffix in (".yaml", ".md") and p.stem.isascii() and p.stem.isdigit():
                ids.add(int(p.stem))
    return ids


def next_task_id(tasks_dir: Path) -> int:
    """Highest numeric basename over docs/tasks/ and docs/tasks/archive/, + 1 (task_creation §4)."""
    return max(_numeric_ids(tasks_dir) | _numeric_ids(tasks_dir / "archive"), default=0) + 1


def _covers_candidates(project_root: Path, spec_rel: str) -> tuple[bool, list[tuple[str, str]]]:
    """(marked, [(rule ID, comment)]) for --spec: the rules no task places yet, then each applies-to rule with its
    class. Reads the markers through scripts/spec_coverage.py, the one reader of them."""
    scripts_dir = str(Path(__file__).resolve().parent.parent)
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    import spec_coverage as sc  # lazy: spec_coverage imports plan_engine

    snap = sc.WorktreeSnapshot(project_root)
    try:
        cfg = sc.load_config(snap)
    except sc.UsageError as exc:
        raise CreationError(str(exc)) from exc
    name = sc.spec_name(spec_rel, cfg)
    proj = sc.load_project(snap, cfg)
    if name is None:
        raise CreationError(f"--spec {spec_rel}: not a spec spec_coverage reads (docs/specs/ and the globs of "
                            "docs/specs/spec-coverage.yaml); give the spec there or leave --spec out")
    if name not in proj.specs:
        return False, []
    rules = proj.specs[name].rules
    # Rules no task places yet: `unplaced`, and a §Mechanism-Lifecycle rule no task lists (`mechanism-cell`
    # without a task), which spec_coverage reports under its own kind.
    open_ids = {f.rule for f in sc.analyze(proj.specs, proj.tasks, cfg["id_re"])
                if f.spec == name and (f.kind == "unplaced" or (f.kind == "mechanism-cell" and f.task is None))}
    out = []
    for rid, rule in rules.items():
        applies = "applies-to" in rule.keys and not any(k in rule.keys for k in ("gap", "deferred", "dropped"))
        notes = (["unplaced"] if rid in open_ids else []) + ([f"applies-to: {rule.keys['applies-to']}"]
                                                             if applies else [])
        if notes:
            out.append((rid, "; ".join(notes)))
    return True, out


def _spec_rel(project_root: Path, spec: str) -> str:
    path = Path(spec)
    full = path if path.is_absolute() else project_root / path
    if not full.is_file():
        raise CreationError(f"--spec {spec}: no such file under {project_root}")
    try:
        return full.resolve().relative_to(project_root).as_posix()
    except ValueError as exc:
        raise CreationError(f"--spec {spec}: not inside the project {project_root}") from exc


def render_task(task_id: int, title: str, today: str, *, spec_rel: str | None, feature: str | None,
                covers: list[tuple[str, str]] | None, spec_marked: bool) -> tuple[str, str]:
    """(yaml text, md text) of a new task with its slots unfilled."""
    y = [
        f"id: {task_id}",
        f"title: {_q(title)}",
        "status: pending",
        "milestone: '<FILL: milestone key>'",
        "blocked_by: []",
        f"created: '{today}'",
        f"updated: '{today}'",
        "effort: '<FILL: XS|S|M|L|XL>'",
        "priority: '<FILL: high|medium|low>'",
        "readiness: raw",
        f"spec_ref: {_q(spec_rel) if spec_rel else 'null'}",
        f"feature: {_q(feature) if feature else _q('<FILL: feature key>')}",
    ]
    if spec_rel and spec_marked:
        y.append("covers:")
        y.append("- '<FILL: keep the rule IDs this task builds, delete the others and this line>'")
        for rid, why in covers or []:
            y.append(f"- {_q(rid)}  # {why}")
    y += ["acceptance_criteria:", "- '<FILL: AC-1 one result a person can check>'"]
    md = (f"# Task {task_id} — {title}\n\n"
          "## Problem and intended outcome\n\n"
          "<FILL: what is broken or missing, and the outcome a person can verify>\n\n"
          "## Goal and ground\n\n"
          "<FILL: from the drill: what is this about, why do it at all, what is the goal; the sentence that was doubted "
          "and what the goal rests on; or the user's words that "
          "name the content itself, not a way to it; or, for a defect, the spec or former behaviour that says what it should be>\n\n"
          "Whose words each acceptance line is:\n\n"
          "- <FILL: AC-1: the user's words, quoted with the date, or an agent's wording>\n\n"
          "## Size\n\n"
          "<FILL: why the task stays whole; required for effort L, else delete this section>\n\n"
          "## Not yet\n\n"
          "- <FILL: what this task leaves out>\n")
    return "\n".join(y) + "\n", md


def slot_rules(task_id: int, yaml_rel: str, md_rel: str, *, spec_rel: str | None, spec_marked: bool,
               feature: str | None) -> str:
    """The block printed at the moment of writing: what each slot needs, then the next step."""
    lines = [
        f"Created Task {task_id}: {yaml_rel} and {md_rel}, status pending. Replace every <FILL: …> slot:",
        "- milestone: the docs/plan.yaml milestones key where the task's dependencies sit, not the closest topic.",
        "- priority: high only when the task gates the critical path or a named consumer needs it now.",
        "- effort: by files touched, XS 1, S 1-2, M 3-5, L 5-8, XL 8+. More than about 5 files, more than one "
        "focused session or two behaviours joined by \"and\": split into tasks that share one feature.",
        "- ## Size: for L, why the task stays whole; below L, delete the section.",
    ]
    if feature is None:
        lines.append("- feature: the docs/plan.yaml features key of the capability the task builds; a new "
                     "capability gets its key there first.")
    if spec_rel and spec_marked:
        lines.append(f"- covers: keep the rule IDs of {spec_rel} this task builds (listed: rules no task places "
                     "yet, and each applies-to rule, which a task building a component of that class lists); "
                     "delete the rest and the <FILL> line.")
    elif spec_rel:
        lines.append(f"- covers: none; {spec_rel} marks no rules.")
    else:
        lines.append("- spec_ref and covers: when the task implements a spec, rerun with --spec <path> instead; "
                     "else spec_ref stays null.")
    lines += [
        "- ## Goal and ground: before you word the acceptance, call the skill forge:bedrock-drill "
        "(skills/bedrock_drill/SKILL.md) with the question what this is really about as a whole, and why; hand it, word for "
        "word, first the user's own words, objections included, then as sentences to doubt the goal as handed over, also an "
        "approved one, and any earlier drill, which does not replace this one; "
        "the acceptance follows from the goal it gives, for the whole thing and not only what is added. Before their yes "
        "the user sees what falls out or comes in, what is their own choice and what rests only on an assumption; an "
        "approved line the goal no longer carries goes to them again before the commit, their old words quoted. A defect "
        "names the spec or the former behaviour that says what it should be; something new in its repair gets the drill.",
        "- Whose words: per acceptance line the user's, quoted with the date, or an agent's wording.",
        "- acceptance_criteria: one checkable result each (AC-1, AC-2 …), self-contained, no \"see above\"; a result, "
        "never a file, tool or way, unless that is itself the result. A line that waits for a condition (\"as soon as\") goes to the task that brings it about.",
        "- ## Problem and intended outcome: why the task exists, in the user's words what it is for, and what a person can "
        "verify at the end. Findings and limits belong here too; so does a way the user chose, ordered or wished, with their words and the date, and for one not chosen "
        "whether the goal needs it or the question is still open; a way nobody asked for goes under ## Open points as a "
        "proposal.",
        "- ## Not yet: what the task leaves out; when nobody named it, write what you leave out and mark it as an agent's "
        "wording; the user sees it before building.",
        "- blocked_by: the IDs whose result this task needs; when an open task needs this one, add this ID to its "
        "blocked_by.",
        "Next: fill the slots, then run plan_engine.py --validate. An unfilled slot is ERROR TASK_SLOT_UNFILLED and "
        "blocks the commit.",
    ]
    return "\n".join(lines)


def create_task(project_root: Path, title: str, *, spec: str | None = None, feature: str | None = None,
                today: str | None = None) -> str:
    """Write the task's two files under project_root/docs/tasks/; return the block to print. Raises CreationError
    with nothing written."""
    title = title.strip()
    if not title or any(ord(c) < 32 or 0xD800 <= ord(c) <= 0xDFFF for c in title):
        raise CreationError("the title must be one non-empty line without control characters or undecodable bytes")
    if SLOT_RE.search(title):
        raise CreationError("the title must not hold a <FILL: …> slot marker")
    project_root = project_root.resolve()
    tasks_dir = project_root / "docs" / "tasks"
    if not tasks_dir.is_dir():
        raise CreationError(f"no docs/tasks/ under {project_root}: run it from the project root or pass "
                            "--project-root")
    if feature is not None:
        features = load_plan(project_root).features
        if feature not in features:
            known = ", ".join(sorted(features)) or "none"
            raise CreationError(f"--feature {feature}: not a key of docs/plan.yaml features (declared: {known}); "
                                "add the capability's key there first")
    spec_rel, spec_marked, covers = None, False, None
    if spec is not None:
        spec_rel = _spec_rel(project_root, spec)
        spec_marked, covers = _covers_candidates(project_root, spec_rel)
    task_id = next_task_id(tasks_dir)
    stem = f"{task_id:03d}"
    taken = [p for d in (tasks_dir, tasks_dir / "archive") for n in {stem, str(task_id)}
             for p in (d / f"{n}.yaml", d / f"{n}.md") if p.exists()]
    if taken:
        raise CreationError(f"task ID {task_id} exists already ({taken[0]}); nothing written")
    yaml_text, md_text = render_task(task_id, title, today or datetime.date.today().isoformat(),
                                     spec_rel=spec_rel, feature=feature, covers=covers, spec_marked=spec_marked)
    try:
        data = yaml.safe_load(yaml_text)
    except yaml.YAMLError as exc:
        raise CreationError(f"the title does not make valid YAML ({str(exc).splitlines()[0]}); nothing written") from exc
    if not isinstance(data, dict) or data.get("id") != task_id:  # self-check before anything is written
        raise CreationError("internal: the generated YAML does not parse back; nothing written")
    yaml_path, md_path = tasks_dir / f"{stem}.yaml", tasks_dir / f"{stem}.md"
    written = []
    try:
        for path, text in ((yaml_path, yaml_text), (md_path, md_text)):
            with open(path, "x", encoding="utf-8") as fh:
                written.append(path)
                fh.write(text)
    except OSError as exc:
        for path in written:
            with contextlib.suppress(OSError):
                path.unlink()
        if isinstance(exc, FileExistsError):
            raise CreationError(f"task ID {task_id} exists already ({exc.filename}); nothing written") from exc
        raise CreationError(f"cannot write {exc.filename}: {exc.strerror}; nothing written") from exc
    rel = os.path.relpath
    return slot_rules(task_id, rel(yaml_path, project_root), rel(md_path, project_root), spec_rel=spec_rel,
                      spec_marked=spec_marked, feature=feature)
