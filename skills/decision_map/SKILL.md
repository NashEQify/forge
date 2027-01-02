---
name: decision-map
description: >
  Keep the open decisions of a large unclear undertaking in one file, settle them one at a time and build a part only
  when nothing it hangs on is open. Use when a question is open on which several parts hang, whose answer could make
  built work worthless and which the talk cannot settle at once; when an open map in docs/maps/ covers the work; or
  when the user asks what is still undecided. NOT for a question one task hangs on (settled in that task's Build),
  one problem whose solution is open (use solve) or writing one spec (use spec_authoring).
status: active
invocation:
  primary: user-facing
  secondary: [workflow-step]
disable-model-invocation: false
uses: [task_creation, task_status_update]
---

Read and follow `framework/work-principle.md` before taking up work.
Resolve this reference against the framework root; retain the consumer CWD.


# Skill: decision-map

## Purpose

What is built on an undecided point can become waste. Decisions that several parts hang on
belong to none of these parts, so without a place of their own they live only in the chat. The map is that place: one
file the user reads in one go and a fresh chat continues from.

## When to call

- The check below says so: before a Build takes its route, in Solve `refine`, in `task_creation`, or while building.
- An open map in `docs/maps/` covers the work at hand.
- The user asks for a map, or what is still undecided in an undertaking.

### When not to call

- One task hangs on the question: that task settles it.
- Everything the parts share is decided: file them as tasks.

## Process

### 1. Check

1. **An open map covers this work** (`docs/maps/*.md` with `Status: open`; the work is one of its parts or serves its
   goal): its `## Parts` decides. A work it does not list yet gets a row first. Free: go on. Waiting: nothing of it is
   specified in detail or built; say in one sentence which question holds it, and go on with §3. The user orders it all
   the same: §5, last point; without a map write a short one: this question, the assumption, this part.
2. **Otherwise ask:** is a question open (a) on which several parts hang, (b) whose answer could make built work
   worthless, and (c) which cannot be settled at once in this talk? All three: §2. Else say in one sentence that
   nothing of this kind is open, and go on without a map.

### 2. Open the map

1. Settle with the user where it goes: the goal, when it is done, the fixed limits. Before you ask, call the skill
   `forge:bedrock-drill` on their words, then the goal. Their yes to these comes first.
2. Write `docs/maps/<slug>.md` by §The file. List as questions only what can be
   asked precisely today; the rest is one line each under `## Not yet askable`. Every known part gets its row, also a
   part that waits for nothing.
3. Where the project keeps tasks, file one task "Settle the open decisions of <undertaking>" (its acceptance: nothing
   open and nothing vague in the map; it is no part), so that the plan shows the map. The session handoff names the map too.
4. A task or run that was started for the whole undertaking is narrowed to its first part, free ones first; its other
   acceptance lines move to the parts that meet them.
5. Show the user in a few everyday sentences where it goes, the questions in order, what is still vague, what is out
   and what step 4 changes, and wait for their yes. Free parts: §5.

**One copy, one writer.** The map counts as it stands on the branch the parts are cut from. A chat on a part's own branch
reads it there (`git show <that branch>:docs/maps/<slug>.md`). Only the chat that holds the talk about the map writes it,
on that branch; if it may not write there, it sends the text to the chat that may.

### 3. Settle one question

Take the first question that hangs on nothing open. One question at a time with the user; research for another one may
run beside it.

- **Talk:** in the form of Build's `clarify`: one question per reply, with your recommendation, its reason and its
  drawback. What the user would notice later is theirs to decide. The technical rest, where they ordered or wished no way, you settle and report;
  a delicate choice gets its critic first (Council §1.0).
- **Research:** look it up (`workflows/runbooks/research/WORKFLOW.md` for a larger one). The source goes into the
  answer. What the user would notice later, they decide on the finding.
- **Trial:** §4.
- **A step only the user can do** (an access, a purchase, a word with someone): say what you need and why. Meanwhile
  take the next question that hangs on nothing open.

Facts and options found before the answer go under the question as `So far:`, so that a fresh chat does not look again.
No user can answer: prepare what can be looked up, then stop; do not answer for them.

**After each answer,** in the same turn:
1. Move the question to `## Settled` with answer, reason, who decided, the rejected ways and every part that hangs on
   the answer. A part that comes up later and rests on it is added there.
2. Go over every question and vague point left: drop, reword or reorder it, or make it a question now.
3. Update `## Parts` and release what is free now (§5).
4. Commit the map where the project's rules allow it.

**An answer that overturns an earlier one** rewrites that entry, and the spine decision and the spec that already hold it.
Go through the parts listed there: tell the user which are built and no longer fit, correct each pending task, and stop
each running one by a message to the chat that builds it.

### 4. Trial

A trial answers one question of the map with throwaway code.

1. Before any code, the question's entry says what is tried and which result decides it.
2. The code lies on a branch `trial/<slug>-<question number>`, which stays for looking up and is never merged. No code is
   taken over from it; the part is built anew.
3. Where the result concerns what the user would notice later, show it to them and they decide. Otherwise you do.
4. Result and reason go into the map like every answer.

### 5. Release or hold a part

A part is **free** when neither an open question nor a vague point holds it. Otherwise it **waits**.

- **Free:** file it as a task at once, where the project keeps tasks (`skills/task_creation/SKILL.md`), put the number into its row, and build it the
  normal way, also while other questions are open. Its Build still gets the user's yes to what they get; what the map
  settled counts there as decided.
- **Waiting, without a task:** it gets none yet.
- **Waiting, with a pending task:** the task gets
  `blocked_by_external: ["open decision <n> in docs/maps/<slug>.md"]`. Remove the entry when the part is free.
- **Waiting, with a running task:** the field does not stop it. Send its chat the message to stop what hangs on the
  question.
- **A settled answer that binds several separately built parts** goes into the architecture spine when it is settled
  (`skills/_protocols/architecture-spine.md`), before the first of them is built.
- **The user orders a waiting part all the same:** say once which question holds it, what could be built for nothing and
  which answer you would assume. They keep to it: write `Assumed for <part>: <answer>` with their words and the date into
  the question's entry, `free, assuming <answer>` into the part's row, and go on as with a free part. The
  question stays open, every other part waits. An answer that differs later overturns (§3). Without their words after
  that sentence it waits. Purpose: the user decides, and the assumption is found again.

**Where an answer leads.** While the map is open, the answer stands in the map, and task files and Solve records link
it. Once a part's spec holds it, the spec leads for that part and the map is the record of how it came about.

### 6. A question that turns up while building

The chat that builds stops what hangs on the question, goes on with the rest and reports the question to the chat that
holds the talk (`agents/buddy/chat-cuts.md`). That chat runs §1: a question for the map is entered there, and the parts
that hang on it wait.

### 7. Go on in a fresh chat, and end

A fresh chat reads the map and goes on with §3; it needs no other account of the talk. What it misses there is a gap in
the map: ask, and write it in.

With nothing open and nothing vague left, set `Status: closed <date>`, close the map's task by `task_status_update` and
take the map out of the handoff. The file stays as a record.

## The file

One file per undertaking, in the user's everyday words. When it gets hard to read in one go, a long answer moves into a file
of its own beside it, and one sentence with the link stays.

```markdown
# Map: <undertaking>

Status: open | closed <date>
Task: <number and title of the task that settles it> | none

## Where it goes

- Goal: <one or two sentences>
- Done when: <what can be seen then>
- Fixed limits: <what no answer may break> | none
- Confirmed: "<the user's words>" (<date>)

## Open questions

### 1. <the question in one sentence>

- Settled by: talk | research | trial (<what is tried, which result decides>) | the user's step (<which>)
- Hangs on: question <n>, vague point <letter> | nothing
- What it decides: <what would be built for nothing if it were guessed>
- So far: <facts, options, recommendation; where the talk stands>

## Not yet askable

- (a) <vague point>: can be asked when <question n is answered | what else must happen>

## Settled

### 2. <the question>

- Answer: <answer>
- Reason: <why>
- Decided by: the user, "<words>" (<date>) | the agent, technical (<date>)
- Rejected: <way>, because <reason>
- Parts that hang on it: <parts>

## Parts

| Part | Waits for | Task |
|---|---|---|
| <what it delivers> | nothing (free) / question <n> / vague point <letter> / free, assuming (§5) | <number> / none yet |

## Out

- <what does not belong to it>, because <reason>
```

Questions stand in the order they are settled. A number or letter is never given twice, so that a task's link holds when a
question is reworded.

## Red Flags

- A part is being built whose row names an open question or a vague point, without the user's words of §5.
- The list of questions runs far ahead: many of them depend on answers nobody has yet.
- An answer stands only in the chat or without reason.
- Trial code turns up in the product.

## Common Rationalizations

| Excuse | Answer |
|---|---|
| "The part is nearly clear, I can start already." | Its row decides. Settle the question that holds it first, or show that the part does not hang on it and change the row. |
| "It is large, so it needs a map." | Size does not decide. Without a question that meets the check, a map only delays. |

## Boundary

- **One problem whose solution is open:** `workflows/runbooks/solve/WORKFLOW.md`.
- **A delicate decision that needs other views:** `skills/council/SKILL.md`; its result becomes the answer on the map.
- **Decisions that keep separately built parts consistent, in checkable form:** `skills/_protocols/architecture-spine.md`.
- **Order of the filed tasks:** `docs/plan.yaml`.

## Anti-patterns

- **NOT** write down every question of the undertaking on the first day. **INSTEAD** only what can be asked now. Because:
  answers change the later questions, and the list goes stale.

## Contract

**INPUT:** an undertaking with a question that meets the check, or an open map. No spec and no task needed.

**OUTPUT:** `docs/maps/<slug>.md`, kept current after each answer; its task; the free parts as tasks.

**DONE:** nothing open, nothing vague, every part filed as a task or moved to `## Out`; the map closed.

**FAIL:** the user cannot answer a question now: it stays open with `So far:`, its parts wait (§5), the rest goes on. The goal
itself changes: settle §2 step 1 again, then go over every entry.

## Source

Idea only: Matt Pocock's skills (MIT License, © 2026 Matt Pocock); Forge's register of adopted methods.
