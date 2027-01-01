---
name: bedrock-drill
aliases: [rfp]
description: >
  Recursive first-principles drill with bottom-up synthesis.
  Decomposes problems down to axiom level (physics / logic /
  values), then builds answers from the bottom up.
  Domain-independent — technical design as well as strategy, career,
  consulting, learning or everyday decisions.
  Triggers when you would name, compare or hand on a first answer to what a thing should contain, show or do, at the latest before a yes to a task or goal and before a design (doubts the goal as handed over, gives the goal to solve for), or when a problem must be decomposed to axiom level before synthesis: a question is stuck, goals or values conflict, a recurring pattern is unclear, repeated why-questions lead to unexamined assumptions, or first principles are asked for explicitly (also frame step 2); NOT for simple factual questions, rewording, summaries, clearly specified execution or routine analysis with a known frame.
status: active
relevant_for: ["solution-expert"]
invocation:
  primary: sub-skill
  secondary: [user-facing, workflow-step]
disable-model-invocation: false
modes: [focused, broad, exhaustive]
uses: [_protocols/analysis-mode-gate]
---

Read and follow `framework/work-principle.md` before taking up work.
Resolve this reference against the framework root; retain the consumer CWD.
Without Buddy (plugin): if this session holds no Buddy boot entry, run `python3 <root>/scripts/forge_setup.py offer-check` once, as its own call (`<root>`: two levels above this skill's folder); if it prints a line, pass that offer to the user in one sentence, then continue with this skill.


# Skill: bedrock_drill

A recursive deep-drill tool. Decomposes a problem into assumptions,
drills the load-bearing one further until bedrock (physics / logic
/ chosen values) is reached. Then builds the answer layer by layer
from the bottom up. See `REFERENCE.md`.

## Standalone boundary

Supplied problem/context suffice; no Git/user repository, development workflow,
task or durable destination is required. Return the report inline with uncertainty.
The caller owns optional persistence through continuity; a proposed conclusion is
not a user decision. Independent review, when selected, uses caller-owned private
temporary transport per `skills/_protocols/dispatch-template.md`.

## When it is due

When it gets settled what a thing should be: what it contains, shows, can do or leaves out. A thing is a goal, a task, a
page, a rule, a document, a recommendation.

**The moment: before you name, compare or hand on a first answer.** No way, sketch, recommendation or architect's
order before the goal is written. It is your plan's first step, whatever the order lists. Read what the thing is for,
write the goal into the record or, without one, your text, and only then read how to make it; a goal kept in mind and
written with the answer is late. Later facts may correct it. Do not judge whether the content is open: an answer the
order brings along is a sentence to doubt, an objection a fact about the need. At the latest before you ask for a yes
to a task, goal or intent, before an architect is called, before a Solve plans ways or a Build designs; once a run; a
sub-build relies on its parent. In a proposal the goal stands before the recommendation, in one to three sentences;
only a line of answer or state may precede it. **Late,** an answer already stands: drill anew from the user's words,
say in the proposal that it came late and what changed. Purpose: a goal taken as given, or found after the answer,
confirms what is built on it.

**Left out** only where you can quote one of these:
- the place that holds this drill for the whole thing and the user's yes to its goal, nothing in it changed since. An
  approval without such a place is none, also of acceptance an agent worded;
- the user's words in this order that name the content itself, not a way to it, and you add nothing ("make the heading
  shorter"). Content is the thing to change and how it should end up, also with a reason beside it; a way is the tool,
  method or setting behind it;
- for a defect, the spec or former behaviour that says what it should be. Something new in its repair gets the drill.

**Short form,** in talk and for a small change (`framework/direct-eligibility.md`) whose content you propose: answer
the three questions of §Close in two or three sentences before you read how to make it; in the reply they precede the
proposal (nothing to read: there is in time). No report. A way that phase 1 asks back: that question first.

**The user corrects what it should be** (also in words that name the content): back to the root, with what they said as
a fact, not on in the corrected sentence. Say what changes, what stays and why. After the second correction of the same
thing make no third version: a fresh agent (`framework/models.md`, row Design) runs this skill. Its brief holds the user's messages copied in order,
those that answer a proposal marked so, paths to the facts and the fixed limits, and none of your proposals, not even as
refused. Show the user its goal, what follows from it and where that differs from yours. None can start: say so and
drill anew from their messages alone.

## Input

| Parameter | Required | Description | Default |
|-----------|----------|-------------|---------|
| problem | yes | Raw problem, or the goal as handed over, word for word | — |
| context | no | Additional context | — |
| max_depth | no | Maximum recursion depth | 5 |
| mode | no | `focused` \| `broad` \| `exhaustive` | focused |
| output_format | no | `narrative` \| `tree` | narrative |

## Output: axiom-tree report

5 sections: (1) **Axiom tree** — nodes with core label, status
(bedrock / drilled / pruned), score. (2) **Bedrock map** — axioms
typed (physics / logic / value); values marked as "YOUR CHOICE".
(3) **Blind spots (user input)** — required prompt for
assumptions structurally invisible to the LLM. (4) **Bottom-up
derivation** — per layer "Given X → Y because Z", with a
3-question integrity check. (5) **Axiom alternatives** — at least one "What if
the value were different?" with a partial re-run.

## Contract

### OUTPUT
**DELIVERS:** the five sections of §Output; for what a thing should be the goal
to solve for stands first (§Close).

**DOES NOT DELIVER:** a solution, an action recommendation or a broad
solution space (`frame`).

### DONE
- All 4 phases executed.
- Bedrock map ≥1 node.
- Phase 4 has ≥1 alternative; almost every problem has values.
- What a thing should be: §Close stands first in the report.
- Output ≤ 200 lines (focused) or, from broad on, cost preview accepted first.

### FAIL
- **Abort:** max_depth reached without bedrock → say so, assert no
  false axiom.

## Flow — 4 phases

### Phase 1: recursive decomposition

**Root, for what a thing should be:** the sentence as it was handed over (order, goal, acceptance line, your own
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

Reformulate → assign a core label (3-5 words) → cycle check (label
already on the path?) → identify assumptions (≥2) → per assumption:
bedrock classification (IF-THEN rules, `REFERENCE.md` §Bedrock,
analysis-mode-gate) OR invalidation potential scored (uncertainty
+ impact, ordinal low / med / high, `REFERENCE.md` §Scoring) →
relevance check ("new info on the original problem?") → pruning
(focused: top-1, broad: top-2, exhaustive: all) → recurse if
depth < max_depth. **User override** allowed at any point.

### Phase 2: bedrock presentation

Collect all bedrock nodes → type them with a one-sentence
decision-rule rationale → mark value-type as **"YOUR CHOICE"** →
bedrock map sorted by type, then tree depth → **Unseen-Assumptions
Prompt (required):** "Which assumptions are missing because they
look too self-evident?" — addressed to the user, dedicated section.
Values and blind spots go to the user as
open, each with your recommendation; you decide none. No user can
answer: they stand at the top of your return.

### Phase 3: bottom-up derivation

From leaves upward: "Given [X] → [Y] because [Z]" per layer.
For what a thing should be it ends in the goal, not in parts, places or ways; "not at all" is a possible end.
**Derivation integrity check (required):** 3 hard-coded questions
(Q1: logical link? Q2: contradiction with another branch? Q3:
concrete counter-reason why Y might not follow from X, and whether it is
refutable?), each PASS / FAIL + a one-sentence
rationale. 1 FAIL → revision (re-formulate Y, re-run all 3, max 2
per layer). 3rd FAIL → user escalation. **Limitation:**
self-critique, no independent verifier. High stakes → council
escalation recommended.

### Phase 4: axiom questioning

Per value axiom (max 3): "What if it were different / inverted?"
→ phase 3 **partially** (only the direct path upward to the root).
Name the cross-branch limitation when visible. No verdict — the
user decides.

### Close: the goal, for what a thing should be

First in the report, in a few everyday sentences: what is this about, as the whole need and the handed-over matter as a
case where it is one, why do it at all, what is the goal. Then what the answers rest on.

Then what is open. First a way that phase 1 asks back, as one question: is it a requirement, or did you
only want <the need, in their words>? Until they answer it is neither taken nor dropped. Then what rests only on an
assumption, the one that would overturn most first; nothing is built on it until they answer.

Last what of the order this goal no longer carries, each as a question to the solution, not decided; for an approved
line also the user's old words (it changes only by `skills/_protocols/approved-acceptance.md` §Change, resume and
re-brief).

The solution comes after it: whoever finds it derives the whole thing from this goal, not only the addition, and says
before the user's yes what falls out, comes in or stays.

## Modes

| Mode | Branching | Cost (all phases) | Cap |
|-------|-----------|-------------------|-----|
| focused | 1/level | ~13 passes | — |
| broad | top-2/level | ~68 passes | Soft: max_depth ≤ 4 |
| exhaustive | all | ~280 passes | Hard: max_depth ≤ 3 |

## Boundary

- Not single-pass analysis → `frame`. Not code review →
  `spec_board`.
- Not open decisions several parts hang on → `decision_map`. Not a knowledge gap →
  `research`.

## Anti-patterns

- **NOT** opening this skill and going on. **INSTEAD** write its
  result first. **Because:** an opened text doubts nothing.
- **NOT** refining the answer the order brings. **INSTEAD** doubt it
  at the root. **Because:** the drill is for what seems clear.
- **NOT** pruning without scoring. **INSTEAD** score first.
  **Because:** wrong branch, wrong drill.
