#!/usr/bin/env python3
"""Forge's setup writer: every deterministic fact and write of the plugin setup (skills/setup/SKILL.md).

The agent decides in conversation (which project); this script gathers the facts and does the writes: the
project's activation line, Claude Code's plugin-root Read allow rule and secret-read deny rules, on Linux with the
temp folder in memory Claude Code's temp folder on disk, and OpenCode's boot
skill. user_scope.py owns the activation line; this script imports it and re-implements none of it.
Settings earlier Forge versions wrote to start Buddy in every session (the `buddy: every-session` key of the machine
setting user.yaml, the line in Codex's and OpenCode's global AGENTS.md, the user-repo allow rule) are still reported
by status and removed by `every-session --off` and `remove`; this script is their only reader.

CLI: forge_setup.py [--dry-run] [--host claude-code|codex|opencode]... <command> [options]
  status [--project DIR]                         facts as JSON, writes nothing
  project --project DIR [--off]                  the activation line and the line for after a compaction in
                                                 DIR/AGENTS.md (+ Claude's rules)
  every-session --off                            remove the every-session settings an earlier version wrote
  remove-migration-wrappers --project DIR --wrapper PATH=TARGET_STATE:SHA256...  remove only the approved
                                                 wrapper migration conflicts (the command the setup skill uses)
  remove-stale-wrappers --project DIR --wrapper PATH=TARGET_STATE:SHA256...  the same, missing targets only
  remove [--project DIR]...                      everything this script wrote
  offer-check [--project DIR]                    the one-time setup offer line (plain text, never JSON)
Writing commands print one JSON object {command, dry_run, written, unchanged, skipped, notes}. Exit 0 on success
(also when nothing changed), 2 on a refusal or usage error (stderr names the file and reason; nothing written:
every target is read and checked before the first write).
Wrapper rows (status/project `wrapper_migration.conflicts`) are {path, target, target_state, sha256}, sha256 the
digest of the SKILL.md bytes; `--wrapper` repeats the approved row as PATH=TARGET_STATE:SHA256 (split on the last
`=`). A removal refuses (exit 2, files kept) unless every approved file still hashes to its digest and still is that
conflict; all are checked before the first removal. A scan that could not inspect a skill root reports
`unavailable` with a reason naming the path, never `clear`.
"""

from __future__ import annotations

import argparse
import fnmatch
import functools
import hashlib
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True

try:
    from .stale_skill_wrappers import (
        exported_skills,
        missing_wrapper_paths,
        parse_approval,
        remove_skill_wrappers,
        wrapper_migration,
    )
    from .user_scope import (
        _LINE_SPACE,
        ACTIVATION_FILE,
        ACTIVATION_LINE,
        ACTIVATION_MAX_BYTES,
        REREAD_LINE,
        SIGN_RULES_FILES,
        SIGN_RULES_PATTERN,
        _inside,
        _kind,
        activation_found,
        has_activation_line,
    )
except ImportError:
    from stale_skill_wrappers import (
        exported_skills,
        missing_wrapper_paths,
        parse_approval,
        remove_skill_wrappers,
        wrapper_migration,
    )
    from user_scope import (
        _LINE_SPACE,
        ACTIVATION_FILE,
        ACTIVATION_LINE,
        ACTIVATION_MAX_BYTES,
        REREAD_LINE,
        SIGN_RULES_FILES,
        SIGN_RULES_PATTERN,
        _inside,
        _kind,
        activation_found,
        has_activation_line,
    )

FRAMEWORK = Path(__file__).resolve().parents[1]
HOSTS = ("claude-code", "codex", "opencode")
PLUGIN_ID = "forge@forge"
PLUGIN_MANIFEST = Path(".claude-plugin") / "plugin.json"
WRAPPER_REMOVAL_COMMANDS = ("remove-stale-wrappers", "remove-migration-wrappers")
LINE = ACTIVATION_LINE.encode("utf-8")
SECOND_LINE = REREAD_LINE.encode("utf-8")  # written directly below LINE; it switches nothing on
OFFER_LINE = (
    "Forge setup: Buddy is not switched on here. Offer the user the forge:setup skill "
    "(Buddy in this project) once."
)
# The project command's note when a hand-written old boot entry stays (skills/setup/SKILL.md §3 says what to do).
OLD_BOOT_NOTE = (
    "Hand-written old Forge boot entries are listed under old_boot and were not edited: show each to the user with "
    "the edit you propose, and edit the file only on the user's yes (forge:setup skill, §3 Old boot entries)."
)
SETTING_REMOVABLE = {"version", "user_repo"}  # remove deletes a setting that holds only these keys
# The machine setting's switch an earlier version wrote: this key with this value started Buddy in every session.
_BUDDY_KEY, _EVERY_SESSION = "buddy", "every-session"


class Refusal(Exception):
    """A command that will not run; the message names the file and the reason."""


# --- locations -------------------------------------------------------------------------------------------------


def _env_dir(name: str, default: str) -> Path:
    value = os.environ.get(name)
    return Path(os.path.abspath(os.path.expanduser(value or default)))


def claude_dir() -> Path:
    return _env_dir("CLAUDE_CONFIG_DIR", "~/.claude")


def codex_dir() -> Path:
    return _env_dir("CODEX_HOME", "~/.codex")


def opencode_dir() -> Path:
    """OpenCode's global config folder: $XDG_CONFIG_HOME/opencode (absolute values only), else ~/.config/opencode."""
    xdg = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg) if xdg and os.path.isabs(xdg) else Path(os.path.expanduser("~/.config"))
    return Path(os.path.abspath(base)) / "opencode"


def opencode_skill_path() -> Path:
    return opencode_dir() / "skills" / "forge-boot" / "SKILL.md"


def opencode_cli() -> str | None:
    """OpenCode has no plugin: it counts as found when its CLI is on PATH."""
    return shutil.which("opencode")


def state_dir() -> Path:
    xdg = os.environ.get("XDG_STATE_HOME")
    base = Path(xdg) if xdg and os.path.isabs(xdg) else Path(os.path.expanduser("~/.local/state"))
    return base / "forge"


def record_path() -> Path:
    return state_dir() / "setup.json"


def marker_path() -> Path:
    return state_dir() / "setup-offered"


def norm(path: str | Path) -> Path:
    return Path(os.path.normpath(os.path.abspath(os.path.expanduser(str(path)))))


def _is_root(path: object) -> bool:
    return isinstance(path, str) and bool(path) and os.path.isfile(Path(path) / PLUGIN_MANIFEST)


@functools.lru_cache(maxsize=None)
def claude_root() -> Path | None:
    """`claude plugin list --json`, entry forge@forge (readFromFolder, else installPath); fallback when the CLI is
    missing or yields no plugin root: installed_plugins.json. A root counts only when it holds the manifest."""
    cli = shutil.which("claude")
    if cli:
        try:
            done = subprocess.run(
                [cli, "plugin", "list", "--json"], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                timeout=30,
            )
            entries = json.loads(done.stdout) if done.returncode == 0 else []
        except (OSError, subprocess.SubprocessError, ValueError):
            entries = []
        for entry in entries if isinstance(entries, list) else []:
            if isinstance(entry, dict) and entry.get("id") == PLUGIN_ID:
                root = entry.get("readFromFolder") or entry.get("installPath")
                if _is_root(root):
                    return norm(root)
    try:
        installed = json.loads((claude_dir() / "plugins" / "installed_plugins.json").read_text(encoding="utf-8"))
        root = installed["plugins"][PLUGIN_ID][0]["installPath"]
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return None
    return norm(root) if _is_root(root) else None


def codex_root() -> Path | None:
    root = codex_dir() / "plugins" / "cache" / "forge" / "forge" / "local"
    return root if _is_root(str(root)) else None


def in_claude_cache(root: Path) -> bool:
    """True when root lies inside Claude Code's plugin cache (a versioned folder a plugin update replaces)."""
    cache = claude_dir() / "plugins" / "cache"
    return _inside(root, cache) and os.path.realpath(root) != os.path.realpath(cache)


def opencode_root() -> tuple[Path, str | None]:
    """The framework root OpenCode's boot skill names, and a note when that root is a versioned plugin folder.
    FRAMEWORK, unless it lies in Claude's plugin cache: then Codex's stable folder when present, else FRAMEWORK."""
    if not in_claude_cache(FRAMEWORK):
        return FRAMEWORK, None
    croot = codex_root()
    if croot is not None:
        return croot, None
    return FRAMEWORK, (f"OpenCode's boot skill names {FRAMEWORK}, a versioned Claude Code plugin folder; run this "
                       "setup again after a plugin update")


def read_rule(path: Path) -> str:
    """The host's form: an absolute path /a/b gives Read(//a/b/**)."""
    return "Read(/" + str(norm(path)) + "/**)"


def root_rule(root: Path) -> str:
    """A root inside the host's plugin cache gets the rule on its version-independent parent."""
    return read_rule(root.parent if in_claude_cache(root) else root)


# Invariant 2's secret-read refusal, written as Claude Code deny rules into the user's settings.
DENY_RULES = ("Read(//**/.env)", "Read(~/.ssh/id_*)")


# Claude Code's working files on disk (env in the user's settings), where the system temp folder is in memory.
TMPDIR_VAR, DISK_TMP = "CLAUDE_CODE_TMPDIR", "/var/tmp"
MEMORY_FILESYSTEMS = ("tmpfs", "ramfs")
PROBE_TIMEOUT = 5  # seconds for each command that asks the system
TMPDIR_PRESENT = "already set in the settings"


# --- the plan: every target read and checked before the first write ----------------------------------------------


def _read(path: Path) -> bytes | None:
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except FileNotFoundError:
        return None
    except OSError as exc:
        raise Refusal(f"{path}: cannot read ({exc.__class__.__name__})") from exc


def _read_quiet(path: Path) -> bytes | None:
    try:
        return None if os.path.islink(path) else _read(path)
    except Refusal:
        return None


def _umask() -> int:
    old = os.umask(0)
    os.umask(old)
    return old


def write_atomic(path: Path, data: bytes) -> None:
    """Write at the resolved target (a symlink stays a link), keeping the file mode; temp file + os.replace."""
    real = os.path.realpath(path)
    folder = os.path.dirname(real)
    os.makedirs(folder, exist_ok=True)
    try:
        mode = stat.S_IMODE(os.stat(real).st_mode)
    except FileNotFoundError:
        mode = 0o666 & ~_umask()
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".forge-setup-")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.chmod(tmp, mode)
        os.replace(tmp, real)
    except BaseException:
        if os.path.lexists(tmp):
            os.unlink(tmp)
        raise


class Plan:
    def __init__(self, command: str, dry_run: bool, hosts: list[str]) -> None:
        self.command, self.dry_run, self.hosts = command, dry_run, hosts
        self.originals: dict[str, bytes | None] = {}
        self.files: dict[str, bytes | None] = {}
        self.written: list[dict] = []
        self.unchanged: list[dict] = []
        self.skipped: list[dict] = []
        self.notes: list[str] = []
        self.stale_skill_wrappers: list[dict[str, str]] = []
        self.wrapper_migration: dict | None = None
        self.old_boot: list[dict] = []
        self.prune: list[str] = []  # folders removed after the writes when they are left empty

    def read(self, path: Path) -> bytes | None:
        key = str(path)
        if key in self.files:
            return self.files[key]
        if key not in self.originals:
            self.originals[key] = _read(path)
        return self.originals[key]

    def put(self, path: Path, data: bytes | None, what: str) -> None:
        self.read(path)
        self.files[str(path)] = data
        self.written.append({"path": str(path), "what": what})

    def same(self, path: Path, what: str) -> None:
        self.unchanged.append({"path": str(path), "what": what})

    def skip(self, path: Path, why: str) -> None:
        self.skipped.append({"path": str(path), "what": why})

    def host(self, name: str) -> bool:
        return name in self.hosts

    def remove(self, path: Path, reduced: bytes, what: str) -> None:
        """Delete a file; a symlink is never unlinked: its target gets the reduced content and the link stays."""
        if os.path.islink(path):
            self.put(path, reduced, what + " (a link: its target emptied of Forge's content, the link kept)")
        else:
            self.put(path, None, what)

    def apply(self, done: list[str]) -> None:
        """Write in plan order, appending each written path to `done`; the first OS error stops the run."""
        for key, data in self.files.items():
            if data == self.originals.get(key):
                continue
            if data is None:
                if os.path.lexists(key):
                    os.unlink(key)
            else:
                write_atomic(Path(key), data)
            done.append(key)
        for folder in self.prune:
            try:
                if os.path.isdir(folder) and not os.path.islink(folder) and not os.listdir(folder):
                    os.rmdir(folder)
            except OSError:
                pass

    def result(self) -> dict:
        return {
            "command": self.command, "dry_run": self.dry_run, "written": self.written,
            "unchanged": self.unchanged, "skipped": self.skipped, "notes": self.notes,
            **({"stale_skill_wrappers": self.stale_skill_wrappers} if self.stale_skill_wrappers else {}),
            **({"wrapper_migration": self.wrapper_migration} if self.wrapper_migration is not None else {}),
            **({"old_boot": self.old_boot} if self.old_boot else {}),
        }


# --- activation lines ------------------------------------------------------------------------------------------


def _lines(data: bytes) -> list[bytes]:
    parts = data.split(b"\n")
    return [part + b"\n" for part in parts[:-1]] + ([parts[-1]] if parts[-1] else [])


def _is_line(line: bytes) -> bool:
    return line.strip(_LINE_SPACE) == LINE


def _is_second(line: bytes) -> bool:
    return line.strip(_LINE_SPACE) == SECOND_LINE


def _is_forge_line(line: bytes) -> bool:
    return _is_line(line) or _is_second(line)


def add_line(plan: Plan, path: Path) -> dict | None:
    """Append the activation line and the second line below it, or add only the second line below an activation line
    already there; the record entry of an appended activation line, else None."""
    data = plan.read(path) if _kind(path) == "file" or not os.path.lexists(path) else None
    head = _lines(data[:ACTIVATION_MAX_BYTES]) if data is not None else []
    if any(_is_line(line) for line in head):
        if any(_is_second(line) for line in head):
            plan.same(path, "activation line already present")
        else:
            _add_second(plan, path, _lines(data))
        return None
    data = plan.read(path)
    if data is None:
        plan.put(path, LINE + b"\n" + SECOND_LINE + b"\n", "file created with the activation line")
        return {"path": str(path), "created": not os.path.lexists(path), "separator": False}
    eol = b"\r\n" if b"\r\n" in data else b"\n"
    data = b"".join(line for line in _lines(data) if not _is_second(line))  # it moves below the activation line
    separator = bool(data) and not data.endswith(b"\n")
    plan.put(path, data + (eol if separator else b"") + LINE + eol + SECOND_LINE + eol, "activation line appended")
    return {"path": str(path), "created": False, "separator": separator}


def _add_second(plan: Plan, path: Path, lines: list[bytes]) -> None:
    at = next(i for i, line in enumerate(lines) if _is_line(line))
    eol = b"\r\n" if b"\r\n" in b"".join(lines) else b"\n"
    if not lines[at].endswith(b"\n"):
        lines[at] += eol
    lines.insert(at + 1, SECOND_LINE + eol)
    for entry in plan.old_boot:  # a hand-written entry reported below it moved down one line
        if entry["path"] == str(path) and entry["kind"] == HAND_WRITTEN and entry["start"] > at + 1:
            entry.update(start=entry["start"] + 1, end=entry["end"] + 1)
    plan.put(path, b"".join(lines), "line for after a compaction added below the activation line")


def drop_line(plan: Plan, path: Path, entry: dict | None) -> None:
    """Remove every activation line and second line, the separator this script added, and a file it created that
    is now empty."""
    data = plan.read(path)
    lines = _lines(data) if data is not None else []
    if not any(_is_forge_line(line) for line in lines):
        plan.same(path, "no activation line")
        return
    out = b"".join(line for line in lines if not _is_forge_line(line))
    if entry and entry.get("separator") and _is_forge_line(lines[-1]):
        for eol in (b"\r\n", b"\n"):
            if out.endswith(eol):
                out = out[: -len(eol)]
                break
    if entry and entry.get("created") and not out.strip(_LINE_SPACE):
        plan.remove(path, out, "file removed (it held only the activation line)")
    else:
        plan.put(path, out, "activation line removed")


# --- old path boots ----------------------------------------------------------------------------------------------
# A boot older than the plugin, in the project's AGENTS.md or CLAUDE.md: (a) a block between Forge's own markers of
# earlier setups (the Codex generator wrote FORGE-CODEX-BOOT, the machine installer FORGE-CLAUDE-BOOT), which setup
# replaces; (b) a hand-written entry, which setup reports and never edits. A file counts as carrying an old boot when
# a line matches user_scope's SIGN_RULES_PATTERN, the pattern of the start notice, so that notice and setup
# find the same files. The entry's other lines are those naming a framework root read from such a line or from a
# framework-root line of that file.
MARKER_BLOCK, HAND_WRITTEN = "marker block", "hand-written"
_MARKER = re.compile(rb"^\s*<!--\s*(FORGE-(?:CODEX|CLAUDE)-BOOT):(START|END)\s*-->\s*$")
_SIGN = re.compile(SIGN_RULES_PATTERN.encode())
_PATH_TOKEN = re.compile(rb"(?<![^\s`'\"<>()\[\]=:])(?:~|/)[^\s`'\"<>()\[\]]*")  # starts a word: no relative path
_ROOT_LABEL = re.compile(rb"[Ff]ramework[-_ ]?[Rr]oot")
_ROOT_TAIL = re.compile(rb"/(?:agents/buddy/|scripts/user_scope\.py)")


def _text(line: bytes) -> str:
    return line.rstrip(b"\r\n").decode("utf-8", "replace")


def _blank(line: bytes) -> bool:
    return not line.strip(_LINE_SPACE)


def _marker_blocks(lines: list[bytes]) -> list[tuple[int, int]]:
    """(start, end) indexes of each closed block between the last START and the END of the same marker; an outer
    block of nested markers is found on the next run, once the inner one is out."""
    blocks, opened = [], None
    for i, line in enumerate(lines):
        found = _MARKER.match(line.rstrip(b"\r\n"))
        if not found:
            continue
        if found.group(2) == b"START":
            opened = (i, found.group(1))  # the last START: a stray START above never swallows user lines
        elif opened and opened[1] == found.group(1):
            blocks.append((opened[0], i))
            opened = None
    return blocks


def _roots(line: bytes) -> set[bytes]:
    """Framework roots a line names: the folder above agents/buddy/ or scripts/user_scope.py in an absolute or ~
    path, and on a framework-root line every such path itself."""
    roots = set()
    for token in _PATH_TOKEN.findall(line):
        token = token.rstrip(b".,;:")
        tail = _ROOT_TAIL.search(token)
        root = token[: tail.start()] if tail else token if _ROOT_LABEL.search(line) else b""
        root = root.rstrip(b"/")
        if len(root) > 1 and root != b"~":
            roots.add(root)
    return roots


def _hand_written(lines: list[bytes], skip: set[int]) -> list[tuple[int, int]]:
    """(start, end) spans of hand-written entry lines outside the marker blocks; a span joins entry lines that stand
    in one paragraph (no blank line between them)."""
    anchors = [i for i, line in enumerate(lines) if _SIGN.search(line) and i not in skip]
    if not anchors and not skip:
        return []
    roots: set[bytes] = set()
    for i, line in enumerate(lines):
        if _SIGN.search(line) or _ROOT_LABEL.search(line):
            roots |= _roots(line)
    named = re.compile(b"|".join(re.escape(root) + rb"(?![\w.-])" for root in sorted(roots))) if roots else None
    hits = sorted(i for i, line in enumerate(lines) if i not in skip and (
        i in anchors or (named is not None and named.search(line))))
    spans: list[tuple[int, int]] = []
    for i in hits:
        if spans and not any(_blank(line) for line in lines[spans[-1][1] + 1:i]):
            spans[-1] = (spans[-1][0], i)
        else:
            spans.append((i, i))
    return spans


def old_boot_entries(folder: Path) -> list[dict]:
    """Every old Forge boot entry in folder's AGENTS.md and CLAUDE.md (first 1 MiB, a link read at its target; a
    CLAUDE.md that is the same file as AGENTS.md is read once): file, kind, 1-based first and last line, the lines."""
    entries: list[dict] = []
    seen: set[str] = set()
    for name in SIGN_RULES_FILES:
        path = folder / name
        real = os.path.realpath(path)
        if _kind(path) != "file" or real in seen:
            continue
        seen.add(real)
        try:
            with open(path, "rb") as handle:
                lines = _lines(handle.read(ACTIVATION_MAX_BYTES))
        except OSError:
            continue
        blocks = _marker_blocks(lines)
        inside = {i for start, end in blocks for i in range(start, end + 1)}
        found = [(start, end, MARKER_BLOCK) for start, end in blocks]
        if _kind(folder / "agents" / "buddy" / "boot.md") != "file":  # in Forge's own checkout the paths are its own
            found += [(start, end, HAND_WRITTEN) for start, end in _hand_written(lines, inside)]
        for start, end, kind in sorted(found):
            entries.append({"path": str(path), "kind": kind, "start": start + 1, "end": end + 1,
                            "lines": [_text(line) for line in lines[start:end + 1]]})
    return entries


def replace_old_boot(plan: Plan, folder: Path, agents: Path) -> bool:
    """Take every block between Forge's markers out of the project's AGENTS.md and CLAUDE.md; in an AGENTS.md
    without the activation line the line takes the first block's place. A hand-written entry, and a block in a file
    whose real path lies outside the project, is reported and not edited; its start and end count the lines of the
    file as written. True when the line was written here."""
    entries = old_boot_entries(folder)
    placed = False
    for path in dict.fromkeys(Path(e["path"]) for e in entries):
        mine = [e for e in entries if Path(e["path"]) == path]
        blocks = [e for e in mine if e["kind"] == MARKER_BLOCK]
        outside = not _inside(path, folder)
        for entry in mine:
            if entry["kind"] == HAND_WRITTEN:
                entry.update(action="reported, not edited", replacement=ACTIVATION_LINE, replacement_in=str(agents))
            elif outside:
                entry["action"] = "reported, not removed: the file lies outside the project"
        if not blocks or outside:
            continue
        lines = _lines(plan.read(path) or b"")
        cut = {i for e in blocks for i in range(e["start"] - 1, e["end"])}
        into = path == agents and not any(_is_line(line) for i, line in enumerate(lines) if i not in cut)
        for entry in reversed(blocks):
            start, end = entry["start"] - 1, entry["end"] - 1
            eol = lines[end][len(lines[end].rstrip(b"\r\n")):]
            put = []
            if into and entry is blocks[0]:
                second_kept = any(_is_second(line) for i, line in enumerate(lines) if i not in cut)
                put = [LINE + eol] if second_kept else [LINE + (eol or b"\n"), SECOND_LINE + eol]
            lines[start:end + 1] = put
            entry["action"] = "replaced by the activation line" if put else "removed"
            for hand in mine:  # a hand-written entry's lines as they stand in the file written
                shift = end - start + 1 - len(put)
                if hand["kind"] == HAND_WRITTEN and hand["start"] > entry["end"]:
                    hand.update(start=hand["start"] - shift, end=hand["end"] - shift)
                elif hand["kind"] == HAND_WRITTEN and hand["end"] > entry["end"]:  # it encloses the block
                    hand["end"] -= shift
        placed = placed or into
        plan.put(path, b"".join(lines), "Forge's old boot block " + (
            "replaced by the activation line" if into else "removed"))
    plan.old_boot = entries
    if any(e["kind"] == HAND_WRITTEN for e in entries):
        plan.notes.append(OLD_BOOT_NOTE)
    return placed


# --- Claude settings -------------------------------------------------------------------------------------------


def settings_path() -> Path:
    return claude_dir() / "settings.json"


def load_settings(plan: Plan) -> dict | None:
    """The settings object; None when the file is missing. Refuses on anything it cannot edit safely."""
    path = settings_path()
    data = plan.read(path)
    if data is None:
        return None
    try:
        obj = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise Refusal(f"{path}: not valid JSON ({exc.__class__.__name__})") from exc
    if not isinstance(obj, dict):
        raise Refusal(f"{path}: not a JSON object")
    perms = obj.get("permissions", {})
    if not isinstance(perms, dict):
        raise Refusal(f"{path}: permissions is not an object")
    for kind in ("allow", "deny"):
        if not isinstance(perms.get(kind, []), list):
            raise Refusal(f"{path}: permissions.{kind} is not a list")
    return obj


def _dump_settings(obj: dict) -> bytes:
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


# A permission list kind and its ownership-record keys: the recorded rules and the "Forge made the list" flag.
_KINDS = {"allow": ("rules", "allow_created"), "deny": ("deny_rules", "deny_created")}


def add_rules(plan: Plan, record: dict, rules: list[str], kind: str = "allow") -> None:
    key, made_flag = _KINDS[kind]
    path = settings_path()
    obj = load_settings(plan)
    created = not os.path.lexists(path)
    obj = {} if obj is None else obj
    perms_created = "permissions" not in obj
    kind_created = perms_created or kind not in obj["permissions"]
    present = obj.get("permissions", {}).get(kind, [])
    missing = [rule for rule in dict.fromkeys(rules) if rule not in present]
    for rule in rules:
        if rule in present:
            plan.same(path, f"{kind} rule present: {rule}")
    if not missing:
        return
    obj.setdefault("permissions", {}).setdefault(kind, []).extend(missing)
    plan.put(path, _dump_settings(obj), f"{kind} rules added: " + ", ".join(missing))
    record[key] = list(dict.fromkeys(record[key] + missing))
    record["settings_created"] = record["settings_created"] or created
    record["permissions_created"] = record["permissions_created"] or perms_created
    record[made_flag] = record[made_flag] or kind_created


def drop_rules(plan: Plan, record: dict, rules: list[str], kind: str = "allow") -> None:
    key, made_flag = _KINDS[kind]
    path = settings_path()
    obj = load_settings(plan)
    gone = set(rules)
    created, made = record["settings_created"], (record["permissions_created"], record[made_flag])
    record[key] = [rule for rule in record[key] if rule not in gone]
    if not record[key]:
        record[made_flag] = False
    if not record["rules"] and not record["deny_rules"]:  # both lists share the file and the permissions object
        record.update(settings_created=False, permissions_created=False)
    perms = obj.get("permissions") if obj else None
    listed = perms.get(kind, []) if perms else []
    found = [rule for rule in listed if rule in gone]
    if not found:
        if obj is not None:
            plan.same(path, f"no Forge {kind} rule")
        return
    kept = list(listed)
    for rule in dict.fromkeys(found):  # one copy each, the last (Forge appends); another copy is the user's own
        del kept[len(kept) - 1 - kept[::-1].index(rule)]
    perms[kind] = kept
    if not perms[kind] and made[1]:
        del perms[kind]
        if not perms and made[0]:
            del obj["permissions"]
    if not obj and created:
        plan.remove(path, _dump_settings(obj), "file removed (it held only Forge's rules)")
    else:
        plan.put(path, _dump_settings(obj), "rules removed: " + ", ".join(dict.fromkeys(found)))
        for rule in dict.fromkeys(rule for rule in found if rule in kept):
            plan.same(path, f"{kind} rule kept: a copy outside Forge's record: {rule}")


# --- Claude Code's temp folder ---------------------------------------------------------------------------------


def _output(*command: str) -> str | None:
    """A probe's stdout; None when the command is missing, fails or times out."""
    try:
        done = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=PROBE_TIMEOUT)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    return done.stdout if done.returncode == 0 else None


def _filesystem(path: str) -> str | None:
    return (_output("stat", "-f", "-c", "%T", path) or "").strip() or None


def _writable_dir(path: str) -> bool:
    return os.path.isdir(path) and os.access(path, os.W_OK | os.X_OK)


def _glob(pattern: str, path: str) -> bool:
    """A tmpfiles.d path pattern against a path, component by component."""
    parts, names = pattern.rstrip("/").split("/"), path.split("/")
    return len(parts) == len(names) and all(map(fnmatch.fnmatchcase, names, parts))


def _aged(folder: str) -> bool:
    """True when systemd removes old files there: no x or X line excludes the folder or Claude Code's folder in it,
    the first tmpfiles.d line that creates the folder (the one that applies) has an age, and the clean-up timer is
    active. Boot-only lines (a `!` in the type) do not count: the timer skips them."""
    config = _output("systemd-tmpfiles", "--cat-config") or ""
    lines = [f for f in map(str.split, config.splitlines()) if len(f) > 1 and "!" not in f[0]]
    used = (folder, f"{folder}/claude-{os.getuid()}")
    if any(f[0][0] in "xX" and any(_glob(f[1], path) for path in used) for f in lines):
        return False
    made = next((f for f in lines if f[0][0] in "dDevqQ" and f[1].rstrip("/") == folder), [])
    if len(made) <= 5 or made[5] == "-":
        return False
    return (_output("systemctl", "is-active", "systemd-tmpfiles-clean.timer") or "").strip() == "active"


def _elsewhere(record: dict) -> str | None:
    """The settings file the recorded variable was set in, when it is not this run's."""
    path = record["tmpdir_file"]
    return path if path and os.path.realpath(path) != os.path.realpath(settings_path()) else None


def tmpdir_check(obj: dict | None, record: dict) -> tuple[bool, str | None]:
    """(the system temp folder is in memory, why the variable is not set; None when it can be). Asks about memory
    only on Linux: elsewhere the answer is False."""
    if not sys.platform.startswith("linux"):
        return False, "not Linux"
    temp = tempfile.gettempdir()
    if _filesystem(temp) not in MEMORY_FILESYSTEMS:
        return False, f"the temp folder {temp} is not in memory"
    env = (obj or {}).get("env", {})
    if not isinstance(env, dict):
        return True, "env in the settings is not an object"
    if TMPDIR_VAR in env:
        return True, TMPDIR_PRESENT
    if TMPDIR_VAR in os.environ:
        return True, "already set in the environment"
    if not _writable_dir(DISK_TMP):
        return True, f"{DISK_TMP} is not a writable directory"
    disk = _filesystem(DISK_TMP)
    if disk is None or disk in MEMORY_FILESYSTEMS:
        return True, f"{DISK_TMP} is in memory or its filesystem cannot be read"
    if not _aged(DISK_TMP):
        return True, f"no age clean-up of {DISK_TMP} by systemd found"
    if other := _elsewhere(record):
        return True, f"Forge's record holds it for {other}; remove it there first (remove under that config folder)"
    return True, None


def add_tmpdir(plan: Plan, record: dict) -> None:
    path = settings_path()
    obj = load_settings(plan)
    in_memory, why = tmpdir_check(obj, record)
    if not in_memory:
        return
    if why == TMPDIR_PRESENT:
        plan.same(path, f"{TMPDIR_VAR} {why}")
        return
    if why:
        plan.skip(path, f"{TMPDIR_VAR} not set: {why}")
        return
    created = not os.path.lexists(path)
    obj = {} if obj is None else obj
    env_created = "env" not in obj
    obj.setdefault("env", {})[TMPDIR_VAR] = DISK_TMP
    plan.put(path, _dump_settings(obj), f"env {TMPDIR_VAR}={DISK_TMP} set (the temp folder is in memory)")
    record.update(tmpdir=DISK_TMP, tmpdir_file=str(path))
    record["tmpdir_file_created"] = record["tmpdir_file_created"] or created
    record["env_created"] = record["env_created"] or env_created
    record["settings_created"] = record["settings_created"] or created


def drop_tmpdir(plan: Plan, record: dict) -> None:
    """Take out the recorded variable, from the recorded settings file and while it has the recorded value. Runs
    before drop_rules, so a file Forge created is removed once nothing is left."""
    value, env_created, file_created = record["tmpdir"], record["env_created"], record["tmpdir_file_created"]
    if value is None:
        return
    path = settings_path()
    if other := _elsewhere(record):
        plan.notes.append(f"{other}: env {TMPDIR_VAR} was set there by Forge's setup and is kept: this run's "
                          f"settings file is {path}; run remove with CLAUDE_CONFIG_DIR={os.path.dirname(other)}")
        return
    record.update(tmpdir=None, tmpdir_file=None, tmpdir_file_created=False, env_created=False)
    obj = load_settings(plan)
    env = obj.get("env") if obj else None
    if not isinstance(env, dict):
        return
    if TMPDIR_VAR in env:
        if env[TMPDIR_VAR] != value:
            plan.notes.append(f"{path}: env {TMPDIR_VAR} changed after Forge's setup wrote it, kept")
            return
        del env[TMPDIR_VAR]
    elif env or not env_created:
        return
    if not env and env_created:
        del obj["env"]
    if not obj and file_created:
        plan.remove(path, _dump_settings(obj), "file removed (it held only Forge's entries)")
    else:
        plan.put(path, _dump_settings(obj), f"env {TMPDIR_VAR} removed")


# --- OpenCode's boot skill ------------------------------------------------------------------------------------


def render_opencode_skill(root: Path) -> bytes:
    """The boot skill OpenCode lists as forge:boot: it points at the boot entry and the plugin's boot skill and
    copies none of their prose."""
    root = norm(root)
    quoted = shlex.quote(str(root))
    text = (
        "---\n"
        "name: forge:boot\n"
        "description: >\n"
        "  Start Buddy, Forge's orchestrator, on OpenCode. Use when the project's\n"
        "  AGENTS.md asks for the forge:boot skill before the first answer.\n"
        "---\n"
        "\n"
        "# Skill: forge:boot (OpenCode)\n"
        "\n"
        f"Forge's setup wrote this file; `python3 {shlex.quote(str(root / 'scripts' / 'forge_setup.py'))} remove` "
        "takes it out.\n"
        "\n"
        f"Framework root: `{root}`\n"
        "\n"
        "Run, as its own call, and follow the printed entry before the first answer:\n"
        "\n"
        f"`python3 {shlex.quote(str(root / 'scripts' / 'user_scope.py'))} --framework-root {quoted} --boot-entry`\n"
        "\n"
        "The rest of the procedure (whether the boot is already running, what to do when the command fails) is in "
        f"`{root / 'skills' / 'boot' / 'SKILL.md'}`.\n"
    )
    return text.encode("utf-8")


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _owned(record: dict, path: Path, data: bytes) -> bool:
    """True when the record owns path and data matches any hash it lists (an interrupted update lists several)."""
    entry = record["opencode_skill"]
    return bool(entry) and entry["path"] == str(path) and _sha(data) in entry["sha256"]


def write_skill(plan: Plan, record: dict) -> None:
    """Write the boot skill: missing → written, equal → unchanged, Forge's earlier render → updated; anything else
    (an edited or foreign file, a link) refuses before the first write."""
    path = opencode_skill_path()
    if os.path.islink(path):
        raise Refusal(f"{path}: a link; Forge's OpenCode boot skill is written only as a file of its own")
    root, note = opencode_root()
    if note:
        plan.notes.append(note)
    want = render_opencode_skill(root)
    data = plan.read(path)
    if data == want:
        plan.same(path, "OpenCode boot skill present")
    elif data is None:
        plan.put(path, want, "OpenCode boot skill written")
    elif _owned(record, path, data):
        plan.put(path, want, "OpenCode boot skill updated")
    else:
        raise Refusal(f"{path}: holds content Forge's setup did not write (edited, or another forge-boot skill)")
    record["opencode_skill"] = {"path": str(path), "sha256": [_sha(want)]}


def drop_skill(plan: Plan, record: dict) -> None:
    """Delete the boot skill when its bytes are Forge's (a recorded hash or the current render); keep an edited one
    or a link with a note. Its forge-boot folder is pruned when left empty; the skills folder never is."""
    entry = record["opencode_skill"]
    path = Path(entry["path"]) if entry else opencode_skill_path()
    record["opencode_skill"] = None
    if os.path.islink(path):
        plan.notes.append(f"{path}: a link, kept (Forge's setup writes no link there)")
        return
    data = plan.read(path)
    if data is None:
        return
    if data == render_opencode_skill(opencode_root()[0]) or (entry and _sha(data) in entry["sha256"]):
        plan.put(path, None, "OpenCode boot skill removed")
        plan.prune.append(str(path.parent))
    else:
        plan.notes.append(f"{path}: edited after Forge's setup wrote it, kept; delete it by hand if it is not wanted")


def opencode_agents(record: dict) -> Path:
    """OpenCode's global AGENTS.md: the recorded one, else the current location."""
    return Path(record["opencode"]["path"]) if record["opencode"] else opencode_dir() / ACTIVATION_FILE


def opencode_parts(plan: Plan, record: dict) -> None:
    """OpenCode's share: the boot skill."""
    skill = opencode_skill_path()
    if not plan.host("opencode"):
        plan.skip(skill, "opencode not selected (--host)")
        return
    if opencode_cli() is None:
        plan.skip(skill, "OpenCode not found (no opencode on PATH)")
        return
    write_skill(plan, record)


# --- the machine setting an earlier version wrote --------------------------------------------------------------


def legacy_setting_path() -> Path | None:
    """Where earlier versions wrote the machine setting: $XDG_CONFIG_HOME/forge/user.yaml (an absolute
    XDG_CONFIG_HOME only), else $HOME/.config/forge/user.yaml; None without HOME."""
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg and os.path.isabs(xdg):
        return Path(xdg) / "forge" / "user.yaml"
    home = os.environ.get("HOME")
    return Path(home) / ".config" / "forge" / "user.yaml" if home else None


def load_legacy_setting(path: Path) -> tuple[dict | None, str | None]:
    """(the setting, None); (None, why an existing setting is unusable); (None, None) when there is none."""
    kind = _kind(path)
    if isinstance(kind, OSError):
        return None, f"machine setting not accessible: {path} ({kind.__class__.__name__})"
    if kind == "missing":
        return None, None
    if kind != "file":
        return None, f"machine setting is not a file: {path}"
    try:
        import yaml  # lazy: status and offer-check run without PyYAML
    except ImportError:
        return None, "PyYAML missing: the machine setting cannot be read"
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        return None, f"machine setting unreadable: {path}: {exc.__class__.__name__}"
    except yaml.YAMLError as exc:
        return None, f"machine setting is not valid YAML: {path}: {exc.__class__.__name__}"
    if not isinstance(data, dict):
        return None, f"machine setting is not a mapping: {path}"
    if data.get("version") != 1:
        return None, f"machine setting version must be 1: {path}"
    return data, None


def legacy_switch_on(data: dict | None) -> bool:
    """The every-session switch an earlier version wrote: `buddy: every-session`."""
    return data is not None and data.get(_BUDDY_KEY) == _EVERY_SESSION


def need_yaml():
    try:
        import yaml
    except ImportError as exc:
        raise Refusal("PyYAML missing (install it with pip install pyyaml)") from exc
    return yaml


def cleanup_setting(plan: Plan) -> tuple[Path | None, dict | None]:
    """The setting an earlier version wrote, for the cleanup commands: (its path, its data). The data is None where
    there is none, and where it is unusable (a note says so and the file is left as is): cleanup never stops at the
    file it cleans."""
    path = legacy_setting_path()
    if path is None:
        plan.notes.append("HOME not set: no machine setting path; the setting step is skipped")
        return None, None
    data, warning = load_legacy_setting(path)
    if warning:
        plan.notes.append(f"{path}: setting unusable, left as is ({warning})")
        return path, None
    if data is None or plan.read(path) is None:
        return path, None
    return path, data


def legacy_repo_rule(data: dict | None) -> str | None:
    """The Read allow rule an earlier version's every-session wrote for the setting's user repository."""
    repo = data.get("user_repo") if data else None
    return read_rule(Path(repo)) if isinstance(repo, str) and os.path.isabs(repo) else None


def put_setting(plan: Plan, path: Path, data: dict, what: str) -> None:
    yaml = need_yaml()
    raw = plan.read(path) or b""
    if any(line.lstrip().startswith(b"#") or b" #" in line for line in raw.splitlines()):
        plan.notes.append(f"comments in {path} are not kept (its keys and values are)")
    text = yaml.safe_dump(data, sort_keys=False, default_flow_style=False, allow_unicode=True)
    plan.put(path, text.encode("utf-8"), what)


# --- the ownership record --------------------------------------------------------------------------------------


def empty_record() -> dict:
    return {"version": 1, "projects": [], "codex": None, "opencode": None, "opencode_skill": None, "rules": [],
            "settings_created": False, "permissions_created": False, "allow_created": False,
            "deny_rules": [], "deny_created": False, "tmpdir": None, "tmpdir_file": None, "tmpdir_file_created": False,
            "env_created": False}


def load_record() -> dict:
    record = empty_record()
    try:
        data = json.loads(record_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return record
    if not isinstance(data, dict):
        return record
    entry_ok = lambda e: isinstance(e, dict) and isinstance(e.get("path"), str)  # noqa: E731
    record["projects"] = [e for e in data.get("projects", []) if entry_ok(e)] if isinstance(
        data.get("projects"), list) else []
    record["codex"] = data["codex"] if entry_ok(data.get("codex")) else None
    record["opencode"] = data["opencode"] if entry_ok(data.get("opencode")) else None
    skill = data.get("opencode_skill")
    if entry_ok(skill):
        hashes = skill.get("sha256")
        hashes = [hashes] if isinstance(hashes, str) else hashes  # an older record: one hash as a string
        if isinstance(hashes, list) and hashes and all(isinstance(h, str) for h in hashes):
            record["opencode_skill"] = {"path": skill["path"], "sha256": list(dict.fromkeys(hashes))}
    for key in ("rules", "deny_rules"):  # an older record without deny_rules reads as empty
        record[key] = [r for r in data.get(key, []) if isinstance(r, str)] if isinstance(
            data.get(key), list) else []
    if isinstance(data.get("tmpdir"), str) and isinstance(data.get("tmpdir_file"), str):  # only with its file
        record.update(tmpdir=data["tmpdir"], tmpdir_file=data["tmpdir_file"],
                      tmpdir_file_created=data.get("tmpdir_file_created") is True,
                      env_created=data.get("env_created") is True)
    for flag in ("settings_created", "permissions_created", "allow_created", "deny_created"):
        record[flag] = data.get(flag) is True
    return record


def save_record(plan: Plan, before: dict, record: dict) -> None:
    if record == before:
        return
    path = record_path()
    if record == empty_record():
        if plan.read(path) is not None:
            plan.put(path, None, "ownership record cleared")
        return
    plan.put(path, (json.dumps(record, indent=2) + "\n").encode("utf-8"), "ownership record updated")


def union_record(before: dict, after: dict) -> dict:
    """Everything either record owns: written before the targets, so `remove` can undo a run that failed midway."""
    projects = {e["path"]: e for e in before["projects"]}
    projects.update({e["path"]: e for e in after["projects"]})
    merged = {"version": 1, "projects": list(projects.values()), "codex": after["codex"] or before["codex"],
              "opencode": after["opencode"] or before["opencode"],
              "opencode_skill": _union_skill(before["opencode_skill"], after["opencode_skill"]),
              "rules": list(dict.fromkeys(before["rules"] + after["rules"])),
              "deny_rules": list(dict.fromkeys(before["deny_rules"] + after["deny_rules"])),
              "tmpdir": after["tmpdir"] or before["tmpdir"],
              "tmpdir_file": after["tmpdir_file"] or before["tmpdir_file"]}
    for flag in ("settings_created", "permissions_created", "allow_created", "deny_created", "env_created",
                 "tmpdir_file_created"):
        merged[flag] = before[flag] or after[flag]
    return merged


def _union_skill(before: dict | None, after: dict | None) -> dict | None:
    """Every hash either record owns for the same skill path: until the file on disk matches one, Forge owns it."""
    if before and after and before["path"] == after["path"]:
        return {"path": after["path"], "sha256": list(dict.fromkeys(before["sha256"] + after["sha256"]))}
    return after or before


def _entry(entries: list[dict], path: Path) -> dict | None:
    return next((e for e in entries if e["path"] == str(path)), None)


def _without(entries: list[dict], path: Path) -> list[dict]:
    return [e for e in entries if e["path"] != str(path)]


# --- commands --------------------------------------------------------------------------------------------------


def project_dir_arg(value: str) -> Path:
    path = norm(value)
    if not path.is_dir():
        raise Refusal(f"{path}: project folder not found")
    return path


def claude_rules(plan: Plan, record: dict) -> None:
    """Claude's share: the plugin-root rule, the deny rules in every case, and the temp folder where it applies."""
    path = settings_path()
    if not plan.host("claude-code"):
        plan.skip(path, "claude-code not selected (--host)")
        return
    root = claude_root()
    if root is None:
        plan.skip(path, "Claude Code plugin not found")
    else:
        add_rules(plan, record, [root_rule(root)])
    add_rules(plan, record, list(DENY_RULES), "deny")
    add_tmpdir(plan, record)


def cmd_project(args, plan: Plan, record: dict) -> None:
    agents = project_dir_arg(args.project[0]) / ACTIVATION_FILE
    entry = _entry(record["projects"], agents)
    if args.off:
        drop_line(plan, agents, entry)
        record["projects"] = _without(record["projects"], agents)
        return
    plan.wrapper_migration = wrapper_migration(agents.parent)
    conflicts = plan.wrapper_migration["conflicts"]
    plan.stale_skill_wrappers = missing_wrapper_paths(conflicts)
    if conflicts:
        plan.notes.append("Offer to remove the listed wrapper migration conflicts. "
                          "Use remove-migration-wrappers only after explicit approval of the exact rows "
                          "(--wrapper PATH=TARGET_STATE:SHA256).")
    if replace_old_boot(plan, agents.parent, agents):
        added = {"path": str(agents), "created": False, "separator": False}
    else:
        added = add_line(plan, agents)
    if added:
        record["projects"] = _without(record["projects"], agents) + [added]
    found = ((plan.host("claude-code") and claude_root()) or (plan.host("codex") and codex_root())
             or (plan.host("opencode") and opencode_cli()))
    if not found:
        plan.notes.append("no selected host found (no Forge plugin on Claude Code or Codex, no opencode on PATH); "
                          "the line takes effect once one is installed")
    claude_rules(plan, record)
    opencode_parts(plan, record)


def cmd_every_session(args, plan: Plan, record: dict) -> None:
    """--off: remove what an earlier version wrote to start Buddy in every session (the switch, the Codex and
    OpenCode home lines). The OpenCode boot skill stays: projects may still carry the line. The user-repo Read allow
    rule stays too (another tool may rely on it); status names it and `remove` takes it out."""
    setting, data = cleanup_setting(plan)
    if data is not None and _BUDDY_KEY in data:
        put_setting(plan, setting, {k: v for k, v in data.items() if k != _BUDDY_KEY}, "Buddy switch removed")
    elif setting is not None and (data is not None or not os.path.lexists(setting)):  # an unusable one has a note
        plan.same(setting, "Buddy switch not set")
    if plan.host("codex"):
        drop_codex_lines(plan, record)
        record["codex"] = None
    if plan.host("opencode"):
        drop_line(plan, opencode_agents(record), record["opencode"])
        record["opencode"] = None


def recorded_line(entry: dict | None, default: Path) -> tuple[Path, dict | None]:
    """The home AGENTS.md to clean (the recorded path, else default) and the record entry when it names that path."""
    target = Path(entry["path"]) if entry else default
    return target, entry if entry and Path(entry["path"]) == target else None


def drop_codex_lines(plan: Plan, record: dict) -> None:
    """The Codex home line at the recorded path, then at the current CODEX_HOME when that is another file: the one
    Codex loads now. The second gets no record entry, so a file Forge did not create is never deleted."""
    current = codex_dir() / ACTIVATION_FILE
    target, entry = recorded_line(record["codex"], current)
    drop_line(plan, target, entry)
    if os.path.normpath(current) != os.path.normpath(target):
        drop_line(plan, current, None)


def cmd_remove(args, plan: Plan, record: dict) -> None:
    setting, data = cleanup_setting(plan)
    named = [project_dir_arg(value) / ACTIVATION_FILE for value in args.project or []]
    for agents in dict.fromkeys(named + [Path(e["path"]) for e in record["projects"]]):
        drop_line(plan, agents, _entry(record["projects"], agents))
        record["projects"] = _without(record["projects"], agents)
    if data is not None:
        rest = {k: v for k, v in data.items() if k != _BUDDY_KEY}
        if set(rest) <= SETTING_REMOVABLE:
            if os.path.islink(setting):
                put_setting(plan, setting, rest, "machine setting reduced at the link's target, the link kept")
            else:
                plan.put(setting, None, "machine setting removed")
        elif rest != data:
            put_setting(plan, setting, rest, "Buddy switch removed")
        else:
            plan.same(setting, "machine setting keeps keys of its own")
    if plan.host("codex"):
        drop_codex_lines(plan, record)
        record["codex"] = None
    if plan.host("claude-code"):
        rules = list(record["rules"])
        root = claude_root()
        if root is not None:
            rules.append(root_rule(root))
        if legacy_repo_rule(data):
            rules.append(legacy_repo_rule(data))
        drop_tmpdir(plan, record)
        drop_rules(plan, record, rules)
        drop_rules(plan, record, list(record["deny_rules"]), "deny")  # only what Forge recorded, never DENY_RULES
    if plan.host("opencode"):
        drop_line(plan, opencode_agents(record), record["opencode"])
        record["opencode"] = None
        drop_skill(plan, record)
    if os.path.lexists(marker_path()):
        plan.put(marker_path(), None, "offer marker removed")


def cmd_status(args) -> dict:
    root, croot = claude_root(), codex_root()
    skill, oc_root = opencode_skill_path(), opencode_root()[0]
    setting = legacy_setting_path()
    data, warning = load_legacy_setting(setting) if setting is not None else (None, None)
    try:
        obj, refused = load_settings(Plan("status", True, [])), None
    except Refusal as exc:
        obj, refused = None, str(exc)
    allow = (obj or {}).get("permissions", {}).get("allow", [])
    deny = (obj or {}).get("permissions", {}).get("deny", [])
    rule = root_rule(root) if root else None
    project = None
    if args.project:
        folder = norm(args.project[0])
        agents = folder / ACTIVATION_FILE
        line = has_activation_line(agents)
        project = {"dir": str(folder), "agents_md": str(agents), "line": line,
                   "reread_line": has_activation_line(agents, REREAD_LINE),
                   "line_inherited": not line and activation_found(folder)}
        project["wrapper_migration"] = wrapper_migration(folder)
        project["old_boot"] = old_boot_entries(folder) if _kind(folder) == "dir" else []
        if wrappers := missing_wrapper_paths(project["wrapper_migration"]["conflicts"]):
            project["stale_skill_wrappers"] = wrappers
    codex_agents, opencode_agents_md = codex_dir() / ACTIVATION_FILE, opencode_dir() / ACTIVATION_FILE
    switch, codex_line = legacy_switch_on(data), has_activation_line(codex_agents)
    opencode_line = has_activation_line(opencode_agents_md)
    repo_rule = legacy_repo_rule(data)
    env = (obj or {}).get("env")
    in_memory, why = tmpdir_check(obj, load_record())
    why = refused or why
    return {
        "hosts": {
            "claude-code": {
                "cli": shutil.which("claude"), "plugin_root": str(root) if root else None,
                "settings": str(settings_path()),
                "rules": {"plugin_root": rule, "plugin_root_present": rule is not None and rule in allow,
                          "deny": {rule: rule in deny for rule in DENY_RULES}},
                "tmpdir": {"value": env[TMPDIR_VAR] if isinstance(env, dict) and TMPDIR_VAR in env
                           else os.environ.get(TMPDIR_VAR),
                           "temp_in_memory": in_memory, "would_set": why is None, "reason": why},
            },
            "codex": {"cli": shutil.which("codex"), "plugin_root": str(croot) if croot else None},
            "opencode": {
                "cli": opencode_cli(), "framework_root": str(oc_root), "skill": str(skill),
                "skill_present": _read_quiet(skill) == render_opencode_skill(oc_root),
            },
        },
        "earlier_every_session": {
            "present": switch or codex_line or opencode_line,
            "setting": str(setting) if setting is not None and os.path.lexists(setting) else None,
            "switch": switch, "warning": warning,
            "codex_agents_md": str(codex_agents), "codex_line": codex_line,
            "opencode_agents_md": str(opencode_agents_md), "opencode_line": opencode_line,
            "user_repo_rule": repo_rule, "user_repo_rule_present": repo_rule is not None and repo_rule in allow,
        },
        "project": project,
        "offered": os.path.lexists(marker_path()),
        "record": str(record_path()),
    }


def cmd_remove_wrappers(args, plan: Plan) -> int:
    """Both wrapper removal commands: one routine (stale_skill_wrappers.remove_skill_wrappers)."""
    done: list[str] = []
    try:
        if len(args.project) != 1:
            raise Refusal(f"{args.command} takes one --project")
        project = project_dir_arg(args.project[0])
        approvals: dict[str, tuple[str, str, str]] = {}
        for value in args.wrapper:
            approval = parse_approval(value)
            if approvals.setdefault(approval[0], approval) != approval:
                raise Refusal(f"{approval[0]}: approved twice with different rows")
        migration = args.command == "remove-migration-wrappers"
        exports: frozenset[str] = frozenset()
        if migration:
            try:
                exports = exported_skills()
            except (OSError, ValueError):
                pass  # without the plugin list only missing-target wrappers are conflicts
        remove_skill_wrappers(project, list(approvals.values()), exports,
                              ("missing", "reachable") if migration else ("missing",), plan.dry_run, done)
        description = "migration conflict wrapper removed" if migration else "stale skill wrapper removed"
        plan.written.extend({"path": str(project / path), "what": description} for path in approvals)
    except (OSError, Refusal, ValueError) as exc:
        print(f"forge setup: {exc}; already removed: {', '.join(done) or 'nothing'}", file=sys.stderr)
        return 2
    print(json.dumps(plan.result(), indent=2))
    return 0


def offer_check(args) -> None:
    """Print the offer once per machine, only after its marker was written; silent where the marker or the
    project's activation line exists; any error prints nothing."""
    try:
        folder = Path(args.project[0]) if args.project else Path(os.getcwd())
        marker = marker_path()
        if os.path.lexists(marker) or activation_found(norm(folder)):
            return
        marker.parent.mkdir(parents=True, exist_ok=True)
        with open(marker, "x"):
            pass
    except (OSError, ValueError):
        return
    print(OFFER_LINE)


# --- CLI -------------------------------------------------------------------------------------------------------


def _common(host_dest: str) -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--dry-run", action="store_true", default=argparse.SUPPRESS,
                        help="compute and print the changes, write nothing")
    common.add_argument("--host", action="append", choices=HOSTS, default=[], dest=host_dest,
                        help="limit the hosts written (repeatable)")
    return common


def parser() -> argparse.ArgumentParser:
    """--dry-run and --host before or after the subcommand; the --host lists of both places are merged."""
    top = argparse.ArgumentParser(description=__doc__.splitlines()[0], parents=[_common("host")])
    sub = top.add_subparsers(dest="command", required=True)
    for name in ("status", "project", "every-session", "remove", "offer-check", *WRAPPER_REMOVAL_COMMANDS):
        cmd = sub.add_parser(name, parents=[_common("host_sub")])
        if name in ("project", *WRAPPER_REMOVAL_COMMANDS):
            cmd.add_argument("--project", action="append", required=True)
        elif name != "every-session":
            cmd.add_argument("--project", action="append", default=[])
        if name in WRAPPER_REMOVAL_COMMANDS:
            cmd.add_argument("--wrapper", action="append", required=True)
        if name == "project":
            cmd.add_argument("--off", action="store_true")
        if name == "every-session":
            cmd.add_argument("--off", action="store_true", required=True)
    return top


COMMANDS = {"project": cmd_project, "every-session": cmd_every_session, "remove": cmd_remove}


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if args.command == "offer-check":
        offer_check(args)
        return 0
    if args.command == "status":
        print(json.dumps(cmd_status(args), indent=2))
        return 0
    if args.command == "project" and len(args.project) > 1:
        print("forge setup: project takes one --project", file=sys.stderr)
        return 2
    hosts = list(dict.fromkeys(args.host + args.host_sub)) or list(HOSTS)
    plan = Plan(args.command, getattr(args, "dry_run", False), hosts)
    if args.command in WRAPPER_REMOVAL_COMMANDS:
        return cmd_remove_wrappers(args, plan)
    record = load_record()
    before = json.loads(json.dumps(record))
    try:
        COMMANDS[args.command](args, plan, record)
        save_record(plan, before, record)
    except Refusal as exc:
        print(f"forge setup: {exc}; nothing written", file=sys.stderr)
        return 2
    if not plan.dry_run:
        done: list[str] = []
        try:
            merged = union_record(before, record)
            if merged != before:
                write_atomic(record_path(), (json.dumps(merged, indent=2) + "\n").encode("utf-8"))
            plan.apply(done)
        except OSError as exc:
            print(f"forge setup: write failed ({exc}); already written: {', '.join(done) or 'nothing'}; "
                  f"the ownership record {record_path()} lists them, so remove undoes them", file=sys.stderr)
            return 2
    print(json.dumps(plan.result(), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
