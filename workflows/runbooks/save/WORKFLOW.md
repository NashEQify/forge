# Save — common session continuity

Read and follow `framework/work-principle.md` before taking up work.
Resolve this reference against the framework root; retain the consumer CWD.


A save records the current state so that the next session can continue. The handoff
holds what is open now; what changed or was closed is noted there once, for the next
session, and the save after that removes it. Closed work that carries weight (a course
taken, a decision, an obligation) goes into the history in the same save, which is why
it can leave the handoff. A save is not a log of what happened.

One entry for mid-session and end-of-session persistence, independent of development.
Apply `skills/knowledge_processor/SKILL.md` and `framework/continuity.md`. Use the
verified active workspace and its existing handoff naming; no fixed CWD,
software task graph or engine is a prerequisite. Availability and file presence do
not select development. No new daily user command is required.

## 1. Orient and reconcile

Read project permissions, navigation and current handoff under the protected
snapshot boundary. Check scoped pending recovery before dependent work. Facts about the
person never enter project recovery or a project handoff. Follow actual workspace ownership when CWD is an external
artifact directory. Inspect Git status only where Git exists.

Reconcile useful session/checkpoint deltas at their existing owners through KP. In software mode, go through the user's
messages of this session one by one, after a compaction from the host's transcript where it keeps one, and add what each
yields and no project text holds; a line waiting in the handoff moves once a place or a new task takes it and stays
while its point is open (`agents/buddy/chat-content.md`).
Triage an existing session buffer without dropping unresolved work (step
`dispatcher-final`, the inline dispatcher final run). Framework-feedback
routing is optional only when an authorized framework contribution is actually in
scope; generic save requires neither that repo nor its development files.

Carry any explicitly selected domain contribution in the handoff. That domain's
adapter validates and returns its contribution once. No binding/selection means no
domain checks. Unavailable required contribution makes save partial; common context
can still be saved with its concrete blocker. Mere task/plan/state files are not
selection. Keep opaque unfinished contributions from previous sessions unchanged
unless their owner supplies an updated contribution.

## 2. Publish coherent continuation

Read the whole existing handoff through the common snapshot. The handoff is the
current state the next session needs, not a log. Every write, at a save or during
the work, rewrites it to that state and appends nothing: no dated session block, no
changelog, no summary of what a session did. A session log beside the handoff is
written only where the project's rules require one; the save adds nothing to it
otherwise. The handoff keeps:
- current coordination and actual running-job status;
- the held-back list (`framework/process-map.md` §Authorization): one entry per
  held-back task or path set with reason, owner and releasing event, cleared once its
  work is committed or published;
- open topics, each as one or two sentences on its purpose and decisive current state,
  then the next step or blocker and a link to the section of its owner (the case, task
  or topic file that holds its detail), plus links to the decisions, and the failed attempts, approvals
  with scope/limits and deferred work the next step needs. Detail beyond that goes to
  the owner; a topic without one gets an owner in the project's matching area before
  its detail is written. Purpose: a fresh session judges relevance from the sentences,
  and a case whose detail sits in the handoff grows it with every session;
- watch items, each with the event or date that resolves it; an item without one moves
  to the plan, a task or the project's feedback file at this save.

What changed or was closed in this session is written into the handoff once, in one
line each, so the next session knows of it; its result goes to its owner in the same
save (commit, task, record, a decision's leading text, and the history for a course
taken or an obligation). The removal applies to these notes only: a one-line change or closure
note an earlier session wrote leaves the handoff at this save, whoever wrote it; so do
superseded facts. A longer closed section leaves the same way, after
its result went to its owner (a decision's leading text, the history for a course or an obligation).
That other chats share the handoff is no reason to keep a closed section: its open remainder stays, as a pointer to
its owner while an open item depends on it.
Open topics, coordination, the held-back list, standing approvals, watch items and what the
user declined (so nobody asks again) stay. Keep a one-line pointer only while an open item still depends on it. No nine
compulsory headings.

Over 16,000 bytes (`wc -c`), more than a new session reads whole before acting, or when
one topic holds more than a quarter of the handoff, the save brings every section to the
form above in the same save: detail beyond it, closed sections and watch items without a
resolving event move to their owner, created where none exists. Nothing open is dropped,
and text leaves only once its owner holds it. Purpose: a size that is only reported
stays, and the bound never deletes open work. §3 reports the size before and after.

Prepare affected knowledge, navigation, latest-result pointers, handoff and any
warranted history as a scoped operation. Knowledge changes update existing owners in
place (KP §5); a restructuring the session showed to be due (KP §6) may run here. Publish through the protected helper, with
durable pending recovery before multifile mutation. Do not parallelize dependent
writes or overwrite after an unprotected last reread. Stale baseline: recapture and
reconcile. Crash/blocked dependency: keep scoped recovery and report partial save.
For separate repositories use separate authorized operations; no global transaction.

History follows KP's meaningful trajectory/decision/obligation threshold, not session
length or save frequency. Domain-mandated audit evidence remains effective through
the selected contribution. Preserve immutable history and unique source meaning.
Remove only buffer items actually reconciled (step `buffer-cleanup`, the
session-buffer cleanup). Verify all required routes and pending
work before claiming complete. Keep useful open defer premises with their revisit
condition in the handoff; no software task system is invented for this purpose.

## 3. Commit, push and verify where authorized

For a held-back fix that changes input to a downstream decision or action, match the independent counterexample
to the exact outgoing diff, consumer input and effect before pushing. Hold the push for an independent check if
the evidence is missing, and record its result with the pending publication. Preserve completed review evidence
(owner: `framework/process-map.md` §Authorization).

Review diff/staged content for secrets, temporary output and unintended changes; use
an available secret scanner. Stage concrete authorized paths/hunks, never a blanket
`git add .` or foreign staged changes. Follow the repository's commit policy. The
commit message of the repository that holds a knowledge change carries its provenance
and any restructuring mapping (KP §4, §6).
An explicit user `save` is a commit-and-push request for the active project's tracked
upstream unless its rules restrict it. This runbook never widens permissions. User
repo changes are persisted separately under that repo's own rules. No force-push,
reset, automatic stash, rebase or branch switch. Without Git, local continuity still
works; no repository is manufactured to save ordinary knowledge.

Check written files, routes and pending status. Measure the handoff with `wc -c`:
above 16,000 bytes or with one topic over a quarter (§2), the report gives the size before
and after §2's moves and the largest remaining sections, and
the save completes. In Git run
`git diff --check` and status; after an authorized push compare local commit with the tracked remote branch.
Report actual knowledge/handoff/history outcome, commit/push or reason omitted, and
concrete partial-persistence/domain blockers. Foreign untouched diffs are not failures.
Do not represent a successful local save as a successful push.
Bindings whose work ended leave at the save. After the development export and before the commit, the save runs
`close` for each binding the export lists under `ready_to_close`, with the reason "work ended" plus the observed task
statuses and the task file as evidence; the commit message carries each closed binding's ID, reason and verified
checks. The report names each entry under `abort_candidates` (work ended, a bound run did not) with its runs and
`absorbed_by`, as one question to the user or coordinator whether to abort them; an abort needs that answer and a
reason, where building had begun first the answers of `skills/close_retro/SKILL.md` §Abort, and the next save closes the binding. Every other blocked binding is named as open work.

## Compatibility

The existing `save` skill/command and runbook path remain entrypoints. New ordinary
save invokes this common procedure directly. Historical engine-driven save retains
`workflow.yaml` step IDs and completion meanings; the development adapter forwards
those steps without discarding pending task reconciliation or workflow export
obligations. Engine-specific interpretation lives solely in
`framework/development-continuation.md`, loaded only for selected/bound development.


### Observational workflow checks

Navigation/recovery never execute commands. Use existing authorized tools for
actions and observe their actual current outcome. The manual action checkpoints
require nonblank evidence supplied with the current `--complete --evidence`
invocation, including force. Missing/failed/timed-out/unknown outcomes stay open
with the concrete blocker; no-new-commit save still requires current persistence
observations for the project root and required remotes. Completion
is agent-confirmed, never engine proof of free-text truth or remote correctness.
See `framework/workflow-engine-cookbook.md` for the retained completion contract.
