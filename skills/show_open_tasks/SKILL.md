---
name: show-open-tasks
description: >
  Show a project's open tasks as one table, in the order of its plan, each with
  a short description. Use when the user asks which tasks are open, what is
  next or for the plan ("zeig offene tasks"); NOT for creating or changing tasks.
status: active
relevant_for: ["buddy"]
invocation:
  primary: user-facing
  secondary: [orchestrator]
disable-model-invocation: false
uses: []
---

Read and follow `framework/work-principle.md` before taking up work.
Resolve this reference against the framework root; retain the consumer CWD.
Without Buddy (plugin): if this session holds no Buddy boot entry, run `python3 <root>/scripts/forge_setup.py offer-check` once, as its own call (`<root>`: two levels above this skill's folder); if it prints a line, pass that offer to the user in one sentence, then continue with this skill.


# Skill: show-open-tasks

## Purpose

One table that shows what is open in a project, in the order it is planned, and what each task is about, without the
user opening a file. Read-only. It works in every project with `docs/tasks/<NNN>.yaml`.

## When to call

- The user wants the open tasks, an overview, a status table or what comes next ("zeig offene tasks", "welche Tasks
  sind offen", "show open tasks", "zeig mir den Plan").

### When not to call

- Changing a task's status: `task_status_update`. Creating one: `task_creation`.
- Choosing or starting the next task: `plan_engine.py --boot` (`agents/buddy/operational.md` §Phase 1).

## Process

1. **Get the rows.** From the project's root run `python3 <root>/skills/show_open_tasks/open_tasks.py` (`<root>`: the
   framework root, two levels above this skill's folder). It prints one tab-separated row per open task, already in
   order: place, ID, title, status, open tasks it waits for, text for the description.
   With `docs/plan.yaml` the order is: in progress, the critical path, what can start now, then the rest by the plan's
   milestones. Without one: priority, newest first.
2. **Apply the agreed order.** When the output has an `AGREED ORDER:` line, the tasks it still orders come in that order,
   right after those in progress. The line itself is not shown. Purpose: what the user agreed leads over the computed order.
3. **Show the table in your reply,** as Markdown, in the user's language, every open task in it:
   `| # | Task | Worum es geht | Stand | Wartet auf |`. "Task" holds number and title. The description is one sentence of at
   most 15 words from the last column, and says what the user gets; where that column is empty, take it from the title.
   Under the table: the number of open tasks and, when there is a `NOT READ:` line, those files. Nothing else, unless the
   user asked for it. Purpose: a command's output is folded away on some hosts, the reply is not.

On request add a column: priority, `created`, or the last change (`git log -1 --date=short --format='%ad — %s' --
docs/tasks/<id>.yaml docs/tasks/<id>.md`).

## Red Flags

- A query of your own in place of step 1: it misses the plan's order.
- Tasks left out "for brevity" without the user asking for a selection.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "A quick grep over the task files shows the same." | It shows neither the plan's order nor what a task is about, and the user asks again. |
| "The titles say enough." | The user asked for a description in several such requests; a title names the work, not what it brings. |

## Contract

### INPUT
A project with `docs/tasks/<NNN>.yaml`; `docs/plan.yaml` is optional.

### OUTPUT
One table of all open tasks (`framework/task-schema.yaml` `terminal_status` names the closed states) in the reply.
Not delivered: a change to any file, advice on what to do next.

### DONE
Every open task stands in the table once, in order, with a description; the count matches the script's.

### FAIL
The script stops with an error: show the error and the file it names; do not fall back to a guess.
