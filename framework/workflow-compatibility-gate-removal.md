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

## Code review rounds past the engine cap

The build (`c73d8446…` to `efcc1dc3…`) and fix (`3b0d19fd…` to `3ac937f9…`) definitions change two sentences of their
code review step: further re-reviews run while the open blocking findings fall, at most 9 runs (not "at most two"), then the user is asked;
past the cap of 3 runs a retry takes `override:` while the open findings fall, as every other step,
and `at-the-cap:` once the loop's limit is ruled on. The stop at 9 runs, the ruling record, steps, order, routes, gates,
predicates and variables are unchanged. A retained run takes the current text at its next retry. Both edges
also exist from each earlier generation that reached the previous definition directly. Upgrade-only: the earlier engine
refuses `override:` on this step.

## Fix rounds without the effort budget

The build (`efcc1dc3…` to `87c4ca44…`) and fix (`3ac937f9…` to `33dc4102…`) definitions change what a fix brief's `## Round`
block names: the round and whether the open blocking findings fell, no longer the task's effort budget, which counts
added work outside a review loop only (`agents/buddy/delegation.md` §Cumulative effort). Steps, order, routes, gates,
predicates and variables are unchanged; a fix brief already written keeps its block. Upgrade-only, also from each
earlier generation that reached the previous definition directly.

## Interview on undecided ways

The build definition (`87c4ca44…` to `03e2dea2…`) changes the text of `interview`: every way
nobody decided gets its purpose, two other ways and a reasoned choice in the build record; an older document replaces a row
only with its approved passage that names this way; a missing purpose is asked for, a missing yes is not. `brief-signoff` opens the source of each Need and each `yes` and returns a brief that
cites a way, a question or the start order. Steps, order, routes, gates, predicates and variables are
unchanged. A completed `interview` or `brief-signoff` keeps its evidence; a pending one takes the current text. Edges also exist from each
earlier generation that reached the previous definition directly. Upgrade-only: the earlier text let a reference close the
step.

## Spec Board leaves low findings open

The spec_board definition (`98f19c04…` to `fa074fda…`) fixes the findings `skills/spec_board/post-pass.md` §6 names, every one above
`low`, no longer all grades; a low is listed. `fix-findings` is no longer required: with nothing above `low` open the spec
does not change, its completion check could not pass, and the step is skipped with that reason. Steps, order, routes,
predicates, gates and variables are otherwise unchanged. A completed step keeps its evidence; a pending one takes the
current text. Upgrade-only, also from each earlier generation that reached the previous definition directly: the earlier
text demands the fix of every grade.

## Solve draft taken back

A solve definition (`f6f0df1a…`) that made one light Council round the standard was never released and is replaced by the definition before it
(`f65912d9…`). No run was started on it. Steps, order, routes, predicates, gates and variables are the same in both; a pending step
takes the restored text, which asks for more, not less. Upgrade-only.

## The user's yes before anything is written

The build definition (`03e2dea2…` to `3a79f226…`) gains the step `clarify`: after `interview` on standard, authority-only and full, first on
standard-implementation-only. It closes only with evidence quoting the user's yes to what they get and what is left out; `spec-write` writes
from that. The solve definition (`f65912d9…` to `2f06a403…`) puts the same act into `refine`, which now requires evidence too. Other steps,
their order, gates, predicates and variables are unchanged. A completed step keeps its evidence. A retained build meets `clarify` once at its
next step: an earlier yes to the same content is quoted, otherwise the user is asked; a retained sub-build passes it by its guard. An
unfinished solve still needs its creation-bound definition. Upgrade-only, also from each earlier generation that reached the previous
definition directly: the earlier text lets a run go on without the user.

## The project's own words in the clarifying talk

The build definition (`3a79f226…` to `f77bdfd0…`) and the solve definition (`2f06a403…` to `36e9a35f…`) count one more thing among what the user
decides in `clarify` and `refine`: what a word means that can mean two things, or is used otherwise than in the project's `GLOSSARY.md`, where the
result depends on it; a settled term goes into that file. A point stays open where the user's words and a text they approved disagree. Steps, order, routes, gates, predicates and variables are unchanged. A completed step
keeps its evidence; a pending one takes the current text. Upgrade-only, also from each earlier generation that reached the previous definition
directly: the earlier text does not ask about words.

## Effort follows what is found

The definitions build (`f77bdfd0…`), fix (`33dc4102…`), review (`1c3af35a…`), spec_board (`fa074fda…`) and solve (`36e9a35f…`) change texts only
(their successors are the entries of `workflow-compatibility.yaml` that name this section's file last). A re-review runs after a heavy finding, not while
findings fall; the same guarantee failing again after its repair goes back to the design; the stop at 9 runs stays. L1 and the standard spec
board name smaller teams, a delicate decision gets one critic, instruction text one reading. The safety floors, with the L2 and Deep teams, are unchanged, and
public contract, schema and data migration still reach Deep. The spec_board route `standard` gains the existing optional step
`delta-verify`, the look after a heavy finding; a run past its depth choice keeps the route it chose and does that look in `fix-findings`. Other steps,
order, routes, predicates, gates and variables are unchanged. A completed step
keeps its evidence; a review already dispatched is finished with its team; a pending step takes the current text. An unfinished solve
still needs its creation-bound definition. Upgrade-only, also from each earlier generation that reached the previous definition directly: the
earlier text orders checks the current one no longer asks for.

## Building starts in a chat of its own

The build definition (`46548fe6…` to `20c09d2b…`) changes the text of `phase-prepare`, the solve definition (`25ff31c9…` to `59279e6d…`) the
text of `write-artifact`: the chat that held the talk completes the files, leaves the step open and starts a building chat that goes on with the same
run (`agents/buddy/chat-cuts.md`). Steps, order, routes, gates, predicates and variables are unchanged. A completed step keeps its evidence; a retained
build that is past `phase-prepare` goes on in its chat, one before it takes the current text. An unfinished solve still needs its creation-bound
definition. Upgrade-only, also from each earlier generation that reached the previous definition directly: the earlier text keeps building in the chat
of the talk.

## A map of the open decisions comes first

The build definition (`20c09d2b…` to `61c8f7a6…`) changes the text of `clarify`, the solve definition (`59279e6d…` to `7c40604b…`) the text of `refine`:
each first checks whether an open decision map holds the work back, or whether a decision is open that several parts hang on
(`skills/decision_map/SKILL.md`); an answer a map holds is linked, not copied. With a new map, `refine` completes on the user's yes to its goal, the map and the
first free part. Steps, order, routes, gates, predicates and variables are unchanged. A completed step keeps its evidence; a retained run that is past the
step does not go back to it, one before it takes the current text. An unfinished solve still needs its creation-bound definition. Upgrade-only, also from
each earlier generation that reached the previous definition directly: the earlier text does not ask for the open decision.
