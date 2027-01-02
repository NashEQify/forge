# Protocol: Spec-Amendment Discipline

Authoring discipline for **amendments to already-locked specs**:
when to dispatch to `brief-architect mode=spec_amendment`, when to
stay Buddy-direct, and the pre-edit gate that applies in both cases.

**Consumed by:** `skills/spec_authoring/SKILL.md` §Amendments to
existing specs (pointer). The build workflow's interview step
(`workflows/runbooks/build/workflow.yaml`, §Retiring a capability). `agents/brief-architect.md` §Modes
(`mode=spec_amendment`) — dispatch contract; see §Your Process +
§Required Output. `docs/specs/306-brief-architect.md §14.2`
(threshold authority).

---

An amendment that changes an objective, score, ranking or rule set runs `skills/spec_authoring/SKILL.md` §Phase 3
items 2–4 for the changed part before it is locked; one that adds or changes a rule code outside the change reads runs
items 1–5, with the caller walk of §Pre-edit code-source-grounding gate step 4.

## Amend in place

Any change to a durable spec edits the clauses where they stand: no appended amendment section, overriding annex or
parallel draft. A rewritten block keeps or explicitly removes each scenario or criterion of the block it replaces.
`spec_version` moves MAJOR when a goal or decision is changed or removed, MINOR for a new decision or section or a
decision widened without changing what it decided, PATCH for a clarification; an integer or two-part version bumps the
part it has. The spec keeps one changelog line per version; the change list (ADDED, MODIFIED, REMOVED, RENAMED, every
other place updated) goes into the commit message or the review return, never into the spec. Source: spec-kit (MIT
License, © GitHub, Inc.); OpenSpec (MIT License, © 2025 Fission AI Inc.); Forge's register of adopted methods.

In a spec that marks its rules (`<!-- rule: <ID>; … -->`), a new rule gets a new ID and its place in the same change
(a task's `covers`, or `gap:` / `deferred:` with its reason); a changed rule keeps its ID; a dropped one keeps its
marker with `dropped:` and the reason; no ID is reused. A rule the change replaces is marked `dropped` in this change,
also while its code still runs (§IDs of the owner). A Buddy-direct amendment that adds or changes a rule (text or
marker, dropping included) lists the stale tasks, archive included, with their `feature:`, and the tests naming a
changed or dropped rule (`spec_coverage.py --rev <before>..`), as the owner defines them; each hit on a dropped rule
gets its fate, and a fate not carried out goes on its task; it adjusts an open stale task (acceptance changes go
to the user) and reopens a done one or files a new task, never rewriting it; an open task it adjusts or whose
`covers` takes a new rule gets the size rule again in that change (owner:
`framework/spec-engineering-rule-placement.md` §Placement at a spec change).

## Pre-edit code-source-grounding gate (applies to all amendment paths)

Before authoring an amendment to an existing §-section that describes
runtime behavior, component placement, or any code-observable state,
ground against the actual code state:

1. **Grep the codebase** for the symbols / components referenced in
   the §-section being amended:
   - **(1a) Identifier extraction:** every backticked symbol in the
     §-section + every CapitalizedWord that names a class /
     component / module / file. Lowercase prose words ("the sidebar",
     "the cache") are not identifiers.
   - **(1b) Repo-shape grep roots:** see `docs/STRUCTURE.md §Code zones`
     for the active repo. Common roots: `src/`, `frontend/src/`,
     `agents/`, `skills/`, `scripts/`. Multi-language repos: include
     all source roots. Skip generated dirs (`dist/`, `node_modules/`,
     `.venv/`).
   - **(1c) Zero-hit handling:** zero hits = symbol no longer exists
     in code OR was renamed OR was never built. **Investigate before
     amending** — do not silently accept the §-section text as
     authoritative when the code anchor is gone.
   - **(1d) Cost ceiling:** ground the 2-3 symbols load-bearing for
     the runtime behavior the §-section describes; not every
     mentioned identifier. If the §-section describes one class doing
     three things, grep the class.
2. **Read the matching code paths** to determine actual current state.
3. **Compare** current code state vs the §-section text being amended.
4. **Caller walk,** when the change adds or changes a rule that code this change does not edit reads (a query, a
   result, an event, a state): grep the rule's symbols outside the change for the callers; with none yet, name the
   planned first caller. Walk the rule through each caller on real data, once for each input class the rule touches,
   and write per caller what it sends, what it gets back and whether the rule's cases hold; for a planned caller, its
   smallest running call. Record the walk in the change spec
   (`framework/spec-engineering-implementation-specs.md` §Convention: spec carriers) and name the callers under
   `## Contribution path` Use (`skills/spec_authoring/SKILL.md` §Phase 3) before board pass 1; without it the spec
   board FAILs before depth is chosen (`skills/spec_board/depth-and-team.md` §1.0). Purpose: a contract checked only
   against its own section is designed by the review passes, one edge per pass.
5. **General rule,** when the spec has over 1000 lines and the amendment adds or changes a passage stating what the
   system does in a case (every amendment: before board pass 1, between passes, after adoption, during the build):
   read and follow `skills/_protocols/spec-amendment-discipline-general-rule.md` before it goes on.

### Bounded amendment sweep, same-commit reconciliation, divergence categories

After the comparison (step 3), before deciding what the amendment commit reconciles, and for a rename, mechanism or
contract change, an amendment that changes what a clause requires, or another amendment with coordinated live impact
(author, integrator, verifier): read and follow
`skills/_protocols/spec-amendment-discipline-reconcile.md` (the bounded amendment sweep per role; the independent
references of a changed clause; the same-commit reconciliation rule; what counts as divergence, categories (a)–(g),
and the strand-scope stop rule).

### Applies to both paths

Buddy runs the gate before drafting a sub-threshold amendment; a dispatched architect (`mode=spec_amendment`) grounds
against code before drafting and returns any spec-drift-fix strands with its prose.

### Trigger conditions (mechanical apply-test)

**Apply when ANY clause in the §-section names a symbol that exists
or should exist in code** — class / file / function / endpoint /
column / env-var / YAML key / migration / CLI flag / config key.
Identifier-mentioned → gate fires, even when other clauses in the
same paragraph are pure intent.

Skip the gate (step 5 keeps its own condition) when the §-section is **identifier-free**:

- Pure design intent (no symbol references)
- Non-implementation prose (rationale, history, glossary)
- Future-direction prose without anchored symbols
- A new section for a feature that does not exist in code yet
  (handled by `spec_authoring` Phase 1 interview; zero-hit grep is
  expected, do not treat as drift)

**AC-in-locked-section-but-not-yet-built clause:** if the §-section
is locked but the AC under amendment is for unbuilt behavior, the
gate applies to the symbols it names; zero-hit grep is expected.

### Why

Without re-reading the code the author leans on the spec text even where it drifted; handoff and spec can both be stale,
and **code is the tiebreaker**. Grounding first also finds drift in adjacent sections and pulls its cleanup into the
same commit. The check of §Dispatch shape covers cross-spec coherence after integration; the
§-prose ↔ code-symbol gate itself is human-only (`consistency_check` covers path drift, not §-prose drift).

### Section cross-references (commit-time WARN)

When an amendment renames, renumbers or removes a section or adds a citation of another Markdown file's section, and
when the pre-commit SOURCE-VERIFICATION check warns about one: read and follow
`skills/_protocols/spec-amendment-discipline-section-citations.md` (same-commit citation updates; supported forms and
how they resolve; what is reported; what is not checked).

## Retiring a capability

When the owner retires a capability (a feature, a history, a stored-data path), the amendment that records it removes
from the spec what served only that capability and, in a spec that marks its rules, marks them `dropped` and gives
each test naming them its fate
(`framework/spec-engineering-rule-placement.md` §Placement at a spec change); the build's brief deletes the matching
code, the tests marked `delete` and every other test whose only subject it is, also one without a rule ID
(`agents/buddy/delegation.md` §Weight by what can break; Invariant 5).

## Architect-dispatch threshold (spec 306 §14.2 — Variante B)

Dispatch `brief-architect mode=spec_amendment` when **any** of:

- Cross-reference cascade ≥3 in one spec (e.g. a class rename
  touches ≥3 active-text occurrences).
- Cross-spec coupling — ≥2 specs need coordinated amendment.
- Class-rename / mechanism-shift / contract-retraction (semantic
  change, not just wording).
- Buddy-heuristic: "interactively more than 1 edit-round with
  cross-ref-sights anticipated".

Sub-threshold amendments (1-line correction, typo, §Changelog-only
append, single-sentence rewording without cross-ref impact) stay
Buddy-direct — no architect dispatch. So does a block rewritten to a
decision already taken, a mechanism or contract change included, when
it decides nothing beyond that decision; the bounded sweep applies.

## Dispatch shape

Buddy dispatches via the `Agent` tool:

- `subagent_type: brief-architect`
- prompt sets `mode: spec_amendment`
- prompt provides: the drill's goal first, or why there is none; target spec file(s) + change-trigger description
  (mechanism shift / class rename / contract retraction) + affected
  ACs/sections + cross-spec references that need coordination +
  `intent_chain`. Architect explores freely from there — no
  whitelist on what it reads.

The architect returns amendment prose + cross-ref edit-list +
`spec_version` bump suggestion + §Changelog entry, **inline** (no
Write target — orchestrator writes per spec 306 §14.4). Buddy integrates
the prose and version/changelog changes; in a spec that marks its rules he
runs `spec_coverage.py --rev <before>..`, completes the fates and writes
each one not carried out on its task.

**Check, whoever wrote the amendment:** on DIRECT the seat of path reviewed, always for a changed rule; before a build the spec board, mostly one reviewer who also compares the other
specs (owner: `skills/spec_board/depth-and-team.md` §2); where no board runs (after building began, in a fix),
`skills/spec_amendment_verification/SKILL.md`.

Author, integrator and verifier perform their applicable responsibilities
under `spec-amendment-discipline-reconcile.md` §Bounded amendment sweep, carrying its context in the existing
edit-list and application observations. Buddy-direct amendments use the
same discipline where relevant.

## What stays in `spec_authoring` skill

Phases 1–3 for greenfield specs and new sections (their source is the user, not the corpus: spec 306 §14.1); the 5-primitives discipline, artifact checklist, verify-before-
recommend and the mediator pass-through audit; sub-threshold amendments (§Architect-dispatch threshold), Buddy-direct
with the pre-edit gate.

## What dispatches out of `spec_authoring` skill

Mechanism-shift, class-rename and contract-retraction amendments → `brief-architect mode=spec_amendment`; a
code-as-evidence catch-up → `retroactive_spec_update/SKILL.md` (it dispatches `mode=retro_spec_update`, spec 306
§14.5); an MCA brief from a locked spec → `brief-architect` default `mode=brief`.
