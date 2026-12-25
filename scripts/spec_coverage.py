#!/usr/bin/env python3
"""spec_coverage.py — check a project's spec-rule placement (framework/spec-engineering-rule-placement.md).

Reads the marked implementation specs under docs/specs/, every task (docs/tasks/ and docs/tasks/archive/) and the
test files, and reports where the rule-placement convention is broken. The project root is the cwd.

Usage:
    python3 scripts/spec_coverage.py              every finding of the worktree project
    python3 scripts/spec_coverage.py --task N     the findings about task N, plus WARN untested for each rule N
                                                  covers that no test names, whatever N's status (close report)
    python3 scripts/spec_coverage.py --staged     pre-commit: the findings of the index that HEAD does not have;
                                                  silent unless a spec, the config or a task file is staged
    python3 scripts/spec_coverage.py --rev A..B   spec change A..B (B empty: the worktree): changed, new and
                                                  dropped rules, the stale tasks, the test lines that name such a
                                                  rule at A or B, then the placement findings at B

Config (optional) docs/specs/spec-coverage.yaml: id_pattern (regex for one rule ID, default 'R-\\d+'), specs (globs
under docs/specs/, default ['*.md']), tests (directories under the root, default ['tests']).

Output: one line per finding, `<LEVEL> <kind> <subject>: <detail>`; LEVEL is ERROR, WARN or STALE (--rev only);
NOTE lines inform. Errors: unplaced, unknown-covers, covers-type, covered-gap, covered-deferred, missing-class,
cross-cutting, bad-marker, bad-id, duplicate-id, mechanism-cell, unreadable (--rev: removed-id, reused-id).
Warnings: stale (the commit that introduced a rule's current text is neither the commit that introduced its covering
task's current covers/acceptance nor an ancestor of it, or the rule's text at that task commit is not the current
one; each commit found by walking back from HEAD, or the snapshot, through same-value parents; a rule's first
version is no change, spec renames are followed), untested (a done
task covers a rule no test names), test-of-dropped (a test line names a dropped rule: the test is deleted, adjusted
or relabelled to the rule that stays, rule-placement §Placement at a spec change). A line that starts like a marker
(`<!--rule:`, indented up to 3, any case) but is not one is bad-marker. --rev also prints NOTE changed/new/dropped
per rule and, per changed, new, dropped or removed rule, `test` lines: each test file naming it at A or B with its
line numbers and `removed`, `still names it` or `new`; STALE when the rule is dropped or removed and the file still
or newly names it, else NOTE (the author's input for the fates); then one NOTE with the scanned roots, the count of
text files under them at B (helpers and fixtures included) and how many name no rule. A test names a rule when the ID
stands in it as a whole token of the project's id_pattern (one scan per file). IDs are unique within a spec, not
across specs: a test naming an ID two specs use counts for both. test-of-dropped is identified per test file.

For callers: findings about covers (unknown-covers, covers-type, covered-gap, covered-deferred) come only from
placing tasks (open and done); superseded, wontfix and absorbed tasks get none. untested skips dropped rules.
unreadable (ERROR, subject the file) marks a current spec or task file that cannot be read. --staged compares the
index with HEAD under the index's config and prints only findings whose (LEVEL, kind, spec, rule, task) HEAD lacks
(rule is the entry text in a covers finding; test-of-dropped adds the test file), then a NOTE count of the findings HEAD has. --staged and --rev run from the repository's top level (else exit 2); the other modes skip
stale with a NOTE line outside it. --rev prints its per-rule lines at level NOTE (NOTE changed|new|dropped
<spec>#<ID>), then ERROR removed-id/reused-id, STALE lines (status, feature), the `test` lines, the NOTE on the test
roots, and every placement finding at B.

Exit codes: 0 no ERROR (warnings allowed), 1 at least one ERROR, 2 usage, config or git failure or an internal
error (never 1, which means findings).

Layers: a pure core (marker parse, rule extents, covers resolution, placement, test-token scan; no I/O), readers
(Snapshot: worktree, or a git revision where ':' is the index), git history handed to the core as introducing
commits with an ancestry test, CLI.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import posixpath
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

_SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

try:
    import yaml  # noqa: E402

    from plan_engine import spec_path_key  # noqa: E402
except ImportError as _exc:  # exit 2, never 1 (findings), when a dependency is missing
    print(f"spec_coverage: cannot import {_exc.name or _exc}: {_exc}", file=sys.stderr)
    sys.exit(2)

SPECS_DIR = "docs/specs/"
TASKS_DIR = "docs/tasks/"
ARCHIVE_DIR = "docs/tasks/archive/"
CONFIG_PATH = "docs/specs/spec-coverage.yaml"
CONFIG_DEFAULTS = {"id_pattern": r"R-\d+", "specs": ["*.md"], "tests": ["tests"]}
NOT_PLACING = {"superseded", "wontfix", "absorbed"}
MARKER_KEYS = {"class", "applies-to", "gap", "ends", "deferred", "dropped"}
PLACE_KEYS = ("gap", "deferred", "dropped")
_SafeLoader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

MARKER_RE = re.compile(r"<!-- rule: (.*) -->")
LOOSE_RE = re.compile(r"\s{0,3}<!--\s*rule\s*:\s*(.*?)\s*(?:;|-->|$)", re.IGNORECASE)  # a marker candidate
HEADING_RE = re.compile(r" {0,3}(#{1,6})(?:[ \t]+(.*?))?[ \t]*#*[ \t]*$")
FENCE_RE = re.compile(r" {0,3}(```|~~~)")
CELL_RE = re.compile(r"·\s*(now|task-(\d+)|beyond-MVP)\b")


class UsageError(Exception):
    """Exit 2: usage, config or git failure."""


# ---------------------------------------------------------------------------------------------------------------
# Core (pure): findings, marker parse and extents, placement, test tokens
# ---------------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Finding:
    level: str
    kind: str
    spec: str | None = None
    rule: str | None = None
    task: int | None = None
    detail: str = ""
    path: str | None = None  # a test file the finding is about (test-of-dropped), part of the identity

    @property
    def identity(self) -> tuple:
        return (self.level, self.kind, self.spec, self.rule, self.task, self.path)

    def subject(self) -> str:
        parts = []
        if self.spec is not None:
            parts.append(f"{self.spec}#{self.rule}" if self.rule is not None else self.spec)
        if self.task is not None:
            parts.append(f"task {self.task:03d}")
        return " on ".join(parts)

    def line(self) -> str:
        return f"{self.level} {self.kind} {self.subject()}: {self.detail}"


@dataclass
class Rule:
    id: str
    keys: dict
    text: str
    mechanism: bool = False
    cells: list = field(default_factory=list)  # (kind, task number or None)

    def classes(self, key: str) -> set:
        return {c.strip() for c in self.keys.get(key, "").split(",") if c.strip()}

    @property
    def change_key(self) -> tuple:
        """What a change compares: the rule text and the marker without its class key."""
        return (self.text, tuple(sorted((k, v) for k, v in self.keys.items() if k != "class")))


@dataclass
class SpecParse:
    rules: dict
    findings: list
    marked: bool


def _line_kinds(lines: list) -> list:
    """Per line: 'fenced' (inside a fence, a fence line or indented 4+), 'blank', 'heading', 'marker' (strict, or a
    loose candidate parse_spec reports) or 'text'."""
    kinds, fence = [], None
    for line in lines:
        m = FENCE_RE.match(line)
        if fence is not None:
            kinds.append("fenced")
            if m and m.group(1) == fence and not line.strip().strip(fence[0]):
                fence = None
            continue
        if m:
            fence = m.group(1)
            kinds.append("fenced")
        elif not line.strip():
            kinds.append("blank")
        elif line.startswith("    ") or line.startswith("\t"):
            kinds.append("fenced")
        elif MARKER_RE.fullmatch(line.rstrip()) or LOOSE_RE.match(line):
            kinds.append("marker")
        elif HEADING_RE.fullmatch(line.rstrip()):
            kinds.append("heading")
        else:
            kinds.append("text")
    return kinds


def _parse_marker(body: str) -> tuple:
    """(id, keys, problem or None) of a marker's content."""
    parts = [p.strip() for p in body.split(";")]
    rid, keys = parts[0], {}
    for part in parts[1:]:
        if not part:
            continue
        key, sep, value = part.partition(":")
        key = key.strip()
        if not sep or key not in MARKER_KEYS:
            return rid, keys, f"unknown key '{key}'"
        if key in keys:
            return rid, keys, f"key '{key}' repeated"
        keys[key] = value.strip()
    if sum(k in keys for k in PLACE_KEYS) > 1:
        return rid, keys, "more than one of gap, deferred, dropped"
    if "ends" in keys and "gap" not in keys:
        return rid, keys, "ends without gap"
    return rid, keys, None


def parse_spec(name: str, text: str, id_re: re.Pattern) -> SpecParse:
    """The rules of one spec text with their extents; the one parser for worktree, index, HEAD and history."""
    lines = text.splitlines()
    kinds = _line_kinds(lines)
    findings, raw = [], []
    for i, kind in enumerate(kinds):
        if kind != "marker":
            continue
        strict = MARKER_RE.fullmatch(lines[i].rstrip())
        if strict is None:
            loose = LOOSE_RE.match(lines[i]).group(1) or f"line {i + 1}"
            findings.append(Finding("ERROR", "bad-marker", name, loose, None,
                                    f"line {i + 1} is not a marker of the form '<!-- rule: <ID>; ... -->' at the line "
                                    "start"))
            continue
        rid, keys, problem = _parse_marker(strict.group(1))
        j = i - 1
        while j >= 0 and kinds[j] == "blank":
            j -= 1
        if problem is None and (j < 0 or kinds[j] == "marker"):
            problem = "no heading or paragraph above it"
        if problem is None and not id_re.fullmatch(rid):
            findings.append(Finding("ERROR", "bad-id", name, rid, None, "ID does not match the project's id_pattern"))
            continue
        mechanism = False
        if problem is None:
            if kinds[j] == "heading":
                head = HEADING_RE.fullmatch(lines[j].rstrip())
                level, title = len(head.group(1)), head.group(2) or ""
                end = j + 1
                while end < len(lines) and not (kinds[end] == "heading"
                                                and len(HEADING_RE.fullmatch(lines[end].rstrip()).group(1)) <= level):
                    end += 1
                start, mechanism = j, title.startswith("§Mechanism-Lifecycle")
                if mechanism and ("gap" in keys or "deferred" in keys):
                    problem = "a §Mechanism-Lifecycle marker carries no gap or deferred"
            else:
                start = j
                while start > 0 and kinds[start - 1] in ("text", "fenced"):
                    start -= 1
                end = j + 1
        if problem is not None:
            findings.append(Finding("ERROR", "bad-marker", name, rid, None, problem))
            continue
        raw.append((rid, keys, start, end, mechanism))
    rules = {}
    for rid, keys, start, end, mechanism in raw:
        drop = set(i for i, k in enumerate(kinds) if k == "marker")
        for _, _, s, e, _ in raw:
            if start <= s and e <= end and (s, e) != (start, end):
                drop.update(range(s, e))
        body = [lines[i].rstrip() for i in range(start, end) if i not in drop]
        rule_text = "\n".join(body).strip("\n")
        if rid in rules:
            findings.append(Finding("ERROR", "duplicate-id", name, rid, None, "ID appears more than once in the spec"))
            continue
        cells = [(m.group(1) if not m.group(2) else "task", int(m.group(2)) if m.group(2) else None)
                 for m in CELL_RE.finditer(rule_text)] if mechanism else []
        rules[rid] = Rule(rid, keys, rule_text, mechanism, cells)
    marked = bool(raw) or any(f.kind in ("bad-marker", "bad-id") for f in findings)
    return SpecParse(rules, findings, marked)


@dataclass
class TaskRec:
    key: int
    data: dict
    archived: bool = False

    @property
    def status(self) -> str:
        return str(self.data.get("status", ""))

    @property
    def placing(self) -> bool:
        return self.status not in NOT_PLACING


def _show(value: object) -> str:
    return "null" if value is None else str(value)


def resolve_covers(task: TaskRec, specs: dict, id_re: re.Pattern) -> tuple:
    """([(spec, id)], findings) for one task's covers."""
    covers = task.data.get("covers")
    if covers is None:
        return [], []
    if not isinstance(covers, list):
        return [], [Finding("ERROR", "covers-type", None, _show(covers), task.key,
                            f"covers is not a list: {_show(covers)}")]
    out, findings = [], []
    for entry in covers:
        if not isinstance(entry, str):
            findings.append(Finding("ERROR", "covers-type", None, _show(entry), task.key,
                                    f"entry {_show(entry)} is not a string (quote IDs that read as numbers)"))
            continue
        if "#" in entry:
            left, _, rid = entry.partition("#")
            spec = spec_path_key(left)
        else:
            rid, spec = entry, spec_path_key(task.data.get("spec_ref"))
            if spec is None:
                findings.append(Finding("ERROR", "unknown-covers", None, entry, task.key,
                                        f"'{entry}' needs spec_ref or <spec>#<ID>"))
                continue
        rid = rid.strip()
        if spec is None or not id_re.fullmatch(rid):
            problem = "no spec file named" if spec is None else "ID does not match the project's id_pattern"
        elif spec not in specs:
            problem = f"spec {spec} is missing or carries no marker"
        elif rid not in specs[spec].rules:
            problem = f"{spec} has no rule {rid}"
        else:
            out.append((spec, rid))
            continue
        if "#" not in entry and id_re.fullmatch(rid):
            # A bare ID that another spec marks needs the cross-spec form; say which.
            holders = sorted(key for key, held in specs.items() if key != spec and rid in held.rules)
            if holders:
                problem += f"; {', '.join(holders)} marks{'' if len(holders) == 1 else ' each'} {rid}: write " + \
                    " or ".join(f"'{key}#{rid}'" for key in holders)
        findings.append(Finding("ERROR", "unknown-covers", None, entry, task.key, f"'{entry}': {problem}"))
    return out, findings


_GLOBAL_FLAGS_RE = re.compile(r"^\(\?([aiLmsux]+)\)")


def _token_re(pattern: str) -> re.Pattern:
    """An ID of the given form as a whole token: not inside a word, not a part of a dotted number. Global flags at the
    pattern's start (`(?i)`) are hoisted, since Python allows them only at the start of the whole expression."""
    flags = _GLOBAL_FLAGS_RE.match(pattern)
    prefix = ""
    if flags:
        prefix, pattern = flags.group(0), pattern[flags.end():]
    return re.compile(prefix + r"(?<![\w.])(?:" + pattern + r")(?![\w]|\.\w)")


class TestIndex(dict):
    """path -> {ID token -> [line numbers]}; `fold` is True when the project's id_pattern ignores case, so tokens and
    looked-up IDs are compared case-folded."""
    fold = False

    def key(self, rid: str) -> str:
        return rid.casefold() if self.fold else rid


def index_tests(tests: dict, id_re: re.Pattern) -> TestIndex:
    """path -> {ID token -> [line numbers]} for every ID-shaped token (the project's id_pattern) in the test files:
    one pass per file, whatever the rule count. tests: path -> text."""
    token, index = _token_re(id_re.pattern), TestIndex()
    index.fold = bool(token.flags & re.IGNORECASE)
    for path, text in tests.items():
        found: dict = {}
        for i, line in enumerate(text.splitlines(), 1):
            for m in token.finditer(line):
                lines = found.setdefault(index.key(m.group(0)), [])
                if not lines or lines[-1] != i:
                    lines.append(i)
        index[path] = found
    return index


def test_names(test_texts: list, rid: str) -> bool:
    """A test names a rule when its ID stands in a test file as a whole token (one rule against texts)."""
    token = _token_re(re.escape(rid))
    return any(rid in t and token.search(t) for t in test_texts)


def test_hits(index: TestIndex, rid: str) -> dict:
    """path -> [line numbers] of the test lines where the rule's ID stands as a whole token (from index_tests)."""
    key = index.key(rid)
    return {path: tokens[key] for path, tokens in index.items() if key in tokens}


def unlinked_tests(index: TestIndex, specs: dict) -> list:
    """The files under the test roots whose ID-shaped tokens name no rule of any marked spec."""
    ids = {index.key(rid) for sp in specs.values() for rid in sp.rules}
    return sorted(path for path, tokens in index.items() if ids.isdisjoint(tokens))


@dataclass
class Ranks:
    """Git history for the core: rule[(spec, id)] -> the commit that introduced the rule's current value, task[key] ->
    the commit that introduced the task's current covers/acceptance (TOP: the snapshot); seen(r, t) is True when
    commit r is commit t or an ancestor of it; fits(spec, id, t) is True when the rule's value at commit t is its
    current value (TOP: the snapshot); label[commit] -> 'date sha7' or the snapshot."""
    rule: dict
    task: dict
    label: dict
    seen: Callable
    fits: Callable = lambda spec, rid, commit: True


def analyze(specs: dict, tasks: list, id_re: re.Pattern, tests: dict | None = None,
            ranks: Ranks | None = None, untested_task: int | None = None) -> list:
    """Every placement finding of one snapshot. specs: name -> SpecParse (marked only); tasks: TaskRec list; tests:
    test file path -> text (None: no test findings)."""
    findings = [f for sp in specs.values() for f in sp.findings]
    lists: dict = {}  # task key -> set of (spec, id)
    for t in tasks:
        resolved, errs = resolve_covers(t, specs, id_re)
        lists[t.key] = set(resolved)
        if not t.placing:  # superseded, wontfix, absorbed: history, no findings
            continue
        findings += errs
        for spec, rid in sorted(set(resolved)):
            rule = specs[spec].rules[rid]
            for key in ("gap", "deferred"):
                if key in rule.keys:
                    findings.append(Finding("ERROR", f"covered-{key}", spec, rid, t.key,
                                            f"the rule is marked {key} but the task covers it"))
    placing = [t for t in tasks if t.placing]

    def classes_of(t: TaskRec, spec: str) -> set:
        return {c for s, rid in lists[t.key] if s == spec
                for c in specs[spec].rules[rid].classes("class")} - {"none"}

    for spec, sp in sorted(specs.items()):
        has_applies = any("applies-to" in r.keys for r in sp.rules.values())
        for rid, rule in sp.rules.items():
            if "dropped" in rule.keys:
                continue
            listers = [t for t in placing if (spec, rid) in lists[t.key]]
            if has_applies and "class" not in rule.keys and "applies-to" not in rule.keys:
                findings.append(Finding("ERROR", "missing-class", spec, rid, None,
                                        "the spec has applies-to rules; this rule carries no class or applies-to"))
            if rule.mechanism:
                if rule.cells and all(kind == "beyond-MVP" for kind, _ in rule.cells):
                    continue
                if not listers:
                    findings.append(Finding("ERROR", "mechanism-cell", spec, rid, None,
                                            "no placing task lists the mechanism rule"))
                lister_keys = {t.key for t in listers}
                for n in sorted({n for kind, n in rule.cells if kind == "task"}):
                    if n not in lister_keys:
                        findings.append(Finding("ERROR", "mechanism-cell", spec, rid, n,
                                                f"a task-{n} cell names the task but it does not list the rule"))
                continue
            if "gap" in rule.keys or "deferred" in rule.keys:
                continue
            placed = bool(listers)
            for c in sorted(rule.classes("applies-to")):
                for t in placing:
                    if c not in classes_of(t, spec):
                        continue
                    placed = True
                    if (spec, rid) in lists[t.key]:
                        continue
                    if t.status == "done":
                        own = {r for s, r in lists[t.key] if s == spec and c in specs[spec].rules[r].classes("class")}
                        if any(u.key != t.key and (spec, rid) in lists[u.key]
                               and any((spec, r) in lists[u.key] for r in own) for u in placing):
                            continue
                    findings.append(Finding("ERROR", "cross-cutting", spec, rid, t.key,
                                            f"the task builds a class-{c} component and does not list this "
                                            f"applies-to: {c} rule"))
            if not placed:
                findings.append(Finding("ERROR", "unplaced", spec, rid, None,
                                        "no placing task lists the rule and no gap, deferred or dropped marks it"))
    if ranks is not None:
        for t in placing:
            t_commit = ranks.task.get(t.key)
            for spec, rid in sorted(lists[t.key]):
                r_commit = ranks.rule.get((spec, rid))

                def current(commit: str) -> bool:  # the task commit saw and holds the rule's current value
                    return ranks.seen(r_commit, commit) and ranks.fits(spec, rid, commit)

                if r_commit is None or t_commit is None or current(t_commit):
                    continue
                if t.status == "done" and any(
                        u.key != t.key and (spec, rid) in lists[u.key] and u.key in ranks.task
                        and current(ranks.task[u.key]) for u in placing):
                    continue
                findings.append(Finding("WARN", "stale", spec, rid, t.key,
                                        f"rule changed {ranks.label[r_commit]}, task covers/acceptance last changed "
                                        f"{ranks.label[t_commit]}"))
    if tests is not None:
        index = index_tests(tests, id_re)
        for t in tasks:
            if not (t.status == "done" and t.placing) and t.key != untested_task:
                continue
            for spec, rid in sorted(lists[t.key]):
                if "dropped" not in specs[spec].rules[rid].keys and not test_hits(index, rid):
                    findings.append(Finding("WARN", "untested", spec, rid, t.key, "no test names the rule ID"))
        for spec, sp in sorted(specs.items()):
            for rid, rule in sp.rules.items():
                if "dropped" not in rule.keys:
                    continue
                for path, lines in sorted(test_hits(index, rid).items()):
                    findings.append(Finding("WARN", "test-of-dropped", spec, rid, None,
                                            f"{path}:{','.join(map(str, lines))} names the dropped rule "
                                            f"({rule.keys['dropped']}); delete, adjust or relabel the test", path))
    return findings


def rev_changes(before: dict, after: dict, tasks: list, id_re: re.Pattern) -> list:
    """--rev: per-rule change lines, ID errors and the stale tasks of a spec change (rule-placement §Placement at a
    spec change). before/after: spec name -> SpecParse; tasks: the TaskRecs at B."""
    out, changed = [], set()
    for spec in sorted(set(before) | set(after)):
        old = before[spec].rules if spec in before else {}
        new = after[spec].rules if spec in after else {}
        for rid, rule in new.items():
            prev = old.get(rid)
            if prev is None:
                out.append(Finding("NOTE", "new", spec, rid, None, "new rule"))
                changed.add((spec, rid, "new"))
            elif prev.change_key != rule.change_key:
                dropped = "dropped" in rule.keys and "dropped" not in prev.keys
                out.append(Finding("NOTE", "dropped" if dropped else "changed", spec, rid, None,
                                   "newly marked dropped" if dropped else "text or marker changed"))
                changed.add((spec, rid, "changed"))
            if prev is not None and "dropped" in prev.keys and "dropped" not in rule.keys:
                out.append(Finding("ERROR", "reused-id", spec, rid, None, "the ID was dropped and is used again"))
        for rid in old:
            if rid not in new:
                out.append(Finding("ERROR", "removed-id", spec, rid, None, "an ID is never removed; mark it dropped"))
    lists = {t.key: set(resolve_covers(t, after, id_re)[0]) for t in tasks}
    placing = [t for t in tasks if t.placing]

    def stale(t: TaskRec, spec: str, rid: str, why: str) -> None:
        out.append(Finding("STALE", "stale", spec, rid, t.key,
                           f"status {t.status}, feature {t.data.get('feature') or '-'}: {why}"))

    def class_tasks(spec: str, c: str) -> list:
        return [t for t in placing if any(s == spec and c in after[s].rules[r].classes("class")
                                          for s, r in lists[t.key])]

    for spec, rid, how in sorted(changed):
        rule = after[spec].rules[rid]
        for t in placing:
            if (spec, rid) in lists[t.key]:
                stale(t, spec, rid, f"covers the {how} rule")
        if "gap" in rule.keys or "deferred" in rule.keys or "dropped" in rule.keys:
            continue
        for c in sorted(rule.classes("applies-to")):
            for t in class_tasks(spec, c):
                if (spec, rid) not in lists[t.key]:
                    stale(t, spec, rid, f"a class-{c} task does not list this {how} applies-to: {c} rule")
    for spec in sorted(after):
        old = before[spec].rules if spec in before else {}
        for rid, rule in after[spec].rules.items():
            added = rule.classes("class") - (old[rid].classes("class") if rid in old else set())
            for c in sorted(added):
                required = [r for r, x in after[spec].rules.items() if c in x.classes("applies-to")
                            and not ({"gap", "deferred", "dropped"} & set(x.keys))]
                for t in placing:
                    if (spec, rid) in lists[t.key] and any((spec, r) not in lists[t.key] for r in required):
                        stale(t, spec, rid, f"the rule is newly class {c}; the task misses an applies-to: {c} rule")
    seen, unique = set(), []
    for f in out:
        if f.identity not in seen:
            seen.add(f.identity)
            unique.append(f)
    return unique


def rev_tests(changes: list, after: dict, index_a: dict, index_b: dict) -> list:
    """--rev: per changed, new, dropped or removed rule (the NOTE and removed-id lines of rev_changes), each test
    file that names it at A or B with its line numbers: `removed` (A only, A's lines), `still names it` or `new`
    (B's lines). STALE when the rule is dropped or removed at B and the file still or newly names it; else NOTE, the
    author's input for the fates. index_a/index_b: index_tests of the test files at A and B."""
    out = []
    for f in changes:
        if f.kind not in ("new", "changed", "dropped", "removed-id"):
            continue
        a, b = test_hits(index_a, f.rule), test_hits(index_b, f.rule)
        gone = f.kind == "removed-id" or "dropped" in after[f.spec].rules[f.rule].keys
        kind = "removed" if f.kind == "removed-id" else f.kind
        for path in sorted(set(a) | set(b)):
            if path in b:
                state, lines = ("still names it" if path in a else "new"), b[path]
            else:
                state, lines = "removed", a[path]
            level = "STALE" if gone and state != "removed" else "NOTE"
            out.append(Finding(level, "test", f.spec, f.rule, None,
                               f"{path}:{','.join(map(str, lines))} {state} ({kind} rule)", path))
    return out


# ---------------------------------------------------------------------------------------------------------------
# Readers: worktree and git revision snapshots
# ---------------------------------------------------------------------------------------------------------------

class Git:
    """git calls in the cwd; one shared `git cat-file --batch` process."""

    def __init__(self) -> None:
        self._batch = None
        self._cache: dict = {}

    def run(self, *args: str) -> str:
        try:
            r = subprocess.run(["git", "--no-replace-objects", *args], capture_output=True)
        except OSError as exc:
            raise UsageError(f"git could not run: {exc}") from exc
        if r.returncode != 0:
            msg = r.stderr.decode("utf-8", "replace").strip().splitlines()
            raise UsageError(f"git {args[0]} failed: {msg[0] if msg else r.returncode}")
        return r.stdout.decode("utf-8", "surrogateescape")

    def ok(self, *args: str) -> bool:
        return subprocess.run(["git", "--no-replace-objects", *args], capture_output=True).returncode == 0

    def blob(self, name: str) -> tuple:
        """(oid, bytes) of an object name, or (None, None) when it is missing."""
        if name in self._cache:
            return self._cache[name]
        if self._batch is None:
            self._batch = subprocess.Popen(["git", "--no-replace-objects", "cat-file", "--batch"],
                                           stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self._batch.stdin.write(name.encode("utf-8", "surrogateescape") + b"\n")
        self._batch.stdin.flush()
        header = self._batch.stdout.readline().decode("utf-8", "surrogateescape").split()
        if len(header) != 3:
            if not header:
                raise UsageError("git cat-file --batch ended")
            self._cache[name] = (None, None)
            return None, None
        data = self._batch.stdout.read(int(header[2]))
        self._batch.stdout.read(1)
        self._cache[name] = (header[0], data if header[1] == "blob" else None)
        return self._cache[name]

    def close(self) -> None:
        if self._batch is not None:
            self._batch.stdin.close()
            self._batch.wait()
            self._batch = None


class WorktreeSnapshot:
    label = "worktree"

    def __init__(self, root: Path) -> None:
        self.root = root

    def list(self, prefix: str) -> list:
        base = self.root / prefix
        out = []
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d != ".git"]
            for f in filenames:
                p = Path(dirpath) / f
                if p.is_file() and not p.is_symlink():
                    out.append(p.relative_to(self.root).as_posix())
        return sorted(out)

    def read(self, path: str) -> bytes | None:
        p = self.root / path
        return p.read_bytes() if p.is_file() else None


class GitSnapshot:
    """A git revision: ':' is the index, anything else a commit."""

    def __init__(self, git: Git, rev: str) -> None:
        self.git, self.rev = git, rev
        self.label = "index" if rev == ":" else rev[:7]
        self.files: dict = {}
        if rev == ":":
            raw = git.run("ls-files", "-s", "-z")
            for entry in filter(None, raw.split("\0")):
                meta, path = entry.split("\t", 1)
                mode, oid, stage = meta.split()
                if stage == "0" and mode.startswith("100"):
                    self.files[path] = oid
        elif rev:
            raw = git.run("ls-tree", "-r", "-z", rev)
            for entry in filter(None, raw.split("\0")):
                meta, path = entry.split("\t", 1)
                mode, kind, oid = meta.split()
                if kind == "blob" and mode.startswith("100"):
                    self.files[path] = oid

    def list(self, prefix: str) -> list:
        prefix = prefix.rstrip("/") + "/"
        return sorted(p for p in self.files if p.startswith(prefix))

    def read(self, path: str) -> bytes | None:
        oid = self.files.get(path)
        return None if oid is None else self.git.blob(oid)[1]


def load_config(snap) -> dict:
    raw = snap.read(CONFIG_PATH)
    if raw is None:
        data = {}
    else:
        try:
            data = yaml.load(raw.decode("utf-8"), Loader=_SafeLoader) or {}
        except (UnicodeDecodeError, yaml.YAMLError) as exc:
            raise UsageError(f"{CONFIG_PATH}: unreadable: {str(exc).splitlines()[0]}") from exc
    if not isinstance(data, dict):
        raise UsageError(f"{CONFIG_PATH}: not a mapping")
    unknown = set(data) - set(CONFIG_DEFAULTS)
    if unknown:
        raise UsageError(f"{CONFIG_PATH}: unknown key(s) {', '.join(sorted(map(str, unknown)))}")
    cfg = dict(CONFIG_DEFAULTS, **data)
    if not isinstance(cfg["id_pattern"], str):
        raise UsageError(f"{CONFIG_PATH}: id_pattern must be a string")
    for key in ("specs", "tests"):
        if not isinstance(cfg[key], list) or not all(isinstance(x, str) for x in cfg[key]):
            raise UsageError(f"{CONFIG_PATH}: {key} must be a list of strings")
    cfg["tests"] = [posixpath.normpath(root) for root in cfg["tests"]]  # './tests', 'tests/' and 'tests' are one root
    try:
        cfg["id_re"] = re.compile(cfg["id_pattern"])
        _token_re(cfg["id_re"].pattern)  # the test scan embeds the pattern; a global flag such as (?i) breaks that
    except re.error as exc:
        raise UsageError(f"{CONFIG_PATH}: id_pattern is not a regex usable inside a line: {exc}") from exc
    for root in cfg["tests"]:
        if root in (".", "..") or root.startswith("../") or root.startswith("/"):
            raise UsageError(f"{CONFIG_PATH}: tests root '{root}' must be a directory inside the project")
    return cfg


def check_id_pattern(cfg: dict, specs: dict) -> None:
    """The test scan finds an ID as a whole token of id_pattern inside a line; an anchored pattern (^R-\\d+$) matches
    the ID alone but never inside a line, so every test would read as naming no rule. Raise UsageError on that."""
    token = _token_re(cfg["id_re"].pattern)
    for name, sp in specs.items():
        for rid in sp.rules:
            if not token.search(f" {rid} "):
                raise UsageError(f"{CONFIG_PATH}: id_pattern '{cfg['id_pattern']}' does not find {name}#{rid} inside "
                                 "a line; drop anchors such as ^ and $")


def spec_name(path: str, cfg: dict) -> str | None:
    """The spec's name under docs/specs/ when the path is a configured spec."""
    if not path.startswith(SPECS_DIR):
        return None
    name = path[len(SPECS_DIR):]
    return name if any(fnmatch.fnmatchcase(name, g) for g in cfg["specs"]) else None


def task_basename_re() -> re.Pattern:
    schema = Path(_SCRIPTS_DIR).parent / "framework" / "task-schema.yaml"
    try:
        pattern = yaml.load(schema.read_text(encoding="utf-8"), Loader=_SafeLoader)["filename"]["task_basename"]
        return re.compile(pattern)
    except (OSError, KeyError, TypeError, re.error, yaml.YAMLError):
        return re.compile(r"^[0-9]+$")


TASK_STEM_RE = task_basename_re()


def task_key(path: str) -> tuple | None:
    """(key, archived) of a task file path, else None."""
    for prefix, archived in ((ARCHIVE_DIR, True), (TASKS_DIR, False)):
        if path.startswith(prefix):
            name = path[len(prefix):]
            if "/" in name or not name.endswith(".yaml"):
                return None
            stem = name[: -len(".yaml")]
            if TASK_STEM_RE.fullmatch(stem) and stem.isdigit():
                return int(stem), archived
            return None
    return None


def by_precedence(paths) -> list:
    """The file paths of one task, the copy that counts first: live (docs/tasks/) before archive; both readers use it."""
    return sorted(paths, key=lambda path: (path.startswith(ARCHIVE_DIR), path))


@dataclass
class Project:
    cfg: dict
    specs: dict  # name -> SpecParse (marked only)
    tasks: list
    load_findings: list
    snap: object

    def test_files(self) -> dict:
        """path -> text of every text file under the configured test roots."""
        files = {}
        for root in self.cfg["tests"]:
            for path in self.snap.list(root):
                data = self.snap.read(path)
                if data is not None and b"\0" not in data:
                    files[path] = data.decode("utf-8", "ignore")
        return files


def load_project(snap, cfg: dict) -> Project:
    findings, specs = [], {}
    for path in snap.list(SPECS_DIR):
        name = spec_name(path, cfg)
        if name is None:
            continue
        try:
            sp = parse_spec(name, snap.read(path).decode("utf-8"), cfg["id_re"])
        except (OSError, UnicodeDecodeError) as exc:
            findings.append(Finding("ERROR", "unreadable", name, None, None, str(exc).splitlines()[0]))
            continue
        if sp.marked:
            specs[name] = sp
    check_id_pattern(cfg, specs)
    tasks: dict = {}
    for path in by_precedence(snap.list(TASKS_DIR)):
        found = task_key(path)
        if found is None:
            continue
        key, archived = found
        if key in tasks:
            continue
        try:
            data = yaml.load(snap.read(path).decode("utf-8"), Loader=_SafeLoader)
            if not isinstance(data, dict):
                raise ValueError("not a mapping")
        except (OSError, UnicodeDecodeError, ValueError, yaml.YAMLError) as exc:
            findings.append(Finding("ERROR", "unreadable", path, None, None, str(exc).splitlines()[0]))
            continue
        tasks[key] = TaskRec(key, data, archived)
    return Project(cfg, specs, [tasks[k] for k in sorted(tasks)], findings, snap)


# ---------------------------------------------------------------------------------------------------------------
# History: the commit graph and, per rule and task, the commit that introduced the current value, found by
# walking back through same-value parents
# ---------------------------------------------------------------------------------------------------------------

TOP = "TOP"  # the snapshot (index or worktree) on top of HEAD


def _task_value(data: object) -> str:
    if not isinstance(data, dict):
        return "null"
    return json.dumps([data.get("covers"), data.get("acceptance_criteria")], sort_keys=True, default=str)


def _changed(cur: object, prevs: list) -> bool:
    """A commit changes a value when it differs from the value at every parent (a merge that keeps one side's value
    changes nothing)."""
    return all(p != cur for p in prevs)


class History:
    """Per rule and per task, the commit that introduced the current value, found by walking back from HEAD through
    same-value parents (a rule's first version is no change); the snapshot on top (TOP) is a child of HEAD. A task is
    stale unless the rule's commit is the task's commit or an ancestor of it and the rule's value at the task's commit
    is the current value."""

    def __init__(self, git: Git, cfg: dict) -> None:
        self.git, self.cfg = git, cfg
        self.index, self.parents, self.label = {}, {}, {}
        self.head = None
        if git.ok("rev-parse", "--verify", "-q", "HEAD^{commit}"):
            raw = git.run("rev-list", "--topo-order", "--reverse", "--format=%H %cI %P", "HEAD")
            for line in raw.splitlines():
                if line.startswith("commit "):
                    continue
                sha, date, *parents = line.split()
                self.index[sha], self.parents[sha] = len(self.index), parents
                self.label[sha] = f"{date} {sha[:7]}"
                self.head = sha
        self._parsed: dict = {}
        self._values: dict = {}
        self._seen: dict = {}
        self._touched_paths: dict = {}
        self._task_commits = None

    def seen(self, r: str, t: str) -> bool:
        """True when commit r is commit t or an ancestor of it (TOP sits on HEAD): t saw r's value."""
        if r == t:
            return True
        if r == TOP or r not in self.index:
            return False
        if t == TOP:
            return True
        if (r, t) not in self._seen:
            floor, stack, visited, found = self.index[r], [t], {t}, False
            while stack and not found:
                for p in self.parents.get(stack.pop(), []):
                    found = found or p == r
                    if p not in visited and self.index.get(p, -1) > floor:
                        visited.add(p)
                        stack.append(p)
            self._seen[(r, t)] = found
        return self._seen[(r, t)]

    def _rules(self, rev: str, path: str, name: str) -> dict | None:
        """The rules of the spec at rev:path; None when the file is missing."""
        oid, data = self.git.blob(f"{rev}:{path}")
        if oid is None:
            return None
        if oid not in self._parsed:
            try:
                self._parsed[oid] = parse_spec(name, data.decode("utf-8"), self.cfg["id_re"]).rules
            except UnicodeDecodeError:
                self._parsed[oid] = {}
        return self._parsed[oid]

    def _renames(self, *revs: str) -> dict:
        """new path -> old path of the specs git sees renamed between revs (or HEAD and the index / worktree)."""
        raw = self.git.run("diff", "-z", "--name-status", "-M", "--diff-filter=R", *revs, "--", SPECS_DIR)
        parts = raw.split("\0")
        return {parts[i + 2]: parts[i + 1] for i in range(0, len(parts) - 2, 3)}

    def _touched(self, path: str) -> set:
        """The commits whose file at path differs from some parent's; any other commit equals its first parent there."""
        if path not in self._touched_paths:
            self._touched_paths[path] = set(self.git.run("log", "--full-history", "--format=%H", "HEAD", "--",
                                                         path).split())
        return self._touched_paths[path]

    def rule_origin(self, name: str, path: str, rid: str) -> str | None:
        """The commit that introduced the current value (change_key) of rule rid of the spec `name`, which HEAD holds at
        path: walk back from HEAD through a parent with the same value (renames followed) to the first commit whose
        value differs from every parent's. None when the walk reaches the rule's first appearance (no change)."""
        here = self._rules(self.head, path, name) or {}
        if rid not in here:
            return None
        value, sha = here[rid].change_key, self.head
        while True:
            parents = self.parents.get(sha, [])
            if sha not in self._touched(path):
                if not parents:
                    return None
                sha = parents[0]
                continue
            step, existed = None, False
            for parent in parents:
                ppath, prev = path, self._rules(parent, path, name)
                if prev is None:
                    old = self._renames(parent, sha).get(path)
                    if old is not None:
                        ppath, prev = old, self._rules(parent, old, name)
                if prev and rid in prev:
                    existed = True
                    if prev[rid].change_key == value:
                        step = (parent, ppath)
                        break
            if step is None:
                return sha if existed else None
            sha, path = step

    def rule_value_at(self, name: str, path: str, rid: str, commit: str) -> tuple | None:
        """change_key of rule rid at commit, the spec found at HEAD's path or the path git sees renamed to it."""
        rules = self._rules(commit, path, name)
        if rules is None:
            old = self._renames(commit, self.head).get(path)
            rules = self._rules(commit, old, name) if old is not None else None
        return rules[rid].change_key if rules and rid in rules else None

    def rule_changes(self, name: str, top: SpecParse | None, top_renames: dict, current: dict | None = None) -> dict:
        """(name, id) -> the commit that introduced each rule's current value (TOP when the snapshot changed it);
        current[(name, id)] receives (current change_key, HEAD path)."""
        if self.head is None:
            return {}
        path = SPECS_DIR + name
        if top is not None and self.git.blob(f"{self.head}:{path}")[0] is None and path in top_renames:
            path = top_renames[path]
        prev = self._rules(self.head, path, name) or {}
        out = {}
        for rid, rule in (top.rules if top is not None else prev).items():
            if rid not in prev:
                continue  # a first version is no change
            commit = TOP if prev[rid].change_key != rule.change_key else self.rule_origin(name, path, rid)
            if current is not None:
                current[(name, rid)] = (rule.change_key, path)
            if commit is not None:
                out[(name, rid)] = commit
        return out

    def task_commits(self) -> dict:
        """key -> ({sha}, {file name}) of the commits that touched docs/tasks/N.yaml or docs/tasks/archive/N.yaml
        (merges against each parent); one git log over both directories."""
        if self._task_commits is None:
            self._task_commits = {}
            if self.head is not None:
                raw = self.git.run("log", "--full-history", "-m", "--format=@%H", "--name-only", "--no-renames",
                                   "--", TASKS_DIR)
                sha = None
                for line in raw.splitlines():
                    if line.startswith("@"):
                        sha = line[1:]
                    elif line.strip() and sha:
                        found = task_key(line.strip())
                        if found:
                            shas, names = self._task_commits.setdefault(found[0], (set(), set()))
                            shas.add(sha)
                            names.add(line.strip().rsplit("/", 1)[1])
        return self._task_commits

    def _task_value_at(self, rev: str, paths: list) -> str | None:
        """covers and acceptance of the copy that counts at rev; 'null' when absent, None when unreadable."""
        for path in paths:
            oid, data = self.git.blob(f"{rev}:{path}")
            if oid is not None:
                if oid not in self._values:
                    try:
                        self._values[oid] = _task_value(yaml.load(data.decode("utf-8"), Loader=_SafeLoader))
                    except (UnicodeDecodeError, yaml.YAMLError):
                        self._values[oid] = None
                return self._values[oid]
        return "null"

    def task_change(self, key: int, top: TaskRec | None) -> str | None:
        """The commit that introduced the task's current covers/acceptance (TOP when the snapshot differs from HEAD):
        walk back from HEAD through a parent with the same value to the first commit whose value differs from every
        parent's (a task's creation counts, parent value 'null'; an unreadable parent differs)."""
        if self.head is None:
            return None
        shas, names = self.task_commits().get(key, (set(), set()))
        paths = by_precedence({d + n for d in (TASKS_DIR, ARCHIVE_DIR) for n in names})
        value = self._task_value_at(self.head, paths)
        if top is not None and _task_value(top.data) != value:
            return TOP
        if value is None or value == "null":
            return None
        sha = self.head
        while True:
            parents = self.parents.get(sha, [])
            if sha not in shas and parents:
                sha = parents[0]
                continue
            same = next((p for p in parents if self._task_value_at(p, paths) == value), None)
            if same is None:
                return sha
            sha = same

    def ranks(self, project: Project, top_is_snapshot: bool, top_renames: dict | None = None) -> Ranks:
        rule, task, current = {}, {}, {}
        for name, sp in project.specs.items():
            rule.update(self.rule_changes(name, sp if top_is_snapshot else None, top_renames or {}, current))
        for t in project.tasks:
            if t.placing and t.data.get("covers"):
                commit = self.task_change(t.key, t if top_is_snapshot else None)
                if commit is not None:
                    task[t.key] = commit
        def fits(spec: str, rid: str, commit: str) -> bool:
            if commit == TOP or (spec, rid) not in current:
                return True
            value, path = current[(spec, rid)]
            return self.rule_value_at(spec, path, rid, commit) == value

        return Ranks(rule, task, {**self.label, TOP: project.snap.label}, self.seen, fits)


# ---------------------------------------------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------------------------------------------

def _git_top(git: Git) -> bool:
    """True when the cwd is the top level of a git work tree."""
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return r.returncode == 0 and os.path.realpath(r.stdout.strip()) == os.path.realpath(os.getcwd())


def _emit(lines: list) -> None:
    for line in lines:
        print(line)


def _exit_code(findings: list) -> int:
    return 1 if any(f.level == "ERROR" for f in findings) else 0


def run_worktree(git: Git, task: int | None) -> int:
    snap = WorktreeSnapshot(Path.cwd())
    cfg = load_config(snap)
    proj = load_project(snap, cfg)
    if task is not None and task not in {t.key for t in proj.tasks}:
        raise UsageError(f"no task {task} in {TASKS_DIR} or {ARCHIVE_DIR}")
    if not proj.specs and not proj.load_findings:
        print(f"NOTE no spec under {SPECS_DIR} carries a rule marker; nothing to check")
        return 0
    ranks, notes = None, []
    if _git_top(git):
        history = History(git, cfg)
        ranks = history.ranks(proj, True, history._renames("HEAD") if history.head else {})
    else:
        notes.append("NOTE stale skipped: the cwd is not the top level of a git repository")
    findings = proj.load_findings + analyze(proj.specs, proj.tasks, cfg["id_re"], proj.test_files(), ranks, task)
    if task is not None:
        findings = [f for f in findings if f.task == task]
    _emit(notes + [f.line() for f in findings])
    return _exit_code(findings)


def run_staged(git: Git) -> int:
    if not _git_top(git):
        raise UsageError("--staged runs from the top level of a git repository")
    staged = git.run("diff", "--cached", "--name-only", "--no-renames").splitlines()
    index = GitSnapshot(git, ":")
    cfg = load_config(index)
    if not any(spec_name(p, cfg) or p == CONFIG_PATH or task_key(p) for p in staged):
        return 0
    has_head = git.ok("rev-parse", "--verify", "-q", "HEAD^{commit}")
    proj_i = load_project(index, cfg)
    proj_h = load_project(GitSnapshot(git, "HEAD"), cfg) if has_head else None
    if not proj_i.specs and not (proj_h and proj_h.specs):
        return 0
    history = History(git, cfg)
    found = proj_i.load_findings + analyze(proj_i.specs, proj_i.tasks, cfg["id_re"], proj_i.test_files(),
                                           history.ranks(proj_i, True, history._renames("--cached", "HEAD")
                                                         if has_head else {}))
    before = set()
    if proj_h is not None:
        before = {f.identity for f in proj_h.load_findings + analyze(
            proj_h.specs, proj_h.tasks, cfg["id_re"], proj_h.test_files(), history.ranks(proj_h, False))}
    new = [f for f in found if f.identity not in before]
    _emit([f.line() for f in new])
    unchanged = len(found) - len(new)
    if unchanged:
        print(f"NOTE {unchanged} findings stand unchanged at HEAD; run python3 "
              f"{os.path.abspath(__file__)} for the list")
    return _exit_code(new)


def run_rev(git: Git, spec: str) -> int:
    if ".." not in spec or "..." in spec:
        raise UsageError(f"--rev expects A..B (B empty: the worktree), got '{spec}'")
    a, b = spec.split("..", 1)
    if not a:
        raise UsageError("--rev needs a start revision A in A..B")
    if not _git_top(git):
        raise UsageError("--rev runs from the top level of a git repository")
    a_sha = git.run("rev-parse", "--verify", a + "^{commit}").strip()
    snap_b = (GitSnapshot(git, git.run("rev-parse", "--verify", b + "^{commit}").strip()) if b
              else WorktreeSnapshot(Path.cwd()))
    cfg = load_config(snap_b)
    proj_a, proj_b = load_project(GitSnapshot(git, a_sha), cfg), load_project(snap_b, cfg)
    if not proj_a.specs and not proj_b.specs:
        print(f"NOTE no spec under {SPECS_DIR} carries a rule marker at {a} or {b or 'the worktree'}")
        return 0
    changes = rev_changes(proj_a.specs, proj_b.specs, proj_b.tasks, cfg["id_re"])
    _emit([f.line() for f in changes])  # the rule and task lines first; the test scan follows
    index_a = index_tests(proj_a.test_files(), cfg["id_re"])
    index_b = index_tests(proj_b.test_files(), cfg["id_re"])
    tests = rev_tests(changes, proj_b.specs, index_a, index_b)
    _emit([f.line() for f in tests])
    print(f"NOTE tests {', '.join(cfg['tests'])}: {len(index_b)} text files under the test roots at {snap_b.label}, "
          f"{len(unlinked_tests(index_b, proj_b.specs))} name no rule")
    placement = proj_b.load_findings + analyze(proj_b.specs, proj_b.tasks, cfg["id_re"])
    _emit([f.line() for f in placement])
    return _exit_code(changes + tests + placement)


def main(argv: list | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--task", type=int, metavar="N", help="findings about task N (the close report)")
    mode.add_argument("--staged", action="store_true", help="pre-commit: index findings new against HEAD")
    mode.add_argument("--rev", metavar="A..B", help="spec change A..B; B empty means the worktree")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code else 0
    git = Git()
    try:
        if args.staged:
            return run_staged(git)
        if args.rev is not None:
            return run_rev(git, args.rev)
        return run_worktree(git, args.task)
    except UsageError as exc:
        print(f"spec_coverage: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # an uncaught error must not read as exit 1 (findings)
        print(f"spec_coverage: internal error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    finally:
        git.close()


if __name__ == "__main__":
    sys.exit(main())
