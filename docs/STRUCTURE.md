# docs/ folder taxonomy

Rule doc for the `docs/` hierarchy. SoT for "where does what go".

## Repo topology (read first)

Two repos, one-way sync. **`forge_dev`** = private dev SoT (this
table describes its `docs/`). **`forge`** = public OSS mirror,
produced solely by `scripts/release-sync.sh`. The sync's exclude
list is the enforcement mechanism for "no internal operational
state in public".

What the **public mirror** carries from `docs/`: framework content
only (`docs/STRUCTURE.md`, `docs/architecture/`),
plus `docs/tasks/.gitkeep` and a hand-maintained `docs/plan.yaml`
**north_star stub** (no live milestones/tasks). The sync's exclude
list decides the rest.

## Durable

| Path | Purpose | Content | Public mirror |
|------|---------|---------|---------------|
| `docs/plan.yaml` | Programme SoT | north_star, operational_intent, phases, milestones | north_star **stub** only |
| `docs/STRUCTURE.md` | This file | Folder-taxonomy rule | yes |
| `docs/specs/` | Specs, tracked | Status in each header; `SPEC-MAP.md` is the register, `README.md` the folder's entry | no |
| `docs/decisions/ADR-<NNN>.md` | ADRs | Status, context, decision, alternatives, consequences | no |
| `docs/decisions/YYYY-MM-DD-<slug>.md` | Records below the ADR triple | Never lead | no |
| `docs/architecture/` | Architecture notes | Hand-written architecture reflections | yes |
| `docs/maps/<slug>.md` | Decision maps, one per undertaking | Goal, open and settled decisions, parts; leads while open, a record once closed (`skills/decision_map/SKILL.md`) | no |
| `docs/tasks/<NNN>.{md,yaml}` | Active tasks | Goal, acceptance, work state, links | no |
| `docs/tasks/archive/<NNN>.{md,yaml}` | Done tasks | Auto-moved by `task_status_update` step 5. WORM (frozen zone). | no |
| `docs/tasks/.gitkeep` | Convention marker | keeps the dir + convention visible | yes |
| `docs/doc-structure.json` | Structure check | Settings and ratchet baseline of `consistency_check --check doc-structure` | no |

## Working records (never authority)

What these hold is never the leading statement, and a stable file links them only as evidence
(`framework/spec-engineering-implementation-specs.md` §Convention: spec carriers). Their lifetime is the project's
choice, stated in its own `docs/STRUCTURE.md`; this default keeps them.

| Path | Purpose |
|------|---------|
| `docs/build/` | Build workflow state files and task records (`YYYY-MM-DD-task-NNN-slug.md`) |
| `docs/solve/` | Solve workflow state files |
| `docs/fix/` | Fix workflow state files |
| `docs/review/` | Review workflow state files (singular per workflow convention) |
| `docs/research/` | Research workflow state files |
| `docs/audit/` | Audit workflow state files (singular per workflow convention) |
| `docs/audit/handovers/` | Audit dogfooding docs as a sub-folder |
| `docs/docs-rewrite/` | Docs-rewrite workflow state files |
| `docs/reviews/` | Review-persona output (sub-folders `board/` + `council/`) — cross-workflow, hence plural |
| `docs/handovers/` | Cross-repo handover bundles, dogfooding reports |
| `docs/dogfood-learnings/` | Live session-dogfooding observations (internal forensics) |
| `docs/discoveries/` | Cross-repo discovery logs |
| `docs/tasks/<NNN>-{gates,delegation,test-plan}.*` | Per-task audit trail files |

Committed work records keep returns, decisions and reviews, not raw evidence
(`skills/_protocols/evidence-author-claims.md` §8.4); Git history keeps raw evidence removed earlier.

## Drift aliases (DO NOT use)

- `docs/spec/` (singular) → canonical `docs/specs/` (plural).
- `docs/plan/` / `docs/plans/` → canonical `docs/plan.yaml` (file, not directory).
- `docs/adr/` → canonical `docs/decisions/`.
- `docs/audits/` (plural) → canonical `docs/audit/` (singular).

`docs/review/` (singular) is NOT a drift alias: it is the review-workflow state-file path (like `docs/build/`);
`docs/reviews/` (plural) holds board / council output.

`consistency_check` check 9 (folder-taxonomy drift) warns on new paths outside this file.

## Override for consumer repos

A consumer repository may have its own `docs/STRUCTURE.md` extending or adapting this convention, its working-record
lifetime included. Skills that write (e.g. the `documentation_and_adrs` ADR path override) give a project-local
`STRUCTURE.md` priority over this default.

## Rationale

- **Auto-discoverable:** `docs/STRUCTURE.md` is the only lookup for "where does what go".
