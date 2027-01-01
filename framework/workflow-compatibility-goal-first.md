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
