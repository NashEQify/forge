# Workflow compatibility — the goal is doubted before the design

Edges of build and solve: step texts, evidence on two steps, the heading `## Bedrock` checked on three.

The definitions build (`28e6a6ab…`) and solve (`453f8280…`) get the goal from the skill `bedrock_drill` before a way is planned
(`skills/bedrock_drill/SKILL.md` §When it is due). In build this stands in `interview`, and in `clarify` where the record
holds no `## Bedrock` yet; `interview` now completes only with evidence, both only when the record holds that heading. The
four conditions `interview` had for the deep drill are gone. `brief-author` and `brief-signoff` give the architect the goal
and bring the lines that do not serve it to the user. In solve it stands in `frame-report`, which now needs evidence and the
heading, in place of the words "First Principles" in the record; `refine` asks again where the goal no longer carries an
approved point. Steps, order, routes, gates and variables are unchanged.

| Retained run | On the current definition |
|---|---|
| Completed steps, `interview`, `clarify` and `frame-report` included | Keep their evidence; no drill is run afterwards. |
| An open `interview` | Takes the current text, needs its evidence and the heading. |
| An open `clarify` | The same, also after an `interview` closed on the earlier text: the drill runs there. |
| A sub-build, or a build past `clarify` | Goes on. Without a goal from the drill the architect's order names as the reason that the run began before the drill was required (`agents/brief-architect.md`). |
| Unfinished solve | Still needs its creation-bound definition and does not go on after the update. |

Upgrade-only, also from each earlier generation that reached the previous definition directly: the earlier text closes
`interview` and `frame-report` without evidence.

## No earlier drill replaces the drill

The definitions build (`24acca47…` to `767f8234…`) and solve (`453f8280…` to `aa7a74e6…`) changed only in the `instruction:` text of
`interview`, `clarify` and `frame-report`: the drill is no longer left out by quoting an earlier drill with the user's yes; that
quote goes in at the root and is doubted. The user's words that name the content itself and a defect's former behaviour still
leave it out. Only a drill the same chat ran on the same order is taken over. Every call asks the same question and hands over the user's own words first (`skills/bedrock_drill/SKILL.md` §The call). A part the designer added that no reason carries falls out; what the user named or approved stays a question to them. Steps, order, evidence, checks, gates and variables are unchanged.

A completed step keeps its evidence, also where it closed on such a quote: no drill is run afterwards. An open step takes the
current text. A `## Bedrock` section the run already holds stands. Unfinished solve runs as in the table above. Upgrade-only,
also from each earlier generation that reached the previous definition directly.

## Real sessions in place of the readings

The definition solve (`aa7a74e6…` to `30958f91…`) changed only in the `instruction:` text of `write-artifact` and `validate`: for a loaded rule
that live work did not follow, real sessions in an isolated copy take the place of the reading of the current and of the new text
(`skills/_protocols/instruction-form.md` §Reproduce before rewriting). Steps, order, evidence, checks, gates and variables are
unchanged; a completed step keeps its evidence. Upgrade-only, also from each earlier generation that reached the previous
definition directly.

## A design before the build

The definition build (`767f8234…` to `f2e5081e…`) changed only in the `instruction:` text of `clarify`, `phase-prepare` and
`phase-verify`: after the user's yes `clarify` calls the skill `ux_authoring` for a change to a surface a person operates, and
where that shows drafts the step closes with the user's choice; `phase-prepare` does it where no draft is chosen yet, as in a
sub-build; `phase-verify` puts the built surface beside the chosen draft before the review. Steps, order, evidence, checks,
gates and variables are unchanged.

A completed step keeps its evidence. A run past `clarify` gets its drafts at an open `phase-prepare`; past that it goes on
without them, and `phase-verify` has nothing to compare. An open step takes the current text. Upgrade-only, also from each
earlier generation that reached the previous definition directly.

## Step texts that agree with their owners

Edges of build, fix, solve, review, research, docs-rewrite and spec_board. Steps, ids, order, routes and variables are unchanged.

| Definition | What its texts now say |
|---|---|
| build | `interview`: a conflict between specs is decided there, the existing spec is mended after the user's yes. `spec-write`, `board`, `phase-verify`: no reviewer before the next step's text is read by itself, because it holds the capture. `board-spec`, `code-review-board`: captured paths stay unchanged until the step is completed, not only until adoption; a review that ran too early is confirmed under a new capture; a small fix after a passing review takes Buddy's own verification report. `close-bookkeeping` reads the spec board's verdict too. `spec-drift-check` as the last step of a linked sub-run is completed, not skipped; the same in fix. `commit-deploy` completes a Solve of the same task that waits there. |
| fix | The same for `phase-verify` and `code-review`; `test-plan`: for instruction text the recorded case or a reading takes the test's place. |
| solve | `refine`: a delicate choice between ways gets its critic before the question to the user. `write-artifact`: code is built by a sub-build that is a run of its own; no reviewer before the text of `validate` is read. `validate` takes a sub-build's adopted review over instead of ordering a second one. `validate`: the spec board at the depth its owner gives; an ordinary plan is no artifact of its own. `commit-deploy` waits for a Build of the same task. |
| review | `phase-close` checks policy `spec_close` instead of `spec_success`: a PASS is checked as before; a NEEDS-WORK whose findings the user leaves open closes with `REJECTED`, carries `remaining_findings` and grants no readiness. |
| research, docs-rewrite | Where earlier research is looked up; a change to `intent.md` waits for the user's yes. |
| spec_board | The spec is mended by Buddy; `fix-findings` no longer checks a file that was not the spec; either wording of the weakest point counts; the name of the delta report. |

| Retained run | On the current definition |
|---|---|
| Completed steps | Keep their evidence; nothing is replayed. |
| An open step | Takes the current text. |
| Unfinished solve and spec_board | Still need their creation-bound definition and do not go on after the update; abort, then a new run on the same record (for a Solve the refusal names the way). |

Upgrade-only, also from each earlier generation that reached the previous definition directly: the earlier texts let a review run
before its capture and leave a run that cannot close.
