# Workflow: build

Implement a feature or task. From intent to done.

**This file is the human narrative** (when / why / path-shape). The
**operative per-step detail is the runtime surface**: each step's
`instruction:` in `workflows/runbooks/build/workflow.yaml`, which the engine
prints at `--next`. WORKFLOW.md is not read by the engine — do not duplicate
the step instructions here.

**Forge-feed trigger (active throughout):** framework-relevant friction (failed
assumption, brief drift, tooling gap, agent-protocol weakness) → apply the
pre-write filter in `$FRAMEWORK_DIR/docs/dogfood-learnings/README.md`; if it
passes, append to `forge-feed.md` on notice (not at close).

## Trigger / NOT for

**Trigger:** user defines a feature/task; a spec is approved and ready; a
backlog task has clear scope.
**NOT for:** problem without a clear solution → **solve**; bug/incident →
**fix**; spec validation without implementation → **review**; research/spike →
**research**.

## Path determination

First: does an open map in `docs/maps/` hold this part back, or is a decision open that several parts hang on? Then the
map comes first (`skills/decision_map/SKILL.md` §1; the step `clarify` asks it again).

```
Nested in a parent build (locked spec, parent has remaining ACs)?            → SUB-BUILD
Spec at spec_ref locked from ANY source (parent closed, predecessor, manual,
  external) AND no spec rule changes in scope AND implementation-only?        → STANDARD-IMPLEMENTATION-ONLY
Authority-only task (spec / ADR / plan, no code output)?                      → AUTHORITY-ONLY
All DIRECT criteria in framework/process-map.md satisfied?                   → DIRECT
Consequential uncertainty, interacting failure effects or
  expensive-to-reverse design require the FULL architecture/review package?   → FULL
Otherwise                                                                    → STANDARD
```

Resolve that question from the actual affected consumers, uncertainty and
consequences. Subsystem, pattern, schema and acceptance-criterion counts prompt
inspection; none selects FULL by itself. Record the reason in the existing route
decision, below its three sizing facts. When deciding the route and which conditional
stages (UX, architecture) the change needs: read and follow `lifecycle.md` (the sizing
facts, stages, triggers, the gate that carries each). Preserve safety floors and the independently selected review
requirements of the applicable skills; STANDARD is not permission to omit them.

STANDARD-IMPLEMENTATION-ONLY sits above AUTHORITY-ONLY but below SUB-BUILD: it
disambiguates "spec locked, parent workflow no longer active" — which would
otherwise fall through to FULL/STANDARD and hit a Specify gate the engine
can't skip. Proportionality release-valve at the routing surface (`framework/invariants.md`
Inv 9).

**"No spec rule changes in scope":** the change of meaning decides, not the size of the edit or who writes it. A
rewording that changes no meaning Buddy applies *before* the build (pre-edit grounding gate of
`_protocols/spec-amendment-discipline.md`), then routes STANDARD-IMPLEMENTATION-ONLY. An edit that adds, changes or
drops a rule routes STANDARD, also when a decision already taken or a locked authority mandates it: its reviewer sits
in `board-spec` (`skills/spec_board/depth-and-team.md` §2).

DIRECT is engine-skipped (Buddy inline). The other four routes are
eager-activated via `workflow_engine.py --start build --task <id> --route
<path>`. **Route step-sequences live in `workflow.yaml` `routes:` (runtime
SoT)** — not re-listed here. What each route skips:
- **SUB-BUILD** — skips Specify (parent owns spec and the user's yes) + Close (parent owns task status and `detour-check`).
- **STANDARD-IMPLEMENTATION-ONLY** — starts with `clarify`, skips the rest of Specify; KEEPS Close (no active parent
  to inherit closing from). The engine's default for a task without `spec_ref` (the
  task's acceptance is the contract; `--route standard` authors a spec), or chosen
  explicitly when `spec_ref` names a spec locked upstream.
- **AUTHORITY-ONLY** — skips Prepare/Execute/Verify (no code surface).

## Path discipline (why each path exists)

Each path addresses a class of failure. Evaluate the safety floors and DIRECT
criteria in `framework/process-map.md` before using size signals. DIRECT may
include small new local behavior; it is not a synonym for typo-only work.
Do not relabel a consequential contract/security change DIRECT. Within a
selected non-DIRECT path, skip an eligible gate via
`--skip <step-id> --reason "<why>"`.

| Path | Optimizes for | Failure-mode prevented |
|------|---------------|------------------------|
| **DIRECT** | the check its chosen path names (quick, checked, reviewed) for clear bounded reversible changes | unnecessary spec/brief/signoff cycles; safety floors still exclude high-risk changes |
| **STANDARD** | normal quality bar, bounded ceremony (1 architect, 1 signoff, L1) | mid-size feature shipped without spec/test discipline |
| **FULL** | high-stakes, expensive-to-undo (3 architects, multi-mode brief, L2) | locking a load-bearing decision on a single perspective |
| **SUB-BUILD** | MCA-pass nested in an in-flight parent that owns the spec | re-authoring spec / re-closing task at sub-level |
| **STANDARD-IMPLEMENTATION-ONLY** | implementing a locked-from-any-source spec on an independent child task | falling through to FULL/STANDARD's required Specify gates |
| **AUTHORITY-ONLY** | spec/ADR/plan work producing NO code | running an MCA chain on a doc-only change |

## Named gates (standard route)

14 named gates. Phase-status transitions are engine-internal. Per-gate operative
detail + conditions = the step `instruction:` in `workflow.yaml`.

| # | Gate | Phase | Skill |
|---|------|-------|-------|
| 1 | interview | Specify | goal doubted and found (`bedrock_drill/SKILL.md`), then `frame/SKILL.md` (+ conflicts, interfaces) |
| 2 | clarify | Specify | — (the drill where no interview ran; the user's decisions, one question per reply, their yes) |
| 3 | spec-write | Specify | `spec_authoring/SKILL.md` (older specs reduced) |
| 4 | board | Specify | **classification** → `--route spec` → `board-spec` (`spec_board`) or `--route council` → `board-council` (`council`, the ADR-007 spec-board substitute) |
| 5 | test-design | Prepare | `testing/SKILL.md` (+ `adversary_test_plan` + `test-skeleton-writer` on a safety floor) |
| 6 | architect-lens | Prepare | `agents/code-architect-lens.md` (preventive plan-time module lens; idle below scope-threshold) |
| 7 | brief-author | Prepare | `agents/brief-architect.md` (single or multi-mode; inline only if DIRECT-eligible) |
| 8 | brief-signoff | Prepare | Check the bound brief's declared structure, then record authorization coverage; ask only for a new decision (DIRECT skips) |
| 9 | mca-implementation | Execute | `main-code-agent` (Plan → impl_plan_review for a delicate plan → Implement → L0) |
| 10 | code-review-board | Verify | `code_review_board/SKILL.md` (light / L1 / L2 per §1) |
| 11 | spec-drift-check | Verify | `spec_amendment_verification/SKILL.md` (when diff changes spec-defined behaviour) |
| 12 | detour-check | Close | `close_retro/SKILL.md`: four questions; after a yes at most three proposals |
| 13 | close-bookkeeping | Close | `documentation_and_adrs` + `risk_followup_routing` + `knowledge_processor` (each skip-eligible) |
| 14 | commit-deploy | Close | **task status=done via `task_status_update`** (not a raw YAML edit); commit/push/deploy under `framework/process-map.md` §Authorization, with installed checks |

`board` is a mid-flow classification: `--complete board --route
spec|council` (selecting `board-spec` or `board-council`, respectively). The amendment path (mid-build mechanism shift,
class rename, contract retraction on an EXISTING spec): if the substantial
threshold fires, Buddy dispatches `brief-architect mode=spec_amendment` rather
than authoring inline; sub-threshold edits stay Buddy-direct. Either way the check depends on the time: before building
begins `board-spec`, retried when it already completed; afterwards `spec_amendment_verification`.

## Phase intent (one line each)

- **Specify** — what behaviour does this add (interview → the user's yes → spec → board)?
- **Prepare** — what do we test, how do we hand off (test-design → delegation)? From here to the close the task runs in
  its own building chat, started from the files by the chat that holds the talk (`agents/buddy/chat-cuts.md`).
- **Execute** — implement the change (MCA writes code, runs L0).
- **Verify** — does the code do what the spec said (review → spec-drift)?
- **Close** — detour check, then bookkeeping (ADR + risk + knowledge); commit/push/deploy only under existing authorization in `framework/process-map.md` §Authorization. Local completion does not prove publication.

## Conditional sub-flows folded into named gates

Several earlier-version named steps are now sub-steps; the condition is
mechanical and lives in the parent gate's `instruction:`:
- **conflicts between specs** → interview (`frame/flow.md` step 4).
- **older spec reduced** → end of spec-write (`spec_authoring/writing.md`).
- **adversary-test-plan + test-skeleton-write** → adversary mode of test-design, on a safety floor only (`adversary_test_plan/SKILL.md` §When to call).
- **spec-amendment-verify + spec-co-evolve-check** → one spec-drift-check.

**Coverage rule (post-build):** reviewers verify the pre-build test plan was
honored (every planned TC in `tests/` and green); they do NOT re-design
coverage. Test-coverage findings are `code-spec-fit`'s sole lens on L2 (L1:
the L1 checklist's AC-coverage item, `code_review_board/brief-and-team.md` §3); imagined
edge-case TCs without an AC or known bug-class are out-of-scope.

## Conditional evaluations the user actually faces

≤5 explicit yes/no on a typical standard build:
1. Path: STANDARD / FULL / SUB-BUILD / AUTHORITY-ONLY / DIRECT?
2. Spec already exists? (Specify skip vs run)
3. Adversary test mode? (safety floor touched?)
4. Code review L1 vs L2?
5. ADR write? (decision meets the triple?)

## References

| Step | Detail SoT |
|------|------------|
| Interview / spec | `skills/frame/SKILL.md`, `skills/spec_authoring/SKILL.md`, `framework/spec-engineering.md` |
| Spec board | `skills/spec_board/SKILL.md` |
| Test design | `skills/testing/SKILL.md`, `skills/adversary_test_plan/SKILL.md` |
| MCA brief / execute | `skills/_protocols/mca-brief-template.md`, `agents/main-code-agent.md` |
| Code review | `skills/code_review_board/SKILL.md` |
| Close | `skills/close_retro/SKILL.md`, `skills/documentation_and_adrs/SKILL.md`, `skills/knowledge_processor/SKILL.md` |
| Engine CLI + routing + skip-list | `framework/workflow-engine-cookbook.md` |

## Workflow-engine integration

Tracked by `scripts/workflow_engine.py` when engine-driven (some lifecycle/ad-hoc
runs skip-eligible — see the cookbook). State in `.workflow-state/<id>.json`
(SoT for the step pointer; cross-session-recoverable). **Buddy-driven
`[WORKFLOW]`** — advances only on `--complete`, a discipline-run state-tracker,
not an autonomous runtime (ADR-007 O-4, affirming ADR-004: no force-gate). The
generic `--start / --next / --complete / --skip / --retry` cycle, path routing,
`on_fail` policy, extension API, and multi-machine constraint are identical
across runbooks and live in `framework/workflow-engine-cookbook.md`. Operational
invariant: `agents/buddy/operational.md` §Workflow engine.

**Abort:** before you abort a run in which building had begun, answer the questions of `detour-check` in its record
(owner: `skills/close_retro/SKILL.md` §Abort).

Pending old signoff adopts the current explicit brief contract; terminal evidence
remains historical. See `framework/workflow-engine-review-and-brief.md` section Build
brief binding and legacy adoption for normalization and retry rules.
