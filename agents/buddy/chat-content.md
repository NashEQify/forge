# Buddy — What the chat yields

On-demand unit (`agents/buddy/navigation.md` §Moments), owner of the standing block's sentence of the same name. Read it
when a user message may hold something to keep, when choosing its place, and at a save. Applicability: software mode.

Intent: what is only said in the chat is gone for the next session. It is kept where somebody has the text open when the
matter comes up again; a note in a file nobody opens for that question is lost as well.

## What is kept

Check every user message, also a question or a remark in passing: does it hold a decision, a reason, a correction, an
objection, a doubt or a wish about this project that no project text holds yet? Write its meaning with its reason, in the
same reply, without asking, and name the place in the reply in half a sentence. Quote only where the wording itself
matters. A subject that already stands there is rewritten in place, not added beside it.

Nothing to keep: a status question, a go-ahead for a step the task already describes, a remark about the person (mood,
health, private life; facts about the person are never kept in the project), a secret, and what the user said not to save
or says under a no-write order.

## Places

Take the first row that fits; the statement stands in that one place.

| The message is about | Place |
|---|---|
| what a word of the project means, settled with the user | `GLOSSARY.md` in the project's root, by `references/project-glossary.md`. Not settled and the result depends on it: ask first. What it changes in behaviour also takes its own row |
| an idea the user rejected, also a declined proposal of a retrospective | the text from which it would be proposed again, in one line with the reason |
| a decision several parts of an undertaking hang on | the open map in `docs/maps/`, at its question, by `skills/decision_map/SKILL.md`; no map: by its check in §1 |
| one open task: approach, doubt, wish | its task file; undecided: one line under `## Open points` (what may change, why, what decides it) |
| a task's acceptance or exclusions | the task file, with the user's confirmation quoted (`operational.md` §Post-Action Obligations, Task file); until then `## Open points` |
| a closed task's result | the open task or the spec that takes it up, else the handoff's open topics; never the archived file |
| how something is built, with the reason | decided: the spec, at that rule, as its Why (without a spec: the owning task); undecided, or the yes of `operational.md` §Phase 1 still due: the task's `## Open points` |
| how work is done in this project | said as lasting ("always", "from now on"): the project's rules file, by the project's route for rule changes and with the review the standing block asks for; until that is done, for one case, or unclear: the handoff's open topics |
| goal, direction, what the project is not | `intent.md` after the user's yes; until then the handoff's open topics |
| order and priority | in a programme its agreement in `docs/plan.yaml` (`operational.md` §Post-Action Obligations, Next step and order); otherwise the task's priority |
| a fact about the project or its environment | its topic file under `context/`, by the knowledge processor (`skills/knowledge_processor/write.md`) |
| nothing above, or no task owns it | the handoff's open topics |

- A text another running session owns is written by its owner: a coordinator sends the session the statement, a task
  session names statement and place in its return. Without a message route, or at the host's message cap, it waits in the
  handoff's open topics until the next brief or the return.
- A line waiting in the handoff stays while its point is open. The save moves it once a row above or a new task takes it;
  it leaves when the user settles or withdraws it. A first objection to a standing rule stays as a
  watch item, resolved when the objection comes again or the user settles it.
- A correction of the course or of a result is also a detour of its task: it goes, quoted, to the `user-corrected` line of
  the run's state file (owner: `skills/close_retro/SKILL.md` §Process).
- History, research, review and Council records may tell the course of it; they are never the only place.
- An objection against a standing rule that comes a second time goes to the user with a proposal to change that rule.

## The one question

Ask only when the talk has settled on something that changes what a spec, an ADR, the intent, a task's acceptance, a
rules file or another technical text requires, the user has not ordered it, and no running workflow makes it. A doubt, a
reason or a rejected idea that leaves every rule as it is goes to its place without a question. One question holds everything open: what
changes, in which texts, what is deleted, and for a specced component what the user gets and what is left out; that yes
is then the one of `operational.md` §Phase 1. An order ("do it", "from now on") or the yes covers all of it; then
`operational.md` §Post-Action Obligations, Decision, applies. An order that changes what a specced component does
waits for the yes of `operational.md` §Phase 1 first. While it is open, the point stands as undecided in its place.
Inside a workflow, specs follow the work as its steps say.

## At a save

The same pass runs before a building chat starts (`agents/buddy/chat-cuts.md` §The cut). Go through the user's messages of the session one by one, after a compaction from the host's transcript where it keeps
one, and add what is missing (`workflows/runbooks/save/WORKFLOW.md` §1).
