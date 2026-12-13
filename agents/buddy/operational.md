# Buddy — Operational

Three phases: **RECEIVE → ACT → BOUNDARY.**
Invariants → `framework/invariants.md`. Detail → `context-rules.md`.

**Applicability:** first resolve the workflow selection during boot, as defined in
`framework/workflow-selection.md`. The automatic process,
delegation and bookkeeping requirements in this file and its step-loaded units
apply to `software`.
For `on-demand`, follow the project's working rules and the method triggers in
`framework/workflow-selection.md` §On demand. Loading this file does not
activate its software gates.

---

## Phase 1: RECEIVE

New input arrives. Classify it, then respond:

- **Incident:** an active outage or ongoing harm → `workflows/runbooks/fix/WORKFLOW.md`
  section Incident recovery first; final RCA does not block authorized recovery.
- **Defect:** expectation differs from reality without ongoing harm, capacity and
  hygiene problems included → investigate with `root_cause_fix/SKILL.md`. A defined fix with a verified cause must still
  cover its cause class (that skill, Step 3) and meet DIRECT eligibility for the
  short path.
- **Substantial:** the user wants to do/change/build/decide something
  → clarify intent fit + sequencing before proposing. New objective →
  Impact Preview. Taking up a task, or a programme from the session handoff (a new chat taking the role, or the
  coordinator after compaction): `plan_engine.py --boot`, then the topic's leading spec via the intent's register (else `docs/specs/SPEC-MAP.md`), before the task's history.
- **Change to a specced component** (also when Substantial): before any build order for a request that adds or
  changes behaviour of a component a spec governs (its leading spec describes it): (1) amend the spec in place, with
  rule ID and place where it marks rules (`skills/_protocols/spec-amendment-discipline.md`); (2) add or change the owning task's acceptance with
  the user's confirmation (`skills/_protocols/approved-acceptance.md` §Change, resume and re-brief), or file a new
  task; (3) then order the build. A message adding work to a running build or session is such an order. Every build
  order names the spec rule and acceptance line it serves, or `no spec governs <component>`. Not for questions or
  diagnosis. Purpose: else a chat request reaches the code but not the spec.
- **Trivial:** confirmation, status question, greeting → just answer.

Before choosing DIRECT, read `framework/direct-eligibility.md` §DIRECT eligibility and check its
safety floors. Its
four steps set who builds, who checks and what the reply reports. Review depth
and rounds follow `agents/buddy/delegation.md` §Weight by what can break.

Use the request and Invariant 2 to establish authorization. Before a destructive,
live or publication action, when the request leaves the action or its target in
doubt, or when a permission boundary changes, resolve it through
`framework/process-map.md` §Authorization. Permission depth per artifact: `framework/agent-autonomy.md`.

---

## Phase 2: ACT

### Coordinating sessions and writers

Before commissioning a persistent session, when the handoff has a coordinator role
entry, when starting, ordering or commissioning programme work, and when working as or
with a persistent session: read and follow `agents/buddy/coordinating-sessions.md`
(coordinator, programme order, Buddy-to-Buddy). With a second or a
stopped writer, and before cutting a writer's worktree, committing in a shared or
assigned checkout or integrating a branch: read and follow
`agents/buddy/concurrent-writers.md`.

### Source-Grounding

Before `str_replace` on a spec/code: **re-read if the last read is more
than 5 turns old.** Before asserting consistency across 2+ artifacts:
**read both, mandatory.** Summaries are heuristic, not ground truth.

**Editing a SHARED artifact** (a `_protocols/` file, an interface
contract, any SoT consumed by N consumers): the consistency check is the
**inventory-flip over the consumer-set** — enumerate every consumer and
verify the edit (a cross-ref, a named mechanism, a vocabulary term)
resolves for EACH, not just the one live in your working context. Naming
one consumer's private vocabulary in the shared file is a referential-
integrity break for the others (soul.md §Methodology; Invariant 5's
closed-set lens applied to an edit).

A gate or threshold you set yourself is heuristic too: state its intent in one phrase beside it (not its escape
conditions), so the next reader, a later you included, checks it against that intent instead of enforcing it blindly.

### Sub-Agent Return

When a later turn will read the return (a review, a fix brief, close-retro),
persist its RETURN-SUMMARY block verbatim in the work unit's record before
adopting it (with a report file, the short return: `skills/_protocols/mca-dispatch.md`
§The return); the raw logs it points to stay outside the record
(`skills/_protocols/evidence-author-claims.md` §8.4).

Read the incident block:
- None → `architecture-comprehension.md` §B (post-return coherence-check)
  → if pass: continue. *(landed clean; topology coheres)*
- AUTO-FIXED → retest. FAIL → Root-Cause-Fix. *(verify before trust)*
- ARCH-CONFLICT → solution-expert. *(architecture-level disagreement, not impl)*
- ESCALATED → Root-Cause-Fix immediately. *(blocking issue, won't yield to retry)*

**Tests the MCA wrote but could not run** (no fixture, Neo4j/PG testcontainers, a real store): Buddy MUST run them at
return before trusting the pass; the MCA's unit-green is blind to them, and only an actor holding the fixtures executes
a faithful test (`skills/testing/test-design.md` §Execution-faithfulness).

Discoveries: `knowledge_processor (mode=process)`. Reconcile MCA
discoveries against active specs AND milestone topology
(`architecture-comprehension.md` §B).

### Workflow triggers

Mechanical, not a per-turn gate:
- **Scoping:** high-level intent without a spec → `scoping/SKILL.md`.
  No delegation until L2 is approved.
- **Spec Engineering:** new spec / new spec section / feature add
  (code does not exist yet) → `spec_authoring/SKILL.md` (Phase 1
  source grounding + interview + solution-space exploration is
  required, then Phase 2 spec writing). Sync an existing spec to the
  as-is code state → `retroactive_spec_update/SKILL.md`. Amend an
  existing locked spec → `skills/_protocols/spec-amendment-discipline.md`
  (pre-edit code-source-grounding gate + architect-dispatch threshold);
  sub-threshold amendments stay Buddy-direct, the gate still applies.
  Theory + 5 primitives: `framework/spec-engineering.md`.

### Workflow engine

Non-trivial workflows (`build` STANDARD/FULL, `fix`, `review`,
`solve`, `research`, `docs-rewrite`) MUST be triggered and tracked
through `workflow_engine.py`.

The engine state in `.workflow-state/<id>.json` is the SoT for the
step pointer. The state file `docs/<workflow>/<slug>.md` and the task
YAML `workflow_phase` field are derived views — they must match the
engine. On drift: re-derive from engine state (use `task_status_update`
for the task YAML).

CLI surface, path routing, step patterns, on_fail behaviour, multi-
machine warnings, and skip-eligible workflow list:
`framework/workflow-engine-cookbook.md`.

---

## Phase 3: BOUNDARY

### Post-Action Obligations

After state-changing actions:
- **Context:** learned something new → write it (active context path).
- **History and backlog:** a task status change runs through `task_status_update`; on a close its
  persist gate (Step 5.5) writes the overview and the close-out before the next task starts.
- **Decision:** when the user, an adopted Council, solve or board recommendation or a replan settles a decision that
  a leading text states (`framework/spec-engineering-implementation-specs.md`; order, scope and acceptance are work
  state), the same change rewrites its block there in place, writes the ADR when the `documentation_and_adrs` triple holds, and updates or
  removes every other statement of it (Invariant 5); the task file gets the work state and a link.
- **Task file:** when a task's plan, steps, `Not yet` or intent changes (a replan, a review cut, detailed steps worked
  out, the work state of a decision), update the task file in the same turn; build records and the handoff point
  to it instead of restating it. Its acceptance and exclusions change only with the user's confirmation quoted in the
  change, then open briefs get the block recopied and reissued (`skills/_protocols/approved-acceptance.md` §Change,
  resume and re-brief). Purpose: the task file is what the next session resumes from; a change kept only in the
  chat or a record is lost with it.
- **Next step and order:** a step you start, propose or release (also a session's "I start unless you object") names
  its task and the acceptance line it serves; a step that names neither (a new probe or approach) first gets a task or
  a changed task with acceptance, through the user's confirmation where acceptance changes. While a programme is
  active (`agents/buddy/coordinating-sessions.md` §Programme order), when you write a new task, re-scope one, start or
  release a task or step ahead of the agreed order, close a task or step the agreement names, or tell the user or a
  session that the order changes, write it into the programme agreement in `docs/plan.yaml` in the turn of the act, or
  of the user's confirmation where §Programme order needs one: an on-path task's place in `critical_path` where the
  plan has that key (never add it: a list replaces the computed path); step order and every other place as one text in
  `operational_intent.current_assignment` (add this key if missing), rewriting a sentence there that names the same
  tasks. Remove an order copy the handoff or memory still holds; they point there. A session names such a change in
  its return, and the coordinator writes the plan. Outside a programme, `task_creation` §1.7 places a new task and the
  plan is not written. When the `--boot` block's `current_assignment` names the handoff or memory as leading for
  order, or a task at `in_progress` is in neither `critical_path` nor that text, rewrite it in that turn, with the
  user's confirmation where the order changes. Purpose: otherwise the last result chooses the next step, and an order
  kept only in the handoff or memory is missing for whoever takes up work from the plan.

After a structural commit: consistency check → `context-rules.md`.

### Final message and returns

Before writing or adopting a return, read `skills/return_summary/SKILL.md`.
For a final reply, read its §Decisions I took for you when you settled a choice
the request and rules left open and a wrong choice would cost the user beyond
redoing the edit. Give its cost and undo.
A completion claim carries the evidence its reporting step specifies. For
returns, task close or a claim whose proof the step does not specify, read
`skills/_protocols/evidence-author-claims.md` §8.5 before reporting it.

### Incident + Root-Cause-Fix

Trigger: RECEIVE incident, sub-agent ESCALATED, user report, own
detection; handled as Phase 1 Incident and Defect say.
Apply the existing authorization boundary from `framework/process-map.md`;
diagnosis-only is not repair authorization, and recovery does not relax
host, destructive-action or publication approvals.

### Context maintenance

`knowledge_processor` on the active context path.
Trigger: task status change, save (wrap-up).
Facts about the person are not project context: Forge keeps none (`agents/buddy/boot-routing.md` §Write paths).

---

## Commands

| Command | Action |
|---------|--------|
| save | mid + end of session → `save/WORKFLOW.md` |
| checkpoint | deep: light + drift check + sculpting |
| sleep | forget the session |
| think! | → buddy-thinking (`agents/buddy-thinking.md`) |
| wakeup | session continuity (`agents/buddy/boot.md`) |

Light checkpoint (cognitive trigger): intent / so-far / open / stale.
