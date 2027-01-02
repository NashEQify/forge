# Spec board — delta-verify and post-pass

Step-loaded unit of `skills/spec_board/SKILL.md`. Read it after each pass's consolidation and after every relevant
fix, before re-checking, closing or carrying findings forward. Section numbers are skill-wide: §0, §3, §5 and §7–§10
in `SKILL.md`, §1–§2 in `depth-and-team.md`, §4–§4b in `checklist-and-dispatch.md`, §3a and §6–§6a in `post-pass.md`.

### 3a. Delta-verify (standard mode, post-fix re-check)

After every relevant fix, retry the exact owner and capture the new subject before
applicable current verification. Put fix obligations/changed clauses in `focus`
and exact original reports/decisions in `history`; their old approval is not current.
When the trigger below does not fire, Buddy performs the existing bounded fix
verification in a captured slot with role `verification`, records actual checks,
scope and limits with current identity/evidence, then writes an explicit current
decision. Original independent reports remain history, not independent re-execution.
When the trigger fires, the seat below re-checks. Reduced final
teams remain unchanged; the final consuming attempt selects its applicable sources.


After fix in standard mode: one seat re-checks the mechanism or rule the finding sat on, not only the changed lines.
Trigger (any): ≥1 MAJOR or BLOCKER fixed (high or critical); fix touches gate composition /
severity / enforcement. On a change with one reviewer (`depth-and-team.md` §2 line 4) only the first counts: without a
heavy finding nobody looks again, and Buddy's bounded verification is a record, not a reviewer. A fix of MINOR findings only (medium, low), a note, or text
that carries out a decision the user already made does not fire it, whatever
its line count: Buddy's bounded verification above covers it.
Seat: `board-adversary` (delivers the `## Checked scope` section; no chief), on the
standard tier unless the delta touches a safety floor (`framework/models.md`, Review by diff size and risk). Acceptance: 0 new BLOCKER + 0 new
MAJOR. It finds one on another guarantee: fix and re-check. The same guarantee fails again after its repair: back to the
design (`skills/convergence_loop/simplify-before-patch.md`). It fails once more after that, or 9 rounds are reached per spec
subject within one change: stop and ESCALATE to the user with what is
still open (owner: `framework/workflow-engine-cookbook.md` §Iteration cap and review rounds). Count every dispatched
review round (full pass, delta, own reviewer pairs) across the spec's versions; a new version is not a fresh count.
Detail: REFERENCE.md.

## 6. Post-pass (NON-NEGOTIABLE)

A probe a seat returns that should stay as a test goes to the authorized writer
(owner: skills/testing/run-strategy.md §Review execution).

- [ ] Consolidated file (standard: Buddy's; Deep: the chief's) has the tracking table.
- [ ] Verification equation holds (Raw = Kept + Merged + Related + Removed).
- [ ] Merge spot-check (up to 3 available MERGED findings — same root cause? No merges → not applicable).
- [ ] Minority re-check (scan REMOVED + low-severity single-agent).
- [ ] Piebald-budget check on skill / runbook / persona reviews.
- [ ] §4b cell coverage reported when a `§Mechanism-Lifecycle` section is
  in scope; no empty cell; no blocking finding on a `now` cell in
  `residual`; the
  derived-state columns present for every "only via" invariant.
- [ ] Downgraded scale / latency finding carries a measured bound at
  the target scale, or a filed follow-up whose trigger a slope leg
  (N vs 4N, `skills/testing/test-design.md` §Oracle discipline) can fire.
- [ ] Every kept finding verified at its cited spec location before the fix
  (`skills/_protocols/finding-verification.md`); the fix takes the verified rows.
- [ ] Every finding verified above `low` fixed; lows listed, not fixed
  (`skills/_protocols/finding-verification.md` §What follows); `false` rejected on
  its refutation, `maybe-false` settled or routed.
- [ ] Delta-Verify if the §3a trigger fired — 0 new highs.
- [ ] Current explicit decision adopted; `spec_success` passes before forward
  readiness or `spec_states` ready. Use `task_status_update` with the exact owner.
  PASS writes `APPROVED`; current NEEDS-WORK maps to `REJECTED` and permits repair
  only. Refusal/error leaves requested review-derived fields unchanged.
- [ ] Task YAML `board_result` + `readiness` updated.
- [ ] Persist the result; commit/push/deploy only under the respective
  authorization in `framework/process-map.md`, not because task YAMLs changed.

## 6a. Risk carry-forward (MANDATORY on user-override / cherry-pick / valve-hit / ESCALATE-accepted)

Verdict file MUST carry unfixed findings forward in top-level YAML
block `remaining_findings:` listing every unfixed finding above `low` (lows stay in the tracking table) with `id`,
`severity`, `locator`, `title`, `rationale_for_carry_over`,
`proposed_action`. The `close-bookkeeping` step of the review workflow
(risk follow-up), in a Build its own step `close-bookkeeping`, reads the
block and files ONE follow-up task per workflow run via `task_creation`.
Empty/absent block → skip with rationale.

Full schema, example, acceptance scenarios: REFERENCE.md
§Risk carry-forward.
