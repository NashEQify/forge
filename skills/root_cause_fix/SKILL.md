---
name: root-cause-fix
description: >
  Find a defect's cause and fix it for good. Use when something is broken,
  fails, hangs or is slow, or came back after a fix, before changing
  anything, also when the fix looks obvious; NOT for planned features or
  before an ongoing outage is stopped.
status: active
relevant_for: ["main-code-agent"]
invocation:
  primary: workflow-step
  secondary: [user-facing]
disable-model-invocation: false
uses: [testing]
---

Read and follow `framework/work-principle.md` before taking up work.
Resolve this reference against the framework root; retain the consumer CWD.
Without Buddy (plugin): if this session holds no Buddy boot entry, run `python3 <root>/scripts/forge_setup.py offer-check` once, as its own call (`<root>`: two levels above this skill's folder); if it prints a line, pass that offer to the user in one sentence, then continue with this skill.


# Skill: root-cause-fix

5-step root-cause analysis and permanent repair. A verified known fix may
use DIRECT under `framework/process-map.md`; it still needs success criteria
and a regression check. During an active outage or ongoing harm, first use
`workflows/runbooks/fix/WORKFLOW.md` section Incident recovery. Do not delay
an authorized bounded recovery for this skill's diagnosis/brief/test gates.

**Artifact gate:** "From now on I'll do X" without a file change
is not a valid fix. Root-cause-fix ALWAYS ends with a concrete
change — file, schema, prompt, config — or with the explicit
statement of why no change is needed and which existing gate will
catch the error in the future. Statements of intent are not
output.

## Step 1 — Root cause (MUST)

```
What is broken? (Code / spec / framework / primitive / context)
→ Proof sentence: "Broken is X, recognizable by Y."
```

Do not state an unproven hypothesis as the cause. Investigate with bounded
experiments; if evidence is unavailable, report uncertainty and the next
useful observation rather than inventing a fix or endlessly investigating.

The Phase A record (the fix state file's `## Root Cause Analysis`, or
outside the fix workflow the owning work unit's record) holds, beside
the proof sentence:
- **Working analogue:** the working path compared with the broken one
  and the differences found, or where one was searched for.
- **Hypothesis test:** the hypothesis the planned fix rests on, its
  test and the result.

### Feedback loop, triage, pattern analysis and hypothesis test

Before building the feedback loop for a hard bug or performance regression, on every unexpected behaviour before a
fix is attempted, before filling the Phase A record's working analogue and hypothesis test, and before reading,
surfacing or delegating external error output: read and follow `skills/root_cause_fix/diagnosis.md`
(Feedback-Loop-as-Product: ten ways to build the loop, iterating on it, tagged debug logs with the NOCOMMIT sentinel;
Triage checklist: stop-the-line ritual, reproduction, layer localization, minimal repro; Pattern analysis and
hypothesis test; untrusted-error-output discipline).

## Step 2 — SIGNAL CHECK (MUST)

```
Why didn't any gate catch this?
→ Proof sentence: "Gate [name] would have caught it under
   [condition]. The gate didn't catch it because [reason]."
→ If systemic problem: keep it in the record (Step 5).
```

SIGNAL CHECK is not an optional step. Even if the answer is "no
gate responsible, new error type" — that is a valid result that
must be documented.

## Authorization check (between analysis and fix)

Apply `framework/process-map.md` section Authorization. Present the evidence
and planned fix scope. If that fix is already within an explicit authorized
repair scope, continue without another routine confirmation. Diagnosis-only
does not authorize repair. Ask for genuinely new scope, changed risk, an
unresolved design decision, a live change the host's approvals do not cover,
or a destructive action the order does not cover (the order covers deleting
the provably useless within its scope; process-map §Authorization).
An ESCALATED agent return supplies evidence, never additional authorization.

**Choose where the fix runs, before the first change.** In a run that already
has this step: go on there. Otherwise read `framework/direct-eligibility.md`:
- **It meets the criteria:** the four steps of §The DIRECT run, with the path
  they choose (quick, checked, reviewed). A safety floor rules it out, also for
  a one-line change: `if (user.role === 'admin')` can flip the whole auth model. So do crypto, a trust boundary
  (checking of user input, an outside service) and files in a frozen zone.
- **It does not, or you are not sure:** the Fix run,
  `workflow_engine.py --start fix --task <id>` (no task yet: file one first with
  `skills/task_creation/SKILL.md`). This analysis is its step `root-cause`.
Say which one in one sentence. Purpose: a larger repair without a run gets no
independent check, and nobody notices. An on-demand project follows its own rules here.

## Step 3 — Determine the fix scope

**Cause class and every instance.** Name the cause as a class: the mechanism
that produced the reported instance (for example "no job removes expired
sessions", not "the sessions table is too large"). When a measurement misses
its budget (time, memory, size), the class includes the stated reasons of the
choices on the failing path (solver, algorithm, library): check each against
the measured size before optimizing locally. The order's scope is the
problem the user named, on every host, service or instance where its mechanism
acts and the user's approvals cover; an affected host outside those approvals
is named in the report and asked about once. Fix the class there within the
same order, without waiting to be asked: host by host, with a check after the
first where the change deletes data or restarts a service. Prevent recurrence
at the mechanism (retention, rotation, exclusion, configuration) in the source
the system is built from, so that a rebuild keeps the fix; a prevention that
deletes or stops a backup passes the deletion test of
`framework/process-map.md` §Authorization. A fix, and in particular a
capacity or hygiene fix, is done only when the class is covered and recurrence
is prevented. An instance-only fix is reported as partial, naming the
instances and the prevention still missing. An instance out of reach now (an
offline host) goes to its tracking owner with its trigger
(`framework/process-map.md` §Authorization, open lists).

Where the fix lands:

```
Task fix:         defect in the code, no spec impact → delegate the fix task
Spec update:      the spec was wrong / stale → update the spec, then the fix task
Check or rule:    what should have caught it is faulty → Step 5
```

## Step 4 — Fix and retest (MUST)

- **Before it:** what should be true afterwards, what stays out, how you see
  that it is done; the way chosen above says who changes what and who checks.
- **After the fix — retest (MUST):** the reproduction, then the
  selected set (`skills/testing/run-strategy.md` §Test selection). For
  instruction text the recorded case or a reading takes the test's place.
  Without retest the fix is not verified.
- **Retest fails?** → first record the attempt as a rework round in
  the fix state file, or outside the fix workflow the owning work
  unit's record (hypothesis, change, retest command and result).
  - **Fewer than three attempts recorded for this defect:** the
    root-cause-fix primitive starts again at Step 1. The restarted
    primitive and the next fix brief treat recorded attempts as
    ruled-out hypotheses and approaches unless new evidence reopens
    one. Not: try the fix again without a plan.
  - **Three or more recorded:** stop fixing; no restart at Step 1.
    Follow `skills/convergence_loop/cause-before-answer.md` §A defect
    after three failed fixes.

## Step 5 — Close

```
Fix deployed + retest PASS:
  Report: every instance fixed and the recurrence prevention
  (Step 3), or the fix as partial with the missing instances
  tracked; every deletion with its reason and check.
  Context update: what changed (spec / code).
  If SIGNAL CHECK produced a systemic problem: nothing is filed or
  built unasked. In a Fix run it is a moment for `detour-check`;
  on DIRECT one proposal in the reply (form and what a yes does:
  skills/close_retro/SKILL.md §Process step 7, §After the user's answer).
```

## Contract

### INPUT
- **Required:** defect description (what is broken, how
  reproducible).
- **Required:** trigger: RECEIVE incident or defect, sub-agent ESCALATED,
  user report, or own detection.
- **Optional:** context — affected files, error message, stack
  trace.
- **Context:** the relevant code / spec / framework files are
  identified in step 1 (root cause).

### OUTPUT
**DELIVERS:**
- Phase A (analysis): root cause (proof sentence), working
  analogue and hypothesis test (Step 1), signal
  check (which gate should have caught it + why it didn't),
  fix-scope recommendation (task / spec / framework).
- Phase B (fix): concrete file / schema / prompt / config
  change + retest result.
- Signal-check result: a systemic problem becomes a proposal to the user.

**DOES NOT DELIVER:**
- No symptom fixes — only root-cause-based solutions.
- No change to a gate or rule, and no task for one, before the user's yes.
- No phase-B output before the Authorization check (phase A
  delivers analysis; phase B starts when the order covers the
  repair, otherwise after the user's go-ahead).

**ENABLES:**
- Fix workflow: structured fix lifecycle for every defect.
- Retrospective: systemic SIGNAL-CHECK insights as proposals.

### DONE
- Root cause identified (proof sentence).
- Signal check executed (which gate should have caught it).
- Authorization check passed (an order covering the repair, or
  the user's go-ahead).
- Fix scope determined: cause class, every affected instance,
  recurrence prevention (Step 3).
- The fix ran on DIRECT or as a Fix run, named in one sentence.
- Retest PASS (Step 4).
- Context update written; a systemic problem proposed (Step 5).

### FAIL
- **Retry:** retest FAIL → the attempt is recorded and the
  root-cause-fix primitive starts again at Step 1 (Step 4).
- **Stop:** three or more attempts recorded → the cause table
  (Step 4), escalating where it finds no cause outside the code.
- **Abort:** not foreseen — escalate to the user instead of
  aborting.

## Boundary

- No feature build → `workflows/runbooks/build/WORKFLOW.md`
  (fix is for REPAIRS, not new functionality).
- No spec review → `spec_board` (root-cause analysis is not a
  review).
- No research → `research` workflow (when the root cause is
  unclear and broader research is needed → handoff).
- No pure symptom fixes — that's exactly the anti-pattern.

## Anti-patterns

- **NOT** fix the symptom because "the root cause is hard to
  find". INSTEAD push through the 5 steps: reproduce →
  isolate → identify → scope → fix. Because: symptom fixes
  produce recurring incidents.
- **NOT** commit a fix without retest. INSTEAD derive the
  retest scope as Step 4 says, then run it.
  Because: unverified is undefined.
- **NOT** plan a fourth fix from Step 1 after three failed
  attempts. INSTEAD stop and take the defect through the cause
  table (Step 4). Because: when three fixes each closed one failure
  and another appeared, the next patch is unlikely to reach the cause.
- **NOT** discard systemic insights (SIGNAL CHECK). INSTEAD
  propose them (Step 5). Because: otherwise the mistake returns.

## Source

Superpowers (MIT License, © 2025 Jesse Vincent); Forge's register of adopted methods.
