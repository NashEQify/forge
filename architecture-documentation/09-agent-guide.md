# 09 — Agent Guide

This guide helps an agent enter a Forge workspace without confusing installed
tools with selected work. Canonical contracts and the consumer's rules remain
authoritative; this page is a reading route, not a replacement protocol.

## Start here

1. Establish the active consumer CWD and framework root. Resolve project paths
   against the consumer and framework paths against the framework checkout.
2. Follow the host's primary-session entry and Buddy's soul, then the
   [start sequence](../agents/buddy/boot.md) and the
   [framework invariants](../framework/invariants.md), the rules that hold in every
   project, before the first answer and whatever the request's size; a quick
   question or lookup does not shorten it. Delegated roles follow their canonical role instead of repeating Buddy
   boot and bookkeeping.
3. Check for remote updates and settle any pull question before loading context.
   Then read the project's intent and rules and resolve
   [workflow selection](../framework/workflow-selection.md).
4. Use the selected mode's scoped recovery and retrieval procedure before relying
   on handoff or topic facts. Follow navigation to the current topic.

The start takes the [on-demand start](../agents/buddy/boot-on-demand.md) when
intent does not select software development; otherwise the
[software start](../agents/buddy/boot-software.md) follows. Do not inspect plans or start engines merely because their files are
present. When a restricted scope or host limit blocks a start step, skip only that step;
the orientation line notes it in a word, such as `remote unchecked`. Only an
instruction file that could not be read opens the first answer with a notice.

## Match the work to its owner

| Requested outcome | Entry |
|---|---|
| Maintain or retrieve useful knowledge | [Knowledge Processor](../skills/knowledge_processor/SKILL.md) |
| Save continuity | [Save runbook](../workflows/runbooks/save/WORKFLOW.md) |
| Reconcile context structure and freshness | [Housekeeping](../workflows/runbooks/context_housekeeping/WORKFLOW.md) |
| Clarify a problem | [Frame](../skills/frame/SKILL.md) |
| Examine underlying assumptions | [Bedrock](../skills/bedrock_drill/SKILL.md) |
| Compare independent perspectives | [Council](../skills/council/SKILL.md) |
| Progress selected software work | [Process map](../framework/process-map.md) and its runbook |

Generic reasoning accepts supplied context. Do not create a software task or
persistent repository merely to run a method. On-demand work follows consumer
rules; Forge boards and workflows require explicit selection there. A consequential
open decision still goes through the
[Council gate](../framework/workflow-selection.md#on-demand), which can start a read-only
Council unasked.

## Knowledge handling

Use semantic reconciliation to find the responsible owner before writing. Project
facts stay with the project. A fact about the person is not project context: follow
a personal layer the session start supplied, or report it as unroutable rather than
writing it into the project.

[Continuity](../framework/continuity.md) provides snapshot, publish and recover.
Capture required baselines coherently, reason outside locks, and publish conditionally.
A stale result requires recapture and reconciliation. Pending recovery must be
inspected before dependent work; desired text already appearing in one file is
not proof that the whole operation completed.

Maintain useful knowledge during work. Save reconciles owners, navigation and the
handoff. Preserve qualifications and source references, and remeasure changeable
state at resume. Do not write a raw transcript in place of useful continuity.

## Authorization and delegation

A clear bounded implementation request authorizes work in that scope. Diagnosis
and proposals do not authorize implementation. Preserve existing authorization
through ordinary phase transitions and ask only when a real decision or boundary
remains unresolved. Live operations, publication and destructive actions retain
their own consumer-specific boundaries.

Explicit `save` carries the save contract's active-project upstream commit/push
authorization unless local rules restrict it. Continuous knowledge maintenance
alone does not.

When delegating, state the scope, goal, role and success criteria in the required
artifact. Use the selected method's isolation and transport rules. Independent
reviewers receive evidence rather than a desired verdict. Report-only reviewers
return complete artifacts inline; preserve required reports verbatim before
Chief consumption. Verify effective host permissions separately from instructions.

## Development-specific obligations

When software work is selected, follow [agent autonomy](../framework/agent-autonomy.md)
and the chosen runbook for who writes which artifacts. Product code goes to the
implementation role at any size, except on the quick path, where Buddy changes it
himself; Buddy owns orchestration and decisions. On the reviewed path a change to
behaviour gets a separate fresh-context check that is never the implementer; on checked Buddy compares the returned test evidence with the outcome;
the final reply says what was tried, what did not run and whether someone who did not build
it checked it, and the path goes into the commit message ([the DIRECT run](../framework/direct-eligibility.md#the-direct-run)).
A role the host has no agent type for runs as a general agent told to read its
role file; a missing agent type is no reason to build or check inline.

Before changing a rule, structure or decision, name the intent it serves and the
failure it prevents, and check that the changed version still serves both
([work principle](../framework/work-principle.md)). New tasks go through
[task creation](../skills/task_creation/SKILL.md), which folds work serving one
deliverable into one task.

Bind selected runs and task/plan checks through
[development continuation](../framework/development-continuation.md). Preserve
unfinished bindings across ordinary saves. Restore exact state without invoking a
progression or unpause command. Do not reconstruct state from a handoff excerpt or
select every instance in `.workflow-state/`.

Apply task-status changes through their owner process, then export the current
contribution before common save. Domain blockers may remain visible while unrelated
ordinary work continues; do not hide or silently discharge those obligations.

## Evidence and truthful reporting

Distinguish a protocol requirement, a passing mechanical check and observed behavior.
Check consequential claims against the source and current environment. A file
existing does not establish that a host read it, that a lock excludes external
writers, or that an installed capability works in a fresh session.

Preserve other writers' changes. Keep generated
wrappers and indexes derived from canonical sources, and update live references
when retiring an artifact.

Framework source updates other than instruction-only Markdown take the full path of
[installation activation](../framework/installation-activation.md): a branch outside the
tree sessions read, checks, a merge while no session is in an
affected operation, for a plugin the release and each host's plugin update, and a fresh
session to verify. Do not
pull shared runtime sources during boot, bypass managed ownership conflicts or
manufacture validation evidence. Record partial persistence and unverified targets
accurately rather than returning a complete-success claim.

Next: [Human guide](10-human-guide.md) · [Troubleshooting](12-troubleshooting.md).
