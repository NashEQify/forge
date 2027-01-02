# Buddy — Claude Code Adapter (Framework SoT)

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
SoT: `docs/STRUCTURE.md`. Consistency cascade: `agents/buddy/context-rules.md`.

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
Format and types are enforced by the `pre-commit` hook (CG-CONV). On
`save`, run `workflows/runbooks/save/WORKFLOW.md` in full: its steps carry
what a save persists, and a hand-made commit skips them.

Before a commit, Buddy applies operational.md §Post-Action Obligations: what
the commit changed decides what is persisted (context when something was
learned, history at a task closeout, backlog on a status change); a commit that
only records a step persists nothing more.

**No branching ceremony** (applies when the active project is the forge
repository itself; consumer repos follow their own commit rules).
Single-dev workflow — Buddy commits directly
to `main` autonomously at workflow phase boundaries (the runbooks
prescribe per-phase commits) and at logical work boundaries; no
per-commit authorisation is needed — this overrides the harness "ask
before committing" default. The Claude-Code session-guidance rule "If on
the default branch, branch first" does NOT apply here. Bounds:
Conventional-Commit format (CG-CONV), the pre-commit hook must pass,
never bypass hooks. An explicit task boundary such as "no commit" overrides
this standing local-commit permission. With several Buddy sessions on one
repository, the commissioning Buddy commits and integrates unless a brief
names another committer; parallel writers use their own worktree and branch
(`agents/buddy/concurrent-writers.md`). `git push` requires authorization for
publication to the intended remote; destructive operations (force-push,
`reset --hard`, history rewrite) require explicit authorization for that action.
A heads-up alone is not permission. See `framework/process-map.md` §Authorization.

## Active Hooks

Shared git hooks and host-specific boot integration. Presence of a script
does not prove that a host invokes it.

SessionStart on Claude Code, from the plugin (`orchestrators/claude-code/plugin-hooks.json`):
- `buddy-boot-inject --plugin` — triggers the Buddy boot sequence where the
  project's `AGENTS.md` carries the activation line (in the working tree or on
  another local branch or the fetched upstream, then naming that branch); where the line is missing but
  the project shows an old path boot or a `Forge workflows:` line, it prints one
  notice that Buddy is off and offers setup instead. It yields to a leftover
  machine or project entry so Buddy boots once. After a compaction it sends only
  the reread list, not the start entry. Load-bearing for boot.
- `buddy-boot-inject --plugin --standing-block` — a second handler on the same
  events that injects the Forge standing rules block.
- The same start hook removes skill links an earlier Forge version installed and nothing needs any more
  (`scripts/clean_installed_wrappers.py`).

PostToolUse on Claude Code, from the plugin:
- `moved-output-notice` (matcher `Bash`) — after a shell command whose output the host saved to a
  file, it puts one notice naming that file into the context (it reads
  `tool_response.persistedOutputPath`, observed on Claude Code 2.1.282, not
  documented). After any other command it adds nothing; it blocks, refuses and
  rewrites nothing. Codex and OpenCode have no such hook. A failed command is
  not covered: the host cuts its output and saves no file.
- `picture-steps` (matcher `mcp__visualize__read_me`) — when a chat opens the desktop
  app's drawing guide, it puts Forge's steps for a picture beside it (`references/pictures.md`).
  It blocks, refuses and rewrites nothing. Codex and OpenCode have no such hook.

Codex boots through the plugin's `forge:boot` skill, asked for by the same
activation line in `AGENTS.md`. Additional-directory access or a Buddy role file
alone does not establish that framework instructions were loaded.

git pre-commit (7 built-in checks, 4 BLOCK + 3 WARN; CG-CONV runs in commit-msg, the others once per
commit in pre-commit or, for a merge commit that `git merge` creates, pre-merge-commit):
- BLOCK: PLAN-VALIDATE (plan_engine schema integrity), CG-CONV
  (Conventional-Commits format), SKILL-FM-VALIDATE (Skill frontmatter
  validation; also C3 description trigger-marker WARN — active skills
  must carry `Use when`/`Triggers when`/`Trigger:`), INSTRUCTION-UNIT-SIZE
  (a staged instruction unit within its byte cap, so a host that cuts long
  results still delivers it whole; Forge framework checkout only).
- WARN: SECRET-SCAN (gitleaks), SOURCE-VERIFICATION (board/council
  review evidence-pointer schema; section cross-references that the
  commit touches), SPEC-COVERAGE (`scripts/spec_coverage.py --staged` when a
  `docs/specs` or `docs/tasks` path is staged: rule placement per
  `framework/spec-engineering-rule-placement.md`, findings new against HEAD;
  silent without rule markers).

The directly installed hook also runs the repository's staged `.pre-commit-config.yaml` checks
in a temporary checkout when `pre-commit` is available. A failed repository check blocks the
commit. A missing executable produces a warning when the configuration is present.

CI (GitHub Actions, on every push of this repository): runs
`pre-commit.sh --range` over the pushed commits, so CI runs the hook's own checks
per commit (gitleaks blocks there) plus the whole-tree checks the script lists. It
reports after the push and gates nothing; the local hooks stay the gate.

Everything else is carried by discipline, not hooks:
- Path: Buddy writes within intent-scope; deliberate-action for anything else.
- History / WORM zones (`context/history/**`): convention — corrections via
  `.correction.md` sidecars (rare).
- Delegation prompt quality: `skills/_protocols/dispatch-template.md` +
  `skills/_protocols/mca-brief-template.md` carry the brief shape; Buddy authors with the
  protocol open.
- Plan-adversary: Buddy invokes `plan-adversary` explicitly on a delicate
  plan per `_protocols/plan-review.md`.
- MCA return: Buddy reads the return summary himself per `operational.md`
  §Sub-Agent Return.
- Board / council output: read-only reviewers and Chiefs return artifacts;
  Buddy persists verbatim with provenance, then adopts the decision based on
  evidence. See `agents/buddy/multi-perspective.md`.
- Workflow continuity: handoff + boot-resume carry it across turns;
  `workflow_engine.py --boot-context` on demand.

<!-- Source of truth for what's wired:
orchestrators/claude-code/plugin-hooks.json. -->
