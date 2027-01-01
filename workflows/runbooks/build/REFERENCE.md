# build Workflow — REFERENCE

Detail mechanics for state tracking in the build workflow. The Buddy-facing
`WORKFLOW.md` is the checklist — this file is the reference for
frontmatter schemas, body sections and the relationship between the three state artefacts
(gates.yaml, state file, workflow_phase).

## State file (every route but SUB-BUILD)

**Path:** `docs/build/<date>-task-<id>-<slug>.md`
**Created in:** `phase-specify`; on a route without it, at the latest at `detour-check`, which reads its answers there
**Form:** Append-only body, commit per phase when authorized under `framework/process-map.md` §Authorization
**DIRECT:** No state file — only `workflow_phase` in the task YAML

### Frontmatter schema

```yaml
---
workflow: build
problem: "one-line task description"
started: YYYY-MM-DD
phase: specify | prepare | execute | verify | close
status: active | paused | done | aborted
task_ref: NNN
artefacts: []
---
```

### Body sections (append-only, one per phase)

```markdown
## Specify
- Spec: {spec_path}
- Mechanism model: {n/a — no state carrier | <spec> §Mechanism-Lifecycle: <name> (cells: N; placed: list → task-N / beyond-MVP)}
- Board: {PASS|NEEDS-WORK} — {0C/0H or finding summary}
- Simplify-before-patch: {n/a | one check block per fix pass >= 2, per convergence_loop (model row first)}
- Decisions: {interview/council key decisions — each mechanism decision names the matrix cells it edited}

## Prepare
- Delegation: {delegation_path}
- Test design: {tc_count} TCs

## Execute
- Affected files: {list}
- MCA discoveries: {findings not present in code}
- Scope deviations: {none | description}

## Verify
- Code review: {PASS|FAIL} {light|L1|L2} — {finding summary}
- Mechanism cells: {n/a | in-scope cells covered N/N; re-verify coverage table at <review path>}
- Simplify-before-patch: {n/a | one check block per fix pass >= 2, per convergence_loop (model row first; patch names its cells)}
- UX review: {PASS|skipped} — {findings or reason for skip}
- Spec amendment: {no | yes, reason}
- ADR check: {ADR-NNN written | skipped: <which-triple-condition-missing>}

## Detours <run ID>
{the four answers, skills/close_retro/SKILL.md §Process; after a yes also `## Proposals <run ID>`}

## Close
- Status: done
- Deploy: {yes|no|n/a}
```

## ADR check

Sub-step (a) of `close-bookkeeping`, from the run's records. Triggers
`skills/documentation_and_adrs/SKILL.md` when the ADR-discipline triple is satisfied:

- **Hard-to-reverse** — meaningful cost to switch later
- **Surprising-without-context** — future reader asks "why like this?"
- **Result-of-real-trade-off** — genuine alternatives with justification

All three required. If any is missing -> one-sentence justification, skip, no ADR. Anti-
pattern: ADR inflation. One-line skip, no block.

Trigger examples in build: new DB driver, auth strategy, schema shape,
API shape (REST vs events), heavy dependency with lock-in.

## workflow_phase (all paths, including DIRECT)

`task_status_update` with `workflow_phase` at every phase boundary:

```
specify -> prepare -> execute -> verify -> close -> done
```

The field is a **pointer** (WHERE the task stands), not storage (WHAT happened).
Consumer: plan_engine, boot resume, status overviews.

## Relationship gates.yaml / state file / workflow_phase

| Artefact | Function | Consumer |
|---|---|---|
| **gates.yaml** | Gate ledger: WHAT has been checked | close verification, audit |
| **State file** | Workflow journal: WHAT has happened | crash recovery, context rebuild |
| **workflow_phase** | Pointer: WHERE the task stands | plan_engine, boot resume |

Complementary, not redundant. gates.yaml is ADR-protected.

## References

| Topic | SoT |
|---|---|
| Task format | `framework/task-format.md` |
| Task status update | `skills/task_status_update/SKILL.md` |
| State model | `framework/workflow-engine-cookbook.md` |
| Workflow template (compliance) | `workflows/workflow-template.md` |
| Gate template | `workflows/templates/gates-template.yaml` |
