#!/usr/bin/env python3
"""doc_structure.py — the document-structure check of the spec carriers
(framework/spec-engineering-implementation-specs.md §Convention: spec carriers), introduced as a ratchet.

CLI (run from the project root; consistency_check.py is the entry and this module the contract):
  python3 $FRAMEWORK_DIR/scripts/consistency_check.py --check doc-structure
      [--project-file PATH] [--json | --write-baseline | --prune-baseline]

Project file (default docs/doc-structure.json; a missing file means the defaults and no baseline key):
  {"schema_version": 1, "config": {<key>: <value>}, "baseline": [{"id", "count", "rule", "path", "detail"}]}
Config keys (each overrides its default; an unknown key is an error):
  register           null: the .md path on a line of the intent's `## Context` that says "register",
                     else docs/specs/SPEC-MAP.md
  registers          []: extra registers (an architecture reading map, say), read like the register
  navigation         null: the files the intent's `## Context` names whose name contains "navigation", plus
                     navigation.md, context/navigation.md, context/NAVIGATION.md where they exist
  spec_dirs          ["docs/specs"]          architecture_dirs  ["docs/architecture"]
  working_paths      ["docs/build/", "docs/tasks/"]
  draft_markers      ["draft", "annex"]      (file-name substrings, case-insensitive)
  authority_markers  ["leading", "source of truth", "SoT", "authoritative", "normative", "binding", "führend",
                      "maßgeblich", "verbindlich"]   (words, case-insensitive)
  amendment_markers  regexes, case-insensitive, replacing the defaults: a heading whose amendment, addendum,
                     nachtrag or erratum (plural s, compounds) ends it or meets a version, number or ( ) [ ] : — – -;
                     ADDED|MODIFIED|REMOVED|RENAMED Requirements; supersedes|replaces
                     followed by §, v<digit> or section; ersetzt followed by §, v<digit> or Abschnitt
  changelog_headings ["change\\s*log", "änderungs(historie|protokoll)", "history"]: regexes, case-insensitive,
                     replacing the defaults; a section under such a heading is exempt from (c)
  decision_prefixes  {}: ID prefix (its letters) -> globs of the documents that own it
  adr_dir            "docs/decisions"        adr_cited_from  []: globs of files whose ADR names count as citations
  task_name_pattern  "(^|[-_])task[-_]?\\d+" (case-insensitive)
  structure_document "docs/STRUCTURE.md"
  Globs match root-relative paths: '**' spans any number of segments, '*' and '?' stay in one.

Rules: a-unregistered, a-unresolved, a-no-register (register completeness); b-route (a route leads with a working
record, draft or annex); b-authority (a durable file cites a working record as authority; other citations are
evidence, listed in the JSON report and never baselined); c-amendment; d-reuse, d-prefix (decision IDs);
e-unresolved, e-superseded, e-uncited (ADR citations); f-task-name; g-lifetime.

Ratchet: a violation's identity is <rule>:<path>:<subject>, free of line numbers; the baseline counts occurrences per
identity. More occurrences than counted are new; fewer are fixed and must leave the baseline. --prune-baseline lowers
counts to what is found and drops entries at 0, never adds, then prints the report. --write-baseline writes the
current violations only while the project file has no baseline key. Any other addition is a hand edit whose commit
quotes the user's approval.

Report: text is NEW <rule> <path>:<line>: <message>, FIXED <id>: ..., NOTE: ..., then one summary line. --json:
  {"schema_version": 1, "root", "register", "violations": [{"id", "rule", "path", "line", "message", "baselined"}],
   "fixed": [{"id", "rule", "path", "baselined_count", "found_count"}], "evidence": [{"path", "line", "target"}],
   "notes": [...], "files_source": "git" | "walk", "unevaluated": [{"id", "rule", "path", "reason"}],
   "summary": {"new", "fixed", "baselined", "unevaluated", "evidence", "by_rule"}}
Exit codes: 0 every violation baselined and every entry still occurs; 1 a new violation or a fixed entry;
2 configuration or input the check cannot run without ("ERROR doc-structure: <reason>" on stderr, no report).

Library (stdlib only): build_report, render_text, render_json, exit_code, write_baseline, prune_baseline,
declared_register, register_rows, register_members, cell_path, register_key, DocStructureError.

Contract details:
- (a) counts every spec and architecture *.md except README.md files and the registers. A file is registered when
  it is the path a register table row's first cell names (a link, or a bare name as <register folder>/<name>.md
  when that file exists) or a register list item's first reference: register_members, which board-depth uses too.
  register_key is a display key only.
- (b) a route's later working-record reference is a b-route when an authority word stands in its own clause (between
  the nearest ';', '|' or sentence end); the working path itself may lead. b-authority reads the intent, the spec and
  architecture Markdown and the files with CODE_SUFFIXES (.py .sh .js .mjs .ts) outside the working paths.
- (d) a reused ID's identity is d-reuse::<ID>, inside one spine d-reuse:<spine>:AD-<n>; one occurrence per extra
  definition, reported where it stands.
- (g) fires only when Git history deletes a file under a build working path; a section passes on its own body.
- Whole-file findings carry line 0. by_rule counts all violations, baselined ones included. Counted occurrences are
  matched in (path, line) order, so a NEW line may name an older occurrence of the same identity.
- Unevaluated: an identity whose file was not read or parsed, whose rule did not run, or rule (g) on a shallow
  history. It is a NOTE, neither fixed nor new, and prune keeps it. A degraded run (no Git facts; files walked)
  leaves every baseline identity unevaluated and refuses write and prune with exit 2.
- --write-baseline prints "doc-structure: baseline written, <n> entries (<path>)" and exits 0; it refuses (exit 2,
  file unchanged) once a baseline key exists, [] included. Write and prune always emit the key. --prune-baseline
  exits like the check. A --project-file that does not exist is exit 2, except under --write-baseline: the approval
  point of the ratchet is the committed project file a project's gate names.
- declared_register reads only schema_version and config, so a baseline slip does not stop board-depth.
"""

from __future__ import annotations

import ast
import io
import json
import os
import posixpath
import re
import subprocess
import tokenize
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

PROJECT_FILE = "docs/doc-structure.json"
DEFAULT_REGISTER = "docs/specs/SPEC-MAP.md"
INTENT = "intent.md"
CODE_SUFFIXES = (".py", ".sh", ".js", ".mjs", ".ts")
RULES = ("a-unregistered", "a-unresolved", "a-no-register", "b-route", "b-authority", "c-amendment", "d-reuse",
         "d-prefix", "e-unresolved", "e-superseded", "e-uncited", "f-task-name", "g-lifetime")

_DEFAULTS: dict = {
    "register": None, "registers": [], "navigation": None,
    "spec_dirs": ["docs/specs"], "architecture_dirs": ["docs/architecture"],
    "working_paths": ["docs/build/", "docs/tasks/"], "draft_markers": ["draft", "annex"],
    "authority_markers": ["leading", "source of truth", "SoT", "authoritative", "normative", "binding", "führend",
                          "maßgeblich", "verbindlich"],
    "amendment_markers": [r"^\s{0,3}#{1,6}\s.*?(amendment|addend(?:um|a)|nachtr(?:ag|äge)|errat(?:um|a))s?"
                          r"(?=\s*$|\s*v?\d|\s*[()\[\]:—–-])",
                          r"^\s{0,3}#{1,6}\s+(ADDED|MODIFIED|REMOVED|RENAMED)\s+Requirements",
                          r"\b(supersedes|replaces)\s+(§|v\d|section)", r"\bersetzt\s+(§|v\d|abschnitt)"],
    "changelog_headings": [r"change\s*log", r"änderungs(historie|protokoll)", r"history"],
    "decision_prefixes": {}, "adr_dir": "docs/decisions", "adr_cited_from": [],
    "task_name_pattern": r"(^|[-_])task[-_]?\d+", "structure_document": "docs/STRUCTURE.md",
}
_KINDS = {"register": "str?", "navigation": "list?", "decision_prefixes": "map", "adr_dir": "str",
          "task_name_pattern": "str", "structure_document": "str"}
_ENTRY_KEYS = ("id", "count", "rule", "path", "detail")

_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_HEADING = re.compile(r"^ {0,3}(#{1,6})\s+(.*?)(?:\s+#+)?\s*$")
_LINK = re.compile(r"!?\[(?:[^\]\\]|\\.)*\]\(\s*(<[^>]*>|[^)\s]+)(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")
_REFDEF = re.compile(r"^ {0,3}\[[^\]]+\]:\s*(<[^>]*>|\S+)")
_TICK = re.compile(r"`([^`]+)`")
_SCHEME = re.compile(r"^(?:[A-Za-z][A-Za-z0-9+.-]*:|//)")
_SEP = re.compile(r"^\|\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?$")
_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
_SPLIT = re.compile(r"[^\s`'\"]+")
_LINE_SUFFIX = re.compile(r":\d+(?:-\d+)?$")
_EXT = re.compile(r"[^./]\.[A-Za-z0-9]+$")
_TEMPLATE = frozenset("<>{}*?$%()[]|")
_ID = re.compile(r"([A-Za-z]+-?\d+[a-z]?)(?=[\s:—–-]|$)")
_FIELD = re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?(Binds|Rule|Settled|Prevents)(?:\*\*)?\s*:")
_STATUS = re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?Status(?:\*\*)?\s*:(?:\*\*)?\s*(.*)", re.IGNORECASE)
_ADR_CITE = re.compile(r"\bADR-0*(\d+)\b")
_ADR_FILE = re.compile(r"ADR-0*(\d+).*\.md$")
_LIFETIME = re.compile(r"\b(lifetimes?|keep(s|ing)?|kept|delet(e|es|ed|ing)|remov(e|es|ed|ing)|lebensdauer|behalten"
                       r"|löschen|gelöscht)\b", re.IGNORECASE)
_CLAUSE = re.compile(r"[;|]|(?<!\b\w)\.(?=\s|$)")  # a '.' after one letter (e.g., i.e.) ends no clause
_SKIP_DIRS = frozenset({"node_modules", "venv", "__pycache__"})


class DocStructureError(Exception):
    """The check cannot run: configuration or input it needs is unreadable or invalid (exit 2)."""


# --- Markdown and path helpers -------------------------------------------------------------------------------


def _fenced(lines: list[str]):
    """(line number, text) of the lines outside fenced code blocks; fence lines themselves are left out."""
    fence = None
    for no, text in enumerate(lines, 1):
        m = _FENCE.match(text)
        if fence is None:
            if m:
                fence = m.group(1)
                continue
            yield no, text
        elif m and text.strip() == m.group(1) and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
            fence = None


def _headings(lines: list[tuple[int, str]]) -> list[tuple[int, int, str]]:
    """(index into lines, level, title) of every heading."""
    return [(i, len(m.group(1)), m.group(2).strip()) for i, (_, text) in enumerate(lines)
            if (m := _HEADING.match(text))]


def _leaves(lines: list[tuple[int, str]]):
    """(title, the heading's own lines): a heading and its body up to the next heading of any level."""
    heads = _headings(lines)
    for k, (i, _, title) in enumerate(heads):
        yield title, lines[i:heads[k + 1][0] if k + 1 < len(heads) else len(lines)]


def _sections(lines: list[tuple[int, str]]):
    """(title, the section's lines): a heading and its body up to the next heading of the same or a higher level."""
    heads = _headings(lines)
    for k, (i, level, title) in enumerate(heads):
        end = next((j for j, lv, _ in heads[k + 1:] if lv <= level), len(lines))
        yield title, lines[i:end]


def _norm(path: str) -> str:
    return posixpath.normpath(path.replace("\\", "/")).lstrip("/")


def _target(raw: str) -> str:
    """A link target as written, without angle brackets."""
    return raw[1:-1].strip() if raw.startswith("<") and raw.endswith(">") else raw


def _clean(target: str) -> str:
    """The path a target names: anchor stripped, percent-encoding decoded."""
    return unquote(target.split("#", 1)[0])


def _refs(text: str) -> list[tuple[int, int, str, str]]:
    """(start, end, kind, target as written) of the links and backticked spans of one line, in order."""
    out, spans = [], []
    for m in _LINK.finditer(text):
        out.append((m.start(), m.end(), "link", _target(m.group(1))))
        spans.append(m.span())
    if m := _REFDEF.match(text):
        out.append((m.start(), m.end(), "link", _target(m.group(1))))
        spans.append(m.span())
    for m in _TICK.finditer(text):
        if not any(a <= m.start() < b for a, b in spans):
            out.append((m.start(), m.end(), "tick", m.group(1).strip()))
    return sorted(out)


def _tokens(text: str):
    """Plain tokens of a text: split at whitespace, quotes and backticks, wrapper punctuation, anchors and line
    suffixes removed; (start, end, token)."""
    for m in _SPLIT.finditer(text):
        tok = m.group(0).lstrip("([{<*_").rstrip(")]}>*_.,;:!?")
        tok = _LINE_SUFFIX.sub("", tok.split("#", 1)[0] if "#" in tok[1:] else tok)
        if tok:
            yield m.start(), m.end(), tok


def _bound(authority, text: str, start: int, end: int) -> bool:
    """An authority word in the reference's own clause (between the nearest ';', '|' or sentence end around it),
    outside the reference itself."""
    head = max((m.end() for m in _CLAUSE.finditer(text, 0, start)), default=0)
    tail = _CLAUSE.search(text, end)
    return bool(authority and authority.search(text[head:start] + " " + text[end:tail.start() if tail else len(text)]))


def _path_form(tok: str) -> bool:
    """LD-A: no whitespace, template or pattern character or URL scheme; and either a '/' with a last segment that
    has an extension or a trailing '/', or a '.md' ending."""
    if not tok or any(c.isspace() for c in tok) or _TEMPLATE.intersection(tok) or _SCHEME.match(tok):
        return False
    if tok.endswith(".md"):
        return True
    return "/" in tok and (tok.endswith("/") or bool(_EXT.search(tok.rsplit("/", 1)[-1])))


def _glob(pattern: str) -> re.Pattern:
    """LD-F: '**' spans any number of segments, including zero; '*' and '?' stay inside one segment."""
    out, parts = "", pattern.split("/")
    for i, part in enumerate(parts):
        last = i == len(parts) - 1
        if part == "**":
            out += ".*" if last else "(?:[^/]+/)*"
            continue
        out += "".join("[^/]*" if c == "*" else "[^/]" if c == "?" else re.escape(c) for c in part)
        out += "" if last else "/"
    return re.compile(out)


def _context_lines(root: Path) -> list[tuple[int, str]]:
    """The lines of the intent's `## Context` section, outside fences; [] when it is missing or unreadable."""
    try:
        lines = list(_fenced((root / INTENT).read_text(encoding="utf-8").splitlines()))
    except (OSError, UnicodeDecodeError):
        return []
    for title, sec in _sections(lines):
        if title.lower() == "context" and _HEADING.match(sec[0][1]).group(1) == "##":
            return sec[1:]
    return []


def _declared(root: Path, cfg: dict) -> str:
    if cfg["register"]:
        return _norm(cfg["register"])
    for _, text in _context_lines(root):
        if "register" in text.lower():
            for *_, raw in _refs(text):
                if _clean(raw).endswith(".md") and not _SCHEME.match(raw):
                    return _norm(_clean(raw))
    return DEFAULT_REGISTER


# --- Public register helpers (board-depth reads these) -------------------------------------------------------


def _read_lines(path: Path) -> list[tuple[int, str]]:
    try:
        return list(_fenced(path.read_text(encoding="utf-8").splitlines())) if path.exists() else []
    except (OSError, UnicodeDecodeError) as exc:
        raise DocStructureError(f"register {path} cannot be read: {exc}") from exc


def register_rows(path) -> list[dict]:
    """One row per table body line outside code fences: {cells, line, section}. The header is the line before a
    '|---' separator; section is the nearest preceding '## ' heading ('' when none). A missing file gives []."""
    return _table_rows(_read_lines(Path(path)))


def _table_rows(lines: list[tuple[int, str]]) -> list[dict]:
    rows, section, body = [], "", False
    for no, line in lines:
        if line.startswith("## "):
            section = line.strip("# ").strip()
        s = line.strip()
        if _SEP.match(s):
            body = True
        elif body and s.startswith("|"):
            inner = s[1:-1] if s.endswith("|") and not s.endswith("\\|") else s[1:]
            rows.append({"cells": [c.strip() for c in re.split(r"(?<!\\)\|", inner)], "line": no,
                         "section": section})
        else:
            body = False
    return rows


def register_key(cell: str) -> str:
    """A display key: a link's target stem (anchor stripped), else the path stem of text ending '.md' or holding '/',
    else the stripped text. Membership is register_members'."""
    if m := _LINK.search(cell):
        target = _clean(_target(m.group(1)))
        return PurePosixPath(target).stem if target else ""
    text = cell.replace("`", "").strip()
    return PurePosixPath(text).stem if text.endswith(".md") or "/" in text else text


def cell_path(root, register, cell: str, _ctx=None) -> str | None:
    """The root-relative path a register cell names: its first reference (resolved from the register's folder, then
    the root), else a bare name as <register folder>/<name>.md when that file exists; None otherwise."""
    ctx = _ctx or _Ctx(Path(root).resolve(), dict(_DEFAULTS))
    rel = Path(os.path.relpath(Path(register).resolve(), ctx.root)).as_posix()
    if refs := list(_item_refs(ctx, rel, cell)):
        return refs[0][3]
    name = cell.replace("`", "").replace("*", "").strip()  # every reference filtered out: a bare name
    bare = posixpath.normpath(posixpath.join(posixpath.dirname(rel), name if name.endswith(".md") else name + ".md"))
    return bare if name and not bare.startswith("../") and ctx.exists(bare) else None


def register_members(root, register, _ctx=None) -> dict[str, dict]:
    """The one register membership: {path named by a table row's first cell or a list item's first reference: row}.
    A list item's row is {cells: [its text], line, section: ''}. Raises DocStructureError on an undecodable file."""
    rows = register_rows(register)
    rows += [{"cells": [_ITEM.sub("", text)], "line": no, "section": ""} for no, text in _read_lines(Path(register))
             if _ITEM.match(text) and _refs(text)]
    members: dict = {}
    for row in rows:
        if path := cell_path(root, register, row["cells"][0], _ctx):
            members.setdefault(path, row)
    return members


def declared_register(root, project_file=None) -> Path:
    """The register's absolute path, whether or not it exists: the project file's `register`, else the intent's
    `## Context` line that says "register", else docs/specs/SPEC-MAP.md. Reads only schema_version and config."""
    root = Path(root).resolve()
    path, raw = _read_project(root, project_file)
    return root / _declared(root, _config(path, raw))


# --- Project file --------------------------------------------------------------------------------------------


def _project_path(root: Path, project_file) -> Path:
    return root / (project_file or PROJECT_FILE)


def _read_project(root: Path, project_file=None, missing_ok: bool = False) -> tuple[Path, dict]:
    """(path, raw object, {} when absent); a missing explicit project file is an error unless missing_ok."""
    path = _project_path(root, project_file)
    if not path.exists():
        if project_file and not missing_ok:
            raise DocStructureError(f"{path}: the project file named does not exist")
        return path, {}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        raise DocStructureError(f"{path}: not readable as JSON: {exc}") from exc
    if not isinstance(raw, dict):
        raise DocStructureError(f"{path}: not a JSON object")
    if unknown := sorted(set(raw) - {"schema_version", "config", "baseline"}):
        raise DocStructureError(f"{path}: unknown key(s) {', '.join(unknown)}")
    return path, raw


def _config(path: Path, raw: dict) -> dict:
    """The merged config of a raw project object ({} for an absent file); raises on invalid input."""
    version = raw.get("schema_version", 1)
    if type(version) is not int or version != 1 or (raw and "schema_version" not in raw):
        raise DocStructureError(f"{path}: schema_version must be 1, not {raw.get('schema_version')!r}")
    config = raw.get("config", {})
    if not isinstance(config, dict):
        raise DocStructureError(f"{path}: config is not an object")
    if unknown := sorted(set(config) - set(_DEFAULTS)):
        raise DocStructureError(f"{path}: unknown config key(s) {', '.join(unknown)}")
    for key, value in config.items():
        kind = _KINDS.get(key, "list")
        strs = isinstance(value, list) and all(isinstance(v, str) for v in value)
        ok = {"str?": value is None or isinstance(value, str), "str": isinstance(value, str),
              "list?": value is None or strs, "list": strs,
              "map": isinstance(value, dict) and all(isinstance(v, list) and all(isinstance(g, str) for g in v)
                                                     for v in value.values())}[kind]
        if not ok:
            raise DocStructureError(f"{path}: config {key} has the wrong type ({kind.rstrip('?')} expected)")
    cfg = {**_DEFAULTS, **config}
    try:
        for rx in [*cfg["amendment_markers"], *cfg["changelog_headings"], cfg["task_name_pattern"]]:
            re.compile(rx)
    except re.error as exc:
        raise DocStructureError(f"{path}: invalid regex in config: {exc}") from exc
    return cfg


def _load_project(root: Path, project_file=None, missing_ok: bool = False) -> tuple[Path, dict, list, dict]:
    """(path, merged config, baseline entries, raw object); raises DocStructureError on invalid input."""
    path, raw = _read_project(root, project_file, missing_ok)
    cfg, baseline = _config(path, raw), raw.get("baseline", [])
    if not isinstance(baseline, list):
        raise DocStructureError(f"{path}: baseline is not a list")
    seen = set()
    for entry in baseline:
        if (not isinstance(entry, dict) or set(entry) - set(_ENTRY_KEYS) or not isinstance(entry.get("id"), str)
                or type(entry.get("count")) is not int or entry["count"] < 1 or entry["id"] in seen):
            raise DocStructureError(f"{path}: invalid or duplicate baseline entry {entry!r}")
        seen.add(entry["id"])
    return path, cfg, baseline, raw


# --- Scan context --------------------------------------------------------------------------------------------


def _git_facts(root: Path, build_paths: list[str]):
    """L6: one source of git facts. (files, {build path: deleted in history}, None), or (None, None, note)."""
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")}
    try:
        out = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others",
                              "--exclude-standard"], env=env, capture_output=True, check=True, timeout=300).stdout
        deleted = {}
        for build in build_paths:
            log = subprocess.run(["git", "-C", str(root), "log", "--diff-filter=D", "-n", "1", "--format=%H", "--",
                                  build], env=env, capture_output=True, timeout=300)
            deleted[build] = log.returncode == 0 and bool(log.stdout.strip())
        shallow = subprocess.run(["git", "-C", str(root), "rev-parse", "--is-shallow-repository"], env=env,
                                 capture_output=True, timeout=300).stdout.strip() == b"true"
    except (OSError, subprocess.SubprocessError) as exc:
        reason = exc.stderr.decode(errors="replace").strip() if getattr(exc, "stderr", None) else str(exc)
        return None, None, f"git facts unavailable ({reason}); files walked, baseline entries not evaluated"
    files = sorted({os.fsdecode(p) for p in out.split(b"\0") if p})
    return (files, None, "shallow Git history; lifetime rule (g) not evaluated") if shallow else (files, deleted, None)


def _walk(root: Path, working: list[str]) -> list[str]:
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = Path(dirpath).relative_to(root).as_posix()
        rel_dir = "" if rel_dir == "." else rel_dir + "/"
        dirnames[:] = sorted(d for d in dirnames if not d.startswith(".") and d not in _SKIP_DIRS
                             and rel_dir + d not in working)
        files += [rel_dir + f for f in filenames]
    return sorted(files)


@dataclass
class _Occ:
    rule: str
    path: str
    line: int
    subject: str
    message: str
    key: str | None = None  # an identity whose path differs from the reported path (d-reuse::<ID>)

    @property
    def id(self) -> str:
        return self.key or f"{self.rule}:{self.path}:{self.subject}"


@dataclass
class _Ctx:
    root: Path
    cfg: dict
    files: list = field(default_factory=list)
    deleted: dict | None = None
    register: str = DEFAULT_REGISTER
    notes: list = field(default_factory=list)
    occ: list = field(default_factory=list)
    evidence: dict = field(default_factory=dict)
    cache: dict = field(default_factory=dict)
    skipped: dict = field(default_factory=dict)  # rule -> {path, or None for the whole rule: reason}
    degraded: str | None = None

    def __post_init__(self):
        cfg = self.cfg
        self.working = [_norm(w) for w in cfg["working_paths"]]
        self.durable_dirs = [_norm(d) for d in cfg["spec_dirs"] + cfg["architecture_dirs"]]
        self.authority = re.compile(r"\b(?:" + "|".join(re.escape(w) for w in cfg["authority_markers"]) + r")\b",
                                    re.IGNORECASE) if cfg["authority_markers"] else None
        self.amend = [re.compile(rx, re.IGNORECASE) for rx in cfg["amendment_markers"]]
        self.changelog = [re.compile(rx, re.IGNORECASE) for rx in cfg["changelog_headings"]]
        self.task_name = re.compile(cfg["task_name_pattern"], re.IGNORECASE)

    def add(self, rule: str, path: str, line: int, subject: str, message: str, key: str | None = None) -> None:
        self.occ.append(_Occ(rule, path, line, subject, message, key))

    def skip(self, rule: str, path: str | None, reason: str) -> None:
        self.skipped.setdefault(rule, {}).setdefault(path, reason)

    def unevaluated(self, rule: str, path: str) -> str | None:
        reasons = self.skipped.get(rule, {})
        return self.degraded or reasons.get(None) or reasons.get(path)

    def exists(self, rel: str) -> bool:
        key = ("exists", rel)
        if key not in self.cache:
            self.cache[key] = (self.root / rel).exists()
        return self.cache[key]

    def md(self, rel: str, *rules: str, whole: tuple = ()) -> list[tuple[int, str]] | None:
        key = ("md", rel)
        if key not in self.cache:
            try:
                self.cache[key] = list(_fenced((self.root / rel).read_text(encoding="utf-8").splitlines()))
            except (OSError, UnicodeDecodeError) as exc:
                self.notes.append(f"{rel} not read: {exc}")
                self.cache[key] = None
        if self.cache[key] is None:
            for rule in rules:
                self.skip(rule, rel, f"{rel} not read")
            for rule in whole:
                self.skip(rule, None, f"{rel} not read")
        return self.cache[key]

    def below(self, rel: str, strict: bool = True) -> bool:
        return any(rel.startswith(w + "/") or (not strict and rel == w) for w in self.working)

    def under(self, rel: str, dirs: list[str]) -> bool:
        return any(rel.startswith(d + "/") for d in dirs)

    def resolve(self, citing: str, target: str, fallback: bool = True, need_file: bool = False) -> str | None:
        """LD-B: against the citing file's folder, then the root. The first that exists (a file when need_file),
        else (unless need_file) the first below a working path, else the first."""
        target = target.replace("\\", "/")
        if target.startswith("/"):
            cands = [target.lstrip("/")]
        else:
            cands = [posixpath.join(posixpath.dirname(citing), target)] + ([target] if fallback else [])
        cands = [c for c in map(posixpath.normpath, cands) if c != ".." and not c.startswith("../")]
        if need_file:
            return next((c for c in cands if (self.root / c).is_file()), None)
        return next((c for c in cands if self.exists(c)), None) or next(
            (c for c in cands if self.below(c, strict=False)), cands[0] if cands else None)

    def spec_files(self) -> list[str]:
        """Spec and architecture *.md files, without the registers and README files."""
        skip = {self.register, *(_norm(r) for r in self.cfg["registers"])}
        return [f for f in self.files if f.endswith(".md") and self.under(f, self.durable_dirs)
                and f not in skip and posixpath.basename(f).lower() != "readme.md"]

    def route_files(self) -> list[str]:
        key = ("routes",)
        if key in self.cache:
            return self.cache[key]
        nav = self.cfg["navigation"]
        if nav is None:
            nav = [_norm(_clean(raw)) for _, text in _context_lines(self.root) for *_, raw in _refs(text)
                   if "navigation" in posixpath.basename(_clean(raw)).lower() and not _SCHEME.match(raw)]
            nav += ["navigation.md", "context/navigation.md", "context/NAVIGATION.md"]
        out, seen = [], set()
        for rel in [self.register, *self.cfg["registers"], *nav]:
            rel, path = _norm(rel), self.root / _norm(rel)
            if not path.is_file():
                if rel in map(_norm, self.cfg["registers"] + (self.cfg["navigation"] or [])):
                    self.notes.append(f"{rel} is configured but does not exist")
                continue
            st = path.stat()
            if (st.st_dev, st.st_ino) not in seen:
                seen.add((st.st_dev, st.st_ino))
                out.append(rel)
        self.cache[key] = out
        return out

    def blocks(self) -> list[tuple[str, int, str, list, bool]]:
        """Decision blocks of the intent, spec and architecture files: (path, line, ID, lines, in a spine)."""
        key = ("blocks",)
        if key in self.cache:
            return self.cache[key]
        out = []
        fileset = set(self.files)
        for rel in ([INTENT] if INTENT in fileset else []) + self.spec_files():
            lines = self.md(rel, "d-prefix", "e-unresolved", "e-superseded", whole=("d-reuse", "e-uncited")) or []
            first = next((i for i, (_, t) in enumerate(lines) if t.startswith("## ")), len(lines))
            head = [t for _, t in lines[:first]]
            spine = any(t.startswith("Altitude:") for t in head) and any(t.startswith("Parent:") for t in head)
            for title, sec in _leaves(lines):
                m = _ID.match(title)
                if m and any(_FIELD.match(t) for _, t in sec[1:]):
                    out.append((rel, sec[0][0], m.group(1), sec, spine))
        self.cache[key] = out
        return out


# --- Rules ---------------------------------------------------------------------------------------------------


def _items(ctx: _Ctx, rel: str, rule: str) -> list[tuple[int, str]]:
    """The route items of a register or navigation file: table body rows, then list items (first line only)."""
    lines = ctx.md(rel, rule) or []
    return [(row["line"], " | ".join(row["cells"])) for row in _table_rows(lines)] + [
        (no, text) for no, text in lines if _ITEM.match(text)]


def _item_refs(ctx: _Ctx, rel: str, text: str):
    """(target as written, resolved path or None for a URL) of an item's references in order; the first leads."""
    for start, end, kind, raw in _refs(text):
        target = None if _SCHEME.match(raw) else ctx.resolve(rel, _clean(raw))
        if raw.startswith("#") or (kind == "tick" and not _path_form(raw) and not (target and ctx.exists(target))):
            continue  # LD-A: a backtick is a reference when it has path form or exists
        yield start, end, raw, target


def _rule_register(ctx: _Ctx) -> None:
    """(a) every spec and architecture file leads a row or item of a register; every register row resolves."""
    reg, specs = ctx.register, ctx.spec_files()
    if not ctx.exists(reg):
        if specs:
            ctx.add("a-no-register", reg, 0, "", "no register while spec or architecture files exist")
        return
    named = set()
    for rel in [reg, *(r for r in map(_norm, ctx.cfg["registers"]) if ctx.exists(r))]:
        named.update(register_members(ctx.root, ctx.root / rel, ctx))
        for row in register_rows(ctx.root / rel):
            for _, _, kind, raw in _refs(" | ".join(row["cells"])):
                if _SCHEME.match(raw) or raw.startswith("#") or (kind == "tick" and not _path_form(raw)):
                    continue
                target = ctx.resolve(rel, _clean(raw), fallback=kind == "tick")
                if target is None or not ctx.exists(target):
                    ctx.add("a-unresolved", rel, row["line"], raw, f"register row names {raw}, which does not "
                            "resolve")
    for spec in specs:
        if spec not in named:
            ctx.add("a-unregistered", spec, 0, reg, f"not named in the register {reg}")


def _rule_routes(ctx: _Ctx) -> None:
    """(b) the first reference of a route row or item is never a working record, draft or annex."""
    markers = [m.lower() for m in ctx.cfg["draft_markers"]]
    for rel in ctx.route_files():
        for no, text in _items(ctx, rel, "b-route"):
            for i, (start, end, raw, target) in enumerate(_item_refs(ctx, rel, text)):
                # A working path itself names where records live; a reference below it is a record.
                name = posixpath.basename(target or "").lower()
                if i == 0 and target and (ctx.below(target) or any(m in name for m in markers)):
                    ctx.add("b-route", rel, no, raw, f"route names {raw} as the leading source; a working "
                            "record, draft or annex never leads")
                elif i and target and ctx.below(target):
                    if _bound(ctx.authority, text, start, end):
                        ctx.add("b-route", rel, no, raw, f"route marks the working record {raw} as authority")
                    else:
                        ctx.evidence[(rel, no, raw)] = None


def _py_pieces(text: str):
    """LD-H: (line, text, is evidence) for string and comment tokens; bare string statements are evidence."""
    tree = ast.parse(text)
    ranges = [(n.lineno, n.end_lineno) for n in ast.walk(tree)
              if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str)]
    strings = {tokenize.STRING, getattr(tokenize, "FSTRING_MIDDLE", tokenize.STRING)}
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        if tok.type == tokenize.COMMENT:
            yield tok.start[0], tok.string, True
        elif tok.type in strings:
            doc = any(a <= tok.start[0] <= b for a, b in ranges)
            for i, part in enumerate(tok.string.split("\n")):
                yield tok.start[0] + i, part, doc


def _md_authority(ctx: _Ctx, rel: str) -> None:
    for no, text in ctx.md(rel, "b-authority") or []:
        found, blank = [], text
        for m in [*_LINK.finditer(text), *filter(None, [_REFDEF.match(text)])]:
            raw = _target(m.group(1))
            blank = blank[:m.start()] + " " * (m.end() - m.start()) + blank[m.end():]
            if not _SCHEME.match(raw) and not raw.startswith("#"):
                found.append((m.start(), m.end(), raw))
        found += [span for span in _tokens(blank) if _path_form(span[2])]
        for start, end, raw in found:
            target = ctx.resolve(rel, _clean(raw))
            if target and ctx.below(target):
                if _bound(ctx.authority, text, start, end):
                    ctx.add("b-authority", rel, no, raw, f"cites the working record {raw} as authority")
                else:
                    ctx.evidence[(rel, no, raw)] = None


def _code_authority(ctx: _Ctx, rel: str) -> None:
    try:
        text = (ctx.root / rel).read_text(encoding="utf-8")
        pieces = list(_py_pieces(text)) if rel.endswith(".py") else [
            (no, line, line.lstrip().startswith(("#", "//", "*", "/*")))
            for no, line in enumerate(text.splitlines(), 1)]
    except (OSError, UnicodeDecodeError, SyntaxError, ValueError, tokenize.TokenError) as exc:
        ctx.notes.append(f"{rel} skipped for (b): {type(exc).__name__}: {exc}")
        ctx.skip("b-authority", rel, f"{rel} not parsed")
        return
    for no, piece, evidence in pieces:
        for *_, tok in _tokens(piece):
            target = ctx.resolve(rel, tok, need_file=True) if _path_form(tok) else None
            if target and ctx.below(target):
                if evidence:
                    ctx.evidence[(rel, no, tok)] = None
                else:
                    ctx.add("b-authority", rel, no, tok, f"code reads the working record {tok}")


def _rule_authority(ctx: _Ctx) -> None:
    """(b) a durable file cites a working record as authority; other citations are evidence."""
    routes = set(ctx.route_files())
    for rel in ctx.files:
        if rel in routes or ctx.below(rel, strict=False):
            continue
        if rel == INTENT or (rel.endswith(".md") and ctx.under(rel, ctx.durable_dirs)):
            _md_authority(ctx, rel)
        elif rel.endswith(CODE_SUFFIXES):
            _code_authority(ctx, rel)


def _rule_amendment(ctx: _Ctx) -> None:
    """(c) no amendment marker outside a changelog section."""
    for rel in ctx.spec_files():
        changelog = None
        for no, text in ctx.md(rel, "c-amendment") or []:
            if h := _HEADING.match(text):
                if changelog is not None and len(h.group(1)) <= changelog:
                    changelog = None
                if changelog is None and any(rx.search(h.group(2)) for rx in ctx.changelog):
                    changelog = len(h.group(1))
            if changelog is not None:
                continue
            if any(rx.search(text) for rx in ctx.amend):
                subject = " ".join(text.split())[:120]
                ctx.add("c-amendment", rel, no, subject, f"amendment marker: {subject}")


def _rule_ids(ctx: _Ctx) -> None:
    """(d) a decision ID heads one block; a mapped prefix stays in its documents. Spine AD-<n> IDs are per file."""
    first: dict = {}
    prefixes = {p: [_glob(g) for g in globs] for p, globs in ctx.cfg["decision_prefixes"].items()}
    for rel, no, bid, _, spine in sorted(ctx.blocks(), key=lambda b: (b[0], b[1])):
        letters = re.match(r"[A-Za-z]+", bid).group(0)
        key = (rel, bid) if spine and letters == "AD" else bid
        if key in first:
            ctx.add("d-reuse", rel, no, bid, f"decision ID {bid} already heads a block in {first[key]}",
                     None if isinstance(key, tuple) else f"d-reuse::{bid}")
        else:
            first[key] = rel
        if letters in prefixes and not any(g.fullmatch(rel) for g in prefixes[letters]):
            ctx.add("d-prefix", rel, no, bid, f"decision ID {bid} has a prefix other documents own")


def _adr_status(lines: list[tuple[int, str]]) -> str:
    """LD-G: a '## Status' section wins over a 'Status:' line; superseded takes precedence over accepted."""
    status = None
    for i, (_, text) in enumerate(lines):
        if (h := _HEADING.match(text)) and h.group(2).strip().lower() == "status":
            status = next((t for _, t in lines[i + 1:] if t.strip()), "")
            break
        if h and (m := re.match(r"status\s*:\s*(.*)", h.group(2).strip(), re.IGNORECASE)):
            status = m.group(1)
            break
    if status is None:
        status = next((m.group(1) for _, t in lines if (m := _STATUS.match(t))), "")
    if (re.search(r"superseded by|replaced by|ersetzt durch|abgelöst", status, re.IGNORECASE)
            or re.match(r"\W*(superseded|replaced|ersetzt)\b", status, re.IGNORECASE)):
        return "superseded"
    accepted = r"(?<!not )(?<!nicht )\b(accepted|angenommen|akzeptiert)\b"
    return "accepted" if re.search(accepted, status, re.IGNORECASE) else "unknown"


def _rule_adrs(ctx: _Ctx) -> None:
    """(e) block citations resolve, nothing settles on a superseded ADR, every accepted ADR is cited."""
    adr_dir, adrs = _norm(ctx.cfg["adr_dir"]), {}
    for rel in ctx.files:
        if posixpath.dirname(rel) == adr_dir and (m := _ADR_FILE.match(posixpath.basename(rel))):
            lines = ctx.md(rel, "e-uncited", whole=("e-superseded",))
            adrs.setdefault(int(m.group(1)), (rel, _adr_status(lines or [])))
    cited = set()
    for rel, _, _, sec, _ in ctx.blocks():
        for no, text in sec:
            settled = (fm := _FIELD.match(text)) is not None and fm.group(1) == "Settled"
            for m in _ADR_CITE.finditer(text):
                n = int(m.group(1))
                cited.add(n)
                if n not in adrs:
                    ctx.add("e-unresolved", rel, no, f"ADR-{n}", f"block cites ADR-{n}, which does not resolve")
                elif settled and adrs[n][1] == "superseded":
                    ctx.add("e-superseded", rel, no, f"ADR-{n}", f"block is settled on the superseded ADR-{n}")
    pending = {n for n, (_, status) in adrs.items() if status == "accepted" and n not in cited}
    globs = [_glob(g) for g in ctx.cfg["adr_cited_from"]]
    for rel in ctx.files if pending and globs else []:
        if any(g.fullmatch(rel) for g in globs):
            try:
                text = (ctx.root / rel).read_text(encoding="utf-8", errors="ignore")
            except OSError:
                ctx.skip("e-uncited", None, f"{rel} not read")
                continue
            pending -= {int(m.group(1)) for m in _ADR_CITE.finditer(text)}
    for n in sorted(pending):
        ctx.add("e-uncited", adrs[n][0], 0, f"ADR-{n}", f"accepted ADR-{n} is cited by no decision block")


def _rule_task_names(ctx: _Ctx) -> None:
    """(f) no architecture file is named after a task."""
    arch = [_norm(d) for d in ctx.cfg["architecture_dirs"]]
    for rel in ctx.files:
        if ctx.under(rel, arch) and ctx.task_name.search(posixpath.basename(rel)):
            ctx.add("f-task-name", rel, 0, "", "architecture file named after a task")


def _rule_lifetime(ctx: _Ctx) -> None:
    """(g) a project that deletes build folders says so in its structure document (LD-K)."""
    builds = [w for w in ctx.working if w.rsplit("/", 1)[-1] == "build"]
    if not builds or ctx.deleted is None:
        reason = "no build working path configured" if not builds else ctx.degraded or "shallow Git history"
        ctx.notes += [] if builds else [f"{reason}; lifetime rule (g) not evaluated"]
        ctx.skip("g-lifetime", None, reason)
        return
    if not any(ctx.deleted.get(b) for b in builds):
        return
    doc = _norm(ctx.cfg["structure_document"])
    if not ctx.exists(doc):
        ctx.add("g-lifetime", doc, 0, "", "build folders are deleted in Git history and the structure document "
                "is missing")
        return
    lines = ctx.md(doc, "g-lifetime")
    if lines is None:
        return  # unreadable: md() has noted it
    names = [b.lower() for b in builds] + ["build folder"]
    for _, sec in _leaves(lines):
        text = "\n".join(t for _, t in sec)
        if any(n in text.lower() for n in names) and _LIFETIME.search(text):
            return
    ctx.add("g-lifetime", doc, 0, "", "build folders are deleted in Git history and no section states their "
            "lifetime")


_RULE_FUNCS = (_rule_register, _rule_routes, _rule_authority, _rule_amendment, _rule_ids, _rule_adrs,
               _rule_task_names, _rule_lifetime)


# --- Report, ratchet, baseline -------------------------------------------------------------------------------


def _scan(root, project_file=None, missing_ok: bool = False) -> tuple[Path, dict, list, _Ctx]:
    root = Path(root).resolve()
    path, cfg, baseline, raw = _load_project(root, project_file, missing_ok)
    ctx = _Ctx(root, cfg)
    files, ctx.deleted, note = _git_facts(root, [w for w in ctx.working if w.rsplit("/", 1)[-1] == "build"])
    ctx.notes += [note] if note else []
    if files is None:
        ctx.degraded = "git facts unavailable"
        files = _walk(root, ctx.working)
    ctx.files = [f for f in files if (root / f).is_file()]
    ctx.register = _declared(root, cfg)
    for rel in [ctx.register, *map(_norm, cfg["registers"])]:
        register_rows(root / rel)  # a register that exists but cannot be decoded stops the check
    for rule in _RULE_FUNCS:
        rule(ctx)
    return path, raw, baseline, ctx


def _entry_scope(entry: dict) -> list[str]:
    return (entry["id"].split(":", 2) + [""])[:2]  # (rule, identity path)


def _report(ctx: _Ctx, baseline: list) -> dict:
    counts = {e["id"]: e["count"] for e in baseline}
    seen: Counter = Counter()
    violations = []
    for o in sorted(ctx.occ, key=lambda o: (o.path, o.line, o.rule, o.subject)):
        seen[o.id] += 1
        violations.append({"id": o.id, "rule": o.rule, "path": o.path, "line": o.line, "message": o.message,
                           "baselined": seen[o.id] <= counts.get(o.id, 0)})
    fixed, unevaluated = [], []
    for e in sorted(baseline, key=lambda e: e["id"]):
        rule, path = _entry_scope(e)
        if reason := ctx.unevaluated(rule, path):
            unevaluated.append({"id": e["id"], "rule": rule, "path": path, "reason": reason})
        elif seen[e["id"]] < e["count"]:
            fixed.append({"id": e["id"], "rule": rule, "path": path, "baselined_count": e["count"],
                          "found_count": seen[e["id"]]})
    by_rule = Counter(v["rule"] for v in violations)
    evidence = [{"path": p, "line": n, "target": t} for p, n, t in sorted(ctx.evidence)]
    baselined = sum(v["baselined"] for v in violations)
    return {"schema_version": 1, "root": str(ctx.root), "register": ctx.register,
            "files_source": "walk" if ctx.degraded else "git", "violations": violations, "fixed": fixed,
            "unevaluated": unevaluated, "evidence": evidence, "notes": list(ctx.notes),
            "summary": {"new": len(violations) - baselined, "fixed": len(fixed), "baselined": baselined,
                        "unevaluated": len(unevaluated), "evidence": len(evidence),
                        "by_rule": {r: by_rule[r] for r in RULES if by_rule[r]}}}


def build_report(root, project_file=None) -> dict:
    """Scan the project at root and compare it with the baseline; the one report text, JSON and exit code read."""
    _, _, baseline, ctx = _scan(root, project_file)
    return _report(ctx, baseline)


def exit_code(report: dict) -> int:
    return 1 if report["summary"]["new"] or report["summary"]["fixed"] else 0


def render_json(report: dict) -> str:
    return json.dumps(report, indent=2, ensure_ascii=False)


def render_text(report: dict) -> str:
    lines = [f"NEW {v['rule']} {v['path']}:{v['line']}: {v['message']}"
             for v in report["violations"] if not v["baselined"]]
    lines += [f"FIXED {f['id']}: remove it from the baseline" if not f["found_count"] else
              f"FIXED {f['id']}: lower its count to {f['found_count']}" for f in report["fixed"]]
    lines += [f"NOTE: {n}" for n in report["notes"]]
    lines += [f"NOTE: not evaluated, kept: {u['id']} ({u['reason']})" for u in report["unevaluated"]]
    s = report["summary"]
    rules = " ".join(f"{r}={c}" for r, c in s["by_rule"].items())
    lines.append(f"doc-structure: {s['new']} new, {s['fixed']} fixed, {s['baselined']} baselined, "
                 + (f"{s['unevaluated']} unevaluated, " if s["unevaluated"] else "")
                 + f"{s['evidence']} evidence" + (f"; {rules}" if rules else ""))
    return "\n".join(lines)


def _write(path: Path, raw: dict, entries: list) -> None:
    """LD-L: one layout; config kept as written, baseline sorted by id with one entry per line."""
    config = json.dumps(raw.get("config", {}), indent=2, ensure_ascii=False).replace("\n", "\n  ")
    rows = [json.dumps({k: e[k] for k in _ENTRY_KEYS if k in e}, ensure_ascii=False)
            for e in sorted(entries, key=lambda e: e["id"])]
    base = "[\n" + ",\n".join("    " + r for r in rows) + "\n  ]" if rows else "[]"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('{\n  "schema_version": 1,\n  "config": ' + config + ',\n  "baseline": ' + base + "\n}\n",
                    encoding="utf-8")


def write_baseline(root, project_file=None) -> tuple[int, Path]:
    """Write the current violations as the initial baseline; refused once a baseline key exists (file unchanged)."""
    path, raw = _read_project(Path(root).resolve(), project_file, missing_ok=True)
    if "baseline" in raw:
        raise DocStructureError(f"{path}: a baseline is already written; --write-baseline writes only the initial "
                                "baseline, and a later entry is a hand edit with the user's approval")
    path, raw, _, ctx = _scan(root, project_file, missing_ok=True)
    if ctx.degraded:
        raise DocStructureError(f"--write-baseline refused: {ctx.degraded} (a degraded run)")
    entries: dict = {}
    for o in sorted(ctx.occ, key=lambda o: (o.path, o.line, o.rule, o.subject)):
        entry = entries.setdefault(o.id, {"id": o.id, "count": 0, "rule": o.rule, "path": o.id.split(":", 2)[1],
                                          "detail": o.message})
        entry["count"] += 1
    _write(path, raw, list(entries.values()))
    return len(entries), path


def prune_baseline(root, project_file=None) -> dict:
    """Lower each count to the occurrences found and drop entries at 0; never add. Returns the report after."""
    path, raw, baseline, ctx = _scan(root, project_file)
    if ctx.degraded:
        raise DocStructureError(f"--prune-baseline refused: {ctx.degraded} (a degraded run)")
    found = Counter(o.id for o in ctx.occ)
    kept = [e if ctx.unevaluated(*_entry_scope(e)) else {**e, "count": min(e["count"], found[e["id"]])}
            for e in baseline if found[e["id"]] or ctx.unevaluated(*_entry_scope(e))]
    if "baseline" in raw:  # no-key: nothing to prune, and no key that would close the initial write
        _write(path, raw, kept)
    return _report(ctx, kept)
