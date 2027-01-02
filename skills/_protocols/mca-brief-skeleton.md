# Implementer brief — task <id>: <goal>

<!-- Copy this file into the work unit's records as the brief. At build signoff the brief opens with the
`brief_contract` frontmatter (`---` block, mca-brief-template.md), and the heading above follows the frontmatter's
closing `---`. Fill every slot; a slot that does not apply keeps its one-line `n/a` or `None.` form with the reason.
What each slot means: skills/_protocols/mca-brief-template.md. Delete this comment. -->

MODEL: <model> (<role row of framework/models.md>)
Serves: <the spec rule (section or ID)> and <the acceptance line (AC-n)> this order serves, or `no spec governs <component>`
(owner: agents/buddy/operational.md §Phase 1: RECEIVE)
Size: goal: <the one user-facing goal, one sentence>; brief <bytes> bytes (`wc -c`), with the files it tells the
implementer to read <bytes>, against a third of the implementer's window (<window> tokens, about 3 bytes each);
past it: split by goal, narrow the files to read, or cut the goal into steps that each end in a commit
Cut: <n> sections — <each boundary's reason: dependency, integration risk or a live consumer>; runnable between sections: <only if something live consumes the path, else no: superseded structure and its tests are deleted>
Review: <once at the end of the task | per section because <safety floor>>; this round <joins the open package | goes live alone because <the user's reason>>
Gate: per section <the section's own tests + the checks of what is live at that point, each with what it protects>; once at the package end <the selected set; the test suite where a safety floor or what every test runs on is touched, by the full gate's runner; of acceptance or container cases only those the change touches, each with its reason; the full gate on the live path; a project gate only at its own moment and by its runner, and where it demands more than the change can break it still holds and its correction is proposed> (skills/_protocols/mca-brief-template-verification.md §Verification-gate cadence)
Report: <path of the report file> (skills/_protocols/mca-dispatch.md)

## Approved acceptance (read-only)

<Copy the block from the task file (skills/_protocols/approved-acceptance.md), then run
`python3 $FRAMEWORK_DIR/scripts/consistency_check.py --check brief-acceptance --brief <this file>`.>

## Implicit-Decisions-Surfaced

```yaml
implicit_decisions_surfaced:
  # locked: `yes — <source>` names approved acceptance, an approved spec, Solve, Council, ADR or intent passage, or
  # `user: '<words that choose it>'` (more: template, decision classes §4); the task's text beyond these, a question or an
  # idea is none. Otherwise no-NEEDS-LOCKING (Buddy decision: <choice>, over <other way>: <why it misses the need>)
  # | no-but-derivable (<why>) | n/a (<why>).
  schema_and_contract:   {locked: "<status>", value: "<decision>"}
  error_and_stop:        {locked: "<status>", value: "<decision; at an open point (agents/main-code-agent.md §Stop conditions): the slice ends | the rest is built>"}
  layer_discipline:      {locked: "<status>", value: "<decision>"}
  structural_invariants: {locked: "<status>", value: "<decision>"}
  vision_alignment:      {locked: "<status>", value: "<decision>"}
  other: []
```

<Below the template's trigger: replace the block by one sentence why it is not enumerated.>

## Complexity-Tracking

| Addition | Need | Simpler alternative it beats |
|---|---|---|
| <layer, abstraction, dependency, store, option, guard; also each one the task or an older Solve names> | <the words that require it, copied, not only "AC-n": the acceptance result, the shown failure, the named consumer, or the user on what it is for; else `not yet: <task>`, or `asked: what do you want to do with <outcome, the way not named>?`, or for a way the user ordered or wished, neither chosen nor confirmed, that the goal does not need `asked: is <way> a requirement, or only <need>?`> | <the more direct way, and why it misses that need> |

<Nothing added: `None.` instead of the table. What is a need, what is decided (then the cell reads `decided: '<words>'`)
and what is neither, such as the text or question that proposes the way: owner
framework/spec-engineering-implementation-specs.md §Convention: §Complexity-Tracking.>

A row with `asked` or `not yet` is not built; the rest is. An addition not listed here is dropped, or reported in the
return with a proposed row.

## Acceptance-Criteria

| Criterion | Obligation | Test |
|---|---|---|
| AC-<n> | <what the implementer does for it> | <test name, or the command that shows it> |

## Tests

<!-- The tests the implementer writes: these and no others (skills/_protocols/mca-brief-template-verification.md
§Tests the brief orders). -->
- Limit: one test per behaviour the change promises, one reproduction failing at BASE per defect, none for unchanged
  behaviour; an edge case only with its reason: AC-N states it | went wrong in use | loses data | wrong money | foreign access | outage (owner: skills/_protocols/mca-brief-template-verification.md §Tests the brief orders)
- <test name> — <the behaviour it covers> — relied on by <whom>; cases: <the cases that change an assertion>
- External input: <input>, <variant>: sample <path>, recorded by <run or command>, copied with secrets and personal
  values replaced by the same form | check <command>, run on the case data, result in the return | unchecked <reason>   # or: none (owner: skills/testing/test-design.md §Execution-faithfulness)
- Unchanged: <behaviour> — guarded by <existing test> | unguarded
- Run: as the `Gate:` line says; the selected set: <test files edited or exercising what changed>; unrun: <what stays out>

## Stop limit

```yaml
stop_limit: {product_paths: [<glob>], product_lines: <N>}
```

## Scope

- Pays into: <the objective of `intent.md` quoted as it stands at dispatch (after a user correction, the corrected
  text, not the design it replaced); what this brief's output is, who uses it at what cadence, which part must be
  exact and which may stay coarse, how it moves that objective, and one case where this brief's measure and the
  objective part. A brief that moves no part of it is not dispatched (owner: skills/spec_authoring/SKILL.md §Phase 3).>
- First running output: <the first user-visible output, end to end on real data, and the date it is due; if this brief
  deepens a design while it is missing, why>
- Implementer: apply this before a substantive implementation choice. Hold the dependent choice on unresolved intent
  and report it to the commissioner (owner: framework/invariants.md §Intent-driven).
- Files: <the files and sections to change>
- Interface: <look contract, experience contract and the chosen draft the spec or task file names: read them, build what the draft shows; where a contract records a requirement or a later decision, the contract holds> | none
- Not to touch: <adjacent files, fields or symbols where the same pattern would apply>
