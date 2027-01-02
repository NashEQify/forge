# Spec authoring — write the spec

Step-loaded unit of `skills/spec_authoring/SKILL.md`. Read it when the interview moves to writing the spec, before
drafting a new spec or section, and before locking a recommendation or a named external or internal surface in it.

## Phase 2 — Write the spec

The agent writes. The user decides what they would notice later; the technical way is the agent's.

### Artifact checklist (REQUIRED on every new spec)

1. **Header,** in the form the project's other specs have: `intent_chain` + metadata table (layer, status,
   `spec_version`, consumers) + "What this spec describes" (3-6 sentences).
2. **SPEC-MAP:** entry in `docs/specs/SPEC-MAP.md` (role / purpose
   — key components). Update consumer columns of all consumed specs
   (bidirectional).
3. **Failure modes:** section in the spec (per spec-engineering.md
   primitive 3). Missing → P3 FAIL on board review.
4. **Implementation surface:** bullet list of files this spec is
   expected to touch (3-7 paths). Estimate at author-time; refined
   by brief-architect at delegation-time. Not binding; makes the
   spec↔code surface explicit.

   **For NEW L1+ specs:** paired with `§Module-Decomposition` section
   (per `framework/spec-engineering-l1-sections.md`). Phase 1 interview elicits
   per-module: single responsibility, interface hide, sibling relations.

5. **§Test-Strategy (NEW L1+ specs):** bug-class catalog per
   `framework/spec-engineering-l1-sections.md` §Convention: §Test-Strategy.
   Levels in scope + real-vs-mocked policy + table of
   `bug_class | AC ref | levels | implementation`. One row per
   defect class that earns a test (`skills/testing/SKILL.md` §How many tests); no duplicates. Phase 1 interview elicits the catalog.

6. **Stored-data shape change:** when the spec changes a persisted
   payload / event / record shape, record the migration-needed check
   (`skills/deprecation_and_migration/SKILL.md` §Migration-needed check):
   decode path named, and version bump, upcast or empty-store
   precondition with its ending trigger.

7. **§Mechanism-Lifecycle (state carrier present):** when the spec
   introduces a thing with two or more states and two or more operations
   that change it — a derived state, a hold / settlement / undo flow, an
   "X changes only via Y" invariant — write the section per
   `skills/_protocols/mechanism-model.md` **before** the board: states
   per carrier, every operation with its grepped producer and its
   consumer, the states × operations matrix with every cell filled and
   placed (`now` / `task-N` / `beyond-MVP` — the vision decides what is
   modelled, the plan when it is built), invariants with enforcement
   locus. Rule: protocol §Scope and placement. Walk each
   state: what can happen to it, who does that, what must hold
   afterwards? One table instead of one rule per scenario. To the user goes only an answer they would notice.
8. **Rule IDs (implementation spec, no `Category: reference`):** one
   marker per normative rule (a MUST, a required behaviour, a limit, an
   invariant): `<!-- rule: <ID>; class: <c> -->`, or `applies-to: <c>`
   for a rule every component of a class must meet; once a spec has an
   `applies-to` rule, every rule carries `class` or `applies-to`
   (`class: none` for a rule outside any class). IDs are
   unique in the spec and never reused. Each rule is placed when the
   spec's tasks are created (a task's `covers`), or marked `gap:` /
   `deferred:` with its reason.
   Owner: `framework/spec-engineering-rule-placement.md`.

**Without 1-2 spec is not findable. Without 3 not reviewable. Without
4 brief author re-derives surface. Without 5 test contract is implicit
— post-build coverage gaps then spawn bundle-tasks. Without 7 the
mechanism is reviewed one route at a time, across many passes. Without 8
a rule has no owner, and a spec change cannot name the tasks it makes
stale.**

### Taking over from an older spec (REQUIRED where the new spec covers what an older one holds)

Done last, before the board; the board gets the older spec with the new one. Go through the older spec section by section:

- **Covered by the new spec:** replace the text with a pointer under its old heading: `> MOVED to <new-spec>.md §A.B`.
  Purpose: one place holds the rule, and old references still arrive.
- **Not covered:** the section stays in the older spec, in force, until one of three holds it: an open task that
  already builds it; a new task (`task_creation`); or a deliberate end with its reason, and the section is cut. An end
  that drops something the user would notice is theirs to decide. With a task the section goes only when that task is
  done. Never cut it silently. Purpose: what the new spec forgot would otherwise vanish with the old one.

Record each section, its way and its task or reason under `## Taken over from older specs` in the build record (no
build: in the new spec's §Changelog). Nothing but pointers left: move the older spec to the project's archive or
delete it, as the project's rules say, and update SPEC-MAP and every reference. One section still in force: it stays
active. More than 30 uncovered sections: stop, the undertaking is too large for one spec; cut it into parts.

### Verify-before-recommend

When spec recommends a library / API / tool / pattern: invoke
`get_api_docs` (or first-party verification) BEFORE locking. A spec
that recommends X claims X exists, is current, does what spec says.
Verify; do not carry from training memory. SoT principle:
`agents/buddy/operational.md` §Source-Grounding.

### Integration-surface grounding (REQUIRED)

`Verify-before-recommend` covers *external* surfaces; this covers the
framework's *own*. When the spec names an existing internal surface it
plugs into — an enum value, a contract field, a gate / close sub-step, a
skill / agent name, a config key — **ground each against the live SoT
before board**: open the authoritative file, confirm the surface exists
*as named*, and cite `file:line` in the spec next to the claim. A spec
that says "feeds the N-value `target:` enum" or "consumes sub-step (b)"
asserts that enum / sub-step exists as named — verify it.

**Existence ≠ behavior.** Confirming the surface exists *as named*
grounds only that it is *declared*. A **behavioral** premise about it —
that it is *written / read / populated / reserved / live / never-called*
— is NOT grounded by the declaration; ground it at the **write/read
path** (the mutation / query site) and cite *that* `file:line`. The verb
is the trigger: if you write "is reserved / populated / never called /
live", you owe the write/read site, not the declaration.

Do NOT carry it
from a source task's framing or from training memory: a source task's
claim about a *third* surface is the least-trustworthy source (it may
itself be stale, and the drift then propagates verbatim into the new
spec). Ungrounded → `[integration-pending]` marker; resolve before board
(the chief raises a finding if the marker is present). SoT principle:
`agents/buddy/operational.md` §Source-Grounding.

### Mediator pass-through audit

When spec captures state downstream of a proxy / aggregator / broker /
wrapper SDK: run the 3-question audit BEFORE locking — forward-what,
compute-vs-pass, timing. Document answers in the §-section.
Unverified → `[mediator-audit-pending]` marker; resolve before board
review. Final adoption refuses while the marker is operative
(`spec_success`, evidence-pointer protocol §9.5); drafts stay writable.
Detail: REFERENCE.md.

### Apply the 5 primitives (from spec-engineering.md)

P1 self-contained problem statements (no hidden assumptions).
P2 ACs testable, ≤3 sentences each. P3 constraint architecture (MUST
/ MUST NOT / PREFER / ESCALATE). P4 decomposition (subtasks <2h,
independently verifiable). P5 evaluation design (measurable, not
"looks OK").
