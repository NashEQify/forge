# Workflow compatibility — removed review checks and task-file upkeep (build and fix)

Edges of build, fix, spec_board, solve: removed review checks, task-file upkeep, instruction text.

The build and fix definitions lost obligations that caught no defect. Steps, ids, order,
routes, variables and the review adoption check are unchanged. Removed:

- the four `file_content_check` leaves on the verdict in the code review steps (build `code-review-board`, fix
  `code-review`) and the step text naming those lines;
- in build `mca-implementation` and fix `fix-execute`, the mandatory `instruction_authoring` call and the read-path
  record for instruction text;
- in fix `root-cause`, `code-review` and `commit-deploy`, the stop on a second verified failure and the independent
  counterexample on the outgoing diff; the class witness stays.

| Retained obligation | Interpretation on the current definition |
|---|---|
| Completed steps | Keep their evidence; nothing is replayed. |
| A code review step in progress | Completes on the adoption check alone; a verdict without the former lines is not refused. |
| An in-progress fix with a recorded recurrence | The class witness still runs red on both triggers; no counterexample is owed before the push. |
| Pending steps | Take the current text. |

The edges are upgrade-only, from each earlier generation that can reach the current definition directly.

## Task file at phase boundaries

The next generation adds to the phase-boundary steps of build (`workflow_phase=` specify, prepare, execute, verify,
close) and fix (specify, execute, verify, close): bring the task file's steps and `Not yet` up to date with what
the last phase changed (`agents/buddy/operational.md` §Post-Action Obligations). Nothing else changes. Completed steps
keep their evidence; a phase step that runs on the current definition updates the task file. Its edges are
upgrade-only, from each generation above and the one before it.

## Spec Board reviewer protocol

The spec_board definition's step texts name the merged reviewer protocol (`agents/_protocols/reviewer-base.md`,
§Checked scope) instead of `reviewer-checked-scope.md`. Nothing else changes; completed steps keep their evidence.

## Solve review of instruction text

The solve definition's `validate` step (`922afe6e…` to `f65912d9…`) now says which existing class instruction text
takes (`code`) and which review and readings stand behind it (`framework/agent-autonomy.md` §Review of instruction
text); `write-artifact` names the current-text reading. Steps, order, routes, predicates, gates, variables and the other classes are unchanged. A completed `validate`
keeps its evidence, also one that recorded instruction text as `architecture-decision`. The edge lets a retained run be
observed; an unfinished run still needs its creation-bound definition before it progresses. Upgrade-only: the earlier
text names no review for instruction text.
