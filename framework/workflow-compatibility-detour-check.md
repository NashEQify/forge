# Workflow compatibility — the step `detour-check`

Edges of build, fix, solve: one more step before the close, and a close bookkeeping without the retrospective.

The definitions build (`61c8f7a6…`), fix and solve (`7c40604b…`) gain the step `detour-check`: after `phase-close` in build and fix, after
`apply-artifact` in solve, on every route that closes a task. It completes only on `detours-answered` (spec 374 §3): four
answers in the run's state file, after a yes proposals or the reason for none; force and skip are refused. The
retrospective leaves `close-bookkeeping`; its other jobs work from the run's records, as they did whenever no retrospective ran. In build,
`phase-specify` creates the state file on every route that holds that step. Other steps, their order, gates, predicates and variables are
unchanged.

| Retained run | On the current definition |
|---|---|
| Completed steps | Keep their evidence, a retrospective already written included; nothing is replayed. |
| Build or fix on a route that closes a task | The engine adds the step as pending, also past the bookkeeping: the run answers it before it closes. Without a state file it creates or names one then. |
| Sub-build, sub-fix | The engine adds the step as skipped by route: the run closes as before, its parent answers. |
| Unfinished solve | Still needs its creation-bound definition and does not go on after the update. |

Upgrade-only, also from each earlier generation that reached the previous definition directly: the earlier text closes a run without
the four answers.
