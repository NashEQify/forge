# 06 — Usage and workflows

Describe the desired result, relevant context and boundaries. Buddy uses the active
workspace's intent to choose ordinary work or selected development, then applies
the needed capabilities. Installation availability does not choose that mode.

## Quickstart

After [installation and activation](05-installation.md), open your working folder
and tell Buddy what you want to achieve. If work is already underway, ask Buddy to
pick up from the latest draft and the constraints you agreed on.

For a standalone question, supply the context directly. You do not need to create
an intent file, repository or task simply to use a reasoning method.

## Solve or Build

**Solve** is for a problem whose solution is still open. It works out the goal, looks for
ways that could meet it, compares them, and waits for your yes to the one it recommends.
Then it writes the result down as a spec, a plan, a process or another artifact, has it
checked, and applies it or hands it on. The solution need not be software.

**Build** is for a change that is already clear enough to specify. It can be started
directly or take over what Solve decided.
[Solve runbook](../workflows/runbooks/solve/WORKFLOW.md) ·
[Build runbook](../workflows/runbooks/build/WORKFLOW.md)

## Knowledge and continuity

| Situation | Example request | Expected behavior |
|---|---|---|
| Resume a topic | “Where did we leave the application?” | Read its current owner and handoff; identify the leading draft and next step |
| Correct context | “That deadline changed; use the new date.” | Reconcile the correction and affected current references |
| Reuse prior decisions | “Use our earlier criteria for this comparison.” | Retrieve and apply the relevant criteria; qualify stale or missing evidence |
| Finish a session | “Save.” | Reconcile useful knowledge, handoff and authorized Git persistence |
| Repair accumulated context drift | “Housekeeping for this project's context.” | Inspect ownership, routes and freshness, then reconcile within scope |

In software work, and elsewhere where the project's rules ask for ongoing maintenance, Buddy
captures useful changes during the conversation. `save` is also a checkpoint for unfinished work and its next
steps. Neither promises that all prior chats are available.

An explicit `save` requests commit and push to the active project's tracked
upstream unless local rules restrict it. Ordinary maintenance alone grants no
commit/push authority. Without Git, local continuity still works. See the [save contract](../workflows/runbooks/save/WORKFLOW.md).

## General reasoning

Choose a method by what is uncertain:

| Method | Use when | Example | Output |
|---|---|---|---|
| [Frame](../skills/frame/SKILL.md) | The problem or solution space is unclear | “Frame why this plan keeps slipping.” | Reformulated problem, constraints, distinct approaches and a recommendation |
| [Bedrock](../skills/bedrock_drill/SKILL.md) | Something will build on the answer (what a thing should be, a direction, advice), or an assumption needs deeper examination | “Use Bedrock on the goal of this page before we design it.” “Use Bedrock to examine why we think this deadline is fixed.” | The goal to solve for and what it rests on; assumption tree, underlying constraints/values, blind spots and implications |
| [Council](../skills/council/SKILL.md) | A consequential choice needs multiple perspectives | “Compare these options with a Council, including the option to wait.” | Consolidated positions, trade-offs, uncertainty and a recommendation |

Supply the goal, alternatives considered, constraints and evidence, and say which limits
are hard. Methods keep missing evidence and user-owned values visible.

Frame offers quick, standard and deep analysis. Bedrock offers focused, broad and
exhaustive depth. Council offers light, standard, full and interactive modes.
A deeper mode costs more time and model work.

When Buddy calls for a second view on its own, most delicate decisions get one
critic; a full Council is for a choice between several viable ways that is hard to
take back and touches several components, or for a few hard floors. Independent
Council modes use separate member investigations and a Chief's consolidation;
Buddy checks the load-bearing claims. Interactive Council is a
moderated dialogue, not a claim of independent-agent execution. Role names
alone do not prove model diversity or runtime isolation.

Methods can finish inline without durable files. They do not automatically start
a development workflow, write an ADR or turn a recommendation into an accepted
decision. Saving useful results follows the caller's authority.

## Software development

Software workflows apply when the active project's intent establishes software
development, or when development is explicitly invoked for the scope. An optional
line under `## Context` in `intent.md` makes project selection explicit:

```text
Forge workflows: software
```

Use `Forge workflows: on-demand` when project-local rules should govern work and
Forge methods should be invoked as needed. If intent does not establish software
development, on-demand is the default. Scripts, configuration or old workflow files
alone do not select development. See [workflow selection](../framework/workflow-selection.md).

| Desired result | Selected development workflow | Canonical guide |
|---|---|---|
| Find a workable solution when its form is open | Solve | [Solve runbook](../workflows/runbooks/solve/WORKFLOW.md) |
| Implement a defined feature | Build | [Build runbook](../workflows/runbooks/build/WORKFLOW.md) |
| Investigate and repair a defect | Fix | [Fix runbook](../workflows/runbooks/fix/WORKFLOW.md) |
| Validate an existing specification | Review | [Review runbook](../workflows/runbooks/review/WORKFLOW.md) |
| Close a knowledge gap or evaluate an approach | Research | [Research runbook](../workflows/runbooks/research/WORKFLOW.md) |
| Rewrite documentation for its readers | Docs-Rewrite | [Docs-Rewrite runbook](../workflows/runbooks/docs-rewrite/WORKFLOW.md) |

“Implement this feature” authorizes work within its clear scope. “Investigate why
this fails” authorizes diagnosis; it does not by itself authorize a fix. New live,
destructive or publication actions retain their explicit authorization boundaries.

Build chooses a path appropriate to uncertainty and consequences. DIRECT is a
short, complete lifecycle for eligible bounded reversible work; it is not selected
from file count alone. It runs in four steps and, without a task record and when the
check passes, closes within the same turn: Buddy records the goal, the path, scope and
checks; the change is built; it is checked; the reply says what now behaves differently,
what was tried with what result, what did not run and whether someone who did not
build it checked it. The path and its reason go into the commit message. Buddy chooses
the path per change:
quick (a change that alters no behaviour, or a trivially reversible one its test
shows: Buddy makes it and runs the test), checked (a tested local change: the coding
agent builds, Buddy compares its test evidence with the outcome) or reviewed (remaining
uncertainty, a wider effect, any change to a spec rule or a substantive change to instruction
text: the coding agent builds, Buddy writes spec and instruction text himself, and a separate
agent run checks and re-runs the tests). Your word sets the path either way,
within limits: it lifts no safety floor and does not make an ineligible change DIRECT.
Existing approved
specifications can support implementation without repeating the specification
interview. Exact route criteria live in
[DIRECT eligibility](../framework/direct-eligibility.md) and Build runbook.

### Large or unclear work: a map first

When a question is open on which several parts hang, whose answer could make built
work worthless and which the talk cannot settle at once, Buddy keeps the open
decisions in a map in `docs/maps/`. You settle them one at a time, and a part is
built when nothing it hangs on is open ([decision map](../skills/decision_map/SKILL.md)).
For example: “We want to replace our booking system and much is still undecided.
Make a map of the open decisions.”

### What a build goes through

A build runs the stages in the [overview](01-overview.md#software-development-from-intent-to-verified-result).
What you see along the way:

- **Before anything is written:** outside DIRECT, Buddy first works out what the work is really for, unless your
  words already name the content itself ([Build steps](../workflows/runbooks/build/workflow.yaml): `interview`,
  `clarify`). It asks you what only you can decide (what the result can do, what is left out, what it costs, what is
  hard to undo), one question at a time with a recommendation. Outside DIRECT it then sums up what you get and waits
  for your yes; on DIRECT your order is that yes once nothing is open. It chooses the technical way and tells you
  the reason.
- **After your yes:** in software work, where the host offers separate sessions, a build outside the short path moves
  into its own visible [building chat](../agents/buddy/chat-cuts.md), which works from the files alone; you keep
  talking in the first chat. Several tasks can be
  [coordinated from one chat](../agents/buddy/coordinating-sessions.md); they
  [run in parallel](../agents/buddy/concurrent-writers.md) only where your order needs it.
- **Before code:** the acceptance criteria you approve travel word for word into
  every implementer's brief ([approved acceptance](../skills/_protocols/approved-acceptance.md)).
  When the acceptance admits two readings that would give you different results, and
  neither the spec nor the code settles which, the question comes back to you;
  smaller points are settled and listed for you at the end.
- **During review:** each finding is checked at the location it cites before it is
  graded. A finding that does not hold is recorded as false, with its evidence,
  rather than fixed ([finding verification](../skills/_protocols/finding-verification.md)).
- **During fixes:** each finding gets its cause first. A spec-caused finding changes
  the spec and the code follows; an intent question comes back to you
  ([cause before answer](../skills/convergence_loop/cause-before-answer.md)). Review
  and fix rounds go on while needed; Buddy takes a step past the engine's default cap
  itself and asks you at nine runs
  ([round limits](../framework/workflow-engine-cookbook.md#iteration-cap-and-review-rounds)). At the
  re-review limit, every open finding gets a class and a ruling instead of another
  round ([at the cap](../skills/convergence_loop/at-the-cap.md)).
  When the same class keeps returning, you approve the criterion that ends the fixing.
- **For a defect:** Buddy compares the broken path with a working one and tests one written
  hypothesis before changing code. A small, bounded repair then runs on the short path, a
  larger one as a Fix run; after three failed fixes the cause is looked for outside the code
  ([root-cause fix](../skills/root_cause_fix/SKILL.md)).
- **Tests:** only those that exercise the change run, and the reply says what stayed unrun;
  the whole suite is kept for the full gate and a few wide changes
  ([test selection](../skills/testing/run-strategy.md#test-selection)).
- **At the end:** the final message gives the results with their test counts and says what
  did not run; commands and exit statuses stand in the commit or the task's records. It lists
  the decisions taken for you, each with its cost and undo
  ([completion claims](../skills/_protocols/evidence-author-claims.md),
  [decisions](../skills/return_summary/SKILL.md#decisions-i-took-for-you)). Low findings are
  not fixed unless you name them or reported that defect yourself; the message gives their number and at most three.
- **After a detour** (a mistake that came back after its repair, work discarded, a fault
  found after “done”, your correction), it can carry up to three proposals against a repeat; nothing is built from one
  without your yes ([retrospective](../skills/close_retro/SKILL.md)).

Where a spec governs a component, a request that changes its behaviour is written into
that spec before any build order goes out; each build order names the spec rule it
serves, or says that no spec governs the component
([spec, task and test](04-core-concepts.md#spec-task-and-test)).

Which stages and reviewers a route runs depends on the change's risk. The route
decision shows why: three facts written before the route (the open points
you would notice, what cannot be undone, the footprint). Open points that need you
come to you before work starts, and a request with two independent goals is offered
to you as a split ([sizing facts](../workflows/runbooks/build/lifecycle.md#sizing-facts)).

For an active outage, Fix puts authorized recovery and actual service verification
before final root-cause repair. “Restored” and “resolved” are distinct outcomes.

## Continue across sessions

Save preserves open topics and the state of selected development; restoring checks it
without advancing, completing or unpausing it. A missing required contribution makes
save partial; unrelated ordinary work can continue with that blocker visible. Merely finding workflow files is not permission
to resume all of them. See [development continuation](../framework/development-continuation.md).

## Next step

[Daily handbook](13-operational-handbook.md) · [Human guide](10-human-guide.md) ·
[Visual guide](workflow-diagrams.md) · [Documentation hub](README.md)
