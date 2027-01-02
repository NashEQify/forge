---
name: close-retro
description: >
  After work with a detour, at most three founded proposals for what the project, or Forge, can change so the mistake
  does not return. Triggers when a Build, Fix or Solve run stands at its step detour-check, before such a run is
  aborted after building began, and when the user corrects a result that was returned as finished; NOT for smooth work
  and NOT for routing review findings (use risk-followup-routing). SoT: docs/specs/374-close-retro.md.
status: active
relevant_for: ["buddy"]
invocation:
  primary: workflow-step
  secondary: [sub-skill]
disable-model-invocation: false
uses: []
---

Read and follow `framework/work-principle.md` before taking up work.
Resolve this reference against the framework root; retain the consumer CWD.

# Skill: close-retro

## Purpose

A mistake that is only mended returns. After work that took a detour, a reader who was not part of it asks what in the
project, or in Forge, let the mistake happen, and the user gets a few proposals without asking. Smooth work costs the
user nothing. Governing spec: `docs/specs/374-close-retro.md`.

## When to call

- At the step `detour-check` of a Build, Fix or Solve run; the run does not close before it passes.
- Before you abort a run in which building had begun (§Abort).
- When the user corrects a result that was returned as finished, also when the repair is small (§Correction
  after the return).

### When not to call

A sub-build or sub-fix (its parent answers), DIRECT work, and work that is already closed; a correction of a task's
returned result is none of these, whatever way the task took.

## The four cases

| Key | It is a detour when | Not |
|---|---|---|
| `repair-returned` | a mistake came back after its repair: the same guarantee failed again | a mistake the first check finds and one repair settles; a further round with a different finding |
| `work-discarded` | finished work was thrown away or replaced, or a decision was taken back | an attempt dropped inside one step before anything was handed on |
| `found-after-done` | the mistake came to light after the work that made it was closed; the place names that close (task, commit or return) | a mistake in code for which no such close can be named |
| `user-corrected` | the user had to correct the course or the result | a new wish; an answer to a question you asked |

The size of the work plays no part. The cases cover the whole task, its other runs included.

## Process

1. **Look.** Read the run's records and what `--next` prints at the step (rounds with their reasons, other runs of the
   task, aborted ones included; it knows only the runs of this checkout). Go through the user's messages of this work
   one by one. Read the sections an earlier run of the task left: propose only what they do not hold.
2. **Answer** in the run's state file, once per run, each key on one line:

   ```markdown
   ## Detours <run ID>

   - repair-returned: no
   - work-discarded: yes: <place>
   - found-after-done: no
   - user-corrected: yes: <place>; <place>
   ```

   An answer is `no`, `no: <reason>` or `yes: <place>`; a place is a path with line, a commit, a run ID or a quoted
   message with its date. After three or more review rounds a `no` to `repair-returned` carries its reason. A line the
   talk chat wrote stays; add to it. No state file yet: create `docs/<workflow>/<date>-<slug>.md` with `task_ref` in
   its frontmatter, or name the file with `--complete detour-check --set state_file <path>`.
3. **Four times no:** complete the step. Say nothing of it to the user.
4. **One yes: call the agent** `close-retro` (`agents/close-retro.md`, by `skills/_protocols/role-dispatch.md`, model by
   `framework/models.md`) with the paths of: the record with the answers, the brief or root cause or frame report, the
   returns, the review verdicts, the spec drift, the task file, the project's checks (test and lint commands, hooks, CI)
   and its rules file. It sees no chat: what the user said reaches it through the quotes in the answers. Save its return
   with the work's records, outside the state file.
5. **Check each moment at its source** and drop a proposal whose moment does not hold or that you would not recommend to
   the user now; note the reason beside the agent's saved return. Mend an overtaken text in this close only where a
   recorded decision of the user already settles its new wording, and name the place in the record; otherwise it takes
   one of the three places.
6. **Write down what is left** under `## Proposals <run ID>` in the state file: one to three numbered entries, each with
   its `Moment:`, or `none: <reason>`. Then complete the step; the run closes without waiting for the user.
7. **Bring them to the user** in the final message of the chat that talks with them, after the result. Each proposal
   is two sentences in everyday words, what would change and what they gain, then the question whether to do it (the user
   confirmed this form: the gain is the goal, and it need not stand first as `skills/bedrock_drill/SKILL.md` asks); name
   a price only if they would notice it. A change that belongs in Forge: say so, and ask for what the yes does, a task
   there or a report they can send. More than one proposal: number them and ask once at the end which to do. Leave out
   the detour, its cause, the four questions and the retrospective: they decide on a change, and the history hides
   what you ask. Tell it when they ask. Example: "I would add an automatic check that compares the field names in the
   tests with a real plan. Such a mistake then shows at once instead of in the second review. Add it?" A building chat
   puts the proposals into its return; the talk chat brings them in this form and drops what it would not recommend,
   with the reason in the record. Build nothing of a proposal and write nothing of it into a rule before the user's
   yes to that proposal.

### After the user's answer

- **Yes, cause in the project:** the change takes its normal path (`framework/direct-eligibility.md`, otherwise a task).
- **Yes, cause in Forge:** a task in Forge's source repository with the moment and the presumed cause, when the
  project's rules or the user's own instructions name such a repository of the user's. Otherwise give the user a text for
  Forge's public issue list: what happened in general words, the presumed cause and the place in Forge, with private
  content replaced by `skills/session_diagnosis/dimensions.md` §Shared copy. Tell them that anyone can read it there, ask
  them to check it for anything confidential, and send it only on their order. A security gap in Forge goes the way
  `SECURITY.md` names, never to the public list. The project gets no substitute rule, the installed copy of Forge no
  change.
- **No:** one line with the reason at the text the proposal would be made from again (`agents/buddy/chat-content.md`
  §Places).
- **No answer yet:** a return to a coordinator carries the line `Open proposals:`; the owner of the handoff enters them
  into its open topics, and they leave when the user decides.

### Abort

Before you abort a run in which building had begun, answer the four cases in its record as in steps 1 and 2; with a yes
go on with steps 4 to 7. The engine refuses the abort until they are answered. An abort for a wrong route with nothing
built needs none of it.

### Correction after the return

The user corrects a result that was returned as finished: that is a detour of its task. The chat that talks with the
user writes the case under `## Detours after the return <date>` into the task's state file, without one into a record in
the task's build folder (`docs/build/<date>-task-<id>-<slug>.md` where it has none; never the archived task file), and runs steps 4 to 7, with the proposals under `## Proposals after the return <date>`. While the run is still
open, reopen it instead: `--retry detour-check --reason "<the user's words>"`.

## Red Flags

- A proposal without a place somebody opened.
- A rule proposed where a test, a lint rule or a hook would find the mistake.
- The user hears about the questions after smooth work, or reads how the mistake came about without having asked.
- You show a proposal and advise against it.

## Common Rationalizations

| Excuse | Answer |
|---|---|
| "The user said it kindly, that was no correction." | The course or the result changed because of their message: `user-corrected: yes`. |
| "Each round had a finding, so nothing came back." | Compare what was guaranteed, not the wording of the finding. The same guarantee failing twice is a yes. |
| "Three proposals look more thorough than one." | Fewer or none is a good result; made-up advice costs the user's trust. |

## Contract

- **INPUT:** the run's ID and state file, its records, the user's messages of this work.
- **OUTPUT:** the sections of steps 2 and 6; after a yes the proposals in the final message or the return.
- **DONE:** the engine check `detours-answered` passed, and the proposals stand where the user reads them.
- **FAIL:** the agent cannot be started or returns `escalate:`. Look for the cause yourself by its role file, say in the
  record that no uninvolved reader looked, and complete the step.

## Source

Idea only: Matt Pocock's skills, `retro` (MIT License, © 2026 Matt Pocock); Forge's register of adopted methods.
