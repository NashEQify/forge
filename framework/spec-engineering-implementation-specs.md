# Spec Engineering — implementation-spec conventions

Step-loaded unit of `framework/spec-engineering.md`. Read it when authoring or reviewing a spec that prescribes code
(public interfaces, a new container or component, added structure), when deciding where knowledge of a change or of
model and method work belongs or which file may lead (at spec-write and at close), when writing an implementation or
fix brief, when the route decision counts two or more deliverables or a change spec passes 12,000 bytes, and when
review traces a diff back to its §Complexity-Tracking rows.

### Convention: spec carriers

One leading home per claim (`skills/knowledge_processor/write.md` §3 names the owners outside these carriers). A
change's specification, model and method work included, lives here:

| Carrier | Holds | Lifetime |
|---|---|---|
| Change spec: the task's acceptance, brief, plan, design note, and its build folder | What this change does and how, including its matrix of promised behaviours; the task file holds goal, acceptance, work state and links | Binds the work and its state, never a claim that outlives the task; kept unless the project's `docs/STRUCTURE.md` deletes build folders at close, after promoting their content and moving what stable files cite |
| Tests | The behaviour itself, case by case, as the executable spec (`skills/testing/SKILL.md` §Test design from the change) | Permanent, maintained with the code |
| Durable spec: the spec at `spec_ref`, its L1+ sections, and the UX contracts and architecture spine its header links (`skills/ux_authoring/contracts.md`, `skills/_protocols/architecture-spine.md`) | The authority for what it defines: behaviour at the level of its contract, contracts between independently built units, invariants and decisions, mechanism models, UX contracts, limits a test only samples, the short why of non-obvious choices, what the system must not do beyond the tested cases, and for a domain fact how the system represents it, pointing to the fact's leading home | Permanent. Code follows it (`code-spec-fit`); the spec-drift check runs when spec-defined behaviour changes |
| ADR | The full why of a choice that passes `skills/documentation_and_adrs/SKILL.md` §ADR-discipline triple; the rule is read in the block | Permanent; superseded, never rewritten |

- **What leads:** the durable spec, the ADR, the intent for purpose (`framework/intent-tree.md`) and the owners §3
  names. A task file, build folder, draft or annex never leads: no register or navigation route names one as the
  leading source; a stable file links it only as evidence.
- **Not restated.** Cases that tests pin are not repeated in the durable spec as prose.
- **At the decision, in place.** A decision tests cannot hold reaches its leading text first, when it is made
  (`agents/buddy/operational.md` §Post-Action Obligations; at the latest before close): a block (Binds, Rule, one-line
  Why, Settled; spine §Format, where Prevents is the Why) rewritten where it stands, never appended
  (`skills/_protocols/spec-amendment-discipline.md` §Amend in place); a missing text starts with it.
- **Readers.** `code-spec-fit`, the spec-drift check, rebuild-readiness and the retroactive spec update read the
  durable spec, the last two with its tests.
- **No retrofit.** New specs and amendments follow this; existing specs are not rewritten to it.

Source: Superpowers (MIT License, © 2025 Jesse Vincent); spec-kit (MIT License, © GitHub, Inc.); BMAD-METHOD (MIT
License, © 2025 BMad Code, LLC); Forge's register of adopted methods.

### Convention: one goal per change

A change works toward one user-facing goal, and its change spec states that goal in one sentence. Two goals means two
or more deliverables that could each be reviewed, tested and shipped without the others; the layers, files and steps
of one result are one goal.

Cut contract text spanning multiple specs by the same one-goal rule. Write and review each part with its
corresponding code change so the contract and implementation can be checked together.

- **Split and defer.** A request with two or more goals keeps one goal for this change: the one the others build on;
  otherwise the one the request names first. Each other goal becomes its own task (`skills/task_creation/SKILL.md`)
  with the reason for the split in its notes. The split is offered before the spec is written:
  - when it moves a criterion of the approved acceptance out of this change, to the user, through the acceptance's
    own change path (`skills/_protocols/approved-acceptance.md` §Change, resume and re-brief);
  - otherwise to the caller, who is the user for a direct request (`framework/process-map.md` §Authorization: the
    scope changes).
  The answer and its reason go into the route decision's record; outside the build workflow, into the decision or
  state file of the record directory (`skills/_protocols/mca-dispatch.md` §The files).
- **Leading statements agree.** A change spec or brief quotes the spec sections and decisions it implements, each with
  its purpose in one phrase. Two that pull apart (a section's purpose against a constraint or a later decision) go to
  the user as one question quoting both before the brief is written; the brief never carries both for its delegate to
  reconcile. Purpose: a delegate resolves the conflict by its own reading, and a rule kept in force can quietly
  replace the section's purpose.
- **Size budget, a proposal and not a gate.** Its purpose: a long change spec hides a second goal and crowds the
  implementer's context. Of 40 recent session briefs, the single-goal ones measured 1,100 to 11,000 bytes; the one
  above 12,000 held two goals. When a change spec passes 12,000 bytes (`wc -c`), state its size to the caller and
  offer a split by goal or keeping it whole. The caller's choice stands; a kept spec records its size and the reason
  where a split's answer goes. A durable spec at `spec_ref` is not measured by this budget.
- **Fit to the delegate's context.** A brief is also cut so that its delegate finishes inside its context with room to
  spare: what it must read before it starts leaves most of its window for the work (reading the code it changes, test
  runs, a fix round). Before dispatch, the briefing agent adds up the bytes (`wc -c`) of the brief and of every file
  the brief tells the delegate to read and, for a session, of its boot units, and compares the sum with the delegate's
  context window as its host or the model's documentation states it, at about 3 bytes per token; when neither states
  it, the window assumed is written in the dispatch file. When the sum passes a third of the window, it splits by goal as above, or narrows the
  files to read to those the change touches; one goal that still does not fit is cut into steps that each end in a
  commit and a report. The brief's stop limit (`skills/_protocols/mca-brief-template.md` §Stop limit) counts what the
  delegate changed, not what it had to hold.

Source: BMAD-METHOD (MIT License, © 2025 BMad Code, LLC); Forge's register of adopted methods.

### Convention: interfaces & protocols (optional, recommended for implementation specs)

Implementation specs that define public interfaces SHOULD include an
"Interfaces & Protocols" section. It is not required; it gives readers one
overview of the public contracts the spec defines.

Contents (as applicable; the technologies in parentheses are examples):
1. **Request/response endpoints** — method, path, request/response schema (for example a REST API)
2. **Message channels** — channel or subject name, payload type, transport, publisher/consumer (for example NATS subjects with JetStream or plain transport)
3. **Code-level interfaces** — interface or protocol types, method signatures (for example Python protocols)
4. **Config files** — path, format, what they control

Section is a summary — detailed specification stays in each relevant
spec section. Goal: fast overview of public contracts defined by this spec.
A table per channel kind (name, payload, transport, publisher, consumer)
is a useful form for message channels.

### Convention: architecture diagram maintenance

If a spec introduces a **new container** (deployable unit) or a
**new component** (module inside a container), in the project's
repository:

1. Update `<project>/docs/architecture/workspace.dsl` (C4 model: element + relations + view)
2. Check/extend affected flow diagrams in `<project>/docs/architecture/flows/`
3. Extend `<project>/docs/architecture/module-flow-matrix.md` (new row/column)

The C4 model is single source of truth for system structure.
New specs that change structure without updating model create drift.

Consumer repos export C4 diagrams to their own deploy target
(e.g. via Structurizr + MkDocs). Pattern, not central service.

### Convention: §Complexity-Tracking for specs and briefs

Added code structure needs a stated need, as added process effort does
(Invariant 9). Every spec that prescribes code, and every implementation
or fix brief, carries a `§Complexity-Tracking` table with one row per
layer, abstraction, dependency, store, configuration option or guard the
change adds:

| Addition | Need | Simpler alternative it beats |
|---|---|---|
| <what, where> | <the words that require it, copied> | <the more direct option, and why it does not meet that need> |

- **Kinds.** Layer: a new module boundary, wrapper or indirection.
  Abstraction: a new interface, base class, registry, generic helper or
  second representation of one model. Dependency: a library, service or
  tool. Store: a database, data file or file format. Configuration option: a flag, parameter, setting or environment
  variable. Guard: a check, branch, fallback, retry or exception handler
  for a state other than the inputs and outcomes the acceptance criteria
  name; handling those is the requested behavior, not a guard. Calling
  existing code or following an existing pattern adds no layer or
  abstraction, but what the new code does still counts: a retry through an
  existing helper is still a guard.
- **Need.** Copy the words that require it: the result an acceptance
  criterion states, a failure demonstrated through the real entry point, a
  named consumer (caller, user or system in intent or plan), or the
  user on what it is for. The text or question that proposes
  a way is no need, nor is a condition not met today. Undecided and
  without a need, it is not built: drop it, `not yet: <task>`, or
  `asked: what do you want to do with <outcome>?`, the way not named.
- **Decided** is what the user chose by name in a message, or approved
  acceptance or an approved Solve, Council, ADR or spec passage settles by
  name. It is built and not reopened; without a need the cell reads
  `decided: '<words>'` and the purpose is asked once. A better way than
  one in approved acceptance goes back as a question. A question, an idea,
  the start order, silence, task text beyond his quoted choice and a rule
  nobody compared or approved decide nothing. Every other way, the user's
  idea included, is a candidate: compared by name, free to win, reported
  as your choice, never as the user's yes.
- **Nothing added:** the section reads `None.`, with no rows.
- **Where the rows go.** The spec holds the rows of its design; a brief
  carries the rows it implements plus its own
  (`skills/_protocols/mca-brief-template.md` §Complexity-Tracking, which
  is also the home of the stricter rule for fixes). Review traces the diff
  back to these rows (`skills/code_review_board/brief-and-team.md` §2 step 4).
- **Project-owned and extensible.** These rules are deliberately few. A
  project extends them in its own rules, for example with further kinds of
  addition or a dependency policy a row's need must meet; an extension adds
  to the rules and never removes the need column.

Source: spec-kit (MIT License, © GitHub, Inc.); Forge's register of adopted methods.

---
