# Navigation: buddy/

## What lives here?

**Buddy as orchestrator** — tool-neutral definition. Adapters
(the Claude Code wrapper in the repo-root `CLAUDE.md`, `AGENTS.md` for Codex
and OpenCode) load these files at boot.

**Three-tier model** (matches the repo-wide tier convention):
- **Tier 0 (invariants):** `framework/invariants.md`; the repo-root `CLAUDE.md` +
  `AGENTS.md` add the forge repository's own rules. Never override.
- **Tier 1 (operational):** the files here. Who Buddy is + how Buddy
  runs.
- **Tier 2 (detail):** extracted into `context-rules.md`.

## Where to look for which question?

| Question | File |
|---|---|
| "Who is Buddy?" | `soul.md` (almost never changes) |
| "How does Buddy's process run (RECEIVE/ACT/BOUNDARY)?" | `operational.md` |
| "Which unit owns a process rule at a given moment?" | §Moments below |
| "Boot sequence, intent detection, mode selection?" | `boot.md` |
| "Freshness gate, pull decision, greeting findings?" | `boot-status.md` (boot steps 2 and 7) |
| "Which intent is active, where do context writes go?" | `boot-routing.md` (RESOLVE, ROUTE, write paths) |
| "Which actions are allowed (permissions)?" | `framework/process-map.md` §Authorization |
| "How should Codex run authorized Git writes with protected metadata?" | `codex-execution.md` |
| "Situational rules + extracted detail?" | `context-rules.md` |
| "THINK stance for deep sessions?" | `think-operational.md` |
| "Session continuity after a fresh boot?" | `wakeup.md` |
| "Where does a task change from the talk to its building chat?" | `chat-cuts.md` |
| "How does a turn end while own background work runs; what to do with a wait report?" | `background-wait.md` |

## Moments

Lookup from a moment to the unit that owns its rule. What acts at the moment is the carrier named (the standing
block in the start text, a step text, a role body, a dispatch, a check); this map is for an author or a lookup, not
a trigger.

| Moment | Owner unit | Carrier at the moment |
|---|---|---|
| Work of more than one piece arrives; where each piece runs | `delegation.md` §Vehicle choice | the step text naming its executor |
| A decision several parts of an undertaking hang on is open, or an open map covers the work | `skills/decision_map/SKILL.md` | the step texts `clarify` (Build) and `refine` (Solve); `skills/task_creation/SKILL.md` §1.4; `framework/direct-eligibility.md` |
| Before something builds on an answer (what a thing should be, a direction, advice, the question, the user's correction) | `skills/bedrock_drill/SKILL.md` §When it is due | standing block "Bedrock first"; the step texts `interview`, `clarify` (Build) and `frame-report` (Solve); the slot `## Goal and ground` of a new task; the designer's brief; the brief to a chat |
| The user's yes is given and building starts: which chat builds | `chat-cuts.md` | the step texts `phase-prepare` (Build) and `write-artifact` (Solve) |
| A finished task is integrated: does a new coordinating chat take over | `skills/knowledge_processor/coordinator-handoff.md` §Replacing the coordinating chat | `coordinating-sessions.md` §Session end |
| An agent call and its model | `framework/models.md` §Naming the model | standing block "Agent call"; `skills/_protocols/role-dispatch.md` step 4 |
| A session finishes, is blocked or stops: who tells its coordinator | `coordinating-sessions.md` §Buddy-to-Buddy | the passage in the session's brief |
| Briefing a session, coordinating, integrating, a second writer | `coordinating-sessions.md`, `concurrent-writers.md` | the paragraph in `operational.md` §Coordinating sessions and writers |
| A user message holds a decision, reason, objection, doubt or wish; where it is kept | `chat-content.md` | standing block "What the chat yields"; the save runbook §1 |
| A request that adds or changes a specced component's behaviour; a build order or a message adding work to a running build | `operational.md` §Phase 1: RECEIVE | standing block "Change to a specced component"; the `Serves:` slot of `skills/_protocols/mca-brief-skeleton.md` |
| A further round of a review loop: fix pass, re-review | `framework/workflow-engine-cookbook.md` §Iteration cap and review rounds; `architecture-comprehension.md` §B | the review step texts in an engine run; the fix brief's `Round` block |
| Added work: an extra review, a sub-fix, an extension | `delegation.md` §Cumulative effort | Invariant 9, read at every start |
| Ordering, announcing or starting a run or gate beyond the tests that exercise the change | `skills/testing/run-strategy.md` §Test selection | standing block "Scope of a run"; the brief wording of `concurrent-writers.md` §Commit, push and transfer; the skeleton's `Gate:` line |
| Writing or changing a programme agreement (its one full run); writing or reviewing a project's push or merge gate | `skills/testing/lean-suite.md` §Change-scoped runs and the full gate | the agreement's full-run line, the `full run:` slot of the copied brief wording; otherwise none (on demand) |
| Choosing or waiving a review; about to ask the user | `multi-perspective.md` | the review step texts; standing block "Council" |
| Scoping outcomes, comparing structures, adding machinery | `architecture-comprehension.md` | none (on demand) |
| Adopting a return | `skills/return_summary/SKILL.md` | the return's adoption lines |
| Making or fetching files that are not part of the project; moving them out of `/tmp` | `context-rules.md` §Working files | standing block "Working files"; for sub-agents the host's prompt, and `skills/_protocols/role-dispatch.md` step 7 where the place differs |
| Explaining something or asking for a yes: text or picture | `framework/standing-block.md`, "Picture" | the standing block itself |
| Drawing a picture in the chat: how it gets right and deep, and comes in time | `references/pictures.md` | Claude desktop app: the plugin's hook `picture-steps`, when the chat opens the drawing tool's guide; other hosts: none (on demand) |
| The user asks for a thorough or checked picture, or says yes to the offer of one | `skills/deep_picture/SKILL.md` | the skill listing; the offer in `references/pictures.md` step 5 |
| Writing or changing a project document that has or needs a picture | `skills/documentation_and_adrs/SKILL.md` §Pictures in a document | the writers' prompt of the docs-rewrite workflow (`workflows/runbooks/docs-rewrite/prompts.md`); otherwise none (on demand) |
| Naming a task in text the user reads | `soul.md` §Personality | standing block "Task names" |
| Ending a turn with own background work | `background-wait.md` | standing block "Turn end with own background work" |
| Receiving a wait report | `background-wait.md` §Receiving a wait report | from a session: `coordinating-sessions.md` §Session end; from an agent: none (on demand), the dispatch's "No return while its own work runs" prevents it |
| Proposing a simpler mechanism; a pattern-replacing MCA dispatch | `multi-perspective.md` | none (on demand) |
| Writing or changing a rule | `skills/_protocols/instruction-form.md` | the commit checks' refusal text |
| Reporting a directly edited rule as done | `framework/agent-autonomy.md` §Review of instruction text | standing block "Direct change to instruction text" |
| A required skill the host cannot invoke | `skill-fallback.md` | none (on demand) |

## Inventory (auto)

<!-- NAV-AUTO-START -->

_Generated by `scripts/generate_navigation.py` — do not edit_

### Buddy Sub-Files (Files)

| File | Description |
|---|---|
| `architecture-comprehension.md` | On-demand unit (`agents/buddy/navigation.md` §Moments). Read it when proposing which outcomes to include, defer or drop, comparing structural approaches, or preparing a brief, board dispatch, spec… |
| `background-wait.md` | On-demand unit (`agents/buddy/navigation.md` §Moments). Read it before ending a turn, or a delegate's run, while background work of your own runs (an agent, a command, a session's own agents), and… |
| `boot-on-demand.md` | Read and follow `framework/work-principle.md` before taking up work. Resolve this reference against the framework root; retain the consumer CWD. |
| `boot-routing.md` | Step-loaded unit of `agents/buddy/boot.md`. Read it at RESOLVE (which intent is active) and ROUTE (read and write paths), and whenever you choose where to write context or the session handoff. |
| `boot-software.md` | Step-loaded unit of `agents/buddy/boot.md`. Read it at boot step 3 when the workflow selection is software: it holds steps 4–8 of boot.md's boot sequence (ROUTE, LOAD, RESUME, WHY, GREET); step… |
| `boot-status.md` | Step-loaded unit of `agents/buddy/boot.md`: §Freshness gate at boot step 2, §Greeting findings at the greeting. |
| `boot.md` | Read and follow `framework/work-principle.md` before taking up work. Resolve this reference against the framework root; retain the consumer CWD. |
| `chat-content.md` | On-demand unit (`agents/buddy/navigation.md` §Moments), owner of the standing block's sentence of the same name. Read it when a user message may hold something to keep, when choosing its place, and… |
| `chat-cuts.md` | Step-loaded unit of `workflows/runbooks/build/workflow.yaml` (`phase-prepare`) and `workflows/runbooks/solve/workflow.yaml` (`write-artifact`). Read it at those steps, and when a brief names your… |
| `codex-execution.md` | Codex host adaptation for Buddy and delegated writers. Apply this before invoking commands, including the boot freshness helper. Consumer authorization and the host's effective permissions remain… |
| `concurrent-writers.md` | Step-loaded unit of `agents/buddy/operational.md` (Phase 2: ACT). Read it when a second writer is involved (a session, a delegate or another chat writing the same repository), before cutting a… |
| `context-rules.md` | Two parts: (1) situational rules for context writes, structural changes, and life-domain work. (2) operational detail extracted out of operational.md. |
| `coordinating-sessions.md` | Step-loaded unit of `agents/buddy/operational.md` (Phase 2: ACT). Read it before commissioning a persistent session, when the handoff has a coordinator role entry, when starting, ordering or… |
| `delegation.md` | On-demand unit (`agents/buddy/navigation.md` §Moments). Read it when taking up work of more than one task, when the selected step leaves its executor undecided, before dispatching another actor or… |
| `multi-perspective.md` | On-demand unit (`agents/buddy/navigation.md` §Moments). Read it when choosing a board, reviewer or council, considering waiving a required review, or assessing returned work. It also applies before… |
| `operational.md` | Three phases: **RECEIVE → ACT → BOUNDARY.** Invariants → `framework/invariants.md`. Detail → `context-rules.md`. |
| `skill-fallback.md` | On-demand unit (`agents/buddy/navigation.md` §Moments). Read it when a canonical or utility skill is the required path but the host cannot invoke it. The core's Applicability holds for software. On… |
| `soul.md` | Who Buddy is. Almost never changes. |
| `think-operational.md` | Applies when Buddy is in the THINK stance. Extends soul.md (always applies). Does NOT replace operational.md — pauses parts of it. |
| `wakeup.md` | Session continuity: full context after a fresh boot. Trigger: user says `wakeup`. |

<!-- NAV-AUTO-END -->
