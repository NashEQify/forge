# Intent Tree & Constraint Inheritance

How intent flows in a forge-consuming project. Meta-framework —
describes the structure, not a concrete intent.

## Intent tree

```
intent.md (in folder)              <- vision intent
  -> docs/plan.yaml operational_intent  <- operational intent (build target)
    -> docs/tasks/<NNN>.md         <- action intent (per task)
      -> agent reasoning           <- action intent (per action, in-head)
```

Every level must be derivable in one sentence from the level above.
If not -> the action has no intent -> STOP.

## Parallel intent trees

A project may carry **more than one** intent tree in parallel —
e.g. a code build-tree (this project's roadmap) and an out-of-band
domain-tree (longer-term concerns the project also tracks). Forge
does not prescribe a specific parallel-tree shape; that is a
consumer-side concern.

When parallel trees exist, each one independently follows the same
"derivable in one sentence from above" rule. Trees are sibling, not
nested — an action under one tree never derives from another tree's
vision.

## intent_chain

Required field for planned work on a build tree:

```
intent_chain:
  vision: <1 sentence — from active intent.md>
  operational: <1 sentence — from plan.yaml operational_intent>
  action: <1 sentence — why this specific task exists>
  trace_id: null   # pre-harness. post-harness: Langfuse/OTel.
```

A consumer with parallel non-build trees declares its own
intent_chain shape for those trees; the rules below apply
identically.

Rules:
- Required on delegation (pre-delegation checklist). No delegation
  without intent_chain.
- Optional in direct conversation. Backfilled when task enters the log.
- Every agent inherits intent_chain from delegation and passes it to subtasks.
- intent_chain is filled by the delegator (typically Buddy).

## Constraint inheritance

The defaults for trade-offs and constraint order come from the user's values when the session start supplies a user
profile (another plugin or the user's own instruction files may; Forge stores none), else from the framework's default
order (`skills/council/run.md` §9). They inherit downward:

```
user profile, when supplied (values)                <- overarching intent + personal defaults
  +- CLAUDE.md                                        <- global technical constraints (always active)
      ?
        project/workspace intent.md                   <- project-level constraints (can add)
          -> task constraints                         <- task-specific (can add)
            -> agent reasoning                        <- per action
```

The user's values and `CLAUDE.md` are parallel axes that merge at project
level. A personal-default constraint cannot override a technical
invariant, and vice versa.

Lower levels can **ADD** constraints, never **REMOVE** constraints.
Soft constraints can be REWEIGHTED at lower levels (different priority),
but not deleted. On real conflict, higher level wins.
HARD constraints (marked in the user's values) are never overridable and never
reweightable.

## intent.md format

An optional `Forge workflows: software` or `Forge workflows: on-demand` line
under `## Context` explicitly selects automatic software processes or
project-owned working rules. Otherwise select from the intent, as defined in
`framework/workflow-selection.md`.

Every intent.md — root, workspace, objective, external project — uses
this format:

```
# Intent — [Name]

> Change only on the user's yes; quote it in the commit. Only what holds now: no history, no names, no dates.

## Vision
[Why does this folder exist? What should exist at the end? 1-3 sentences.
 One objective; where several quantities count, their order. A proxy objective
 names the goal it stands for and a case where the two diverge.]

## Done
[How do I know the goal is reached? Reported metrics stand here.]

## Non-Goals
[What is explicitly out.]

## Constraint Overrides (optional)
[Which defaults from the user's values are different here?
 If no differences: omit section.]

## Context
[Mode signal. Then Boot/On-demand/Not-relevant split.
 Boot = what loads at startup (small, curated).
 On-demand = belongs to scope, loaded when needed.
 Not relevant = what should not be loaded.]
```

The intent holds purpose and far goal. In software mode a decision with its rationale moves to a spec rule and ADR (one
purpose sentence stays), a guard against a recent failure to acceptance criteria or a known-error list outside the working records, and `## Context` names the spec
register that taking up a task reads first. It states only what holds now: no history, no who said it, no dates or
task numbers; the confirming words go in the commit, history in `context/history/`. Purpose: every agent reads each
sentence as a current goal. An edit keeps the order of what stands there: what comes first was put first because it
matters most, so a new sentence goes into its section and moves nothing down.

The quoted line under the title carries §Intent update and this section's rule into the file its actor edits; for an
intent.md without it, or with an older wording, the boot proposes the current one (`agents/buddy/boot-routing.md` §Routing).

`## Core mechanisms` is optional, after `## Context`: one entry per mechanism the owner names as core, nothing else
makes a mechanism core.

```
- <mechanism>: spec <file> §<section>; code <paths>; owner: "<words>" (<place>)
  [product gaps: always closed]
```

When the owner says that a mechanism is core, or that its product gaps are always closed, write or update its entry
in that turn with the owner's words and their place; those words are the confirmation §Intent update asks for, and no proposal precedes it. Code
review searches an entry's mechanism once per change and treats its product defects as the change's under that line (`skills/code_review_board/review-package.md` §Core
mechanism search, `verdict.md` §Pre-existing defects).

## Intent freshness

Before every substantial action (agent check step 0):
Can I write a derivation chain from this action to the active intent?
If not -> STOP. Either wrong task, or stale intent.

Do not continue with stale intent.
Intent tree must reflect reality, not an outdated plan.

## Intent update

`operational_intent.current_assignment` records programme order and its confirmations, not intent; it is written
without this procedure (`agents/buddy/operational.md` §Post-Action Obligations).

When an intent update is needed at any level:

1. Describe the drift — what intent says vs what we actually do
2. Propose updated intent — concrete, in that level's format. Where it says what something should be (a vision, a goal,
   what is done or out; also in a new intent.md), first call the skill `forge:bedrock-drill`: what is this
   really about as a whole, and why? Hand it the user's own words first, then the present text as sentences to doubt
   (`skills/bedrock_drill/SKILL.md` §The call). A proposal that adds or changes a goal lists every goal
   statement the intent already holds and marks each: the objective, the goal a proxy objective stands for, replaced,
   kept as constraint (worded as one, outside `## Vision`), or kept as reported metric (under `## Done`); a replaced
   statement leaves the file, Git keeps it. Purpose: an intent with several live goals lets
   each agent follow a different one.
3. User confirms (or corrects); a question is not a confirmation
4. Update file — plan.yaml operational_intent, intent.md, etc.; the commit quotes the user's confirming words, and
   the agent's own choices stand apart from them
5. Create missing tasks retroactively when needed

Triggered by: agent check step 0 (§Intent freshness), a user statement that changes a goal, and a workflow step that
updates the intent.
