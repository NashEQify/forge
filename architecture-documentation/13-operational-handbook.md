# 13 — Daily handbook

Use your ordinary working folder and describe what you want to accomplish. Buddy
uses the project's rules and relevant knowledge to continue the work. Software
workflow machinery is needed only for selected software work; you can use knowledge
and reasoning directly.

For setup or an upgrade, use [installation](05-installation.md). This page starts
with a verified installation and covers the work between sessions.

## Start a session

Open the workspace that owns the work. The current directory identifies the active
project; framework files supply shared methods, while the project's own intent,
navigation and rules supply its goals and boundaries.

The agent should load the applicable boot context, check relevant pending recovery,
and read the current handoff before relying on saved state. It does this before its
first answer even for a quick question. A blocked check is one word in the
orientation line, such as `remote unchecked`; only an instruction file that could
not be read opens that answer with a notice. Detailed topics are read when
relevant.

Give a concrete first request:

> Continue the comparison from the latest draft. Check our earlier constraints,
> then tell me which unresolved question matters most.

Where you would have to piece together from text what you want to know or decide,
Buddy [draws it in the chat](../framework/standing-block.md),
or gives a table where the host cannot draw.

## Retrieve and correct context

When a question depends on prior work, expect the agent to read its topic owner
and linked evidence. If navigation is incomplete, a bounded search can locate the
material. “No relevant record found in the searched scope” is different from
“this never happened.”

Useful corrections can be made during the conversation:

> The schedule changed. Keep the earlier date as historical context and use the
> new date for the current plan.

A correction updates the current owner and the places that point to it; repeating a known
fact adds no entry ([Knowledge Processor](../skills/knowledge_processor/SKILL.md)).

In software work you need not ask for it: a decision, reason, correction, doubt or wish
about the project that you say in the chat is written where it will be needed again, and
Buddy names the place ([what the chat yields](../agents/buddy/chat-content.md)).

Where the project's rules require ongoing maintenance, replies end with a line starting
`FACTS:`. It tells you what went into the project's knowledge files under `context/`
(`geschrieben` for written, `blockiert` for blocked), or `keine` for nothing; notes in task files or the handoff do not count
([continuous maintenance](../skills/knowledge_processor/continuous-maintenance.md)).

## Keep project information in scope

| Information | Responsible location |
|---|---|
| An activity, draft, technical setup or project decision | Its project/topic owner |
| Where to continue open work | Existing session handoff, with leading-file pointers |
| A term settled with you | [`GLOSSARY.md`](../references/project-glossary.md) in the project's root |

Project knowledge lives in the project's `context/`, maintained under the project's
rules and subject to explicit limits such as “do not save.” Forge keeps no facts
about the person. If your own setup names a place for them, Buddy follows it;
otherwise such a fact is reported as unroutable and never written into the
project. Maintenance alone does not authorize commits, pushes or
operational changes.

## Use a method during ordinary work

Ask for **Frame**, **Bedrock** or **Council** ([usage and methods](06-usage-workflows.md#general-reasoning)).
The result can stay inline; invoking a method does not require software bookkeeping
or change the whole project's mode.

For example: “Use Frame on why this preparation keeps expanding. We have two weeks,
and the outcome is a usable first version.”

## Save and finish

Say `save` for a checkpoint or at session end. The common save process:

1. Reconciles useful session changes at their responsible owners; in software work it
   goes through your messages of the session once more.
2. Updates worked-on topics in the handoff while retaining other open work. The
   handoff stays short: detail moves to the file that owns it.
3. Carries any explicitly selected development contribution and its blockers.
4. Publishes coherent knowledge, navigation and continuation state.
5. Performs authorized Git persistence and checks the actual outcome.

An explicit `save` requests commit and push to the active project's tracked upstream
unless local rules restrict it. Say “save locally without committing or pushing” when
that is your intended boundary. Local continuity also works without Git.

The completion report should distinguish knowledge/handoff persistence, Git commit
and push, and any partial outcome. A successful local write is not evidence of a
successful push. The [save runbook](../workflows/runbooks/save/WORKFLOW.md) defines the checks.

## Continue software work

When development is selected, its adapter records the exact workflow identities,
state references and required task/plan checks. Save carries that contribution;
the next session validates it before continuation. A larger build may run in a
building chat of its own; the handoff names it until its result is back.

Restoring a session does not advance steps, complete tasks or unpause workflows.
Authoritative state files remain necessary: a short handoff summary cannot replace
them. Gitignored workflow state does not travel automatically with Git. A move to
another machine needs that state handled explicitly, with compatibility verified.

Missing or incompatible state blocks exact development continuation. It does not
require abandoning unrelated everyday work. Keep the blocker visible and use the
[development continuation contract](../framework/development-continuation.md) for recovery.

## Handle interruptions honestly

Protected continuity uses scoped baselines and recovery records. If an interrupted
change leaves owners and navigation inconsistent, inspect and reconcile the actual
files before relying on them. Preserve later corrections; do not blindly replay
an old proposed write or delete recovery records to silence a warning.

“Owner updated; reconciliation pending” is a partial result. A blocked private
write remains unpersisted until its authorized owner can be updated. Separate
repositories have separate publication operations, not a global transaction.
See [troubleshooting](12-troubleshooting.md) and [protected continuity](../framework/continuity.md).

## Housekeeping and updates

Ask for housekeeping when routes, ownership or current views need broader attention.
It deletes nothing merely for age and creates no background schedule.

To update Forge on Claude Code or Codex, use the host's plugin update
([installation](05-installation.md#updating)); OpenCode
reads the Forge folder its boot skill names: pull it when it is a clone; when it is a host's
plugin folder, update the plugin there and run the setup again
([OpenCode](05-installation.md#opencode)). Changing Forge's own sources follows
[installation activation](../framework/installation-activation.md).

[Human guide](10-human-guide.md) · [Usage](06-usage-workflows.md) · [Documentation hub](README.md)
