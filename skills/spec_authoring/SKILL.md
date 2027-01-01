---
name: spec-authoring
description: >
  Interview-based authoring of a NEW spec or spec section — solution-space
  exploration + intent_chain + the path by which it pays into the intent. Triggers when a NEW spec is
  needed (the code does not exist yet); NOT for syncing a spec to code (use
  retroactive_spec_update) or reviewing one (use spec_board).
status: active
relevant_for: ["main-code-agent"]
invocation:
  primary: workflow-step
  secondary: [user-facing]
disable-model-invocation: false
uses: [frame, spec_board, spec_update]
---

Read and follow `framework/work-principle.md` before taking up work.
Resolve this reference against the framework root; retain the consumer CWD.


# Skill: spec-authoring

## Guiding principle

**The spec defines the product. Incidents are fixed in the spec,
not in the code.**

Authoring = product decision act, not documentation. What is in the
spec gets built. When something surfaces during implementation that
the spec doesn't cover: **back to the spec**, don't improvise in
code. Theory: `framework/spec-engineering.md`. Detail (grilling, mediator audit,
lessons-table): `REFERENCE.md`.

## When to call

- **Write a NEW spec** (greenfield).
- **NEW section in existing spec** when the section describes a
  feature that doesn't exist yet (interview for user intent required).
- User intent exists, no structured spec yet.
- A part that a decision map released needs its spec.
- Specify phase in build workflow.

**Feature additions to existing specs** = `spec_authoring`, not
`retroactive_spec_update`. The feature does not yet exist in code, so
no code evidence; user intent must be clarified via interview. When
unsure: code already exists? Yes → retroactive, no → authoring.

## Do not call for

- **Bring existing spec to as-is code state** → `retroactive_spec_update`.
- **Only review** → `spec_board`.
- **Cross-spec verify of a change no board checks** → `spec_amendment_verification`.

## Phase 1 — Interview

Buddy settles with the user what they would notice later: what the result can do, what is left out, what it costs,
what is hard to undo. One question per reply, each with a recommendation, its reason and its drawback; facts are
looked up, never asked; the technical way, where the user ordered or wished none, is Buddy's to choose and report. Then Buddy states in a few sentences what
the user gets and what is left out, and writes the spec only after their yes. Before the first question Buddy
calls the skill `forge:bedrock-drill` on the order as handed over and writes from the goal it gives
(`skills/bedrock_drill/SKILL.md` §When it is due). In a Build and a Solve all this happened up to step `clarify` or
`refine`: write from what was confirmed there, do not ask again.

Buddy works out himself, before and while writing:

- technical and difficult details, edge cases, concerns and trade-offs, until the spec is self-contained; one that
  turns out to be the user's goes to them as a question.
- **For NEW L1+ specs — bug-class elicitation:** for each draft AC,
  settle what defect class it guards against and at which test
  level. Capture noun-phrase answers as `bug_class` rows in the
  §Test-Strategy catalog (Phase 2 checklist item 5). Dedup at
  elicitation; small variations within a bug class do not warrant a
  new row, and an edge case only per `testing/SKILL.md` §How many tests;
  the rest stands as a sentence in the spec. When in
  doubt, drop.

In a build, before the interview settles scope: read and follow
`workflows/runbooks/build/lifecycle.md` (which conditional stages, UX
and architecture, the change needs, and their observable triggers).

Order of the questions and terms that conflict with the project's own: REFERENCE.md §Grilling.

### Older specs as a source of ideas

Where `docs/specs/` holds older specs on the same subject, read the close ones (by SPEC-MAP) for ideas, not as rules:
what did they think through that this design lacks, even if their architecture is gone? Sort each idea: already in; take in now; better than our way
(Council gate); later (link the milestone or task that holds it, a new one only if none does); dropped. The user
decides per class. Purpose: worked-out thinking is kept, and an old picture is no order.

### Solution-space exploration (REQUIRED)

Mechanic: `skills/frame/SKILL.md` (SoT). 8 sub-steps run inside the
interview. Especially: reformulate problem, first-principles drill
(the `bedrock_drill` report above, not run again), ≥3 fundamentally different
approaches (null option allowed), happy/edge/effort/reversibility
evaluation. Its bedrock map flows in as constraint source
— physics/logic axioms = hard constraints, YOUR-CHOICE = soft with
rationale. If a council fires after exploration: council gets frame
approaches as input (no fresh start).

## Phase 2 — Write the spec

When the interview moves to writing the spec, before drafting a new spec or section, and before locking a
recommendation or a named external or internal surface in it: read and follow `skills/spec_authoring/writing.md`
(artifact checklist, REQUIRED on every new spec, items 1–8; taking over from an older spec; verify-before-recommend;
integration-surface grounding, REQUIRED; mediator pass-through audit; the 5 primitives).

## Phase 3 — Contribution path, before lock

`intent_chain` format: `framework/intent-tree.md` (SoT); required on delegation (`framework/invariants.md` Invariant 3).

Before a spec, objective or contract is locked, in a build or in direct conversation, its author writes a
`## Contribution path` section into it:

1. **Use:** who consumes the output, at what cadence, which part must be exact and which may stay coarse. The design
   follows the use, not the method. Code the spec does not build that reads its rules, or their planned first caller,
   is named here and walked on real data before board pass 1, else the spec board FAILs it (owner:
   `skills/_protocols/spec-amendment-discipline.md` §Pre-edit code-source-grounding gate step 4).
2. **Path:** how that output moves the objective of the active `intent.md` as it stands now, and one case where a
   proxy in the design and the real goal diverge.
3. **Degenerate cases,** when the design defines an objective, score or ranking: evaluate it by hand on doing nothing,
   one obvious improvement and a known good reference, with the three results. Doing nothing scoring at least as high
   as the improvement, or the reference scoring below either, sends it back to the design.
4. **Rule set,** when the design sets rules its output must satisfy together (constraints, rigor rules, a freeze): a run
   shows the whole set admits a solution; until a run exists, item 5's output is that run, and no freeze stands before
   it. A reference solution stays as yardstick even when it is no constraint; a freeze against re-debating names the
   next running increment, not the design.
5. **First running output:** the first user-visible output, end to end on real data, and when it is due; deepening the
   spec while it is missing names why.
6. **Effect,** when the design includes a measure whose purpose is to make something smaller or faster (a bound, a
   pruning rule, a cache): its acceptance states the effect as a number tied to that purpose (members removed, bound
   against the achievable value), checked on the smallest case that shows it. A measure that is built and fires but
   misses that number is not done.

Purpose: a design can agree with a sentence of the intent and move none of it; the running output, not another review
round, is the evidence that it does. An agent receiving the spec checks its plan against this section before its first
plan step; a plan that moves no part of the path stops and goes back to the commissioner.

## Brief authoring (separate skill)

Brief-time MCA delegation artifact lives in `agents/brief-architect.md`,
not here. spec_authoring produces the spec; brief-architect produces
the per-task brief that translates spec → MCA-ready instructions.

## Amendments to existing specs

This skill covers **greenfield specs** and **new sections that need
an interview**. It does NOT cover mechanism-shift / class-rename /
contract-retraction amendments to locked specs — those go through
`brief-architect mode=spec_amendment` when the substantial-amendment
threshold fires.

**Amendment discipline** (pre-edit gate, dispatch threshold, dispatch
shape, greenfield-direct rationale): `_protocols/spec-amendment-discipline.md`.
In a spec that marks its rules, a new rule is placed in the same change and
a changed rule's covering tasks are listed and handled (owner:
`skills/_protocols/spec-amendment-discipline.md` §Amend in place).

## Why orchestrator-direct (no fresh-context architect)

Greenfield authoring is run by Buddy (interview + draft), not handed to `brief-architect`: the architect grounds
against an existing artifact, and a greenfield spec has none; the interview needs the user in the loop. Author
anchoring is caught by the independent `spec_board` (two reviewers; a changed rule in an existing spec one:
`skills/spec_board/depth-and-team.md` §2).

## Contract

**INPUT:** user intent, no existing spec file for this scope,
access to `framework/spec-engineering.md` + `docs/specs/Spec header.md`.
Optional: decision map, frame report.

**OUTPUT:** new spec under `docs/specs/`, SPEC-MAP entry,
failure-modes section, implementation-surface estimate.

**DOES NOT:** board review (→ `spec_board`), code, implementation,
brief authoring (→ `agents/brief-architect.md`).

**DONE:** spec file with header + content + failure modes +
implementation surface + contribution path; SPEC-MAP bidirectional; 5
primitives applied.

**FAIL handling:** interview gaps → more rounds. User cannot answer
fundamental intent questions → ESCALATE back to `decision_map` or intent.md
sharpening.

## Boundary

- No update of existing specs → `spec_update`.
- No review, no cross-spec verify → `spec_board`, where none runs `spec_amendment_verification`.

## Anti-patterns

- **NOT** write a spec without solution-space exploration, unless every way is decided. INSTEAD `frame` sub-steps 1-8 in the interview. Because:
  without it the user falls back on the first solution.
- **NOT** leave failure modes for later. INSTEAD a required Phase 2 output. Because: the author knows now what can go
  wrong, and the board fails P3 without it.
- **NOT** treat `intent_chain` as checkbox. INSTEAD derive vision → operational → action.
- **NOT** author several new specs in parallel. INSTEAD one at a time, full interview each. Because: switching makes
  the interviews shallow.
- **NOT** ask "does the spec look complete?". INSTEAD name the uncertainties; ask sharp questions with your own
  recommendation. Because: the author's job is finding the gaps the user did not see.
- **NOT** lock a structural refactor on visible-edge analysis. INSTEAD trace the transitive import graph per
  `_protocols/mca-brief-template-verification.md` §Structural-refactor pre-lock checklist before the brief locks it.
  Because: a missed back-edge binds the implementer to a broken design.
- **NOT** ask a two-option question from a handoff/spec disagreement before code-grounding. INSTEAD ground first; ask
  only what survives. Because: both options may miss reality.
- **NOT** assume mediator pass-through; run the 3-question audit (REFERENCE.md). Because: invisible state stays
  invisible until production.
- **NOT** name an existing framework surface (enum / contract / gate / skill) without grounding it against the live
  SoT and citing `file:line`; a source task's claim about a third surface may be stale.
- **NOT** write a state-bearing mechanism as one bullet per side spread over several specs. INSTEAD one
  `§Mechanism-Lifecycle` matrix in the owning spec, every cell filled (`_protocols/mechanism-model.md`). Because:
  the defects live in the cells nobody wrote.

Lessons-table: REFERENCE.md.
