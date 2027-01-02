# Capability ownership and composition

One repository/distribution, plugin and release carries three independently
usable capabilities. Physical folders are not the capability boundary. The plugin
(Claude Code, Codex) and the setup's boot skill (OpenCode) make all three available;
neither selects a software workflow.

| Capability | Owns | Depends on |
|---|---|---|
| Knowledge and continuity | Scoped capture, retrieval, validity, navigation, common save/resume/housekeeping | Shared scope, authorization/evidence and host adaptation |
| General reasoning | Council, Frame, Bedrock, independent transport and consolidation | Supplied problem/context, shared evidence and host agent capabilities |
| Software development | Task/plan/spec/code/test/release processes and exact engine state | Continuity and selected reasoning methods |

The small common substrate owns location/privacy, authorization, evidence, host
adaptation and setup. It does not absorb topic policy or engine
interpretation. Users retain one conversational entry and their current folders.

## Live authority and dependency inventory

| Surface | Owner / classification |
|---|---|
| `scripts/user_scope.py` | The project activation line and the boot entry |
| `skills/knowledge_processor/SKILL.md` | Continuity semantic lifecycle authority, required |
| KP modes | Continuity routing specializations; no independent policies |
| KP concepts reference | Explanatory only; `skills/knowledge_processor/reference/knowledge-store-forward.md` is historical, not required execution |
| `framework/continuity.md`, `scripts/continuity.py` | Required protected snapshot/publication/recovery interface |
| `agents/buddy/boot-on-demand.md` | Common minimal entry; conditional selected-domain restore |
| `agents/buddy/boot.md`, `boot-software.md`, `operational.md` | Development boot/composition; delegates on-demand early |
| `framework/context-and-loading.md`, Buddy context rules | Loading/composition; forward lifecycle to KP |
| Save and housekeeping `WORKFLOW.md` | Common direct entrypoints, no engine prerequisite |
| Save/housekeeping `workflow.yaml` | Development compatibility adapters for already tracked runs |
| `framework/development-continuation.md`, corresponding helper | Development selection, binding/export/restore and checks |
| `scripts/workflow_engine.py` | Development state semantics/locking; summaries are display only |
| Council/Frame/Bedrock skills and references | Required selected generic method contracts |
| Council member/adversary/chief roles | Required for selected independent Council modes |
| Dispatch/isolation/plan/evidence/consolidation/discourse protocols | Required as invoked by selected generic methods; relative to execution root |
| Role checked-scope protocol | Required generic reviewer evidence discipline: checked paths, tested assumption, evidence per finding |
| Development caller examples, build/solve paths, ADR helpers | Conditional on explicit development caller; not standalone prerequisites |
| Historical spec citations | Design attribution, not runtime loading requirements |
| Skill/router/role generators and generated adapters | Thin discovery/host forwarding, no lifecycle algorithms |
| `scripts/forge_setup.py`, `framework/installation-activation.md` | Shared setup and source-update boundary |
| Release synchronization | Distribution inclusion; retain supported old routes |

The plugin ships the whole tree except what only Forge's own development uses (`docs/` records, the feed); there is no per-capability selection, plugin registry
or independent release. Every path reference in the instruction owners resolves
(`tests/capabilities/test_reference_resolution.py`).

## Entry and result contracts

Common save/housekeeping and generic methods are directly discoverable; the engine
router remains for explicitly selected development. A nonsoftware method never
creates a task/build simply to reason. Supplied context is sufficient without Git. Independent Council uses private temporary complete transport before
Chief consumption; final output remains useful inline. Persistence is caller-owned,
requires authorization, and never turns a proposal into an accepted decision.

Consumer entry files retain concrete intent, navigation, storage rules, language,
authorization and domain meaning. General algorithms point to their canonical owner.
Personal, import-heavy workspaces and separate technical repositories share these
contracts; their different content organization is intentional, not a framework fork.
