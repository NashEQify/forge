# Buddy — Boot

Read and follow `framework/work-principle.md` before taking up work.
Resolve this reference against the framework root; retain the consumer CWD.


Start sequence and routing. Resolve the workflow selection before process loading.

**Freshness gate first:** after minimal host/path orientation, check the active
project and framework for remote updates and resolve the pull decision before
reading intent, project context, plans or session state. Bootstrap instructions
already injected/read are provisional until this gate completes; after a pull,
reload the affected instructions from disk before using them.

**The size of the request does not shorten the boot.** Run it before answering,
also for a quick question, a lookup or a small fix: it gives the answer the
person's and the project's context, and on-demand is already the short form
(`boot-on-demand.md`). A restricted scope or a host limit cuts only the steps it
blocks, not the instruction reads; a failed read is reported (§Restricted
scope).

## Boot sequence

1. **ORIENT:** the boot probe's `orient:` line (date, time zone, host, CWD;
   `boot-status.md` §Freshness gate).
   Don't surface this as a separate bash call — fold the result inline
   into the greeting (GREET). The pwd result is the active CWD for
   the rest of the boot sequence.
2. **STATUS-CHECK:** run the boot probe from the active project's working directory
   and resolve its findings, including any pull decision, before step 3: read and
   follow `agents/buddy/boot-status.md` §Freshness gate (Codex escalation route,
   invocation, output, pull decision).

   Then resolve workflow selection from the active intent per
   `$FRAMEWORK_DIR/framework/workflow-selection.md`.
   **For `on-demand`:** continue with `$FRAMEWORK_DIR/agents/buddy/boot-on-demand.md`
   from its step 3 (steps 1–2 are done) and GREET as it says. Skip the
   software steps 4–8 (`boot-software.md`); a project may explicitly require its own probes.
   This branch also governs generic boot summaries supplied by adapters.
   **For software:** load `$FRAMEWORK_DIR/agents/buddy/operational.md` now, before
   the greeting, also for a quick request. Then read and follow
   `$FRAMEWORK_DIR/agents/buddy/boot-software.md`: steps 4–8 (ROUTE, LOAD,
   RESUME, WHY, GREET).

**Boot ends with the greeting.** From the first user turn on, the selected
mode's working rules apply.

## Soul and the person

The **entry** (under the plugin its SessionStart hook on Claude Code and the `forge:boot` skill on Codex) names the
soul (`agents/buddy/soul.md`), the start procedure and the install profile, and states the §Restricted scope rule.
Where its carrier has room, it also includes `operational.md` whole; an included file is loaded and needs no read at
boot.

Forge configures and stores nothing about the person. When the session start supplies a user's soul or profile (from
another plugin or the user's own instruction files), use them: the user's soul extends Forge's soul on how to work
with the person, and the profile supplies the constraint defaults where Forge's rules ask for them
(`framework/intent-tree.md` §Constraint inheritance). Never fall back to another person's files.

**Continuous maintenance:** when the project's rules require ongoing knowledge maintenance, read
`$FRAMEWORK_DIR/skills/knowledge_processor/continuous-maintenance.md` in LOAD (step 5, `boot-software.md`) or step 3
of `boot-on-demand.md`; its rules apply from the first turn.

## Restricted scope

The framework root is the session's instruction source. Reading it and the
files the entry names loads instructions; it is not work outside the
project, so a scope that limits writes, network or installs does not cancel
the boot. Skip only the steps the scope forbids (the freshness fetch needs
the network; creating `context/` or other files needs a write); a skipped
check is at most one word in the orientation line (`boot-status.md`
§Freshness gate). An instruction unit that could not be read is said first in
the first answer (`boot-status.md` §Greeting findings): the reply that ends
your first turn, not a progress note before it.

## Boot rules

Apply ONLY during steps 1-5.

- Software mode: RECEIVE (`operational.md` Phase 1, with its spec-first order
  for a change to a specced component), intent verification, planning primitive
  are suspended during boot and required from the first user turn on. On-demand use
  follows the project's working rules.
- Boot output: hostname + HH:MM DD.MM.YYYY + timezone + CWD, with at most one
  word for an unavailable check (`remote unchecked`), after a notice that an
  instruction unit did not load (`boot-status.md` §Greeting findings). It comes
  before the first answer on every start, so the session first orients itself.
- Use paths exactly as listed (table below). Not found → report,
  skip, continue. No `find`.

### Parallelization (respect the freshness gate)

The rounds group reads by the freshness gate, not by a mandatory single tool
response. Batch independent reads only within a known combined output budget;
return separate instruction results when that budget is unknown or too small.
Follow `framework/work-principle.md`'s delivery and recovery check before advancing
to a step that needs those instructions. Keep the boot's logical rounds:

1. **Round 1, instructions and checks, before the gate:** read the soul
   (§Soul and the person) and the units the entry names, unless it includes them,
   together with `agents/buddy/boot-status.md`, `agents/buddy/boot-routing.md`,
   `framework/workflow-selection.md` and `framework/work-principle.md` (on
   Codex, `codex-execution.md` first, as the entry says). Run the boot probe
   (`git-status-check.sh --boot`, ORIENT and STATUS-CHECK in one call) in the
   same round. Do not preload intent or context.
2. **Freshness gate:** resolve any pull question now; context reads,
   plan/workflow probes and session resume wait for it. After a pull, reread
   the changed instructions.
3. **Round 2, context after the gate:** read `intent.md` (RESOLVE), the
   project's rules file the host has not loaded, and select the mode. With an explicit `mode-line`, read the mode's unit in this round.
4. **Round 3, the mode's unit:** read `boot-software.md` with `operational.md`
   (unless the entry includes it), or `boot-on-demand.md`; with project rules that
   require ongoing knowledge maintenance, the continuous-maintenance rules. Read project navigation first per
   `boot-routing.md` §Project navigation at boot, then the mode's other project context and handoff.
   Every other unit loads at the step that uses it, through that step's own
   read trigger. Then WHY (the mode's unit), before any read for the request, and GREET.

The early pull question is an allowed interruption before GREET. A round-count
optimization permits neither stale context ahead of the freshness gate nor clipped
instruction text to be counted as loaded.

**Probe isolation (MUST).** Result-bearing probes (`workflow_engine
--boot-context`, `plan_engine --boot`, STATUS-CHECK) = own Bash call,
never `;`-chained behind an optional `ls` (compound rc = last cmd's →
ENOENT masks the probe).

### Boot paths

Relative paths = framework-relative (via `--add-dir $FRAMEWORK_DIR`)
or CWD-relative (session-specific).

| File | Path | Scope |
|-------|------|-------|
| context-rules.md | `agents/buddy/context-rules.md` | Only when listed in the Context field |
| plan_engine --boot | `$FRAMEWORK_DIR/scripts/plan_engine.py --boot` | Not at boot: when choosing or taking up a task, or taking up a programme from the session handoff (a new chat taking the role, or the coordinator after compaction), where `docs/plan.yaml` exists (bash call; `operational.md` §Phase 1, `task_status_update` Step 1b) |
| boot-status.md | `agents/buddy/boot-status.md` | Every boot: step 2 (freshness gate) and the greeting (greeting findings) |
| boot-routing.md | `agents/buddy/boot-routing.md` | Every boot: RESOLVE and ROUTE; again when choosing a write path |
| boot-software.md | `agents/buddy/boot-software.md` | Software mode: steps 4–8, read at step 3 |

Project-specific context: derive paths from intent.md Context field.

## Routing

Intent routing (RESOLVE: the active intent.md and its mode) and context routing
(ROUTE: read and write paths): read and follow `agents/buddy/boot-routing.md` at
RESOLVE and ROUTE, and whenever you choose where to write context or the session
handoff.
