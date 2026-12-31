# Spec board — depth mode and team composition

Step-loaded unit of `skills/spec_board/SKILL.md`. Read it when deciding scope and depth mode (including the pre-gates
and the foundation flag) and assembling the team, before dispatching the board and before each later pass's team.
Section numbers are skill-wide: §0, §3, §5 and §7–§10 in `SKILL.md`, §1–§2 in `depth-and-team.md`, §4–§4b in
`checklist-and-dispatch.md`, §3a and §6–§6a in `post-pass.md`.

## 1. Depth mode

### 1.0 Depth and pre-gates (MANDATORY)

Default = standard. **Deep** only on one of these floors:
- **security** (auth / consent / crypto);
- **public contract, schema or data migration**;
- **full-path** (`dev_path: full`).

The number of findings never raises the depth: what a heavy finding brings is `post-pass.md` §3a.
Skipping the board is decided before it is invoked, by the contract-surface question of
`agents/buddy/multi-perspective.md` (board-skip discipline).

**Pre-gate FAIL (new L1+ specs only) — two required sections:** new
L1+ spec submitted without either section → **FAIL before §1.0 runs:

1. **§Module-Decomposition missing** → FAIL. Author adds per
   `framework/spec-engineering-l1-sections.md` §Convention: §Module-Decomposition.
2. **§Test-Strategy missing** → FAIL. Author adds bug-class catalog
   per §Convention: §Test-Strategy.

**Pre-gate FAIL (any spec above L0, new or amended) — §Mechanism-Lifecycle:** the
diff introduces or changes a state carrier (two or more states, two or
more operations; any derived state; any "X changes only via Y" / "never
X" invariant; a hold / settlement / undo flow) and the owning spec has no
`§Mechanism-Lifecycle` section for it, or the section has an empty cell →
**FAIL before §1.0 runs.** Author adds / completes it per
`skills/_protocols/mechanism-model.md`. This gate applies to legacy specs
too once the amendment touches the mechanism (the no-retrofit boundary
ends at the touch).

**Pre-gate FAIL (any spec above L0, new or amended) — caller walk:**
the diff adds or changes a rule that code this change does not edit
reads (grep the changed symbols outside the change), or that a named
planned first caller will read, and the change spec records no caller
walk: each caller walked on real data once for each input class the
rule touches, a planned one by its smallest running call → **FAIL
before §1.0 runs.** Author walks and records it per
`skills/_protocols/spec-amendment-discipline.md` §Pre-edit
code-source-grounding gate step 4. Purpose: without the walk each pass
closes one caller edge and the fix adds the next.

**Pre-gate FAIL (spec over 1000 lines, amended) — general rule, every
pass:** a behaviour passage changed since the last pass has no
general-rule entry → **FAIL before §1.0 runs.**
Author records it per
`skills/_protocols/spec-amendment-discipline-general-rule.md`. Purpose:
a review of the amended text does not search the rest of the spec.

**Board review of §Test-Strategy** (when present): every AC ≥1
bug_class row (no orphan); no duplicate bug_class (semantic dedup);
each bug_class is a noun phrase (not test-case name). Vague /
duplicate / orphan = findings (severity per impact).

Legacy specs **silent-skip** both — touch-it-fix-it via
`_protocols/spec-amendment-discipline-reconcile.md` categories (d) and (e).

## 2. Team composition

- **Standard:** `board-adversary` + `board-implementer`; Buddy
  consolidates (no chief). `board-architect-roots` joins only on §2a.
- **Deep pass 1:** all 7 (+ Adv-2, Adv-3 Sonnet, Consumer Sonnet)
  + **architect-roots** (ALWAYS in pass 1).
- **Deep pass 2+:** 4 (Adv + Adv2 + Impl + Impact).
- **Deep final:** 2 (Adv + Impl).

Specialists by content: schema/API → `code-api-contract`;
readability → `board-consumer`; first principles → `board-adversary-2`.

### 2a. Architect-roots trigger

Include `board-architect-roots` on Deep pass 1, and in standard only when
the spec links an architecture spine the change
writes or amends (`skills/_protocols/architecture-spine.md`).

### 2b. Implementer trigger (producer check)

Include `board-implementer` — in any mode, including a lean
verification-only pass — on the pass that **adds or changes** a cell
whose producer is `unbuilt: Task N` or whose placement is `task-N` /
`beyond-MVP`, or that specifies a flow (settlement, undo, retry,
supplement, completion) whose caller does not exist in `src/` at HEAD.
A pass that leaves those cells untouched does not add the seat. Its
mandate: for each such operation, grep the producer site and confirm
the placement (planned caller task with `blocked_by` and an explicit
refusal now, or built now when no caller task is planned) or raise a
finding; a producer "specified in another task" is not a producer
(`_protocols/mechanism-model.md` §Scope and placement). The one lens
that asks "who produces this field" has caught the no-producer
CRITICALs where it ran and was absent where the flows were built on
speculation.

### 2c. After a mechanism redesign

When a pass or the Simplify-before-patch gate replaces the mechanism
(new derived state, new sole exit, new state vocabulary), the next pass
is a cold seat over the **whole updated matrix** — `board-adversary` +
`board-implementer` (or `spec-verification`) with the mandate "attack
every cell", no chief — never an orchestrator-only verification of the
fix.

**User-review prompt (foundation specs):** "What would none of
these agents see?" → `## User-Review` in consolidated. Required, no gate.
