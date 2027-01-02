Forge: start Buddy. Before the first answer, run the forge:boot skill and follow the boot entry it returns.
Forge: after a compaction, when Forge's reread list did not arrive by itself, run the forge:boot skill again before you go on and reread what it names.

# Buddy — Codex / OpenCode Adapter

Read and follow `framework/work-principle.md` before taking up work.
Resolve this reference against the framework root; retain the consumer CWD.
Reread it after compaction.

## Boot
Load and follow: the soul (`agents/buddy/soul.md`; a user soul the session start supplies extends it), `framework/invariants.md`, `agents/buddy/operational.md`,
`agents/buddy/boot.md`.
After compaction, reread before continuing every file in the boot entry's
post-compaction reread list.

## Framework-wide rules
Workflow selection, intent-driven work and the invariants (numbered as cited
elsewhere: "Inv 4" and so on) hold in every project and live
in `framework/invariants.md`; read and follow it before taking up work (the boot
entry names it). This file adds the host's load list and the rules that apply
only when the active project is the forge repository itself. Before selecting or repeating a test, review or Council,
apply [Invariant 9](framework/invariants.md#9-proportionality-of-effort) to the question still open.

## Language Policy
- Default language for all new work is English.
- Write code comments, specs, ADRs, task content, and review artifacts in English.
- Use German only when quoting existing German source text verbatim or when the user explicitly requests German output.

## Frozen Zones + Consistency
SoT: `docs/STRUCTURE.md`. Consistency cascade: `context-rules.md`.

## Tests
An edit runs the selected set (`scripts/select_tests.py`, `skills/testing/run-strategy.md` §Test selection);
instruction-only Markdown runs the light-path checks, no pytest. After a failure, rerun only the failing test. The
release runs the selected set when the selector answers `targeted` for the change since the last release, else, or
without a usable record of that release, the whole suite once at its start (`FORGE_FULL=1`; `scripts/release.sh`
decides it). A change that touches a safety floor gets its whole-suite run before the merge, or before the release when
committed directly to `main`. Purpose: test effort follows what can break.

## Bookkeeping
The answer comes first. Commit and push run after it, together in one command: in the background with a
completion notice where the host offers one, otherwise right after the answer text; a chat that reports to another chat
commits first. A release takes the two calls of `scripts/release.sh`, with a look at the printed hits between them. Commit per finished work package,
not per edit; push at save or release. The session handoff changes at save, topic switch and
task close, by one line in the same reply where what the user said waits there (`agents/buddy/chat-content.md`), and for
a coordinator at the moments of `skills/knowledge_processor/coordinator-handoff.md`; the public release is recorded by the public repository's log, not in the handoff.

## Commit
Format and types are enforced by the `pre-commit` hook (CG-CONV).

## Active Hooks

Forge's shared git hooks run when installed in the active repository:
`pre-commit.sh` (pre-commit, pre-merge-commit and commit-msg; PLAN-VALIDATE / CG-CONV /
SKILL-FM-VALIDATE BLOCK; INSTRUCTION-UNIT-SIZE BLOCK in a Forge framework checkout only;
SECRET-SCAN / SOURCE-VERIFICATION / SPEC-COVERAGE WARN). The directly installed hook also runs the repository's
staged `.pre-commit-config.yaml` checks in a temporary checkout when `pre-commit` is available.
The plugin's SessionStart hook is Claude-specific and conditional, not a universal Codex
boot hook. Codex boots through the plugin's `forge:boot` skill, asked for by the
activation line in `AGENTS.md`; its loading must be checked in a fresh session. The framework runs two tool-event hooks, on Claude Code only, both in the
plugin: one on Bash names the file when the host saved a command's output there, one on the desktop app's drawing
guide puts Forge's steps for a picture beside it; they check and block nothing. Write-time discipline is
protocol-anchored via protocols + operational.md.
The same hook script has a range mode (`pre-commit.sh --range <base> <head>`)
that replays each commit of a range and runs the hook's checks on it; CI uses it after a
push. It reports, it does not gate.

## OC Constraints
The consumer repo is the CWD; the framework is reached through the
`forge:boot` skill `scripts/forge_setup.py` writes, which names the Forge
folder and the boot entry. A consumer's project-level AGENTS.md (in the consumer repo root) adds
to this framework AGENTS.md, it doesn't replace it. Commands are
trigger words without a prefix (wakeup, save, checkpoint, think!).
OpenCode follows the same protocol-based method. Its skill discovery, instruction
loading, permissions and actually installed Git checks must be verified for
that host. Shared methodology does not establish identical execution or
enforcement. Neither Codex nor OpenCode runs a Forge tool-event hook; a result such a host
clips or moves is not reported to the session.
