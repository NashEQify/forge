# Spec board — depth mode and team composition

Step-loaded unit of `skills/spec_board/SKILL.md`. Read it when deciding scope and depth mode (including the pre-gates
and the foundation flag) and assembling the team, before dispatching the board and before each later pass's team.
Section numbers are skill-wide: §0, §3, §5 and §7–§10 in `SKILL.md`, §1–§2 in `depth-and-team.md`, §4–§4b in
`checklist-and-dispatch.md`, §3a and §6–§6a in `post-pass.md`.

## 1. Depth mode

### 1.0 Depth and pre-gates (MANDATORY)

Default = standard; §2 names its team. **Deep** only on one of these floors:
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

**Which check a spec or a spec change gets.** The first line that fits decides, whoever wrote the text and however
small the edit:

1. A rewording that changes no meaning: no reviewer, with the written reason of `agents/buddy/multi-perspective.md`
   §Board-skip discipline.
2. A floor of §1.0 is touched: **Deep**. In an existing spec `board-impact` also takes question 1 of
   §2d; its dispatch names it.
3. A new spec, or a new section for something that did not exist, with its own flow and its own states:
   **standard with two reviewers**, `board-adversary` + `board-implementer`. In an existing spec the adversary also takes
   question 1 of §2d.
4. Every other change to an existing spec, a new, changed or dropped rule included: **standard with one reviewer**,
   `board-adversary`, §2d.

Purpose: a second reviewer earns its place at a flow with several states; one changed rule needs one fresh look.
Standard has no chief, Buddy consolidates. Before the build no separate `spec_amendment_verification` runs on any line.
A spec changed again after its verdict and before building begins reopens the board step and gets its line anew.
Mending the review's own findings before the PASS is adopted is no such change, unless the fix itself meets line 2 or 3.
With one reviewer `post-pass.md` §3a alone says whether someone looks again; otherwise §2b, §2c and the Deep passes
hold as well.
Where no board runs, another check holds: a spec changed after building
began, in a fix, or synced to the code gets `skills/spec_amendment_verification/SKILL.md`. A change that meets
`framework/direct-eligibility.md` and runs on DIRECT gets the check its path names, also when it changes a spec rule; a
changed rule that fails eligibility goes to the Build and gets its reviewer.

- **Deep pass 1:** all 7 (+ Adv-2, Adv-3 Sonnet, Consumer Sonnet)
  + **architect-roots** (ALWAYS in pass 1).
- **Deep pass 2+:** 4 (Adv + Adv2 + Impl + Impact).
- **Deep final:** 2 (Adv + Impl).

Specialists by content, never with one reviewer: schema/API → `code-api-contract`;
readability → `board-consumer`; first principles → `board-adversary-2`.

**User-review prompt (foundation specs):** "What would none of
these agents see?" → `## User-Review` in consolidated. Required, no gate.

### 2a. Architect-roots trigger

Include `board-architect-roots` on Deep pass 1, and with two reviewers when
the spec links an architecture spine the change
writes or amends (`skills/_protocols/architecture-spine.md`).

### 2b. Implementer trigger (producer check)

With one reviewer (§2 line 4) no seat joins: that seat takes the mandate
below itself. Otherwise include `board-implementer` — in any mode,
including a lean verification-only pass — on the pass that **adds or changes** a cell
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
is a cold look over the **whole updated matrix** — `board-adversary` +
`board-implementer` (or `spec-verification`) with the mandate "attack
every cell", no chief — never an orchestrator-only verification of the
fix. With one reviewer it is that one `board-adversary` seat, and it comes
only after a heavy finding (`post-pass.md` §3a).

### 2d. One reviewer: what the seat gets

The seat reviews the changed rules and what hangs on them, not the rest of the spec. Its dispatch names the changed
places, the author's edit-list where one exists, and these questions, answered in `## Checked scope`:

1. **Other specs:** does the change still agree with them? By the scope rule and the rows that apply of
   `skills/spec_amendment_verification/SKILL.md` §1 and §3. A break is a finding with a severity, mended like every other;
   that skill's result block and its escalation to the user do not apply. Stale tasks are listed after the findings;
   Buddy handles them by its §4.
2. **Producers:** who writes each field and calls each flow the change names (§2b)?
3. **Architecture spine,** when the change writes or amends a linked one: the substance check of
   `skills/_protocols/architecture-spine.md` §Checks.
4. **Look and experience contract,** when the change has one (`skills/ux_authoring/SKILL.md`): the dispatch names both
   files. Does every surface, state and wording the change touches agree with the spec, and is an empty, loading or
   error state missing?

No other agent checks the change before the build: no specialist or UX seat, no `plan-adversary` for the dispatch.
The author's pre-gates of §1.0 stay; they are no reviewers. After the findings: `post-pass.md` §3a.
