# 02 — Architecture

Forge has three capability owners and a small shared foundation. The boundaries
follow responsibilities, not directories. A skill, helper and host adapter can
cooperate without becoming one universal workflow.

## High-Level

```mermaid
flowchart TB
    Entry[User goal and workspace rules] --> Continuity[Knowledge and continuity]
    Entry --> Reasoning[General reasoning]
    Entry --> Development[Software development]
    Development --> Continuity
    Development --> Reasoning
    Continuity --> Shared[Scope, authorization, evidence and host adaptation]
    Reasoning --> Shared
    Development --> Shared
    Shared --> Host[Existing agent host and workspace files]
```

| Capability | Owns | Needs |
|---|---|---|
| Knowledge and continuity | Capture, retrieval, validity, navigation, save and resume | Authorized scope and accessible owners |
| General reasoning | Frame, Bedrock and Council | A supplied problem, context and the selected method's host capabilities |
| Software development | Tasks, plans, specs, implementation, tests and release | Continuity and whichever reasoning methods the work selects |

The [capability contract](../framework/capabilities.md) is the complete ownership
inventory. The shared foundation does not decide a consumer's topic taxonomy,
storage policies, operational approvals or domain meaning.

## Buddy as Orchestrator

Buddy is the conversational entry. It reads the active workspace's intent and
rules before choosing how to work. Where Buddy is
[switched on](05-installation.md#two-switches), a project that does not select
software development takes the minimal on-demand start.

On-demand work follows local rules. Forge methods run when you ask for them, and
Buddy starts Bedrock or Council himself when their trigger applies. Installing a workflow engine, finding a task file or working in a
folder containing scripts does not select a software workflow. Selection belongs
to [workflow selection](../framework/workflow-selection.md).

Every session in which Buddy starts runs its whole start before the first answer, whatever the size of
the first request. Every such start runs the
[start sequence](../agents/buddy/boot.md): orientation, a check for remote updates,
workflow selection, and the [framework invariants](../framework/invariants.md), the
rules that hold in every project. The selected mode continues in
its own unit: the [on-demand start](../agents/buddy/boot-on-demand.md) loads relevant continuity, checks pending recovery
and resumes the named handoff; the [software start](../agents/buddy/boot-software.md)
adds the selected development context. When a restricted scope or host limit blocks a
step, the orientation line notes it in a word, such as `remote unchecked`; only an
instruction file that could not be read opens the first answer with a notice. No start silently updates shared framework sources while sessions use them.

## Knowledge and continuity

The [Knowledge Processor](../skills/knowledge_processor/SKILL.md) owns semantic
judgment: what is useful, where it belongs, what it corrects and what must be read.
It maintains useful knowledge during work and reconciles it at save.

The [continuity helper](../framework/continuity.md) owns protected file operations.
It captures a coherent same-scope snapshot, compares the baseline before publishing
and records recovery information for interrupted multi-file publication. The model
reasons outside the lock. A stale baseline requires fresh reconciliation.

Project knowledge stays with its project; Forge keeps no facts about the person.
Same-scope protection is not a global transaction across
repositories, and cooperating locks cannot exclude an external editor.

## General reasoning

Frame clarifies the problem; Bedrock examines its foundations; Council compares
perspectives. Their contracts accept supplied context without a Git repository,
software task or stored profile.

Most delicate decisions get one independent critic; a full Council is for a choice
with several viable ways that is hard to reverse and touches several components, or
that falls under a fixed floor ([gate](../skills/council/SKILL.md)).

Independent Council modes separate member analysis from consolidation. Complete
reports reach the Chief before consolidation; Buddy retains decision ownership
and checks consequential source claims. Agreement does not prove correctness.
Host permissions determine whether isolation is enforced or protocol-based.

A useful result may remain inline. Persisting it is caller-owned and authorized
separately; saving a proposal does not turn it into an accepted decision.

## Workflow Model

Software development adds explicit runbooks and mechanical state. The build
runbook organizes specification, preparation, execution, verification and closeout;
other runbooks handle open solutions, defects, research, review and documentation
rewrites; save and housekeeping are common to all work. Their gates apply to selected
work, with proportionality defined by the process map.

The plan engine validates project planning data. The workflow engine interprets
selected workflow definitions, progress, routes and evidence. Neither is a scheduler
or a background worker: an agent or user must invoke it.

[Development continuation](../framework/development-continuation.md) binds exact
selected runs and checks to the common handoff. Restore inspects current state
without advancing or unpausing it. Summaries are not authoritative engine state.
Local `.workflow-state/` is gitignored; pushing a handoff does not transport it.

## Tier Model

| Layer | Responsibility |
|---|---|
| Entry instructions | Who Buddy is, where the framework lives, and what to load at start |
| Framework invariants | The rules that hold in every project, read before the first answer wherever Buddy starts |
| [Standing rules](../framework/standing-block.md) | A short set that holds every turn, delivered at session start and again after compaction (on Codex and OpenCode the agent rereads them when the second `AGENTS.md` line asks for it) |
| Operational instructions | Working and delegation rules for the selected capability |
| Skills, references and protocols | Detail loaded when the current action needs it |

This is a loading discipline, not a separate permission system. Platform permissions
and consumer rules still govern tools and data access. More loaded instructions do
not guarantee better adherence.

## Skill Model

Skills share one format. Frontmatter supplies discovery metadata, while the body
and referenced material define execution. [Skill anatomy](../framework/skill-anatomy.md)
is the contract; the [skill map](../framework/skill-map.md) is the inventory.
Generated wrappers forward to canonical files rather than copying policy.

## Hooks (Mechanism)

Shared Git hooks provide commit-time checks when installed in the active repository.
On Claude Code the plugin's SessionStart hook starts Buddy; on Codex and OpenCode the
project's `AGENTS.md` line asks for the `forge:boot` skill. Forge runs two tool-event hooks, both
`PostToolUse` and on Claude Code only: one on `Bash` names the file holding a command's output when the host moved it
there, one on the desktop app's drawing guide adds Forge's steps for a picture. They check and block nothing. It
has no `PreToolUse` or `UserPromptSubmit` hook; Codex and OpenCode run no Forge tool-event hook.

Protocol requirements, mechanically validated structure and observed host behavior
are different evidence classes. See [host integrations](07-tool-integrations.md)
and the [enforcement registry](../framework/enforcement-registry.md).

## Extension Points

Extend the owner of the responsibility: a method in its skill, continuity semantics
in the Knowledge Processor, protected storage in the continuity helper, host loading
in an adapter. Keep consumer domain policy local. Review the selected dependency
closure when adding a method or installation profile dependency.

Next: [Repository map](03-repository-map.md) · [Core concepts](04-core-concepts.md).
