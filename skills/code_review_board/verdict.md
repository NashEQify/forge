# Code review board — verdict and re-review

Step-loaded unit of `skills/code_review_board/SKILL.md`. Read it when reviewer returns are in and a verdict is
consolidated or decided, and before dispatching a multi-reviewer re-review. Section numbers are skill-wide: §1 and §6–§10 in `SKILL.md` (§1.0a in `live-path.md`), §2–§3 in `brief-and-team.md`, §4–§4a in
`checklist-and-dispatch.md`, §5–§5a in `verdict.md`, §11 in `review-package.md`.

## 5. Verdict

**Reality first, then disposition.** At L2 the chief first uses recall-biased KEEP / REFUTED triage
(`agents/code-chief.md` §CHIEF-1 step 3), using only existing reviewer evidence to refute and carrying each
kept finding's trigger-certainty verbatim. The chief supplies no confidence rating. This lets uncertain findings reach normal
disposition (a narrow latent HIGH still → `accept`). Verify each kept finding at its cited location
(`skills/_protocols/finding-verification.md`). Triage once, verify once, then disposition once using the verified grade.

**Before adopting the verdict**, qualify the current reports of the final
applicable review under `evidence-pointer-schema.md` §9. Buddy's decision uses PASS / PASS_WITH_RISKS / FAIL / PARTIAL;
light/reproduction PARTIAL stays incomplete environmental evidence and cannot
satisfy `code_success`. Check before review-derived writes: PASS → APPROVED,
PASS_WITH_RISKS → APPROVED_WITH_RISKS (existing alias allowed), FAIL → REJECTED,
PARTIAL → null. Only success permits forward readiness under existing risk rules.
Refusal/error leaves requested fields unchanged. Buddy also applies the decision-grounding
C-VERIFY (`agents/buddy/architecture-comprehension.md` §B):
for the pivotal code claims the verdict rests on, re-execute any not
already independently re-executed by a non-asserter lens (a present
pointer ≠ verified); SILENT rendered loud; FALSIFIED → re-frame, don't
adopt.

```
PASS:            0C + 0H
PASS_WITH_RISKS: 0C + ≤2H (carry-forward MANDATORY), no open finding the Mechanism-cell floor blocks
FAIL:            ≥1C or >2H, or an open finding the Mechanism-cell floor below blocks
                 → triage → MCA fixes fix-now → look at the mechanism again (§Re-review)
```

**Risk carry-forward** (on PASS_WITH_RISKS / FAIL non-fix-now /
cherry-pick / ESCALATE-with-open): verdict YAML
`remaining_findings:` per entry: `id`, `target`, `severity`,
`locator`, `title`, `rationale_for_carry_over`, `proposed_action`.
Schema + example: REFERENCE.md.

**7-value `target:` enum:**

- `spec_text` — MEDIUM+ only; batch-patched, no task
- `new_task` — MEDIUM+ only; LOW FORBIDDEN
- `watch_item` — appended to `context/risk-watch.md`
- `accept` — DEFAULT non-blocking; MANDATORY for LOW (owner: `finding-verification.md` §What follows)
- `absorb_next` — MEDIUM+ only; kept in the verdict, next file-touch closes
- `closes_with: <id>` — duplicate / convergence to another fix
- `re_review: <reviewer>` — scoped specialist re-look

Empty `target:` = validation fail. All same `target:` = missed
triage anti-pattern. `risk-followup-routing` files new_tasks
mechanically.

**Proportionality triage** (every verdict, NON-NEGOTIABLE on FAIL; a `fix-now` finding is fixed on PASS and
PASS_WITH_RISKS too, checked as `review-package.md` §Small fix after a passing review decides, else by the §4
re-verify table):

| Disposition | Criterion |
|---|---|
| **fix-now** | blocks requirement OR reproduces reported defect; every CRITICAL and the safety floors below. HIGH narrow latent = `accept` unless a safety floor applies |
| **accept** | non-blocking AND (narrow+backstopped OR latent OR self-introduced narrower than original). DEFAULT non-blocking |
| **watch** | `accept` + named future trigger |
| **fix-later** | MEDIUM+ only. Named concrete defect + measurable downstream cost. LOW FORBIDDEN |

**Cause before the fix brief.** Every fix-now finding, and every blocking
one the pass leaves, gets its cause and answer first, every review
(`skills/convergence_loop/cause-before-answer.md`; fix brief Section 5): a
wrong finding leaves with a ruling, an intent one as a question to the
caller; a spec-caused one goes to the spec in this pass.

**Pre-existing defects.** First: a product defect under the code paths of an entry in the project's `intent.md`
`## Core mechanisms` that carries `product gaps: always closed` (its observable outcome contradicts the entry's spec)
is triaged as if this change introduced it; the verdict names the entry. Second: a finding the Mechanism-cell floor
below blocks follows that floor, also when it reproduces on the baseline.
Every other finding about behavior this change neither introduced nor exposed (its observable outcome reproduces on the pre-change
baseline through the same entry point, and it is not the reported defect) does not block this change: `accept` with the limit
recorded in the verdict, `watch`, or `new_task` under the value floor. An
acceptance criterion about what the fix or change does binds this change,
not prior state; it is in scope only when its observable outcome fails now.
Outside the first two cases, a pre-existing CRITICAL or safety-floor defect goes to
the user as a scope decision, not into this fix pass.

**Hard floor LOW** (enum above): LOW feels important = severity wrong;
re-classify MEDIUM with named defect, or accept.

**Value-floor `new_task`:** before chief writes `new_task` for any
finding (HIGH included), inline-rationale answers "what operational
impact does NOT doing this followup have?":
- "Nothing breaks" / no named consumer / no measurable cost →
  re-route `accept`.
- "Future-edit safety" / "follows convention" without named consumer
  → re-route `accept` or `watch_item`.
- Real measurable cost + named consumer + reproducible failure
  shape → `new_task` justified.
- **Vision-named-surface carve-out (observable, not posture):** a
  surface the active `intent.md` Vision names as a product deliverable,
  or a consumer the Vision / plan names, IS a **named consumer even at
  zero built instances** — "not built yet" is not "no consumer." Do NOT
  re-route to `accept` on no-consumer grounds for a Vision-named product
  surface; on a platform / middleware the consumable surface IS the
  deliverable and zero-built-consumers is the normal pre-launch state.
  Decided by reading the Vision (observable), not by judging intent.
  On a mechanism, "no consumer yet" only places the work in its
  caller's task (`_protocols/mechanism-model.md` §Scope and placement,
  rule 4 — the one home of the rule).

`new_task` without operational-impact sentence = validation fail.
Hard floors override, from MEDIUM up: CRITICAL, security/auth/consent/crypto, schema
/ public-API contract, full-path tasks stay `fix-now` / `new_task`.

**Mechanism-cell floor (blocking severities only):** a CRITICAL / HIGH
finding, or one that falsifies a stated invariant dangerously
(`_protocols/finding-verification.md` step 4), on a `now` cell of a
`§Mechanism-Lifecycle` matrix is `fix-now` or goes to the
Simplify-before-patch gate — never `new_task`, `accept`, `watch_item` or
`absorb_next`. An open live cell at blocking severity makes the verdict
FAIL (with the gate record), not PASS_WITH_RISKS. MEDIUM / LOW on a live
cell follow the triage above, with the cell annotated in the matrix (`✗ accepted: <reason>`
or `→ task-N` plus the `blocked_by` edge). Cells placed in another task
or beyond the MVP leave as `blocked_by` edges (beyond-MVP: the plan /
milestone entry), not `remaining_findings` rows. Rule and placement: `_protocols/mechanism-model.md` §Scope and
placement, §Bind rules — parking an invariant's open blocking routes on
the next producer's task was the recurring way one mechanism stayed
defective across tasks.

**Bundling content-split:** bundled items tagged
`value_class: real-impact | nice-to-have`. Preserve each reviewer's
provenance when merging duplicate evidence. Agreement can strengthen
confidence; reviewer count alone changes neither severity nor disposition.
Apply the same impact criteria to solo and convergent findings.

**Test-coverage findings = the L2 coverage owner** (`code-spec-fit` with a
spec_ref, else `code-domain-logic` working the §3 checklist; L1: the §3
checklist's AC-coverage item). Coverage
findings name (a) concrete failure-mode missing tests catch, (b) why
existing test surface (integration, indirect, contract-pinning)
doesn't catch it, (c) the smallest change that closes the gap. A test
finding or a rejected added test is dispositioned in the verdict skeleton's
findings row (owner: `skills/code_review_board/test-findings.md` §What follows). "Coverage at integration level" = valid `accept`.

**Process discipline:** no "leanest fix" for non-fix-now (`accept`
= closed); self-introduced narrower than original → `accept`; Buddy
MUST NOT offer paths A/B/C.

**Re-review:** only after a verified CRITICAL or HIGH (or a dangerously falsified invariant), or when a fix touches a safety
floor, an expected value or an oracle: Buddy has the mechanism looked at
again (§4 re-verify table) without asking the user. It finds nothing heavy: done. It finds something heavy on another
guarantee: fix and look again. The same guarantee fails again after its repair: back to the design
(`skills/convergence_loop/simplify-before-patch.md`, counted per mechanism across review owners, workflows and tasks). The
limit is reached when it fails once more after that, or at 9 runs, where the user decides (owner:
`framework/workflow-engine-cookbook.md` §Iteration cap and review rounds); then
`skills/convergence_loop/at-the-cap.md` §At the cap.
Without a reproduction: single-reviewer
pass-1.5 (scope = `affected_scope`); bundled (>5 clusters/files),
replaced mechanism, other multi-reviewer → §5a.
Full table: REFERENCE.md.

## 5a. Re-review two-phase (multi-reviewer re-reviews)

The default re-review is the §4 re-verify table; its scoped adversary
and replaced-mechanism cases use this section's two-phase. Before the fix pass that precedes a pass-2+ re-review,
the §4 Simplify-before-patch gate runs; a recurring class takes its
decision rule (simplify or invariant), not another route patch.

Triggers: any re-review with >1 reviewer dispatched
(multi-reviewer pass-1.5, bundled clusters, pass-2+).

Exception (narrow): a re-review with exactly one reviewer dispatched
AND scope = single named finding AND single cluster (e.g. "verify
F-CR-007 patched at the cited line") stays single-reviewer pass-1.5,
no two-phase. All three conditions required — single-reviewer alone
is not enough (a bundled multi-cluster dispatch with one reviewer
still inherits cross-cluster prior-frame contagion). The exception
is scoped by reviewer count + cluster count + single-finding focus.
Second exception: the reproduction re-run of the §4 re-verify (one
`code-verification`) is mechanical red→green evidence per finding, so it
needs no two-phase. The scoped adversary and the replaced-mechanism
re-verify follow the two-phase, with every subsumed prior finding's
reproduction re-run in the Phase-2 table.

**Phase 1 — cold-derive (60-70%):** diff + scope + persona + spec
(locked) + code paths. FORBIDDEN: prior board findings / brief
rationale / chief verdict / lens framing. Output: findings on
as-coded state per §4a code-quote; closure-claims carry 4-link chain
per `_protocols/mca-brief-template-verification.md` §Reviewer Checkpoints.

**Phase 2 — reconcile (30-40%):** prior findings as appendix.
Output: table — prior finding | addressed? | evidence | correct fix?
| new shape (smell-transfer +1/+2).

Chief: Phase-1 = primary evidence, Phase-2 = closure-verification.
`remaining_findings` = Phase-1 minus prior-cycle-confirmed-closed.

**Fix-completeness C-VERIFY:** when a fix claim names a third-party teardown or lifecycle API, read and follow
`REFERENCE.md` §Fix-completeness C-VERIFY before the Phase-2 table marks it addressed.
