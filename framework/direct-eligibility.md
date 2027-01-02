# DIRECT eligibility

Step-loaded unit of `framework/process-map.md`. Read it before taking or proposing the DIRECT path for software
work, and when a verified known fix is considered for DIRECT.

## DIRECT eligibility

Write the three sizing facts (`workflows/runbooks/build/lifecycle.md` §Sizing facts) and check against them,
safety floors first. DIRECT excludes changes to authorization/auth,
secrets, schema/data migration, public or cross-component contracts, live
infrastructure where a failure outlasts a rollback (data lost, resources spent,
actions sent in someone's name, an account at risk), and changes with
hidden/racing/unbounded failure effects. A live change that a redeploy undoes
is checked against the criteria below like any other.
Size does not cancel a safety floor.

Otherwise DIRECT requires ALL of:
- A clear authorized outcome and concrete success criteria.
- A locally bounded, reversible change following an observed existing pattern.
- No unresolved consequential design decision or new subsystem; no open map in `docs/maps/` that holds
  this part back (`skills/decision_map/SKILL.md` §1).
- Relevant implementation/spec context read and an executable verification
  appropriate to the changed behavior; a defect's claimed cause is checked.

New local behavior is allowed. A pre-existing spec is not a reason to repeat
spec authoring; update any affected contract description within scope. File
and line counts are useful warning signals, never the eligibility decision.
If a criterion is unknown, gather targeted evidence; if still unresolved,
use STANDARD/FULL or ask the missing decision, not a ritual authorization.

## Choosing the path

An eligible change still needs a choice of how much check it gets (Invariant 9):
what a defect would cost, how easily the change is undone, and how sure the
record is that it does what it should. Choose one path per change:

- **quick:** the change alters no behaviour (a typo, formatting, wording), or
  it is a trivially reversible local change whose existing test shows its
  effect directly. A defect would show at once and cost little to undo.
- **checked:** the change alters local behaviour along an observed pattern,
  and an executable test covers that behaviour (it fails without the change). The test carries the risk;
  nobody reads the code again. Buddy compares the returned evidence with the outcome.
- **reviewed:** uncertainty remains (the cause, the pattern or the test's
  reach is not established), or the effect reaches beyond the changed unit. A
  defect could pass the builder's tests unseen, so someone who did not build
  it checks.

A change that adds, changes or drops a rule of a spec always takes **reviewed**, however small: the seat also checks the
rule against the other specs (`skills/spec_board/depth-and-team.md` §2d, question 1). A rewording that changes no meaning
does not. Purpose: a changed rule binds later work, and its author misses what it contradicts.
A still-eligible fix that changes what an existing boundary passes to a downstream
decision or action takes **reviewed**. Its effect must be tested at the consumer.

In doubt between two paths, ask what a defect would do: it would do real harm and stay unnoticed, or be hard to take back:
**reviewed**; otherwise the lighter one. Name the path with its reason where step 4 says. The user's word sets the path in either
direction for the change it names ("quick", "reviewed"), and so does a standing
preference in the user profile the session supplies; neither lifts a safety floor or eligibility, and a standing
preference never drops the reviewer of a changed spec rule:
work outside them gets one sentence saying why, and the path it takes instead.
Interactive and autonomous work choose the same way. A question, a lookup or a
request that changes no code has no path to choose and gets no question about
one; a changed spec rule alone, or a substantive change to instruction text, takes **reviewed**, written by Buddy
himself (owner: `framework/agent-autonomy.md` §Review of instruction text).

## The DIRECT run

DIRECT is a short complete lifecycle of four steps, in this order:

1. **Record:** in the turn, the sizing facts, path, outcome, scope, success criteria and verification plan.
   For a defect, state the promised behaviour and what happens on failure before editing.
   For a boundary fix, plan a reproduction through the normal entry that checks the exact value or
   disposition the consumer receives and the resulting effect, including an action that must be withheld.
   This record is the delegation.
   A new interface, screen or page, or one whose arrangement or steps clearly change, also as a small single file: the
   order does not choose the arrangement. Call the skill `forge:ux-authoring` (a host without skill calls: read
   `skills/ux_authoring/SKILL.md`): it shows the user drafts and they choose, before step 2. A field, a column or a single
   moved element needs none. The record then names the chosen draft and both contracts. Purpose: the user judges it by seeing it before it is built.
2. **Build:** if a proposed or discovered change alters the producer, its consumers or
   their expectations, the builder holds that deviation while Buddy checks eligibility again.
   On checked and reviewed, main-code-agent (instruction text: Buddy himself) receives the record in its prompt,
   implements, runs the relevant tests and returns inline (`agents/main-code-agent.md` §Direct path).
   On quick, Buddy makes the change himself and runs the relevant test (the exception in Invariant 4): the selected
   set (`skills/testing/run-strategy.md` §Test selection), never the whole suite, and after a failure only the failing
   test until it passes.
3. **Check:** compare the actual diff with the Record's deciding scope facts before using the planned
   DIRECT check. If a safety floor applies or a consequential fact remains unresolved, hold the affected
   work until the route is resolved. On reviewed, a change to behaviour gets one fresh-context
   `code-verification` seat, started as its own agent run and never the
   implementer. Dispatch either host role form through
   `skills/_protocols/role-dispatch.md` §The call with the record, the implementer's
   return and the diff; for instruction text also with the user's approving words
   and the list of affected statements and actors. The seat
   independently runs the required reproduction
   and assigned direct exercises. For a boundary fix, it also derives a counterexample from
   the recorded guarantee and executes it through the normal entry on the outgoing diff.
   Hold publication until that check verifies the exact value or disposition and its effect.
   For equivalent selected-suite execution, it
   runs the applicable set or qualifies its original receipt under
   `skills/testing/run-strategy.md` §Run strategy. The seat returns inline.
   A typo- or format-only change gets a diff check. On checked,
   Buddy sees in the return that the named test failed before the change and passes after it. On quick, nothing checks
   beyond the builder's own test.
4. **Report:** Buddy reads the returns and checks the claim the result rests on. Before claiming completion,
   check the conditions for the same-turn exception below. The final reply, after any boot status the first answer opens with
   (`agents/buddy/boot.md` §Restricted scope), says what the change now
   does in the request's own terms (the behaviour it promised, not only the
   code edit). One or two plain sentences follow: what was tried and with what result, the counts of a test run
   included, what did not run, whether someone who did not build it checked it, and on quick that Buddy changed it himself. A check that Buddy or the building
   agent ran itself is never called independent; nor is a verifier run that executed nothing or returned PARTIAL.
   When no separate agent run can be started for reviewed, the reply says the change has no independent check.
   The path with its reason, the commands with exit status, who changed the code and the verifying agent's id and
   verdict go into the commit message, without a commit into the record. Purpose: the user reads the result, not how it came about.
   Where the user chose a draft, the reply shows the built surface beside it and names the differences.
   A low finding is neither fixed nor tested nor turned into a task, and no later review raises it again. The
   final reply gives the number of lows and at most three of them, each in one everyday sentence with its
   consequence. A low is fixed only when the user names it or when it is the defect the user reported. A
   superfluous test the change added is still deleted (owner: `skills/_protocols/finding-verification.md` §What
   follows).

A role that is not installed as an agent type on the host runs as a general
agent run told to read its role file (`agents/<role>.md`) first (`skills/_protocols/role-dispatch.md`); a missing
agent type is not a reason to build or check inline.

No separate spec, architect or signoff cycle, and no workflow engine.

The work **closes in its turn** when it has no task record (`docs/tasks/<id>`),
no fix pass has started, and its result goes into this turn's final reply.
Then the four steps carry it: no brief, dispatch, report, review-brief, review
or verdict files and no review package. On quick and checked
nothing else is recorded either, except one handoff line when the change stays
uncommitted at the end of the turn (Invariant 2); on reviewed the handoff keeps
what continuous maintenance writes. Otherwise the steps
keep their roles, and the files of `skills/_protocols/mca-dispatch.md` and the
review package of `skills/code_review_board/review-package.md` apply. When
the work stops closing in its turn (a failed check starts a fix pass, a task
record is made, the turn ends on a question other than the choice of a draft), Buddy first saves the record as the
brief file and the returns so far, verbatim, in the record directory
(`mca-dispatch.md` §The files).

**No review capture on DIRECT,** with or without a task: only a workflow run can own one. The seat's return, saved
verbatim with the range it covers, is the evidence, also at the task's close.

**After the check,** whatever the change is: the builder mends what is above `low` and runs its tests again. After a
CRITICAL or HIGH finding one seat looks at the mended place again. Nothing heavy: done.

**DIRECT no longer fits** (a criterion above fails, or the same guarantee fails again after its repair; instruction text is
then written anew, `framework/agent-autonomy.md` §Review of instruction text, 3): start the run
`framework/process-map.md` names, Build or Fix, from its first step, and give it the record, the returns and the diff as
input. What the user already said yes to counts there as long as it is unchanged.
DIRECT stays outside the workflow engine.

An authorization boundary and an independent quality check are different gates.

---
