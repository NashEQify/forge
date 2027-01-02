# Workflow: solve

Problem-driven workflow. Starts from a **problem** (not a feature /
bug / spec / question) and ends with a **reproducible solution
artefact**, where the form of the solution is itself open.

**Forge-feed trigger (active throughout):** friction with Forge itself, on notice, not at close: one entry in the feed
of Forge's source repository where your rules name it (`docs/dogfood-learnings/`, filter in its README), else one line
in your return or reply; never into the installed copy.

## Trigger / NOT for

**Trigger:** “Forge my idea” followed by the idea or problem, "solve: [problem]", unclear problem with no clear
workflow allocation, meta-problems (new processes, structural
questions, methodology decisions).

**NOT for:** features → build, bugs → fix, spec
validation → review, questions → research.

**solve and the decision map:** solve = one problem whose solution form is still
open (spec? runbook? code? process?). A large undertaking with an open decision
that several parts hang on → `skills/decision_map/SKILL.md`; `refine` checks for it.

## Path determination

The standard and full routes share one path through all 8 named gates. Depth scales
over the frame modes (quick / focused / deep) inside the
`frame-report` gate. For "directed" runs where the user already has
the problem defined and the direction chosen, Buddy can short-circuit through
`refine` with a one-line approach; the user's yes to what they get stays due.

## Named gates

The solve workflow has **8 named gates**. Phase-status transitions
are engine-internal.

| # | Gate | Skill | Conditional |
|---|------|-------|-------------|
| 1 | frame-report | goal doubted and found (`bedrock_drill/SKILL.md`), then `frame/SKILL.md` (8 sub-steps) | depth: quick / focused / deep |
| 2 | refine | — (the user's decisions and yes + optional critic or council + refinement notes) | per `skills/council/SKILL.md` §1.0 |
| 3 | write-artifact | `spec_authoring/SKILL.md` or build sub-workflow (with registration plan as inline sub-step) | select the exact artifact path |
| 4 | validate | choose the review method by artifact and consumer | apply the method's roster, decision owner and success policy |
| 5 | apply-artifact | direct / handoff to build / handoff to docs-rewrite / self-apply | fresh invocation evidence, agent-confirmed |
| 6 | detour-check | `close_retro/SKILL.md` | four questions; after a yes at most three proposals |
| 7 | close-bookkeeping | `documentation_and_adrs/SKILL.md` + `knowledge_processor/SKILL.md` | ADR skip-eligible, history entry required |
| 8 | commit-deploy | git pre-commit hooks | — |

## State file

One state file per solve invocation: `docs/solve/YYYY-MM-DD-<slug>.md`
with YAML frontmatter (`phase`, `status`, `artefacts`). After every
phase: append `## Phase N — <name>` body section and persist the result.
Set `task_ref` to the attached task or to null. Use the original file from the first ordinary accepted Frame for all
dependent work and retries. If a path mismatches, use the original while
preserving history. Hold when that path cannot be established.
Phase commits follow `framework/process-map.md` section Authorization: commit
only under an applicable request or standing repository policy. Continue unchanged
authorized work without routine reapproval; a local phase does not authorize
push/deployment, and authorized missing publication remains an unresolved obligation.

Phase-status updates (engine-internal): `phase-frame → phase-refine →
phase-artifact → phase-validate → phase-execute`. The state file
frontmatter mirrors the engine state; on drift, re-derive from the
engine.

## Detail per gate

**1. frame-report** — first the skill `bedrock_drill` on the user's own words (its §The call), before any way is planned; the
step closes on the goal it found or on the quote that leaves it out. Then `frame/SKILL.md` 8
sub-steps: reformulate, plan + review, first-principles, repo-check, constraints, SOTA,
solution-space, evaluate + recommend. Result is a connected frame
report in the state file.

**2. refine** — first the check for an open decision that several parts hang on (`skills/decision_map/SKILL.md`), then three sub-steps:
(a) **user dialog** — settle what the user would notice later, one question
per reply with a recommendation, then get their yes to what they get and what
is left out; without it no artifact is written;
(b) **critic or council** — per `skills/council/SKILL.md` §1.0: one critic for a delicate decision, a Council only for
several viable ways that are hard to take back and touch several components, or on its floors. Output
under `docs/reviews/council/`. Record a one-line rationale otherwise.
Both entries reach dialogue and notes independently of the Council decision, and the yes comes after it;
(c) **refinement notes** — chosen approach, rationale, open points
as a "Phase 2" section in the state file.

**3. write-artifact** — an artefact that is the product itself (code,
instruction text) is written in a building chat of its own, from the files
(`agents/buddy/chat-cuts.md`). Create the artefact (spec / workflow /
protocol / code plan). Keep essential guidance self-contained and conditional
detail reachable per `skills/_protocols/piebald-budget.md`. Inline
sub-step: write a "Registration" section explaining how the artefact
lands in process-map / STRUCTURE.md / handoff fields.

**4. validate** — select the review by the actual artifact and its consumer.

- For code, use `code_review_board` and `code_success`. For `spec` use
  the Spec Board at the depth `skills/spec_board/depth-and-team.md` §2 gives. For `ui-spec` use Spec Board `mode=ux`. For
  `reader-facing-doc` use Spec Board `mode=ux` with `board-ux-ia` and
  `board-ux-heuristic`. Use `spec_success` for all three Spec Board classes.
  Capture the selected artifact on this exact Solve's `validate` step and
  adopt its current decision.
- For instruction text (standing text an agent follows) use class `code`, reviewed per
  `framework/agent-autonomy.md` §Review of instruction text: a separate seat
  always, a reading or isolated sessions where an observed behaviour is to stop.
- For an architecture decision, run critic or Council per `skills/council/SKILL.md` §1.0 (one Refine ran on it counts) and
  record the authorized decision maker's disposition. For an implementation
  plan, apply `impl_plan_review` after delegation and before coding when the
  actual plan, implementation task's spec and delegation exist and its trigger
  applies. Buddy reads the plan reviews directly and records `APPROVED`.
  Hold on missing prerequisites, `REVISE` or `REJECT` under that method.
- Keep the original reports and apply the routed method's ownership, roster
  and convergence rules. Complete with fresh evidence and its applicable
  proof. Council and implementation-plan decisions are operator-confirmed.
  See [decision fields](REFERENCE.md#validation-decision).
- Update review-derived readiness only for the actual bound task using its
  applicable current decision through `task_status_update`.

**5. apply-artifact** — variants per `framework/agent-autonomy.md`:
direct (process-map register + stale cleanup + authorized deployment), handoff to
build (spec/plan → build workflow), handoff to docs-rewrite,
self-apply. Complete with `--complete apply-artifact --id WORKFLOW` and
fresh `--evidence TEXT` recording the current validated artifact and version.
For a handoff, include the receiving owner, its acknowledgment and the next
authorized action. For direct execution, record the observed outcome. The
manual completion is agent-confirmed. Task-dependent execution starts once
an applicable real task exists.

**6. detour-check** — four questions answered in the state file; the run does not close without them. After a yes the
`close-retro` agent looks for the cause, and the user gets at most three proposals (`skills/close_retro/SKILL.md`).

**Abort:** before you abort a run in which building had begun, answer the questions of `detour-check` in its record
(owner: `skills/close_retro/SKILL.md` §Abort).

**7. close-bookkeeping** — from the run's own records: (a) ADR-discipline triple: solve hits this trigger more often
than build (open-solution shape → real trade-off decisions); (b) `knowledge_processor` wrap-up: history entry with
frame-report-ref + IMPACT CHAIN under `context/history/` (the gate's completion artifact); (c) forge-feed entries
noticed and not yet written.

**8. commit-deploy** — apply `framework/process-map.md` section Authorization:
commit, push and dashboard deploy only when the respective action is authorized.
Close the state file checked in Frame with `phase: done` and `status: done`.
For a bound run, close its actual task via `task_status_update`. Complete
the exact Solve with fresh evidence of current local persistence and any
applicable authorized outcomes. The engine checks the terminal record and
the bound task's done status. Retain a missing authorized outcome as an
open obligation.

## References

| Topic | Detail SoT |
|-------|------------|
| Frame | `skills/frame/SKILL.md` |
| Spec authoring | `skills/spec_authoring/SKILL.md` |
| Spec board | `skills/spec_board/SKILL.md` |
| Code review board | `skills/code_review_board/SKILL.md` |
| Impl plan review | `skills/impl_plan_review/SKILL.md` |
| Knowledge processor | `skills/knowledge_processor/SKILL.md` |
| Council template | `workflows/templates/council.yaml` |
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
python3 $FRAMEWORK_DIR/scripts/workflow_engine.py --start solve --task <id> [--route <path>]
python3 $FRAMEWORK_DIR/scripts/workflow_engine.py --start solve --set state_file docs/solve/<date-slug>.md  # taskless
python3 $FRAMEWORK_DIR/scripts/workflow_engine.py --next                       # current step + instruction
python3 $FRAMEWORK_DIR/scripts/workflow_engine.py --complete <step> --evidence "<short>"
#   classification step (mid-flow route): --complete <step> --route <key>
#   skip-eligible step: --skip <step> --reason "<why>"   ·   re-run: --retry <step> --reason "<why>"
#   >=2 workflows live? add --id <wf> (from --next `ID:`) — engine refuses keyless (exit 5)
```

`on_fail` per step: `block` (fix + retry), `warn` (`--complete --force` + reason),
`skip` (auto `warn_skipped`), `escalate` (pauses, user decision). Cross-session
resume surfaces active workflows at session start (`--boot-context`).

Full CLI + path-routing + extension API (`--guard` / `--handoff-context`) +
multi-machine constraint + skip-eligible list:
`framework/workflow-engine-cookbook.md`. Operational invariant:
`agents/buddy/operational.md` §Workflow engine.


### Observational workflow checks

Navigation/recovery never execute commands. Use existing authorized tools for
actions and observe their actual current outcome. The manual action checkpoints
require nonblank evidence supplied with the current `--complete --evidence`
invocation, including force. Missing/failed/timed-out/unknown outcomes stay open
with the concrete blocker; no-new-commit save still requires current persistence
observations for applicable project/user roots and required remotes. Completion
is agent-confirmed, never engine proof of free-text truth or remote correctness.
See `framework/workflow-engine-cookbook.md` for the retained completion contract.
