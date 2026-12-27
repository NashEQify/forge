# Testing — run strategy

Step-loaded unit of `skills/testing/SKILL.md`. Read it when deciding a test plan's run strategy, before running tests
in an implementation round, fix pass, review or verification, and before reusing an already executed check as
evidence. The spec-freshness check before execution stays in `SKILL.md`.

## Run strategy

| Trigger | Scope |
|---------|-------|
| Commit | L0 |
| Spec / process | L0 + L1 |
| Code | L0 + L2 + L3 (the selected set, below) |
| Workflow | L0 + L1 + L4 |
| Milestone | L0 - L5 |
| Boot | Entropy audit (L5 light) |

Spec-process integration: `Interview → Spec → Review → TEST
DESIGN → PRE-IMPL EVAL → Decomposition → Delegation`.

**Qualified execution evidence.** An already executed check may satisfy the same
execution obligation only after inspecting its complete original receipt and
establishing applicability. Compare the checked source/subject and relevant later
changes; environment, tool and configuration assumptions; covered consumers and
test/oracle scope; actual producer; results, failures and limits. Record that
comparison in the existing brief or verification return, without a separate form.

Reused execution does not substitute for independent source, approach or oracle
scrutiny, required reviewer perspectives, or actual direct adversarial probes.
Changed assumptions or oracles, unexplained failures or unestablished applicability
reopen the relevant execution. Attribute reused results to their actual producer;
never describe them as reviewer-executed.

### Review execution

The assigned runner runs the prescribed gate once when due, or cites a qualified earlier receipt, and the change's
required witnesses, oracles and kill checks. Seat test runs stay within the bound the dispatch states; a further run
names the new evidence it adds. A probe a seat writes that should stay as a test goes to Buddy as a reproduction for
the authorized writer; other probes are scratch.

### Test selection

This is the single home of the suite-scope rule; other instructions point here.

**Run the tests that exercise the change.** Implementation rounds, fix passes, reviews and verification run the
**selected set**: the test files, not folders, that the change edits, and those that exercise what it changed; a test
that only builds the app as setup does not. Whoever orders or starts a run names them first. If nearly everything is
still hit, take the tests of the changed module and its direct callers. Say in one line what stays unrun: that informs
the user; it is no gap to close, no open point of a return and no reason for a run. It runs at the project's gate or
release, else when the user asks. Name tests that were already red; do not chase them. After merging a branch, run the
tests both sides added or changed since they parted: a break between two changes shows only there.

Inside a package of several sections the selected set runs once, at its end; a section runs its own tests and the
checks of what is live at that point (`skills/_protocols/mca-brief-template-verification.md` §Verification-gate cadence).

A project whose rules file names a selection tool follows its answer, `broad` (the suite is due) included. Forge's own
repository names `scripts/select_tests.py`; its docstring holds its edges and limits.

**Instruction-only Markdown runs no pytest.** Its verification is the light-path checks
(`framework/installation-activation.md` §Light path). A test that reads the file's content is in the set and runs.

**No whole-suite run per change.** The whole suite runs at the project's full gate (`lean-suite.md` §Change-scoped
runs and the full gate). It is due for a change only when the change touches a safety floor
(`skills/adversary_test_plan/SKILL.md` §When to call) or what every test runs on (shared test setup, a dependency or
runtime version), and not where the project's rules file waives it in the user's words; a project's rule that names a
gate and its moment (a push, a merge, a review round, a close, a release) holds (`lean-suite.md` §Change-scoped runs
and the full gate). That run is the broad run: once, after the last change to the code under test and before the
merge, by the full gate's runner (without a named runner, the role that merges). It starts only when no change to the
tested state is in work; an idle wait is no reason for one, and a run on an interim state proves nothing about the end
state. With no broad run due and a project rule that merges a bounded change on targeted tests, the project's gate
script does not run. A small code change after that run, such as a fix pass, runs only the tests that exercise the
changed module directly. The broad run stands when no other code changed after it. A small fix after a review in which
every seat passed runs only the tests that failed before it, until green (`skills/code_review_board/review-package.md`
§Small fix after a passing review).

**Every run beyond the selected set names what it protects.** Before such a run or gate is ordered, announced or
started, its actor names what in this change it protects and runs only that part; a hook's, an order's or an earlier
brief's demand is no reason. A due broad run takes the project's test suite unreduced; separate acceptance or
container cases follow the change's reach, all of them only where the cases reach the changed shared part in different
ways (a new engine version, a new image base); a shared file in the diff is no reason by itself: name the changed
behaviour and the cases that exercise it. The live path keeps its full gate (`skills/code_review_board/live-path.md`),
unless the project's rules say otherwise; a release runs the full gate unless the project's rules say otherwise
(`lean-suite.md` §Change-scoped runs and the full gate). No run beyond the selected set starts while a change to the
tested state is in work; an idle wait is no reason for one. Nothing to name: the smallest check that executes the
change (a selected set that is green on a stub of the changed script proves nothing about it). A project gate (a hook,
CI or a rule in the project's rules file; a task's acceptance, an agreement or an order is none: propose its
correction to the user before the run) that demands more than the change can break still holds: name the mismatch,
propose the gate's correction to its owner, never bypass it; the user chooses between the correction and the run.
Propose once per gate: a recorded answer (in the project's rules file, else the handoff) stands until the gate or the
kind of change differs; without an answer the gate runs at its moment. Purpose: a run the change cannot fail only
costs time.

**Every run is parallel** (`lean-suite.md`). A selected-set run, which names test paths, runs
the tests on the project's full-gate list that it picks (`lean-suite.md` §pytest shape).

**No rerun after a hash-checked transfer.** When the tested bytes reach their target
unchanged and each path is hash-checked, the broad suite is not run again: activation
verifies the installation (entrypoints, fingerprint, closure, a fresh session), not the
code. A selected-set run on the target is optional evidence about its environment.

**Test runs are effort.** A budget names its test runs, and a run beyond the selected
sets and a due broad run takes the same comparison as any added work
(`agents/buddy/delegation.md` §Delegation hygiene, Cumulative effort).

Failure attribution for the broad run: `skills/convergence_loop/SKILL.md` §Net-new failures from the full-suite sweep.

**Shared fixtures are collision surfaces.** Before each gate run, check
`git status` on shared `tests/**` fixtures (`conftest.py`, fixture
data). An uncommitted change from a parallel session is resolved before
the round, not worked around in scratch copies.
