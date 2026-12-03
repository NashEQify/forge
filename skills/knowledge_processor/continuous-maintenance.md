# Knowledge Processor — Continuous maintenance

Step-loaded unit of `skills/knowledge_processor/SKILL.md`. Read it at boot (LOAD, or step 3 of
`agents/buddy/boot-on-demand.md`) when a user scope is configured or the project's rules require ongoing knowledge
maintenance, and again after compaction; its rules apply from the first turn. Before the first write this
maintenance causes, and again after compaction, read `retrieve.md` for the baseline and follow `write.md`.

§Admission is the skill's one admission check. `write.md` §2 sends every write to it, in every mode; a reader who
comes from there without continuous maintenance reads that section only. A coordinating chat reads
`coordinator-handoff.md` in this directory with §Admission when it takes the role and after compaction.

## Admission

Identify the future question/decision/continuation each candidate supports. Apply this admission check to topic
knowledge, continuation checkpoints, handoffs, history and FACTS candidates before classifying a delta:

1. **Required record:** an explicit request to retain a particular item or a domain
   audit obligation goes to its specified owner with its required evidence.
2. **Knowledge:** retain facts about the subject, the content of statements, commitments,
   decisions with their reasons, scoped preferences, events and observed experiences/outcomes. Record their meaning,
   implications and necessary detail. A statement being made, repeated or processed
   does not by itself add knowledge about its subject.
3. **Open work:** name the unfinished goal, leading owner or artifact, next action or
   blocker. Retain a constraint, approval boundary or failed attempt when it changes
   that next action. Update this checkpoint to the current state as work progresses.
4. **Conversation and execution trace:** when the candidate only records that
   something was said, drafted, attempted, rendered, processed, checked or edited, and
   adds no knowledge from step 2 or dependency from step 3, do not persist it in topic
   files, checkpoints, handoffs, history or FACTS. Tool calls, search sequences,
   intermediate outputs, draft versions, tool or rendering paths, layout fixes, routine
   confirmations, completed checks and edits are examples; their occurrence alone does
   not make them knowledge. A general wish to lose no information, or an ongoing task,
   does not make its entire course a record to preserve.

For mixed input, extract the finding, decision, outcome or remaining dependency and
drop the surrounding chronology. Before a write, name the future decision or next action
that would change without it; if there is none, do not write. If the current owner or
artifact and its pointer suffice to resume, retain the pointer and next action. A
different section name does not turn a trace into knowledge or necessary continuation
state.

## Continuous maintenance

Configuring user scope authorizes its maintenance; project rules authorize project
maintenance. Honor explicit limits including “do not save”. Reconcile useful new
facts, decisions, corrections and changed state admitted by §Admission in the same
response cycle, before final output. Apply that admission check before preparing a
topic update or continuation checkpoint; it also governs handoff, history and FACTS.
A task-specific instruction remains with that task/topic. Checkpoint
substantive results before a topic switch; keep each open topic in the existing handoff as one or two sentences on purpose and
current state, its next step or blocker and a link to its owner; its detail goes to the
owner, created when the topic has none (owner: `workflows/runbooks/save/WORKFLOW.md` §2). Preserve the applicable agreement, authorized changes
and unresolved requirements there or at their existing topic/task owner. New leading
drafts/results update their topic
pointer and handoff in the same operation, including externally stored results: the
pointer names the current artifact's location, state and any open review or approval,
not its version history.
After compaction/resume reread `framework/work-principle.md`, project rules,
configured boot set, full handoff and relevant topics; retrieve the applicable
agreement and unresolved requirements and apply its comparison before dependent
continuation. Check pending reconciliation before dependent work.

Every write updates rather than appends (`write.md` §5): first find where the subject already
stands in the scope, then change its leading owner in place, replace other copies by
a link or remove them once the owner is committed, and leave an unresolved
contradiction visible at the owner. A current-state section (status, open steps,
leading artifact) is rewritten to the current state, not extended by a dated paragraph;
in the same write remove open steps the current state shows done or replaced, keeping
any decision with its reason and any approval boundary they carried. Event entries,
history and dated records marked as not current stay as they are. Keep at the claim what its meaning needs (scope; a date
only where the claim's age matters; a source only when it is not the scope's own
person); the change's provenance goes into its commit, never into a second statement of
the claim (`write.md` §4). Dated records marked as not current (earlier
interpretations, retained erroneous claims, events) are not copies; leave them.

FACTS line while continuous maintenance applies, the reply's last line:
`FACTS: keine | {Fakt} → {Ziel} [geschrieben|blockiert:{Grund}]`.
Its reader is the user, who checks in it what this maintenance put into the knowledge kept for the user or the
project. `{Ziel}` is a file under the user scope's `context/user/`, or, when the project's rules require ongoing
knowledge maintenance, a file under the project's `context/`; `maintenance-pending.md`, the session handoff,
`overview.md` and `history/` are never one. An entry names a write admitted by §Admission to such a file, or one
whose write was blocked. A task file, spec, ADR or build record, return, brief and message to a session are work
records, never a `{Ziel}` either: a turn whose writes went only to work records or the excluded files, or that hands
an item to the owner of a task or a session, ends with `FACTS: keine`; when such a write records a decision or
approval of the user, the reply's text names it and where it stands. A
blocked write is **not persisted**; state target and reason in the conversation, retry only with available source
and authorized writable owner. A blocked private payload never enters another repo's handoff; a blocked project
entry may stay in that project's handoff. Conversation-only retention cannot promise recovery after context loss.
