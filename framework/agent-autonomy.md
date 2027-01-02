# Agent Autonomy

Tier-1 refinement of invariants 2-4 (`framework/invariants.md`).

SoT for the question: "who writes which artifact, with which gate,
through which routing".

These Forge delegation and review gates apply to software development.
For `on-demand`, project-local working rules govern delegation and review;
see `framework/workflow-selection.md`. Explicitly requested
Forge methods retain their scoped requirements and all authorization bounds.

---

## The three autonomy sub-questions (orthogonal)

Autonomy decisions split into three independent sub-questions.
Every write act must answer all three:

1. **Permission** — may this agent write this path at all?
   Approved scope in shared Invariant 2 and role ownership in Invariant 4;
   effective platform permissions are a separate technical boundary.
2. **Gate** — does this act require pre-write review or peer consultation?
   Artifact-type specific, encoded in the table below.
3. **Routing** — who executes the act concretely?
   Encoded in `agents/buddy/delegation.md` (routing lookup),
   downstream of permission + gate.

The sub-questions are logically orthogonal, but two seam cases exist
(see gate polymorphism below).

---

## Consultation cascade

Three documents form one cascade:

**`framework/invariants.md` Invariants 2-4** (Tier-0 anchor)
-> **framework/agent-autonomy.md** (specific, this file)
-> **local workflow runbook** (further refinement when workflow mechanics require it)

**Rule 1 — earlier layer beats later layer:** if shared Invariant 4 is explicit
(e.g. "docs/ = Buddy zone"), later layers refine it — not override it.

**Rule 2 — later layer may refine, not invent:** specific layers may
concretize generic layers (e.g. "docs/specs/*.md requires spec_board"),
but not contradict them. The invariant-parity test detects adapter drift;
semantic contradictions need review and behavioral checks. `plan_engine
--validate` validates its structured inputs, not arbitrary prose semantics.

**Rule 3 — resolve uncertainty:** inspect the relevant facts before routing.
If DIRECT eligibility remains unknown, use the appropriate standard path
or ask the missing consequential decision. A redundant review is not always
cheaper; safety floors are never bypassed. Authorization is governed by
`framework/process-map.md`, not repeated at each routine phase transition.

---

## Gate polymorphism

Pre-write gates appear in two structurally different forms:

- **Review-skill gate**: `spec_board` (incl. mode=ux), `code_review_board`,
  `impl_plan_review`.
  Gate is satisfied by running the skill.
- **Peer-consultation gate**: `council`, `solution-expert`.
  Gate is satisfied by consultation, and in merger-cases
  gate and routing are the same mechanism.

In the table below, gate is encoded as `<gate-type>:<target>`, e.g.
`review:spec_board`, `peer:council`, `none`.

### Gate composition (multiple gates in one cell)

If multiple gates are listed (`+`), execution is **sequential in notation order**:

1. Left entry first (notation order is normative).
2. If no veto, run the next gate.
3. If peer and review conflict: peer wins (highest consultation authority).
4. If a cell shows reversed order (`review:X + peer:Y`), table is wrong —
   fix the table, not agent behavior.

Conditional gates are encoded inline in parentheses and apply only when true.

### Merger cases — why not duplicated in routing

For merger cases (`peer:...`), routing is implicit:

- `peer:council` -> council is both gate and routing target.
- `peer:solution-expert` -> same.
- `review:*` agents are also merger-style at review level:
  review output is gate result.

Therefore the delegation-routing table in `operational.md` is **not a full
agent list**. It lists **pure routing decisions**.
Merger cases are represented in the gate column of this file.

---

## Table — artifact type, autonomy, conflict resolution

By artifact category, not by individual file pattern. The category
column drives permission and review; specific path patterns are listed
for reference only.

| Category | Who edits | Who must review | On conflict |
|---|---|---|---|
| **Orchestrator-text** (`agents/`, `framework/`, `skills/`, `workflows/`, `references/`, `context/`, `docs/`; in any project, text an agent follows) | Buddy directly | text an agent follows: §Review of instruction text; other text: spec_board on substantive changes; none on wording/typo or for a context note | run `plan_engine --validate`; on disagreement, escalate to user |
| **Consumer code** (`src/`, `scripts/` consumer-side, `tests/`) | main-code-agent (NOT Buddy, except the quick path of Invariant 4) | code_review_board post-write; on DIRECT, the check its path names | MCA iterates; spec change ⇒ escalate to Buddy |
| **Spec** (`docs/specs/*.md`) | Buddy in Specify, or at a decision | spec_board before the build (which check: `skills/spec_board/depth-and-team.md` §2); a decision taken is written at once, reviewed at its next review | convergence_loop (again only after a heavy finding, stop at 9) → user escalation |
| **ADR** (`docs/decisions/` or the project's ADR path) | Buddy | critic or council on architecture decisions (`skills/council/SKILL.md` §1.0); none on small docs | council decision binds |
| **Config / hooks** (`pyproject.toml`, `package.json`, `orchestrators/**/hooks/`, `scripts/hooks/`) | Buddy or main-code-agent depending on scope | code_review_board on semantic change | revert; reopen with explicit user gate |
| **Generated / AUTO blocks** (`framework/skill-map.md` AUTO, `framework/agent-skill-map.md`, `*/navigation.md` AUTO) | regenerator scripts only | `consistency_check` + `--check` modes of the generators | rerun the generator; manual edits revert on next run |

### Substantive and wording changes

A wording/typo fix:
- preserves what an actor does, when it acts and what evidence it needs
- no change to normative prose tokens (MUST, MUST NOT, never, only, …)
- no add/remove negations or quantifiers
- no new/removed bullet
- no new/removed subsection/header level
- no semantic interface change (field names, types, paths, agents, workflows)

If any criterion is violated, it is **substantive** → trigger the
review for the artefact category.

### Review of instruction text

Instruction text is standing text that later sessions load and an agent follows, in any project: a skill, a role or
agent file, a rules file such as `CLAUDE.md` or `AGENTS.md`, a protocol, a template, a workflow's step text. A spec has
its own row; a task file, a brief for one dispatch, the session handoff and a context note are work records.

1. **Review, always.** A substantive change is reviewed by someone who did not write it before the work is reported
   done. Purpose: the author's own readings pass on a text that contradicts a unit the reader never saw.
   - **Solve and DIRECT:** one fresh `code-verification` seat on the most capable tier (`framework/models.md`, row
     Final review). On DIRECT that is path reviewed, Buddy writes the text, and one seat takes all such edits of the
     turn. In Solve the seat also reads a wording-only change, because `validate` completes only on an adopted review.
     Where no agent can be started, the report says the change has no independent check.
   - **Build and Fix:** the level's roster and re-verify table (`skills/code_review_board/SKILL.md` §1, §4); the review
     brief carries the questions of item 2.
   - **Mixed changes:** code or a spec in the same change also gets its own row's review (§Path precedence).
2. **The reviewer's questions,** answered by its own search: (a) other statements of the same rule, (b) every actor
   and upkeep path the rule reaches, (c) cases outside the author's scenario, (d) obligations the old text carried,
   (e) with readings, whether their load set is what the actor has at that moment, (f) for a new `SKILL.md` or a change
   to its boundary or anti-patterns, the matrix of `skills/_protocols/skill-guardrails.md`,
   (g) where the change departs from what the user approved, in their words as the dispatch or the work's record quotes
   them: a departure they do not cover is a finding, also one the author names; no such words found: say so. A gap the change did not
   cause is noted, not graded. In Solve and on DIRECT the dispatch also gives the user's approving words and the author's list of affected statements
   and actors, each by path and section, and the seat returns each one that list lacks; the author mends them.
3. **After the seat** (Solve and DIRECT): the author fixes what is above `low`. After a HIGH or CRITICAL finding one
   `code-verification` seat looks at the changed rule again, with every place it stands. Nothing heavy: done. The same rule fails
   again after its repair: write it anew from its purpose instead of repairing it. At the limit each finding is
   ruled per `skills/convergence_loop/at-the-cap.md` (`framework/workflow-engine-cookbook.md` §Iteration cap and review rounds).
4. **One reading last.** Where the change is meant to stop an observed behaviour, one reading runs on the final text, after the
   review's fixes; for a loaded rule that live work did not follow, isolated real sessions in its place
   (`skills/_protocols/instruction-form.md` §Reproduce before rewriting). A reading that forces a change is
   repeated once for the case it failed. Readings never replace the review.

### Path precedence

When a path matches more than one category, the most specific category
wins for permission and routing; review obligations are unioned.
Example: `src/auth/session.py` is consumer code AND security-relevant —
MCA writes, code_review_board + security both review.

### Delegation artifact

CLAUDE.md requires: no agent call without a delegation artifact.

| Path | Artifact | Minimum content |
|---|---|---|
| Direct | plan block in turn output or state file | scope + goal + agent (1 sentence each) |
| Standard | gate file in `docs/solve/` or `docs/tasks/` | scope + goal + agent + ACs + constraints |
| Full | state file with plan + review output | full frame + plan-review block |

### "Autonomy" — two distinct meanings

- **In this file:** permission / who-reviews / conflict resolution.
- **In workflow runbooks:** phase mode (Discuss / Bounded / Agent-autonomous / Mechanical).

These are orthogonal concepts; avoid cross-document confusion.

---

## Enforcement via `plan_engine --validate`

Autonomy-specific checks:
1. mirror-check (all sections referencing this file in CLAUDE/AGENTS)
2. existence-check (this file + expected header + main table)
3. reference integrity (links in CLAUDE/AGENTS/operational/delegation/solve workflow)

---

## Consumers of this file

Referenced by:
- `framework/invariants.md` §Code delegation
- `agents/buddy/operational.md` self-execution + delegation routing
- `workflows/runbooks/solve/WORKFLOW.md` phase autonomy
- `workflows/runbooks/docs-rewrite/WORKFLOW.md`
- `workflows/runbooks/fix/WORKFLOW.md` execute skills
- `framework/process-map.md`
- `framework/getting-started.md`

Consciously not listed: build/review/research/context_housekeeping runbooks,
which use phase-mode autonomy and rely on Tier-0 reference path.

---

## Short version (cold start)

If you need a fast autonomy answer:
1. find artifact type in table
2. check permission
3. check gate (`review:X`, `peer:Y`, `none`)
4. check routing target
5. apply cascade (CLAUDE permission, this file gate+routing)
6. unknown type -> analogy rule; no analogy -> defensive default
7. before a wording exemption, check that the actor's actions, timing and required evidence stay the same
   (§Substantive and wording changes). If unsure, apply the artifact gate.
