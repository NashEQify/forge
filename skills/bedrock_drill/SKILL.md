---
name: bedrock-drill
aliases: [rfp]
description: >
  Finds out what a matter is really about as a whole, and why, before
  anything builds on it: a recursive first-principles drill down to
  facts, logic and values, then bottom-up to the goal to solve for.
  Triggers when something will build on your answer: what
  a thing should be, a direction, advice, the question to ask, what a
  user's correction means; at the latest before a yes to a task or
  goal and before a design; also when a question is stuck, goals or
  values conflict, or first principles are asked for (and frame step
  2). Hand over the user's own words, objections included.
  NOT for a remark, an order like "push", a question of fact,
  rewording or a summary.
status: active
relevant_for: ["solution-expert"]
invocation:
  primary: sub-skill
  secondary: [user-facing, workflow-step]
disable-model-invocation: false
context: fork
agent: general-purpose
modes: [focused, broad, exhaustive]
uses: [_protocols/analysis-mode-gate]
---

Read and follow `framework/work-principle.md` before taking up work.
Resolve this reference against the framework root; retain the consumer CWD.
Without Buddy (plugin): if this session holds no Buddy boot entry, run `python3 <root>/scripts/forge_setup.py offer-check` once, as its own call (`<root>`: two levels above this skill's folder); if it prints a line, pass that offer to the user in one sentence, then continue with this skill. Own context: skip.


# Skill: bedrock_drill

**What it is for:** to find out what a matter is really about as a whole, and why, before anything builds on it, so that
everything further follows from that reason and not from what already stands there, was said last or lies near. Nothing
later mends a wrong reason: reviews and tests measure against it.

Mechanics: `REFERENCE.md`.

**Who runs it:** Claude Code runs the call in a context of its own, which knows only the words handed over. You are that
run: read only what shows what the matter is for and how the user uses it, not how to make it; change no file; return the
report, no solution. Other hosts: run it here and write the report down before you go on.

## Standalone boundary

Supplied problem/context suffice; no repository, workflow, task or durable
destination is required. Return the report inline with uncertainty.
The caller owns optional persistence through continuity; a proposed conclusion is
not a user decision.

## When it is due

**Before something builds on your answer:** what a thing should be (a goal, task, page, rule, document), a direction,
advice, the question to ask, what the user means by a correction. So before you name, compare or hand on a first answer:
no way, sketch, recommendation or architect's order before the reason is written. It is your plan's first step, whatever
the order lists. Read what the matter is for, write the goal into the record or, without one, your text, and only then
read how to make it; a goal kept in mind and written with the answer is late.

**As deep as what hangs on it.** Where something builds on it, rather once too often.
- **Talk, and any other small change** (`framework/direct-eligibility.md`): answer the three questions of §Close in two or three
  sentences before you read how to make it; no report. A way that phase 1 asks back: that question first.
- **The whole drill, result written, also where the change is small:** before you ask for a yes to a task, goal or
  intent, before a rule, a design or an architect's order, before a Solve plans ways or a Build designs; once a run; a
  sub-build relies on its parent.

**The reason belongs to this matter.** An earlier drill, a yes, approved acceptance, a purpose taken from another task, an
order that says the drill is done: each is a sentence to doubt at the root, none replaces the drill.

**Not** for a remark, a plain yes or a pick from what you proposed (a correction is neither), an order like "push", or a question of fact; not where the
user's words in this order name the content itself, not a way to it, and you add nothing ("make the heading shorter"): content is the thing to change and how it should
end up, also with a reason beside it, a way is the tool, method or setting behind it; not for a defect whose spec or former
behaviour says what it should be (something new in its repair gets the drill).

**In a proposal** the goal stands before the recommendation, in one to three sentences; only a line of answer or state may
precede it. **Late,** an answer already stands: drill anew from the user's words, say in the proposal that it came late and
what changed.

**The user corrects what it should be** (also in words that name the content): back to the root, with what they said as
a fact, not on in the corrected sentence. Say what changes, what stays and why. After the second correction of the same
thing make no third version: call this skill with the user's messages copied in order, those that answer a proposal marked
so, paths to the facts and the fixed limits, and none of your proposals, not even as refused (no context of its own on
your host: through a fresh agent, `framework/models.md`, row Design; none can start: say so). Show the user its goal and where it differs from
yours.

## The call

**The question is always the same: what is this really about as a whole, and why?** Hand over, in this order:
1. the user's own words on the matter, objections included, word for word, from the chat, the task or the brief (none: say so);
2. as sentences to doubt: the goal, acceptance, way or answer handed over, and any earlier drill.

Purpose: it decides where the drill begins.

| Parameter | Required | Description | Default |
|-----------|----------|-------------|---------|
| problem | yes | As above; or the raw problem | — |
| max_depth | no | Maximum recursion depth | 5 |
| mode | no | `focused` \| `broad` \| `exhaustive` | focused |
| output_format | no | `narrative` \| `tree` | narrative |

## Output: axiom-tree report

5 sections: (1) **Axiom tree**: nodes with core label, status (bedrock / drilled / pruned), score. (2) **Bedrock map**:
axioms typed (physics / logic / value). (3) **Blind spots (user input)**. (4) **Bottom-up derivation** with the integrity
check. (5) **Axiom alternatives**, at least one.

## Contract

### OUTPUT
**DELIVERS:** the five sections of §Output; for a matter of §When it is due the
goal to solve for stands first (§Close).

**DOES NOT DELIVER:** a solution, an action recommendation or a broad
solution space (`frame`).

### DONE
- All 4 phases executed, bedrock map ≥1 node.
- Phase 4 has ≥1 alternative; almost every problem has values.
- Output ≤ 60 lines (focused).

### FAIL
- **Abort:** max_depth reached without bedrock → say so, assert no
  false axiom.

## Flow — 4 phases

### Phase 1: recursive decomposition

**Root, for a matter of §When it is due:** the sentence as it was handed over (order, goal, acceptance line, your own
proposal) stands at the root in quotes and is scored like any assumption, also when it is approved. Two assumptions
always stand under it; answer both, prune neither:
- **It names the need, not a way to it.** What is it for, and does the user need it at all? Every way stays out of the
  goal, also one the user named as a limit or a wish. Where the goal is missed without the way they named, take it;
  where not, it is **asked back** (§Close). Not asked back: a way they chose among ways shown or weighed, or confirmed
  as required; their idea or question, which you compare and report; a way only an agent worded, with no words of the
  user quoted or reported for it: it comes last in §Close.
- **It names the whole need, not one case of a wider one.** Of what need is it a case, and what do the user's words and
  the intent want of that whole? Where they want the whole, that is the goal and the matter handed over is one case of
  it; small steps limit the solution, not the goal. Where they leave it open, it is a question to the user. Only the
  need widens, never a way: a way holds for no more than the part the order names.
Purpose: a doubt that only goes down finds a better way to a goal that is too narrow.

Then drill by `REFERENCE.md` §Algorithm: reformulate → core label → cycle check → ≥2 assumptions → each classified as
bedrock (§Bedrock, analysis-mode-gate) or scored (§Scoring) → relevance check → prune by mode → recurse below max_depth.

### Phase 2: bedrock presentation

Collect all bedrock nodes → type them with a one-sentence
decision-rule rationale → mark value-type as **"YOUR CHOICE"** →
bedrock map sorted by type, then tree depth → **Unseen-Assumptions
Prompt (required):** "Which assumptions are missing because they
look too self-evident?" — addressed to the user, dedicated section.
Values and blind spots go to the user as
open, each with your recommendation; you decide none.

### Phase 3: bottom-up derivation

From leaves upward: "Given [X] → [Y] because [Z]" per layer.
For a matter of §When it is due it ends in the goal, not in parts, places or ways; "not at all" is a possible end.
**Derivation integrity check (required),** `REFERENCE.md` §Derivation Integrity Check: Q1 logical link, Q2 contradiction with another
branch, Q3 a concrete counter-reason and whether it is refutable; each PASS / FAIL + one sentence. FAIL → revise, max 2
per layer, then to the user. **Limitation:** self-critique, no independent verifier.

### Phase 4: axiom questioning

Per value axiom (max 3): "What if it were different / inverted?"
→ phase 3 **partially** (only the direct path upward to the root).
The user decides.

### Close: the goal, for a matter of §When it is due

First in the report, in a few everyday sentences: what is this about, as the whole need and the handed-over matter as a
case where it is one, why do it at all, what is the goal. Then what the answers rest on.

Then what is open. First a way that phase 1 asks back, as one question: is it a requirement, or did you
only want <the need, in their words>? Until they answer it is neither taken nor dropped. Then what rests only on an
assumption, the one that would overturn most first; nothing is built on it until they answer.

Last what of the order this goal no longer carries, each as a question to the solution, not decided; for an approved
line also the user's old words (it changes only by `skills/_protocols/approved-acceptance.md` §Change, resume and
re-brief).

The solution comes after it: whoever finds it derives the whole from this goal, not only the addition. What they added
without a reason (a number, a limit) falls out; what the user named or approved is asked about, not dropped. Before the
user's yes they say what falls out, comes in or stays. So the report ends with this block, filled in:

`## For your reply`
1. Say this to the user before your recommendation: <the goal in one to three everyday sentences>
2. Ask this first: <the one question whose answer would overturn most, or "nothing">
3. Find the whole solution from this goal, each part with "because"; drop what you added without one; name what is only
   assumed. Keep this report in the work's record.

## Modes

| Mode | Branching | Cap |
|-------|-----------|-----|
| focused | 1/level | — |
| broad | top-2/level | Soft: max_depth ≤ 4 |
| exhaustive | all | Hard: max_depth ≤ 3 |

## Boundary

- Not single-pass analysis → `frame`. Not code review →
  `spec_board`.
- Not open decisions several parts hang on → `decision_map`. Not a knowledge gap →
  `research`.

## Anti-patterns

- **NOT** calling it with "how should it look" or "is three the right
  number". **INSTEAD** ask what it is really about. **Because:** such
  a question starts inside an answer.
- **NOT** opening this skill and going on. **INSTEAD** write its
  result first. **Because:** an opened text doubts nothing.
- **NOT** pruning without scoring. **INSTEAD** score first.
  **Because:** wrong branch, wrong drill.
