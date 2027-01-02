# 04 — Core Concepts

These terms and approaches explain how Forge chooses work, carries knowledge and
evaluates results. They apply at different scopes; using one does not imply using
them all.

## Capability, profile and workflow

A **capability** is an independently usable responsibility: knowledge and
continuity, general reasoning, or software development.

Where Buddy runs is a switch, not an installation: one line in a project's
`AGENTS.md` starts Buddy in that project, while the plugin makes Forge's skills
available ([two switches](05-installation.md#two-switches)). The line does not define
the purpose of the current conversation.

A **workflow selection** comes from project intent or explicit development
invocation. On-demand projects use their own working rules and explicitly requested
Forge methods. Software projects can use the automatic development processes.
[Workflow selection](../framework/workflow-selection.md) owns this choice.

## How Forge works

These approaches shape every Forge workflow. Each names how Forge implements it and
where its rule lives.

### Intent-driven work

**Intent** names the outcome the work should serve. A consumer's `intent.md` states
the goal as facts an agent can check against, and may select `software` or
`on-demand` workflows. Each task derives its intent from that goal in one sentence.
Scope, defer and effort decisions reason from it, so a locally sensible change
does not work against the larger goal. The agent may help sharpen an incomplete
intent; it does not invent one. Rule: [intent tree](../framework/intent-tree.md).

### Spec-driven design

The spec defines the product; code is produced from it. When a defect shows the spec
was wrong or silent, the spec changes first and the code follows. When the spec
already states the right behaviour, a reproducing test pins it and the code adapts.
Forge implements this with:

- **Three carriers.** A change's working spec (acceptance, brief, plan) binds while
  the change runs and then stays with its records. Tests hold the behaviour case by
  case. The durable spec holds what tests cannot: contracts between separately built
  units, invariants, limits and the rationale of non-obvious choices. A durable
  decision enters it in place when made.
  [Spec carriers](../framework/spec-engineering-implementation-specs.md#convention-spec-carriers)
- **A test matrix from the spec.** The behaviour spec gives one row per promised
  behaviour, an edge case only when it went wrong in use or does real harm, and that matrix is the test plan
  before any code. [Test design](../skills/testing/SKILL.md)
- **A need for every addition.** A new layer, abstraction, dependency, configuration
  option or guard carries a row that states its need and the simpler alternative it
  rejected. A fix adds no public surface and guards no state that was never shown to
  occur, unless such a row names why.
  [Complexity tracking](../framework/spec-engineering-implementation-specs.md#convention-complexity-tracking-for-specs-and-briefs)
- **Specs written by interview and reviewed for rebuild-readiness.** New specs come
  from an interview that explores the solution space; a spec board asks whether an
  implementer could rebuild the behaviour from the spec alone. Two reviewers read a
  new spec, one reads a changed rule in an existing spec and compares it with the other
  specs; security, public contracts and migrations get the large review.
  [Spec authoring](../skills/spec_authoring/SKILL.md) · [Spec board](../skills/spec_board/SKILL.md)
- **A screen you see before it is built.** When a change adds a screen or page, or clearly
  changes how one is arranged or used, Forge shows two or three drafts of the main screen with
  realistic content, different in arrangement and use, one recommended; you pick, mix or change.
  A settled look stays, and a small change gets no draft. Your choice goes into two contracts: how
  it looks (tokens, components) and how it behaves (surfaces, states, journeys of a named person,
  wording), with a check that every stated need has a screen. The UX board reviews them, the UI is
  built from them, and the result is shown beside the draft. Anthropic's `frontend-design` skill draws
  the drafts where it is installed; otherwise Forge draws them itself and says so.
  [UX authoring](../skills/ux_authoring/SKILL.md)
- **An architecture spine for parts built apart.** When a change defines a contract that
  another task or implementer builds against, Forge writes down only the decisions that
  two separately built parts could otherwise get incompatibly wrong, each with what it binds,
  what it prevents and its rule, and names everything else as deferred with its reason.
  A lower level inherits the higher spine read-only. Inside one part, the mechanism model
  stays the tool. A script checks the spine's form; the architect reviewers check its substance.
  [Architecture spine](../skills/_protocols/architecture-spine.md)
- **One leading text per decision.** A current rule lives in the durable spec, its full
  why in an ADR, the purpose in `intent.md`. Task files, build folders, drafts and annexes
  are working records: a stable file may cite them as evidence, never as the source. A
  decision reaches its leading text when it is made, not at task close: the clause is
  rewritten in place, with no appended amendment section, and every other statement of
  the old decision is updated or removed in the same change. Taking up a task reads the
  topic's spec through the register `intent.md` names before the task's history. A
  structure check reports an unregistered spec, a working record named as leading, an
  amendment chain or an unresolved ADR citation; it starts from a baseline of the
  existing violations that may only shrink, so a project can run it in its own gate.
  [Spec carriers](../framework/spec-engineering-implementation-specs.md#convention-spec-carriers) ·
  [Structure check](../skills/consistency_check/SKILL.md)
- **One vocabulary per project.** When a word could mean two things and the result depends
  on it, Forge asks. The settled meaning goes into `GLOSSARY.md` in the project's root, with
  the words not used for it. Every start reads the file, and a different use of a settled
  term is named and settled before work builds on it. A project without settled terms has
  no such file. [Glossary](../references/project-glossary.md)
- **Drift kept visible.** Amendments to a locked spec are checked against the code
  before they are written. A spec that fell behind the code is brought up to date
  from the code, never extended with wishes. When a fix decides an outcome no spec
  item states, that outcome goes into the spec in the same change.
  [Amendments](../skills/_protocols/spec-amendment-discipline.md) ·
  [Retroactive update](../skills/retroactive_spec_update/SKILL.md) ·
  [Spec gaps a fix reveals](../skills/convergence_loop/cause-before-answer.md#spec-gaps-a-fix-reveals)

The method as a whole: [spec engineering](../framework/spec-engineering.md).

### Proportional effort

Effort follows consequences, reversibility and uncertainty. Safety floors are
checked first: authorization, secrets, data migrations, public contracts and live
infrastructure keep their safeguards however small the change. A bounded,
reversible change that follows an existing pattern can take the short complete path,
which still includes verification. File counts are a warning signal, not the
decision. The route decision records three facts first: the open points the user
would notice, what cannot be undone, and the footprint. A change works toward one
goal; a second goal is offered as its own task, and a long change spec prompts a
split the user may decline. Conditional stages such as UX and architecture run only on their trigger.
Each kind of mistake is checked once, where it can be seen: a wrong decision before building, a build that misses its
agreement by an agent that did not build it, a detail by the builder's tests. A heavy finding is fixed and looked at again; when the
same guarantee fails a second time, the design is reconsidered instead of repaired. A further check names the heavy mistake it could find. [Process map](../framework/process-map.md) ·
[Short-path eligibility](../framework/direct-eligibility.md) ·
[Sizing facts](../workflows/runbooks/build/lifecycle.md#sizing-facts) ·
[One goal per change](../framework/spec-engineering-implementation-specs.md#convention-one-goal-per-change)

### Evidence before claims

A completion claim carries the evidence it requires beside it: the test command with
its counts from a run after the last edit, the retest that reproduces the original
symptom, the commit and the state after the push. Without that evidence, the record
says what holds ("not run", "push pending"). The approved acceptance is checked line
by line, verbatim. [Completion claims](../skills/_protocols/evidence-author-claims.md)

The same rule applies to a session looked at afterwards. Session diagnosis reads a
transcript and its subagents' transcripts where they lie, read-only. It checks first
whether Forge loaded, then reports seven dimensions: the process timeline, plan
adherence, repeated work, stumbles, quality evidence, request conflicts, and cost and
time. Every finding cites its transcript line, and the report asks whether the problem
occurs without Forge. [Session diagnosis](../skills/session_diagnosis/SKILL.md)

### Independent review, one decider

Reviewers investigate separately and read one package of exactly the change under
review. Every kept finding is verified at the location it cites, and that check sets
its grade. Its cause is classified before it is answered. The implementer may push
back with technical reasons. Buddy, the orchestrator, rules on the push-back, checks
the load-bearing claims and owns the decision. Agreement among reviewers is evidence
to examine, not proof.
[Finding verification](../skills/_protocols/finding-verification.md) ·
[Cause before answer](../skills/convergence_loop/cause-before-answer.md)

### Who builds and who checks

In software work, product code goes to the coding agent at any size; "it is only
one line" is no exception, except on the quick path below. On the full paths the
review board checks a change. On the short path Buddy chooses per change how much
check it gets, from what a defect would cost, how easily the change is undone and
how sure the record is:

- **quick:** the change alters no behaviour (a typo, formatting, wording), or it is a
  trivially reversible local change its existing test shows directly. Buddy makes it
  himself and runs the test; nothing else checks it.
- **checked:** a local behaviour change along an existing pattern that an executable
  test covers. The coding agent builds it; Buddy compares its test evidence with the outcome.
- **reviewed:** uncertainty remains, or the effect reaches beyond the changed unit.
  The coding agent builds it, and a separate, fresh agent run that never built it
  gets the record, the builder's report and the diff and re-runs the reproduction
  and the tests itself.

In doubt between two paths Buddy asks in one sentence; when you told him to run the
work through, he takes the heavier one and says so. Your word ("quick", "reviewed")
or a standing preference in a profile the session supplies sets the path; none of this lifts a safety
floor. Every short path has four steps: record the goal, path, scope and checks; build;
check; report. Without a task record and when the check passes, they close within
one turn. The final reply says what the change now does, which checks ran with their
results, the path and who changed the code, and on reviewed the agent run that
checked it. A check Buddy or the builder ran is reported as their own, never as
independent; when no separate run can be started for reviewed, the reply says the
change has no independent check. A role the
host has no agent type for runs as a general agent told to read its role file first.
[The DIRECT run](../framework/direct-eligibility.md#the-direct-run) ·
[Invariants](../framework/invariants.md#4-code-delegation)

### Instruction-first mechanisms

Forge's methods are plain instruction text that any capable agent host can load.
A rule's form follows the failure it must prevent: a missing step gets a required
slot, output of the wrong shape gets a recipe, behaviour that must differ by case
gets a condition the agent can check, and a rule that is skipped gets firmer wording
only where a reproduction shows the skip. Scripts, validators and Git hooks
make specific mechanical checks where they are invoked; they do not make the methods
enforced. [Instruction form](../skills/_protocols/instruction-form.md)

The rules that hold in every project, whatever its workflow, sit in one short unit
that every installation reads before the first answer: workflow selection, the
goal as the input to every decision, review responsibility, authorization,
delegation, cleanup of stale artifacts and statements, deployment verification, proportional
effort, checked claims, and a one-line record of each state-changing action. The rules of one repository
stay in that repository's own instruction files. Before a rule, structure or
decision is changed, the intent it serves and the failure it prevents are named,
and the changed version is checked end to end against both.
[Framework invariants](../framework/invariants.md) ·
[Work principle](../framework/work-principle.md)

### Explicit authorization boundaries

**Authorization** names what may actually happen. A clear implementation request
authorizes the work in its scope, and that authorization survives ordinary phase
changes. A request to investigate authorizes a diagnosis, not a fix. Publication,
live operations and destructive steps keep their own explicit boundary; a clean-up
or fix order covers deleting what is provably useless within its scope. Bookkeeping
never widens a boundary. A saved proposal remains a proposal until the user
accepts it. [Authorization](../framework/process-map.md#authorization)

### Decisions taken for you, made visible

Within an approved scope, agents settle many points without asking. Those the request
did not decide, and where a wrong choice would cost you more than redoing the point,
are listed in the final message, each with that cost and how to undo it. A point
that needs your judgment stays a question asked before acting.
[Decisions I took for you](../skills/return_summary/SKILL.md#decisions-i-took-for-you)

## Owner, scope and navigation

An **owner** is the responsible location for a fact or decision. Project facts
belong in the project; Forge keeps no facts about the person. A useful
fact should not become competing copies across unrelated handoffs.

**Navigation** provides routes to detail. A project entry should
point to topic records rather than preload all history. Before dependent work,
retrieve the relevant owner and its qualifications, not just a remembered summary.

The [Knowledge Processor](../skills/knowledge_processor/SKILL.md) owns semantic
reconciliation; the [continuity helper](../framework/continuity.md) owns protected
writes. Those are separate responsibilities.

## Capture, save and resume

**Capture** maintains useful knowledge during work: corrections, decisions,
constraints and context that will matter again. This is not transcript archiving.

**Save** reconciles owners and routes and leaves a usable handoff. Explicit `save`
also authorizes the active project's upstream commit/push under the save contract,
unless local rules restrict it. Ordinary knowledge maintenance does not authorize
Git publication.

**Resume** retrieves the goal, decisions, open points and next step, then rechecks
changeable state. It does not silently start every open topic. See the
[save runbook](../workflows/runbooks/save/WORKFLOW.md) for the full contract.

## Snapshot, publication and recovery

A **snapshot** captures required same-scope files and pending status coherently.
A **conditional publication** compares the current files with that baseline before
replacing them. When another writer has changed the baseline, reconciliation starts
again from current evidence.

A **pending recovery record** preserves intended changes and partial progress for
an interrupted multi-file update. Recovery inspects actual current content; it does
not blindly replay the old text. A completed owner edit with unfinished route
reconciliation is partial persistence, not a completed save.

These protections coordinate participating writers. They neither authorize a write
nor exclude every external editor. [Continuity](../framework/continuity.md) defines
the exact boundary and result states.

## Frame, Bedrock and Council

| Method | Main question | Typical result |
|---|---|---|
| Frame | Are we solving the right problem? | Reformulated problem and solution space |
| Bedrock | What is this about, why do it at all, what is the goal? Which assumptions does this depend on? | The goal to solve for; first-principles analysis and synthesis |
| Council | How do viable alternatives compare? | Perspectives, disagreements and a reasoned recommendation |

These methods can operate on supplied context and return useful inline output.
No repository, task or permanent file is inherently necessary. The caller owns
whether and where the result is saved.

## Roles, isolation and evidence

A **role** supplies a perspective or responsibility. A **skill** supplies a method.
A host **wrapper** makes that role or skill discoverable and points to its canonical
instructions. Wrappers should not become a second policy source.

Independent reviewers investigate before consolidation. A Chief organizes findings
where the selected mode requires one; Buddy owns the resulting decision, as
[above](#independent-review-one-decider). Independent agreement can still share an error.

**Context isolation** is a protocol unless the host supplies stronger separation.
Read-only role instructions and effective filesystem permissions are also distinct.
Verify the runtime boundary before claiming it is mechanically enforced.

## Development state

A **task** records tracked software work. A **plan** relates work to goals. A
**workflow instance** records exact selected execution state. A handoff summarizes
continuation and carries explicit bindings; it does not replace any of these owners.

A new task is checked against open ones before it is written: a duplicate is not
filed, and work that serves the same deliverable as an open task (one decides the
other's shape, is its acceptance, changes the same files or needs the same install
window) is folded into it as steps or acceptance criteria. Such parts stay separate
tasks only when they differ in owner, timing, authorization or safety floor, and that
reason is written down.
[Task creation](../skills/task_creation/SKILL.md)

[Development continuation](../framework/development-continuation.md) restores only
bound work without advancing or unpausing it. Local gitignored engine state does not
travel with a Git push. Missing state is a continuation blocker, not an invitation
to reconstruct progress from prose.

## Spec, task and test

A task is tied to its spec and to its tests, so a rule of the spec cannot go unbuilt
unnoticed.

- **Features.** `docs/plan.yaml` lists the project's features under `features`: each
  a capability with a key, a title, its spec and the spec's sections. A task names the
  feature it builds in `feature:`, and validation refuses an unknown key.
  `plan_engine.py --features` shows the open and done tasks per feature and per spec.
  [Task creation](../skills/task_creation/SKILL.md) ·
  [Task schema](../framework/task-schema.yaml)
- **Task size.** A task is one capability a person can verify end to end. Its `effort`
  runs from XS to XL by files touched, and an L or XL task is split. The parts share
  one feature, or the task body states in a `## Size` section why it stays whole.
  `plan_engine.py --validate` warns about an open L task without that section and about
  every open XL task.
  [Size rule](../skills/task_creation/SKILL.md#18-size-must)
- **Rules placed in tasks.** An implementation spec marks each normative rule with a
  marker and a stable ID. Every rule has a place: a task lists it under `covers`, or
  the spec records it as a gap or a deferral with the reason. The place lives on the
  task, so the spec carries no planning.
  [Rule placement](../framework/spec-engineering-rule-placement.md)
- **A check for the placement.** `scripts/spec_coverage.py` reports an unplaced rule
  and a bad `covers` entry as errors, and coverage that went stale or that no test
  names as warnings. It runs at commit as a warning, at task close with `--task`, and
  at a spec change with `--rev`, which also lists the tasks the change makes stale and the
  tests that name a changed or dropped rule, so the change can say which tests go or change.
- **Creating a task.** `python3 scripts/plan_engine.py --new-task "<title>"` takes
  the next free ID and writes the task files with `<FILL: …>` slots; it accepts
  `--spec <path>` and `--feature <key>` and prints what each slot needs. `--validate`
  refuses a slot left unfilled.
  [Task creation](../skills/task_creation/SKILL.md#4-write-the-task-file-must)
- **Spec first, then the build.** A request that changes the behaviour of a component a
  spec governs waits for your yes to what you get; a small, clear one starts on your order.
  Then it goes into the spec, then into the owning task's acceptance or a new task, and
  only then does the build order go out. Every
  build order carries a `Serves:` line naming the spec rule and the acceptance line it
  serves. `consistency_check.py --check brief-acceptance --brief <path>` verifies that
  line and that the brief copies the approved acceptance exactly.
  [Phase 1: Receive](../agents/buddy/operational.md) ·
  [Approved acceptance](../skills/_protocols/approved-acceptance.md)

Next: [Installation](05-installation.md) · [Usage and methods](06-usage-workflows.md).
