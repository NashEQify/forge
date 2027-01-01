# Workflow compatibility — one reviewer for a change to an existing spec

Edges of build, review, spec_board: texts only.

The definitions build (`565fdfd3…` to `647c4ed0…`), review (`7682eb2c…` to `4e00b7b7…`) and spec_board (`c32d4bd5…` to `385d3407…`) name the
check a spec change gets (`skills/spec_board/depth-and-team.md` §2): a new spec, or a new section with its own flow and states, two reviewers;
every other change to an existing spec one, who also compares it with the other specs, so no separate `spec_amendment_verification` runs before a
build; the safety floors keep Deep. With one reviewer only a heavy finding brings another look. In build, `board-spec` also says to capture before
a single reviewer runs. Steps, order, routes, gates, predicates and variables are unchanged: capture, adoption and the `spec_success` check hold
for one reviewer as for two.

| Retained run | On the current definition |
|---|---|
| Completed steps | Keep their evidence; nothing is replayed. |
| A review already dispatched | Is finished with its team. |
| A pending step whose text changed (`spec-write`, `board-spec`, `routing`, `plan-review`, `team-selection`, `delta-verify`) | Takes the current text. |
| A build on `standard-implementation-only` whose spec rule changed without a review | Keeps its route; no step is added to it. |

Upgrade-only, also from each earlier generation that reached the previous definition directly: the earlier text asks two reviewers and a separate
check for the same change.

## Merged skills

Further edges of build, review and research. Skills that became part of others are no longer named: in build, `interview` holds the comparison of
the specs a new one builds on, the older specs read for ideas and the call of `api_and_interface_design`, and `spec-write` the rule for an older
spec the new one takes over from, now recorded in the build record in place of `drift-list-cross.md` and `drift-items.yaml`. In review every route
runs `spec_board`; the routes `sectional` and `architecture` are now `long-spec` and `spec-set`. In research the step `knowledge-capture` keeps its
ID and files the result through `knowledge_processor`. Steps, order, gates, completion checks and variables are unchanged.

| Retained run | On the current definition |
|---|---|
| Completed steps | Keep their evidence; nothing is replayed, and older drift files stay as they are. |
| A pending `interview`, `spec-write`, `routing`, `board-dispatch` or `knowledge-capture` | Takes the current text. |
| A review already routed `sectional` or `architecture` | Goes on. `board-dispatch` says which section it follows now: `long-spec` (§2e) for the first, `spec-set` (§2f) for the second. |

Upgrade-only, in build and review also from each earlier generation that reached the previous definition directly: the earlier text leads to skills that
are gone.
