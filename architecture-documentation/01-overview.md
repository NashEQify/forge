# 01 — Overview

Forge is an opinionated discipline for software development with AI coding agents, built
above all for the single developer: one process from the idea to the checked result, with
effort in proportion to what a mistake would cost, and software that stays maintainable
because its specs and decisions are kept current. It is a set of skills, roles and workflows built around one design, for the craft (specs, test design, briefs,
verified review, root-cause fixing, architecture, security, UX, documentation) and for
the workflow control around it (sizing, scoping, delegation to a coding agent and
separate reviewers, evidence before "done", continuation across sessions). Forge is
agent instruction text plus supporting tools, and runs in the agent application you
already use.

You work through **Buddy**, the conversational entry. Describe the goal in ordinary
language. Your workspace's intent and rules determine the relevant context, working
style and limits on action. Where you would have to piece an explanation together
from text, Buddy draws it in the chat, or gives a table where the host cannot draw
([standing rules](../framework/standing-block.md)).

## What Forge covers

Forge has three parts. Each is described in its own section below.

| Part | Result | Typical request |
|---|---|---|
| Continuity and your own data | The project's intent, its knowledge and a session handoff in files you own, so work resumes where it stopped | “Continue the open task from where we stopped.” |
| Reasoning methods | A comparison of viable choices, examined assumptions or a clearer problem, on the question you supply | “Use a Council to compare these approaches.” |
| Software development | A connected path from intent to a verified result: spec, plan, implementation, review, fixes and an evidenced close | “Build this feature and verify the behavior.” |

Continuity and your own data are the base every session stands on: every project
gets its goal, its knowledge and its open work carried forward.
Software development is the
part most of Forge's skills, roles and workflows belong to. It uses the other
two: continuity lets a change that spans sessions resume, and the methods serve
its decisions.

The [capability contract](../framework/capabilities.md) defines their ownership.

## Continuity and your own data

At the start of a session Buddy reads the project's goal in `intent.md`, the
relevant knowledge in `context/` and the session handoff. This needs no software
task system and works for everyday projects as well as software work.

The knowledge is a set of Markdown files in workspaces you control. Project
knowledge lives with the project. You can read, edit, back up and
move these files yourself, and another supported agent host can use them once it
has access to the files.

Useful facts and corrections are reconciled during work under the applicable
maintenance authority. The agent reads relevant context before dependent answers,
keeps claims at a responsible owner and updates routes when leading material changes.

An activity, application or technical setup belongs with its project or topic
owner. Topic navigation leads to details when needed. There is no automatic
transcript archive.

`save` reconciles knowledge and the session handoff. It preserves open topics,
next steps, blockers and necessary approvals. An explicit `save` also requests
commit and push to the active project's tracked upstream unless its rules restrict
that action. Ordinary continuous maintenance alone does not authorize publication.
See the [daily handbook](13-operational-handbook.md) for the practical sequence.

Continuity is file-based. The agent needs access and must read the right files;
Forge does not provide automatic access to previous chats or a hosted memory service.
Protected publication checks the baseline before replacing files and retains
recovery information for interrupted changes across multiple files. Its locks
coordinate cooperating writers, not every external editor.

## Reasoning methods

Ask Buddy for a method by name and give it the question, the goal and the
constraints. Three methods address different needs:

- **Council** compares a choice from distinct perspectives, preserving disagreement
  and uncertainty for a better-informed decision.
- **Bedrock** examines assumptions down to logic, physical constraints and chosen
  values, then traces their implications.
- **Frame** clarifies the problem and opens a meaningful solution space before
  recommending an approach.

Ask for one by name and it runs on the context you supply. Buddy also starts two
unasked in any kind of work; Frame runs by itself only inside Build and Solve. Before something is built on an answer (a goal, a direction, advice, a
design), he first works out what the matter is about and why
([Bedrock](../skills/bedrock_drill/SKILL.md)). Before a delicate choice he has it
challenged, usually by one independent critic, by a Council when it also has several
viable ways, is hard to reverse and touches several components
([gate](../skills/council/SKILL.md)).

A method can return a useful report directly in the conversation. It does not need
Git, a software workflow or an automatically created task.
Persistence is separate and follows the caller's authorization. A recommendation
is still a proposal until the relevant decision is made.

See [method selection and examples](06-usage-workflows.md#general-reasoning).

## Software development: from intent to verified result

Workflows for building, fixing, reviewing and researching, the engineering skills
they call and the roles they dispatch run here as one process.

**Build** takes a defined change through the stages below. When the solution is
still open, the Solve workflow works out what would
meet the goal and how to check it, and can hand the chosen change to Build.
[Solve or Build](06-usage-workflows.md#solve-or-build).

Buddy chooses the stages the change needs. Each stage hands a defined output
to the next. [Build lifecycle](../workflows/runbooks/build/lifecycle.md). Large
unclear work, where an open question holds several parts and could make built work
worthless, and which the talk cannot settle at once, starts with a map of the open decisions; a part is built once nothing it
depends on is open ([decision map](../skills/decision_map/SKILL.md)).

| Stage | What Forge does | What is particular |
|---|---|---|
| Intent and sizing | Writes down the goal, the acceptance criteria and the authorization, and picks the route from three written facts: open points the user would notice, what cannot be undone, and the footprint | Safety floors are checked before any shortcut; a short path still verifies ([eligibility](../framework/direct-eligibility.md)); one goal per change, a second goal offered as its own task ([sizing facts](../workflows/runbooks/build/lifecycle.md#sizing-facts)) |
| Your decisions | Asks one question at a time about what you would notice later, with a recommendation, and waits for your yes to what you get | Before any spec, brief or code; the technical way, where you named none, is the agent's to choose and report ([clarify](../workflows/runbooks/build/workflow.yaml)) |
| Spec, UX, architecture | Writes the behaviour the change promises as a spec with one test-matrix row per promise; UX and architecture run on their trigger. UX shows you clickable drafts of a new or rearranged screen before it is built, one recommended; your choice goes into a look and an experience contract, and the built screen is shown beside the draft ([UX authoring](../skills/ux_authoring/SKILL.md)). Architecture writes a spine: only the decisions separately built units could otherwise choose incompatibly, with the rest named as deferred ([architecture spine](../skills/_protocols/architecture-spine.md)) | The matrix is the test plan before code; the durable spec keeps what tests cannot ([spec carriers](../framework/spec-engineering-implementation-specs.md#convention-spec-carriers)); a measure meant to make something smaller or faster states its effect as a number and is not done until it reaches it ([effect](../skills/spec_authoring/SKILL.md#phase-3--contribution-path-before-lock)) |
| Plan | Checks every pair of tasks that share a file or interface before the first dispatch | Conflicts are ruled by the approved acceptance, then the architecture spine, then the spec ([plan conflicts](../skills/_protocols/plan-conflicts.md)); every next step names its task and the acceptance line it serves, and a step that names neither first gets its task and its place in the plan, with your confirmation where acceptance changes ([next step](../agents/buddy/operational.md#post-action-obligations)) |
| Dispatch | Hands each implementer a brief file with the approved acceptance verbatim and read-only, on a model named for its role | The implementer reports in a file and returns a short summary; it starts no agents of its own ([dispatch](../skills/_protocols/mca-dispatch.md), [models](../framework/models.md)); before the brief is written, the spec sections and decisions it implements must agree, and a conflict between them comes to you as one question instead of going into the brief ([leading statements](../framework/spec-engineering-implementation-specs.md#convention-one-goal-per-change)) |
| Review | Reviewers read one package of exactly the change under review | Each finding is verified at its location before it is graded; its cause is classified; the implementer may push back ([review package](../skills/code_review_board/review-package.md), [verification](../skills/_protocols/finding-verification.md)) |
| Fix | Fixes the cause the classification found, in the code, the spec or the mechanism; an intent question goes back to the user | Fix rounds keep their memory and end at a cap with a ruling per open finding; debugging stops after three failed fixes ([cause before answer](../skills/convergence_loop/cause-before-answer.md), [at the cap](../skills/convergence_loop/at-the-cap.md)) |
| Close | Records the result, moves durable decisions into their owners and closes the task | Each completion claim carries its evidence ([completion claims](../skills/_protocols/evidence-author-claims.md)); after work with a detour, up to three proposals so the mistake does not return ([retro](../skills/close_retro/SKILL.md)) |

Where the host offers sessions, a larger build moves after your yes to its own
building chat, which works from the files alone
([chat cuts](../agents/buddy/chat-cuts.md)).

Effort follows risk and uncertainty. A bounded reversible change can take a short
complete path; consequential contracts, security, migrations and live systems keep
their safeguards. On the short path Buddy chooses per change how much check it gets:
a change that alters no behaviour, or a trivially reversible one its existing test
shows, he makes himself (quick); a tested local change goes to the coding agent, and
Buddy compares the returned test evidence with the outcome; nobody reads the code
again (checked); and a change with
remaining uncertainty or a wider effect is checked by a separate agent run (reviewed).
A changed spec rule or a substantive change to instruction text is always reviewed.
The final reply says what ran, what did not run and whether someone who did not build
the change checked it; the path and its reason go into the commit message, and your
word ("quick", "reviewed") sets the path ([who builds and who checks](04-core-concepts.md#who-builds-and-who-checks)). Decisions an agent takes for you that would cost you if wrong are listed in its
final message with their cost and undo. Explicitly selected development state can
contribute to common save and resume; loading a session checks its exact state and
does not silently advance work or unpause a workflow.

The approaches behind these stages are in [core concepts](04-core-concepts.md#how-forge-works);
the routes are in [development usage](06-usage-workflows.md#software-development).

## Forge and the frameworks it learned from

The idea, the concept and how the parts work together are Forge's own. Where
another open agent framework had already solved a practice well, Forge adopted it
into that design instead of reinventing it: adapted to Forge's rules, in places word
for word, under their MIT licenses and with credit. Each project is known for
something of its own:

| Project | Known for | What Forge took, in its own terms |
|---|---|---|
| [Superpowers](https://github.com/obra/superpowers) | Subagent-driven development, systematic debugging, verification before completion, writing skills that agents follow | Brief and report files for each implementer, a model per role, the review package, fix rounds with memory and a cap, hypothesis-first debugging, conflict checks across a plan's tasks, the claim-to-evidence table, matching an instruction's form to the failure it prevents, diagnosing why a session went wrong |
| [Addy Osmani's agent-skills](https://github.com/addyosmani/agent-skills) | A broad library of engineering skills | Skills for documentation and decision records, security, frontend, shipping, migration and API design; a triage checklist; variation lenses for framing a problem; accessibility and performance checklists |
| [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD) | Right-sized agile planning, explicit decisions, review triage | Verifying each finding before grading it, classifying its cause, approved acceptance carried verbatim, a change made in the owning document first with its decision IDs kept, a fix that guards only demonstrated states, edge rows as the test plan, when to settle a point and report it, the look and experience contracts for a screen, the architecture spine with its inclusion test |
| [spec-kit](https://github.com/github/spec-kit) | Spec-driven development: the specification as the source of the code | The complexity-tracking table, the gap inventory that checks each requirement against the present code, a decision entering the spec at once in place of what it contradicts, and keeping change records with the task |
| [Matt Pocock's skills](https://github.com/mattpocock/skills) | Small, sharp engineering skills | Zooming out to the module map, deep-module architecture review, the feedback loop as the product of debugging, the decision-record threshold, the one-question-at-a-time design interview, a project glossary, a map of the open decisions of a large undertaking, a look back after a detour, compressed replies |
| [OpenSpec](https://github.com/Fission-AI/OpenSpec) | A list of added, modified, removed and renamed requirements | That list for amending a spec; a rewritten block keeps the scenarios of the one it replaces |

Forge's design holds them together: every adopted method answers to the same
intent, authorization rules, evidence standard and proportional effort, and hands its
result to the next step, so the methods work as one process instead of as separate
rule sets. This is a description, not
a ranking: each project above stands on its own, and someone who wants exactly one of
their approaches may be better served by it directly.

Some adoptions are ideas that Forge wrote in its own text. The others keep
substantial text or a table's structure: the agent-skills and Matt Pocock skills and
the checklists among them, and several tables and protocol structures from
Superpowers, BMAD-METHOD and spec-kit. The [register of adopted methods](../framework/adopted-methods.md)
lists each one, its source, what changed and the Forge file that holds it. The root
[NOTICE](../NOTICE) carries the license notices for adapted text.

## What's in the box

Forge ships as one plugin for Claude Code and Codex; on OpenCode, which has no
plugin, the setup writes a boot skill that does the same. The plugin makes Forge's
skills available; one committed line in a project's `AGENTS.md` starts Buddy in that
project only ([two switches](05-installation.md#two-switches)).
With Buddy, the project has knowledge maintenance, save, the reasoning methods and the
development tooling. Availability does not select a software workflow.

The plugin and the setup carry the supported host integrations. Actual capabilities and
instruction loading differ by host; Cursor's rules-based integration is distinct.
Use [installation](05-installation.md) and [host support](07-tool-integrations.md)
to choose and verify your setup.

## Who is it for?

Forge is written for developers who use Claude Code, Codex or OpenCode for agent-driven
software work, above all a single developer on changes too complex to hold in one
session. Single skills, boards and the reasoning methods are useful on their own;
the full workflow earns its weight on complex changes. Maintainers who want shared
methods across workspaces keep each workspace's own content, vocabulary and
operational approvals.

The trade-off is discipline and overhead. A small context update is inexpensive
compared with a multi-agent Council or review board. More perspectives can expose
errors, but shared assumptions can survive review. File checks and Git hooks verify
specific properties; they cannot guarantee model judgment or universal compliance.

## Next reading

[Daily handbook](13-operational-handbook.md) · [Usage and methods](06-usage-workflows.md) ·
[Installation](05-installation.md) · [Architecture](02-architecture.md) · [Documentation hub](README.md)
