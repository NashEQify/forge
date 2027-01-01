# Workflow: review

Review or validate spec(s). No code — only spec quality.

## Trigger

- User requests a spec review.
- Milestone gate check (every spec in the milestone must be reviewed).
- Post-change trigger (spec changed, re-review needed).
- Build workflow specify phase delegates a board review.

## NOT for

- Code review after implementation → verify phase in **build** or **fix**.
- Architecture decisions → **solve** (with council).
- Investigation / root cause → **fix** or **solve**.
- Implementation → **build**.

## Review routing

```
change to existing spec(s), any size     → spec_board (check: skills/spec_board/depth-and-team.md §2)
1 spec, standard size                    → spec_board (standard or deep)
1 spec, >1000 lines, foundation          → sectional_deep_review
2+ specs, shared contracts               → architecture_coherence_review
UI spec after a functional PASS          → spec_board (mode=ux)
```

## Named gates

The review workflow has **5 named gates**. Phase-status transitions
are engine-internal. Depth scales over the routing decision (above),
not over workflow variants.

| # | Gate | Skill | Conditional |
|---|------|-------|-------------|
| 1 | routing | classification | route: standard / sectional / architecture |
| 2 | board-dispatch | `spec_board/SKILL.md` (or sectional / architecture per route) | Chief recommends; Buddy owns the decision and checks pivotal source claims |
| 3 | convergence-loop | `convergence_loop/SKILL.md` | only on NEEDS-WORK; again only after a heavy finding, stop at 9 |
| 4 | close-bookkeeping | `task_creation/SKILL.md` | risk follow-up: only when verdict has non-empty `remaining_findings:` |
| 5 | commit | git pre-commit hooks | — |

## State file

`docs/review/YYYY-MM-DD-<slug>.md` per review run. Commit per phase.

**Proportionality:**
- **With task ref:** mandatory, full state file.
- **Without task ref (ad-hoc / milestone gate check):** state file
  optional; the engine tracks workflow_phase regardless.

Frontmatter, body content per phase, drift notes: `REFERENCE.md`.

## Detail per gate

**1. routing** — pick the review skill based on the spec set (table
above). Pick mid-flow via `--complete routing --route <key>`.

**2. board-dispatch** — dispatch the routed skill. Output paths:
- spec_board               → `docs/reviews/board/{spec_name}-consolidated-pass{N}.md`
- sectional_deep_review    → `docs/reviews/sectional/{spec_name}-deep.md`
- architecture_coherence_review → `docs/reviews/architecture/{spec_name}-coherence.md`

Chief consolidates findings per pass. At adoption Buddy writes the
adoption verdict `docs/reviews/board/{task_id}-spec-verdict.md`
(task-less run: `{spec_name}-verdict.md`; `skills/spec_board/SKILL.md`
§7). Before dispatch, load public `skills/_protocols/evidence-pointer-schema.md`
§9 and capture this workflow's `board-dispatch` owner. Nested skills receive that
exact pair, without a competing capture. Preserve full producer returns, write
Buddy's explicit decision and adopt it. Dispatch completion checks current
`evidence`, accepting NEEDS-WORK so repair remains reachable. Buddy owns the
decision and verifies pivotal source claims after reading the relevant sources;
Chief consolidation is a recommendation.

**3. convergence-loop** — on NEEDS-WORK: fix-loop via `convergence_loop`,
a further pass only after a heavy finding (stop at 9), rising severity threshold. PASS at 0C+0H. Skip-eligible
when the first pass was already PASS. Relevant fixes explicitly retry
`board-dispatch`, fresh-capture the changed subject before applicable verification,
adopt the new decision and return through existing steps. A skipped optional
convergence step never grants success.

**Required phase-close** checks `spec_success` on the retained `board-dispatch`
owner before task-status writes and completion. On refusal/error leave requested
review-derived fields unchanged. PASS writes APPROVED; current NEEDS-WORK maps to
REJECTED for repair and cannot advance readiness. Apply public §9.6 through
`task_status_update` with the exact owner, including spec_states ready.

**4. close-bookkeeping** — for every verdict file written this run,
check the top-level YAML block `remaining_findings:`. Non-empty →
file ONE follow-up task via `task_creation`. No remaining findings:
skip with one-line rationale.

**5. commit** — persist the verdict and update `board_result` / `readiness`
as applicable. Apply `framework/process-map.md` section Authorization to any
commit or push; a review request is not publication permission.

## References

| Topic | Detail SoT |
|-------|------------|
| Spec board | `skills/spec_board/SKILL.md` |
| Sectional deep review | `skills/sectional_deep_review/SKILL.md` |
| Architecture coherence | `skills/architecture_coherence_review/SKILL.md` |
| Convergence loop | `skills/convergence_loop/SKILL.md` |
| Workflow engine CLI | `framework/workflow-engine-cookbook.md` |

## Workflow-Engine Integration

This runbook is tracked by `scripts/workflow_engine.py` when engine-driven
(some lifecycle / ad-hoc runs are skip-eligible — see the cookbook's *Skip
allowed for* list). The engine holds step state in `.workflow-state/<id>.json`
(SoT for the step pointer; persistent + cross-session-recoverable) and is
**Buddy-driven `[WORKFLOW]`** — it advances only when Buddy drives
`--complete`, a discipline-run state-tracker, not an autonomous runtime
(ADR-007 O-4, affirming ADR-004: no force-gate).

Generic cycle (identical across every workflow):

```bash
python3 $FRAMEWORK_DIR/scripts/workflow_engine.py --start <name> --task <id> [--route <path>]
python3 $FRAMEWORK_DIR/scripts/workflow_engine.py --next                       # current step + instruction
python3 $FRAMEWORK_DIR/scripts/workflow_engine.py --complete <step> --evidence "<short>"
#   classification step (mid-flow route): --complete <step> --route <key>
#   skip-eligible step: --skip <step> --reason "<why>"   ·   re-run: --retry <step> --reason "<why>"
#   >=2 workflows live? add --id <wf> (from --next `ID:`) — engine refuses keyless (exit 5)
```

Mandatory adoption refuses force/failure-policy bypass, even in compound checks;
public evidence-pointer protocol §9 owns capture/adopt/check and producer duties.
Ordinary `on_fail` per step: `block` (fix + retry), `warn` (`--complete --force` + reason),
`skip` (auto `warn_skipped`), `escalate` (pauses, user decision). Cross-session
resume surfaces active workflows at session start (`--boot-context`).

Full CLI + path-routing + extension API (`--guard` / `--handoff-context`) +
multi-machine constraint + skip-eligible list:
`framework/workflow-engine-cookbook.md`. Operational invariant:
`agents/buddy/operational.md` §Workflow engine.
