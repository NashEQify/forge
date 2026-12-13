# Spec Engineering — rule placement

Step-loaded unit of `framework/spec-engineering.md`. Read it when writing or amending an implementation spec, when
writing a task that implements one, and when acting on the stale tasks a spec change reports.

### Every normative rule has an ID and a place

A **rule** is a normative statement of an implementation spec that code must meet: a MUST, a required behaviour, a
limit, an invariant. What counts as one rule is the project's choice; each rule carries a stable ID and a place:

- **covered:** a task lists its ID in `covers` (`framework/task-format.md`);
- **gap:** the spec records that no task builds it and why;
- **deferred:** the spec records that it is built later and why (beyond the current scope or milestone).

A rule marked `dropped` needs no place. A rule marked `gap` or `deferred` that a task lists in `covers` is a
contradiction and an issue: once any task builds a rule, it is not a gap. A cross-cutting rule is placed per task
(§Cross-cutting rules).

The place lives on the task, not in the spec: the spec stays free of planning, and each assignment has one home. Gaps
and deferrals have no task, so the spec carries them; a marker names no task except as the free text of `ends:`.

**IDs are stable and unique within their spec.** An ID is never renumbered and never reused in its spec. A changed
rule keeps its ID. A dropped rule keeps its ID and its marker, marked dropped with the reason, so a task or test that
names it still resolves. The ID form is the project's choice (section numbers such as `9.11`, prefixed IDs such as
`R-7`). A `covers` entry names a rule of the task's `spec_ref`; a rule of another spec is written `<spec>#<ID>`, with
the spec's path under `docs/specs/` (`platform.md#4.1`). Entries are strings: task YAML quotes IDs that read as
numbers (`covers: ['9.2']`).

Scope: implementation specs. A spec with `Category: reference` carries no markers. A `§Mechanism-Lifecycle` section
is one rule with one marker, and its place derives from its cells (`skills/_protocols/mechanism-model.md` §Scope and
placement): covered when a task lists the section's ID in `covers` and each task a `task-N` cell names lists it too;
deferred when every cell is `beyond-MVP`. Its marker carries no `gap` or `deferred` of its own.

### Marking rules in the spec

One marker per rule, as an HTML comment, so the rendered spec stays readable and a check can read it:

    <!-- rule: 9.2; class: core -->
    <!-- rule: 9.11; applies-to: core -->
    <!-- rule: R-12; applies-to: core; gap: work limit not modelled yet; ends: the measurement task -->
    <!-- rule: R-7; deferred: beyond the MVP milestone -->
    <!-- rule: R-3; dropped: replaced by R-9 in v2.1 -->

After the ID, `key: value` pairs separated by `;` (values contain no `;`): `class` and `applies-to` (each one or more
classes, comma-separated), then at most one of `gap` (with optional `ends:`, the event that ends it), `deferred`,
`dropped`, each with its reason. In a spec that has any `applies-to` rule, every rule carries `class` or
`applies-to`; a rule that belongs to no class writes `class: none`. Classes are scoped to their spec.

A marker on the line under a heading covers that section down to the next heading of the same or a higher level; a
marker after a paragraph covers that paragraph. A rule's text is its extent without the nested extents that carry a
marker of their own.

### Cross-cutting rules

A rule that applies to every component of a class (all cores, every endpoint) is marked `applies-to: <class>`; a
component's rules are marked `class: <class>`. A task that builds a component of class `<c>` (its listed rules of
that spec carry `class: <c>`) lists each rule of that spec marked `applies-to: <c>` in `covers`, unless the rule is
marked `gap` or `deferred`. A new gap is the user's decision: a spec rule is not built. A done task that misses such a
rule is followed by a new task that lists the rule together with a `class: <c>` rule of that component; a task for
another component does not count. Placing tasks are open and `done` tasks; a superseded, wontfix or absorbed task
places nothing. Purpose: the component's task
is where such a rule is built or forgotten (a component built without the spec's "use all cores" and work-limit rules
is the case this catches).

### Placement at a spec change

A new spec's rules are placed when its tasks are created, before the first build on it; after the last task of the
decomposition, each rule ID no task lists and no marker places gets a task or a gap (the user's call).

In an amendment, a new rule gets a new ID and its place in the same change; a changed rule keeps its ID. A rule is
**changed** when its text or its marker changes, a dropped rule included; a marker change that only adds or edits
`class` is not a change of the rule. Stale, with archived tasks included, are:
- each task whose `covers` lists a changed rule;
- for a new or changed rule marked `applies-to: <c>`, each task of class `<c>` that does not list it; for a rule
  newly marked `class: <c>`, each task that lists it and does not list every `applies-to: <c>` rule of that spec
  (a rule marked `gap` or `deferred` is never required).

An open stale task is adjusted (an acceptance change goes to the user, `skills/_protocols/approved-acceptance.md`
§Change, resume and re-brief; a dropped rule leaves its `covers`). A done stale task is never rewritten: it is
reopened (`task_status_update`) or followed by a new task covering the rule (`task_creation`). The report of stale
tasks names each task's `feature:`, so the user sees which capabilities the change reaches.

When Buddy adjusts an open stale task, or adds a new rule to an open task's `covers`, he re-applies the size rule
(`skills/task_creation/SKILL.md` §1.8) to the grown task in the same change and sets its `effort` to the result: an L
or XL task is split into tasks that share its `feature:` (an acceptance change goes to the user), or its MD body
states in a `## Size` section why it stays whole. `plan_engine --validate` warns `DECOMPOSE` for an open L task
without that section and for every open XL task. Purpose: else successive spec changes grow an open task, unnoticed,
into the work log the size rule prevents.

### No-retrofit boundary

A spec without markers stays as it is until its project adopts the convention for the whole spec in one change; an
amendment to an unmarked spec adds no markers.

Source: BMAD-METHOD (MIT License, © 2025 BMad Code, LLC); spec-kit (MIT License, © GitHub, Inc.); Superpowers (MIT
License, © 2025 Jesse Vincent); Forge's register of adopted methods.
