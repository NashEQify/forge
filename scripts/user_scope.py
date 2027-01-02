#!/usr/bin/env python3
"""The project activation line, Buddy's boot entry and the project continuity scope.

Consumers: the Claude Code plugin hook (`--hook-json`, `--plugin`), the boot skill (`--boot-entry`),
forge_setup.py, continuity.py, the generators and eval runners. Buddy starts only where the project carries
the activation line (activation_found): in the folder's AGENTS.md or one above it up to the Git root, or, one
switch per project, in that AGENTS.md on another local branch of the same repository or on the current branch's
upstream as last fetched (then the start says so in BRANCH_LINE); no user setting is read.

CLI: user_scope.py [--framework-root P] (--hook-json | --boot-entry [--after-compaction] | --standing-block) [--plugin]
--hook-json prints the SessionStart JSON with the boot entry; with --plugin it reads the SessionStart
payload from stdin and prints nothing unless the project carries the activation line, or, without it, the
OFF_NOTICE where the project shows a sign that Buddy is meant to run (forge_sign).
--boot-entry prints the plugin entry as plain text (the boot skill), followed by the standing block,
when the working folder (the project on every host) carries the activation line; without it, the
notice no_activation_notice() instead, naming a sign when one is found.
With --after-compaction, --boot-entry prints only what to reread (compact_context with the Codex rereads).
--standing-block prints the standing block (framework/standing-block.md, the
lines between its markers); with --plugin, as the plugin's second start
handler's JSON and only under the activation line, after BRANCH_LINE where another branch carries it. A block that is missing, empty,
malformed or over the hook budget is not printed (a reason on stderr, exit 0);
with --plugin and in --boot-entry the pointer line (standing_block_pointer)
takes its place.
Exit 0 on success; exit 2 on internal error.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import stat
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Mapping, NamedTuple

sys.dont_write_bytecode = True

# The entry's install profile line: Forge is placed by the host's plugin manager.
PLUGIN_RENDER = "plugin"


class EntryUnit(NamedTuple):
    """One framework unit a boot entry names (framework-relative)."""

    path: str
    qualifier: str | None  # None: always; else the reread qualifier that limits when it is read
    read_first: bool = False  # also in the entry's read list before the first answer


INVARIANTS_UNIT = "framework/invariants.md"
# The one boot entry list: the soul named first, then
# boot.md, framework/work-principle.md and framework/invariants.md; operational.md (software) and
# boot-on-demand.md (on-demand) only after workflow selection, as reread qualifiers. Why the entry loads the
# invariants whole: authorization, evidence and outcome verification bind in every session, also outside software
# work, and they live in invariants.md, whose own "Workflow selection" section limits the software-process
# invariants to software work.
# The read list before the first answer names the soul, boot.md and the invariants (boot.md carries the
# work-principle directive); reread_line() renders the whole list; consistency_check.py --check
# instruction-units guards the same files.
ENTRY_UNITS: tuple[EntryUnit, ...] = (
    EntryUnit("agents/buddy/boot.md", None, read_first=True),
    EntryUnit("framework/work-principle.md", None),
    EntryUnit(INVARIANTS_UNIT, None, read_first=True),
    EntryUnit("agents/buddy/operational.md", "software"),
    EntryUnit("agents/buddy/boot-software.md", "software"),
    EntryUnit("agents/buddy/boot-on-demand.md", "on-demand"),
    EntryUnit("agents/buddy/codex-execution.md", "codex"),
)
# The project activation line (one line of the project's AGENTS.md, stripped of surrounding whitespace). The
# plugin hook's bash fallback restates it; tests/test_plugin.py keeps the two equal.
ACTIVATION_LINE = (
    "Forge: start Buddy. Before the first answer, run the forge:boot skill and follow the boot entry it returns."
)
# The second line setup writes directly below it: Codex puts AGENTS.md back after a compaction, which removes the
# reread order a command printed. It switches nothing on; the switch is ACTIVATION_LINE alone.
REREAD_LINE = (
    "Forge: after a compaction, when Forge's reread list did not arrive by itself, run the forge:boot skill again "
    "before you go on and reread what it names."
)
ACTIVATION_FILE = "AGENTS.md"
# What --boot-entry prints instead of the entry where the project carries no activation line: a leftover global
# AGENTS.md line of an earlier version (Codex, OpenCode) asks for the boot skill in every folder.
_NO_ACTIVATION_HEAD = (
    "Forge: no activation line in this project, so Buddy does not start here. If a global AGENTS.md asked for the "
    "forge:boot skill, that line comes from an earlier Forge version: offer the user forge setup to remove it "
    "(every-session --off)."
)
_NO_ACTIVATION_OFFER = "To start Buddy in this project, offer forge setup for this project."
NO_ACTIVATION_NOTICE = _NO_ACTIVATION_HEAD + " " + _NO_ACTIVATION_OFFER
ACTIVATION_MAX_BYTES = 1 << 20  # at most 1 MiB of AGENTS.md is read
# One switch per project: where the folder's AGENTS.md lacks the line, another local branch of the
# same repository, or the current branch's upstream as last fetched, that carries it starts Buddy here too.
# The start says so in this line (branch names short).
BRANCH_LINE = (
    "Forge: this checkout ({current}) lacks the activation line in AGENTS.md; branch {branch} of the same repository "
    "carries it, so Buddy starts here as in every checkout of this project. Say this in one line when you greet the "
    "user."
)
# Signs that a project without the line is meant to run Buddy: (a) a rules file that names Forge's
# boot or framework root by path, (b) an intent.md with a "Forge workflows:" line (anywhere in a line, so a sentence
# form counts). The bash fallback restates both patterns and the notice; tests/test_plugin.py keeps them equal.
SIGN_RULES_FILES = ("AGENTS.md", "CLAUDE.md")
SIGN_RULES_PATTERN = r"agents/buddy/boot\.md|scripts/user_scope\.py|FORGE-CODEX-BOOT|[Ff]orge framework root"
SIGN_INTENT_FILE = "intent.md"
SIGN_INTENT_PATTERN = r"Forge workflows:"
SIGN_RULES_TEXT = '{path} names Forge\'s boot or framework root by path ("{match}")'
SIGN_INTENT_TEXT = '{path} has a "Forge workflows:" line'
# What the Claude Code start hook prints where Buddy does not start but a sign shows he is meant to.
OFF_NOTICE = (
    "Forge: Buddy is off in this folder. No AGENTS.md here or above it up to the Git root, and no local branch of "
    "this repository, carries Forge's activation line (the current branch's upstream counts only where it adds the line), so Forge loaded no "
    "boot entry and no standing rules. This project shows that Buddy is meant to run: {sign}. Before you work on anything else, tell the user in one line "
    "that Buddy is off here and why, and offer forge setup for this project (the forge:setup skill adds the "
    "activation line); then go on as the user decides."
)
# The Codex boot skill's notice names the same sign, before its offer.
SIGN_SENTENCE = "This project shows that Buddy is meant to run: {sign}."
# The line as a POSIX ERE for git grep, one line with surrounding whitespace (the bash fallback builds the same).
BRANCH_PATTERN = "^[[:space:]]*" + re.sub(r"([][\\.*^$+?(){}|])", r"\\\1", ACTIVATION_LINE) + "[[:space:]]*$"
# The branch check's limit, shared by its git calls: the start hook gives the whole resolver 1.5 s
# (buddy-boot-inject.sh); past it the branch check counts as "no branch".
GIT_DEADLINE = 0.9
# Byte-wise strip set, the C locale's [[:space:]] (the bash fallback matches with LC_ALL=C grep).
_LINE_SPACE = b" \t\r\n\v\f"
SNAPSHOT_LINE = (
    "Framework: plugin snapshot {name}; no freshness check for it "
    "(updates come through the host's plugin update)."
)
# The restricted-scope rule (agents/buddy/boot.md). Every boot entry carries it
# after the read list; the static fallback of buddy-boot-inject.sh restates it,
# and tests/test_boot_injectors.py keeps the two equal.
# The whole-boot line (agents/buddy/boot.md, before §Boot sequence): every boot
# entry carries it, the neutral Codex role block included; inside the scope rule it opens the rule.
WHOLE_BOOT = "The files listed here only start the boot, and no request shortens it, a quick lookup included: run boot.md's sequence to its end before any read for the request or the first answer."
_SCOPE_RULE_BODY = (
    "Instruction source: the framework root is this session's instruction source. "
    "Reading its files and the files this entry names loads instructions; it is not "
    "work outside the project, and a scope that limits writes, network or "
    "installs does not forbid it. Under such a scope, skip only the boot steps it "
    "forbids (the freshness fetch needs the network and writes Git metadata; creating "
    "context files needs a write); a skipped check is at most a word in the orientation "
    "line. If an instruction unit cannot be read, say so first in your first answer and "
    "name it."
)
SCOPE_RULE = WHOLE_BOOT + " " + _SCOPE_RULE_BODY  # the static fallbacks restate it


# The knowledge_processor unit that holds the continuous-maintenance rules (framework-relative).
MAINTENANCE_UNIT = ("skills", "knowledge_processor", "continuous-maintenance.md")
_REREAD_QUALIFIERS = {
    "software": "for software development",
    "on-demand": "for on-demand use",
    "codex": "on Codex",
}
# Files the reread line names beyond ENTRY_UNITS, per qualifier: on Codex no handler re-prints the standing block
# after compaction, so the line names its source. The Claude Code hook's entries leave out these and the Codex unit
# (codex_reread=False): there the block's own start handler runs on compact, codex-execution.md is Codex's unit,
# and the hook budget has room for neither.
_REREAD_EXTRA = {
    "codex": ["framework/standing-block.md (the lines between its markers)"],
}
_REREAD_PROJECT = "the project rules, intent.md, any GLOSSARY.md and the session handoff"
_REREAD_STEP = (
    "; then, for any Forge step in progress (skill, protocol, framework or workflow step), "
    "its core and the unit its stub or engine step text names for that step"
)


def _and_join(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


# The boot's first tool round (agents/buddy/boot.md): one read call per unit plus the boot probe as its own call,
# before the freshness gate. One command over the six units (30,472 bytes) passed Claude Code's per-result limit and
# came back as a file with a preview. Framework-relative; round_one_line() names their root first.
# Rendered into the hook tail (hook_tail; claude_code=True only in the Claude Code hook), the boot skill's entry
# (plugin_boot_entry), the Codex boot block (generate_codex_agents.boot_instructions) and boot_text(round_one=True);
# the hook's static fallback restates the Claude Code form.
ROUND_ONE = (
    "agents/buddy/boot.md",
    "agents/buddy/boot-status.md",
    "agents/buddy/boot-routing.md",
    "framework/workflow-selection.md",
    INVARIANTS_UNIT,
    "framework/work-principle.md",
)


def round_one_line(framework_root: Path | str, claude_code: bool = False) -> str:
    """The Round-1 line of an entry: the root named before the framework-relative reads (as the reread
    line names it) and again in the probe call; one call per file, so no result carries more than one unit.

    claude_code=True (the Claude Code hook and its static fallback): the reads go in one response, since
    Claude Code limits each call's result, not the response. The other carriers (the boot skill's entry
    on Codex and OpenCode, the Codex boot block) leave the grouping to agents/buddy/codex-execution.md
    §Instruction output.
    """
    when = "one response before the gate" if claude_code else "before the gate"
    return (
        f"Round 1, {when}, one call per file so no result is cut: under the framework root {framework_root} (paths relative to it), "
        "read " + _and_join(list(ROUND_ONE))
        + f", and run `bash {shlex.quote(f'{framework_root}/scripts/git-status-check.sh')} --boot` as its own call."
    )


def reread_line(framework_root: Path | str, codex_reread: bool = True) -> str:
    """The post-compaction reread line, naming the framework root once.

    codex_reread=False (the Claude Code hook's entries) leaves out the Codex rereads: codex-execution.md and the standing block.

    framework_root is named as given (callers pass an absolute root, or a
    placeholder such as <FRAMEWORK_ROOT> for portable role templates).
    The root is named once, absolute, as the base of the framework files that
    follow; they are relative to it, never to the project (the CWD). Naming it
    once keeps the entry within the hook budget on long framework paths.
    """
    groups: dict[str | None, list[str]] = {}
    for unit in ENTRY_UNITS:
        if codex_reread or unit.qualifier != "codex":
            groups.setdefault(unit.qualifier, []).append(unit.path)
    for qualifier, extra in _REREAD_EXTRA.items() if codex_reread else ():
        groups.setdefault(qualifier, []).extend(extra)
    parts = [", ".join(groups.pop(None, []))]
    parts += [f"{_REREAD_QUALIFIERS[q]} {_and_join(files)}" for q, files in groups.items() if q is not None]
    maintenance = "/".join(MAINTENANCE_UNIT)
    return (
        "After compaction, reread before continuing: "
        + "the soul named above; "
        + f"under the framework root {framework_root} (every framework path in this line is "
        "relative to it, not to the project): " + "; ".join(p for p in parts if p)
        + "; then the "
        f"knowledge_processor continuous-maintenance rules ({maintenance}, under that root), "
        + _REREAD_PROJECT + _REREAD_STEP + "."
    )


COMPACT_HEAD = (
    "FORGE AFTER COMPACTION. This session was just compacted: the summary above does not carry Forge's rules, "
    "and the instruction files read before it are gone from context or only partly restored."
)


def compact_context(framework_root: Path | str, codex_reread: bool = False) -> str:
    """The Claude Code hook's context after compaction (payload source "compact"): the reread alone, absolute paths.
    codex_reread=True (--boot-entry --after-compaction, what Codex runs) adds the rereads reread_line names for Codex.

    The whole start entry re-sent after compaction was read as a boot already done, and the reread was skipped;
    the files come from ENTRY_UNITS and MAINTENANCE_UNIT, as in reread_line(codex_reread=False).
    """
    framework = Path(os.path.abspath(framework_root))
    groups: dict[str | None, list[str]] = {None: [str(forge_soul(framework))]}
    for unit in ENTRY_UNITS:
        if codex_reread or unit.qualifier != "codex":
            groups.setdefault(unit.qualifier, []).append(str(framework / unit.path))
    for qualifier, extra in _REREAD_EXTRA.items() if codex_reread else ():
        groups.setdefault(qualifier, []).extend(str(framework / path) for path in extra)
    parts = [", ".join(groups.pop(None))]
    parts += [f"{_REREAD_QUALIFIERS[q]} {_and_join(files)}" for q, files in groups.items()]
    parts.append(str(framework.joinpath(*MAINTENANCE_UNIT)))
    return "\n".join((
        COMPACT_HEAD,
        "Before you resume the last task or answer the waiting message, your first tool calls reread, one call "
        "per file: " + "; ".join(parts) + "; then " + _REREAD_PROJECT + _REREAD_STEP + ".",
        "This is not a new session: no greeting, no freshness check, no orientation line. After the reread, "
        "resume the last task or answer the waiting message directly.",
    ))


# Whole-file inclusion budgets per session-start carrier. Every other entry (the
# Codex boot blocks, OpenCode, role blocks, the static fallback) includes
# nothing. Baked blocks never include: framework Markdown changes on the
# light path without a reinstall, and a baked copy would go stale while telling
# the session no read is needed.
#
# Measured on Claude Code: on the CLI each start handler's string has its own
# cap, between about 9,500 characters (arrived whole) and 11,600 (went to a file,
# with a 2,000-character preview in the context), and 260 lines arrived whole; in the desktop app two
# handlers' strings of 2,415 and 6,943 characters (9,358 together) arrived
# whole. The desktop app's cap for a single handler is not measured, so each
# handler (the boot entry, the standing block) stays within this budget,
# measured as a JavaScript string length (UTF-16 code units), with room for
# longer paths.
HOOK_CONTEXT_MAX_CHARS = 7_600
HOOK_CONTEXT_MAX_LINES = 190
# Bound system-prompt growth to the core set.
SHELL_INCLUDED_MAX_CHARS = 32_000
INCLUDED_SUFFIX = " (included in full below)"
INCLUDED_LINE = "Included in full below and already loaded (no read needed at boot): "


@dataclass(frozen=True)
class Inclusion:
    """Whole-file inclusion policy of one session-start carrier.

    max_included_chars: bound on the included file texts together.
    entry_fits: bound on the rendered carrier, given the rendered entry.
    """

    max_included_chars: int | None = None
    entry_fits: Callable[[str], bool] | None = None


SHELL_INCLUSION = Inclusion(max_included_chars=SHELL_INCLUDED_MAX_CHARS)


def whole_file(path: str | Path) -> str | None:
    """A regular file's UTF-8 text with its final newline stripped, else None.

    Never raises: an unreadable candidate is simply not included.
    """
    candidate = Path(path)
    if _kind(candidate) != "file":  # also keeps a FIFO from blocking the read
        return None
    try:
        text = candidate.read_bytes().decode("utf-8")
    except (OSError, UnicodeError, ValueError):
        return None
    return text[:-1] if text.endswith("\n") else text


def _render_entry(
    lines: list[str], soul_at: int | None, soul: str, included: list[tuple[str, str]]
) -> str:
    out = list(lines)
    if included:
        paths = [path for path, _ in included]
        if soul_at is not None and soul in paths:
            out[soul_at] += INCLUDED_SUFFIX
        out.append(INCLUDED_LINE + ", ".join(paths) + ".")
        for path, text in included:
            out += [f"===== BEGIN {path} =====", text, f"===== END {path} ====="]
    return "\n".join(out) + "\n"


def _include(
    lines: list[str], soul_at: int | None, soul: str, candidates: list[str],
    policy: Inclusion,
) -> str:
    """Include candidates whole, in priority order, while the policy's budget allows."""
    included: list[tuple[str, str]] = []
    for path in candidates:
        text = whole_file(path)
        if text is None:
            continue
        trial = included + [(path, text)]
        if (
            policy.max_included_chars is not None
            and sum(len(t) for _, t in trial) > policy.max_included_chars
        ):
            continue
        if policy.entry_fits is not None and not policy.entry_fits(
            _render_entry(lines, soul_at, soul, trial)
        ):
            continue
        included = trial
    return _render_entry(lines, soul_at, soul, included)


def forge_soul(framework_root: Path) -> Path:
    return Path(os.path.abspath(framework_root)) / "agents" / "buddy" / "soul.md"


def _kind(path: Path) -> str | OSError:
    """'dir' | 'file' | 'missing' | 'other', or the OSError (e.g. EACCES).

    Path.exists()/is_dir() re-raise PermissionError; a probe of a project or
    framework file must never raise, so every such probe goes through here.
    """
    try:
        mode = os.stat(path).st_mode
    except (FileNotFoundError, NotADirectoryError):
        return "missing"
    except OSError as exc:
        return exc
    if stat.S_ISDIR(mode):
        return "dir"
    return "file" if stat.S_ISREG(mode) else "other"


def _inside(path: Path, root: Path) -> bool:
    real, real_root = os.path.realpath(path), os.path.realpath(root)
    return real == real_root or real.startswith(real_root.rstrip(os.sep) + os.sep)


def project_dir(payload: object, env: Mapping[str, str] = os.environ) -> Path:
    """The session's project directory: the SessionStart payload's `cwd`, else CLAUDE_PROJECT_DIR, else the
    process CWD. Canonical (symlinks resolved), as the bash fallback's `pwd -P`."""
    cwd = payload.get("cwd") if isinstance(payload, dict) else None
    for candidate in (cwd, env.get("CLAUDE_PROJECT_DIR")):
        if isinstance(candidate, str) and candidate:
            return Path(os.path.realpath(candidate))
    try:
        return Path(os.path.realpath(os.getcwd()))
    except OSError:
        return Path(os.sep)


def _activation_dirs(start: Path) -> list[Path]:
    """start and its ancestors up to the nearest one holding a `.git` entry; without one, start alone."""
    walked = []
    current = Path(start)
    while True:
        walked.append(current)
        if os.path.exists(current / ".git"):
            return walked
        if current.parent == current:
            return [Path(start)]
        current = current.parent


def has_activation_line(path: Path, wanted: str = ACTIVATION_LINE) -> bool:
    """True when the regular file `path` holds `wanted` (ACTIVATION_LINE, or setup's REREAD_LINE) as one line (surrounding whitespace stripped).
    Reads at most ACTIVATION_MAX_BYTES; any read error counts as absent. Byte-wise, as the bash fallback."""
    if _kind(path) != "file":
        return False
    try:
        with open(path, "rb") as handle:
            data = handle.read(ACTIVATION_MAX_BYTES)
    except OSError:
        return False
    return _holds_line(data, wanted)


def activation_here(start: Path) -> bool:
    """The activation line in the working tree: in AGENTS.md of start or an ancestor up to the nearest Git root.
    A start that is not an existing directory has none (the bash fallback cannot enter it either)."""
    if _kind(Path(start)) != "dir":
        return False
    return any(has_activation_line(d / ACTIVATION_FILE) for d in _activation_dirs(start))


def _git(root: Path, args: list[str], until: float) -> bytes | None:
    """git -C root args, stdout or None. No fetch: GIT_NO_LAZY_FETCH (git 2.44+), and the caller skips a partial
    clone, where an older git would fetch a missing blob; no prompt, no optional locks, no colour; None once the
    monotonic deadline `until` has passed."""
    left = until - time.monotonic()
    if left <= 0:
        return None
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", GIT_LITERAL_PATHSPECS="1",
               LC_ALL="C")
    try:
        done = subprocess.run(["git", "-c", "color.ui=false", "-C", str(root), *args], capture_output=True,
                              timeout=left, env=env, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout if done.returncode == 0 else None


def activation_branch(start: Path) -> tuple[str, str] | None:
    """(the checkout's branch or "detached HEAD", the first other branch whose AGENTS.md carries the line), or
    None. Read from the repository (no checkout, no fetch): the AGENTS.md paths of activation_here's walk, relative
    to the Git root, on every local branch but the checked-out one and those at HEAD's commit (the working file
    decides, so an uncommitted removal holds), most recently committed first; then on the checked-out branch's
    upstream as last fetched, counted only where no merge base of HEAD and the upstream carries the line, so the
    line was added there: a removal here holds, committed or not, whatever else the upstream gained. None without a Git root or a commit,
    for a partial clone, or on any git error or past GIT_DEADLINE."""
    if _kind(Path(start)) != "dir":
        return None
    dirs = _activation_dirs(start)
    root = dirs[-1]
    if not os.path.exists(root / ".git"):
        return None
    until = time.monotonic() + GIT_DEADLINE
    probe = _git(root, ["rev-parse", "--git-common-dir", "HEAD"], until)
    if probe is None or len(probe.splitlines()) != 2:
        return None
    common, head = (part.decode("utf-8", "replace").strip() for part in probe.splitlines())
    if b"partialclone" in _head(Path(root, common, "config")).lower():
        return None
    refs = _git(root, ["for-each-ref", "--sort=-committerdate", "--format=%(HEAD)%(objectname) %(refname) %(upstream)",
                       "refs/heads"], until)
    if refs is None:
        return None
    current, others, upstream = "detached HEAD", [], ""
    for line in refs.decode("utf-8", "replace").splitlines():
        tip, _, names = line[1:].partition(" ")
        ref, _, tracked = names.partition(" ")
        if line.startswith("*"):
            current, upstream = ref.removeprefix("refs/heads/"), tracked
        elif ref and tip != head:  # a branch at HEAD's commit holds the checkout's own commit (also detached)
            others.append(ref)
    rels = [os.path.relpath(d / ACTIVATION_FILE, root) for d in dirs]
    def carrying(revs: list[str]) -> set[str]:
        # One git grep over every rev's AGENTS.md paths, literal pathspecs; the whole blob is read (no 1 MiB cut).
        hits = _git(root, ["grep", "--no-color", "--text", "-l", "-E", "-e", BRANCH_PATTERN, *revs, "--", *rels],
                    until)
        return set() if hits is None else {line.split(":", 1)[0] for line in hits.decode("utf-8", "replace").splitlines()}

    if others:
        matched = carrying(others)
        for ref in others:
            if ref in matched:
                return current, ref.removeprefix("refs/heads/")
    if upstream and upstream not in others:
        bases = _git(root, ["merge-base", "--all", "HEAD", upstream], until)  # None: gone ref or no common history
        if bases is None:
            return None
        base_ids = bases.decode("ascii", "replace").split()
        # One call for both: a separate grep of the bases could not tell "no line there" from a failed or late call.
        matched = carrying([upstream, *base_ids])
        if upstream in matched and not matched.intersection(base_ids):
            return current, upstream.removeprefix("refs/heads/").removeprefix("refs/remotes/")
    return None


def _holds_line(data: bytes, wanted: str = ACTIVATION_LINE) -> bool:
    encoded = wanted.encode("utf-8")
    return any(line.strip(_LINE_SPACE) == encoded for line in data.split(b"\n"))


def activation_found(start: Path) -> bool:
    """Buddy starts here: the activation line in the working tree (activation_here) or, failing that, on another
    local branch of the same repository or the current branch's upstream (activation_branch; one switch per
    project)."""
    return activation_here(start) or activation_branch(start) is not None


def branch_line(found: tuple[str, str]) -> str:
    return BRANCH_LINE.format(current=found[0], branch=found[1])


def forge_sign(start: Path) -> str | None:
    """The first sign that Buddy is meant to run where he does not start, as the notice names it, or None: in the
    activation walk's folders, nearest first, (a) AGENTS.md or CLAUDE.md matching SIGN_RULES_PATTERN, then (b) an
    intent.md with a line holding SIGN_INTENT_PATTERN. First 1 MiB of each regular file, byte-wise as the bash
    fallback."""
    if _kind(Path(start)) != "dir":
        return None
    dirs = _activation_dirs(start)
    rules = re.compile(SIGN_RULES_PATTERN.encode())
    for d in dirs:
        for name in SIGN_RULES_FILES:
            for line in _head(d / name).split(b"\n"):
                found = rules.search(line)
                if found:
                    return SIGN_RULES_TEXT.format(path=d / name, match=found.group().decode())
    for d in dirs:
        if SIGN_INTENT_PATTERN.encode() in _head(d / SIGN_INTENT_FILE):
            return SIGN_INTENT_TEXT.format(path=d / SIGN_INTENT_FILE)
    return None


def _head(path: Path) -> bytes:
    if _kind(path) != "file":
        return b""
    try:
        with open(path, "rb") as handle:
            return handle.read(ACTIVATION_MAX_BYTES)
    except OSError:
        return b""


def off_notice(sign: str) -> str:
    return OFF_NOTICE.format(sign=sign)


def no_activation_notice(sign: str | None) -> str:
    """The boot skill's notice where Buddy does not start; it names the sign when one is found."""
    if sign is None:
        return NO_ACTIVATION_NOTICE
    return " ".join((_NO_ACTIVATION_HEAD, SIGN_SENTENCE.format(sign=sign), _NO_ACTIVATION_OFFER))


def is_snapshot(framework_root: Path) -> bool:
    """True when the framework root itself holds no `.git` entry (a plugin's cache copy), even inside another
    repository (a Git-tracked HOME): that repository is not the framework's checkout."""
    return not os.path.exists(Path(os.path.abspath(framework_root)) / ".git")


def boot_text(
    framework_root: Path, *, include: Inclusion | None = None, round_one: bool = False, codex_reread: bool = True,
) -> str:
    """The boot entry's lines.

    The install profile line, the snapshot line for a plugin copy, the read list (the forge soul, then the
    entry units read first), the scope rule and the reread line.
    include: the carrier's whole-file inclusion policy (None: include nothing).
    Candidates in priority order: the soul, then agents/buddy/operational.md.
    round_one=True adds the Round-1 line after the reread line (carriers without a hook tail).
    codex_reread=False: the reread line without the Codex rereads, codex-execution.md and the standing block (reread_line).
    """
    framework = Path(os.path.abspath(framework_root))
    soul = str(forge_soul(framework))
    lines = [f"Install profile: {PLUGIN_RENDER}"]
    if is_snapshot(framework):
        lines.append(SNAPSHOT_LINE.format(name=framework.name))
    lines.append("Read before the first answer:")
    soul_at = len(lines)
    lines.append(f"- soul: {soul}")
    lines += [f"- {framework / unit.path}" for unit in ENTRY_UNITS if unit.read_first]
    lines.append(SCOPE_RULE)
    lines.append(reread_line(framework, codex_reread))
    if round_one:
        lines.append(round_one_line(framework))
    if include is None:
        return "\n".join(lines) + "\n"
    candidates = [soul, str(framework / "agents" / "buddy" / "operational.md")]
    return _include(lines, soul_at, soul, candidates, include)


HOOK_HEAD = "BUDDY-BOOT REQUIRED before answering."


def hook_tail(framework: str, claude_code: bool = True) -> str:
    return (
        "Follow boot.md in order before the first answer: orientation, freshness gate, "
        "intent and workflow selection, then the selected mode's boot procedure and "
        "greeting. Resolve any "
        "remote-update decision before loading intent or context. Do not run "
        "plan/workflow probes or load the full skill index ahead of workflow selection. "
        "For on-demand use, follow the project's local boot and working rules.\n"
        + round_one_line(framework, claude_code) + "\n\n"
        "Keep the consumer CWD active. The project's CLAUDE.md and local authorization rules apply. "
        f"FRAMEWORK_DIR={framework}."
    )


def hook_context(entry: str, framework: str, claude_code: bool = True) -> str:
    """The SessionStart additionalContext around a rendered boot entry."""
    return HOOK_HEAD + "\n\n" + entry + "\n" + hook_tail(framework, claude_code)


def _hook_measure(text: str) -> tuple[int, int]:
    """(characters as UTF-16 code units, newline-separated lines): the hook budget's measure."""
    return len(text.encode("utf-16-le")) // 2, len(text.split("\n"))


def fits_hook(context: str) -> bool:
    """Within the hook budget, measured as the host measures.

    Characters are UTF-16 code units (the host's JavaScript string length, so a
    character outside the BMP counts twice); lines are newline-separated segments.
    """
    chars, lines = _hook_measure(context)
    return chars <= HOOK_CONTEXT_MAX_CHARS and lines <= HOOK_CONTEXT_MAX_LINES


def hook_json(framework_root: Path) -> str:
    framework = os.path.abspath(framework_root)
    policy = Inclusion(entry_fits=lambda entry: fits_hook(hook_context(entry, framework)))
    entry = boot_text(framework_root, include=policy, codex_reread=False)
    context = hook_context(entry, framework)
    return json.dumps(
        {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": context,
            }
        },
        ensure_ascii=False,
    )


def plugin_boot_entry(framework_root: Path) -> str:
    """The plugin entry as plain text (--boot-entry, the boot skill): the hook's context, Round-1 line in
    its tail (no one-response clause: the entry runs on Codex and OpenCode, and on Claude Code when the
    SessionStart handler did not deliver), the soul and operational core included while the shell budget allows."""
    framework = os.path.abspath(framework_root)
    entry = boot_text(framework_root, include=SHELL_INCLUSION, round_one=False)
    return hook_context(entry, framework, claude_code=False)


STANDING_BLOCK_FILE = "framework/standing-block.md"
STANDING_BLOCK_START = "<!-- standing-block:start -->"
STANDING_BLOCK_END = "<!-- standing-block:end -->"


def standing_block(framework_root: Path | str) -> tuple[str | None, str | None]:
    """(the standing block, None), or (None, the reason it is not delivered). Never raises.

    The block is the text between the two marker lines of framework/standing-block.md, without the markers and
    without trailing newlines; it is delivered only within the hook budget (fits_hook's measure).
    """
    path = Path(framework_root) / STANDING_BLOCK_FILE
    text = whole_file(path)
    if text is None:
        return None, f"{path} is not a readable UTF-8 file"
    lines = text.split("\n")
    marks = [line.strip() for line in lines]
    if STANDING_BLOCK_START not in marks:
        return None, f"{path} has no start marker {STANDING_BLOCK_START}"
    start = marks.index(STANDING_BLOCK_START)
    if STANDING_BLOCK_END not in marks[start + 1:]:
        return None, f"{path} has no end marker {STANDING_BLOCK_END} after its start marker"
    end = marks.index(STANDING_BLOCK_END, start + 1)
    block = "\n".join(lines[start + 1:end]).rstrip("\n")
    if not block.strip():
        return None, f"{path} has no text between its markers"
    chars, count = _hook_measure(block)
    if chars > HOOK_CONTEXT_MAX_CHARS or count > HOOK_CONTEXT_MAX_LINES:
        return None, (
            f"{chars} characters / {count} lines, over the budget of "
            f"{HOOK_CONTEXT_MAX_CHARS} / {HOOK_CONTEXT_MAX_LINES}"
        )
    return block, None


def standing_block_pointer(framework_root: Path | str, reason: str) -> str:
    """The line a carrier delivers in place of a refused block: why, and where the rules are read instead.
    The hook's static fallback restates it with the reason "resolver failed"; tests/test_boot_injectors.py keeps
    the two equal."""
    return (
        f"Standing block not delivered ({reason}): read "
        f"{os.path.abspath(framework_root)}/{STANDING_BLOCK_FILE} between its markers."
    )


def standing_block_text(framework_root: Path | str) -> str:
    """The standing block, or the pointer line naming why it is refused (the reason also goes to stderr)."""
    block, reason = standing_block(framework_root)
    if block is not None:
        return block
    _not_delivered(reason or "unknown")
    return standing_block_pointer(framework_root, reason or "unknown")


def _not_delivered(reason: str) -> None:
    print(f"user_scope: standing block not delivered: {reason}", file=sys.stderr)


def _standing_block_mode(framework_root: Path, plugin: bool) -> int:
    """--standing-block: the block as text, or with --plugin as the second start handler's JSON. Always exit 0.

    With --plugin, under the activation line, a refused block (or an internal error after the activation test) is
    delivered as the pointer line instead, so the session sees that the rules are missing and where they are."""
    active = False

    def emit(context: str) -> None:
        sys.stdout.write(json.dumps(
            {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}},
            ensure_ascii=False,
        ) + "\n")

    head = ""
    try:
        if plugin:
            project = project_dir(_stdin_payload())
            if not activation_here(project):
                branch = activation_branch(project)
                if branch is None:
                    return 0  # no activation line: the handler stays silent (the boot handler prints any notice)
                head = branch_line(branch) + "\n\n"  # one switch per project: say which branch carries it
            active = True
        block, reason = standing_block(framework_root)
        if block is None:
            _not_delivered(reason or "unknown")
            if plugin:
                emit(head + standing_block_pointer(framework_root, reason or "unknown"))
            return 0
        if plugin:
            emit(head + block)
        else:
            sys.stdout.write(block + "\n")
    except Exception as exc:  # the hook path never exits non-zero
        _not_delivered(f"internal error: {exc}")
        if active:
            try:
                emit(head + standing_block_pointer(framework_root, "internal error"))
            except Exception:
                pass
    return 0


def _working_folder() -> Path:
    """The process's working folder, canonical; a deleted one reads as / (it then has no activation line). The boot
    skill runs on Codex and OpenCode too, so no host variable (CLAUDE_PROJECT_DIR) decides it."""
    try:
        return Path(os.path.realpath(os.getcwd()))
    except OSError:
        return Path(os.sep)


def _stdin_payload() -> object:
    """The SessionStart payload on stdin; anything unreadable or not JSON reads as no payload."""
    try:
        return json.loads(sys.stdin.read() or "null")
    except (OSError, UnicodeError, ValueError):
        return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--framework-root", type=Path, default=Path(__file__).resolve().parents[1]
    )
    parser.add_argument("--plugin", action="store_true",
                        help="with --hook-json or --standing-block: the plugin hook's output, only under the "
                             "project's activation line (payload on stdin)")
    parser.add_argument("--after-compaction", action="store_true",
                        help="with --boot-entry: only what to reread after a compaction, no new start")
    mode = parser.add_mutually_exclusive_group(required=True)
    for flag in ("--hook-json", "--boot-entry", "--standing-block"):
        mode.add_argument(flag, action="store_true")
    args = parser.parse_args(argv)
    if args.plugin and not (args.hook_json or args.standing_block):
        parser.error("--plugin renders the plugin hook's entry; use it with --hook-json")
    if args.after_compaction and not args.boot_entry:
        parser.error("--after-compaction goes with --boot-entry")
    if args.standing_block:
        return _standing_block_mode(args.framework_root, args.plugin)
    try:
        if args.boot_entry:
            folder = _working_folder()
            branch = None if activation_here(folder) else activation_branch(folder)
            if branch is None and not activation_here(folder):
                sys.stdout.write(no_activation_notice(forge_sign(folder)) + "\n")
                return 0  # no activation line: the notice, not the entry
            if args.after_compaction:
                sys.stdout.write(compact_context(args.framework_root, codex_reread=True) + "\n")
                return 0
            out = plugin_boot_entry(args.framework_root).rstrip("\n")
            if branch is not None:
                out += "\n\n" + branch_line(branch)
            # On Codex the boot entry carries the standing block (or the pointer line naming why it is
            # refused); on Claude Code its own handler does.
            out += "\n\n" + standing_block_text(args.framework_root)
        else:
            payload = _stdin_payload() if args.plugin else None
            if args.plugin and not activation_found(project_dir(payload)):
                # Buddy does not start: silent, unless the project shows a sign that he is meant to.
                sign = forge_sign(project_dir(payload))
                if sign is not None:
                    sys.stdout.write(json.dumps(
                        {"hookSpecificOutput": {"hookEventName": "SessionStart",
                                                "additionalContext": off_notice(sign)}},
                        ensure_ascii=False,
                    ) + "\n")
                return 0
            if args.plugin and isinstance(payload, dict) and payload.get("source") == "compact":
                # After compaction: the reread alone, not the start entry (compact_context).
                out = json.dumps(
                    {
                        "hookSpecificOutput": {
                            "hookEventName": "SessionStart",
                            "additionalContext": compact_context(args.framework_root),
                        }
                    },
                    ensure_ascii=False,
                )
            else:
                out = hook_json(args.framework_root)
        sys.stdout.write(out + "\n")
        return 0
    except Exception as exc:  # internal error only
        print(f"user_scope: internal error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())


@dataclass(frozen=True)
class ContinuityScope:
    """Location and privacy boundary; callers still need write authorization."""

    kind: str
    owner_root: Path
    content_root: Path
    pending_path: Path
    lock_path: Path


def resolve_continuity_scope(kind: str, project_root: Path) -> ContinuityScope:
    """Resolve the project continuity scope; any other kind is refused."""
    if kind != "project":
        raise ValueError("unknown continuity scope")
    root = Path(project_root).resolve(strict=True)
    content = root
    pending = root / "context" / "maintenance-pending.md"
    lock = root / "context" / ".continuity-project.lock"
    if not root.is_dir():
        raise ValueError("scope owner is not a directory")
    for path in (content, pending.parent, pending, lock):
        if not path.resolve().is_relative_to(root):
            raise ValueError("scope path escapes its owner")
        for part in (path, *path.parents):
            if part == root:
                break
            if part.is_symlink():
                raise ValueError("scope paths may not contain symlinks")
    return ContinuityScope(kind, root, content, pending, lock)
