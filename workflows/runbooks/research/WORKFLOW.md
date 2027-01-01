# Workflow: research

Research, evaluate, spike. Result: knowledge, not code.

**Forge-feed trigger (active throughout this workflow):** methodology-
level friction (cluster scoping, adversary timing, evaluation gap) →
apply the pre-write filter in `$FRAMEWORK_DIR/docs/dogfood-learnings/README.md`;
if it passes, append to `$FRAMEWORK_DIR/docs/dogfood-learnings/forge-feed.md` on
notice. Cluster-specific feeds stay in cluster files. Not at close.

## Trigger

- User asks for SOTA, alternatives, patterns.
- Build workflow `interview` step (research after a board pass) — as
  a sub-workflow.
- Spike before an architecture decision.
- Tool / library evaluation.

## NOT for

Architecture decision → **solve**. Implementation → **build**.
Bug → **fix**. Spec validation → **review**.

## Path determination

Quality level set in `scope` step:
- **Standard** — synthesis suffices, 1 agent, web research.
- **High** — evidence required, ≥3 sources, adversary check.

## Named gates

The research workflow has **5 named gates**. Phase-status transitions
are engine-internal.

| # | Gate | Skill | Conditional |
|---|------|-------|-------------|
| 1 | scope | classification | route: standard / high |
| 2 | research | `get_api_docs/SKILL.md` + WebSearch / WebFetch | — |
| 3 | synthesis | — (Buddy or general-purpose agent) | High mode adds adversary check |
| 4 | knowledge-capture | `knowledge_processor/larger-results.md` | each of (persist, context-gap-check, impact) skip-eligible with one-line rationale |
| 5 | commit | git pre-commit hooks | only with applicable authorization; otherwise skip |

## State tracking

State file `docs/research/<date>-<slug>.md` only on a standalone task.
Sub-workflow persists into the parent state file.

Frontmatter:
`workflow: research | problem: "1 line" | started | phase | status | task_ref | artefacts: []`.

## Detail per gate

**1. scope** — read existing research artefacts under
`<active-context>/research/sota-*.md` and `docs/research/` (max ~5
files, judgment-based — more loads cognitive cost without information
gain). Decide quality level: standard or high. Pick mid-flow via
`--complete scope --route <key>`.

**2. research** — web research per quality level. WebSearch, WebFetch,
`get_api_docs` for library docs.

**3. synthesis** — consensus + matrix + position. On high quality:
adversary check via `board-adversary` on weaknesses of the research.

**4. knowledge-capture** — four skip-eligible sub-checks:
(a) file the findings by `skills/knowledge_processor/larger-results.md` (place, sources,
extend an existing file instead of a second one);
(b) context-gap check — do findings close documented gaps? If yes,
update context files;
(c) impact — does the research affect open tasks / specs? If yes, add
to session-buffer PENDING;
(d) workflow-retro (safety net) — primary write is on-notice (see
preamble). Methodology-level only; cluster-specific feeds stay in
cluster files. Skip if none.

**5. commit** — apply `framework/process-map.md` section Authorization.
Persist the requested result locally before handoff. Commit only with
applicable request/standing repository authorization; push is separate and
never implied by research. If neither is authorized, skip this optional
publication step with a reason. Local persistence is enough to complete
research; do not claim that a skipped commit or push was performed.

## Iteration bounds

| Phase | Max | On overshoot |
|-------|-----|--------------|
| scope | 2 sharpening rounds | user decides scope or aborts |
| research | 3 iterations | accept + document gaps |
| synthesis | 2 quality rounds | accept Standard, document caveats |

## Cross-workflow handoffs

| Parent | Sub / target | Trigger |
|--------|--------------|---------|
| build | research (sub-workflow) | deeper research needed during interview |
| solve | research (sub-workflow) | frame phase: SOTA trigger |
| research | solve / build | architecture question → solve, impl-ready → build |

## References

| Topic | Detail SoT |
|-------|------------|
| WebSearch / WebFetch | built-in tools |
| Knowledge processor, filing a larger result | `skills/knowledge_processor/SKILL.md`, `larger-results.md` |
| Task status update | `skills/task_status_update/SKILL.md` |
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

`on_fail` per step: `block` (fix + retry), `warn` (`--complete --force` + reason),
`skip` (auto `warn_skipped`), `escalate` (pauses, user decision). Cross-session
resume surfaces active workflows at session start (`--boot-context`).

Full CLI + path-routing + extension API (`--guard` / `--handoff-context`) +
multi-machine constraint + skip-eligible list:
`framework/workflow-engine-cookbook.md`. Operational invariant:
`agents/buddy/operational.md` §Workflow engine.
