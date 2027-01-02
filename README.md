# Forge

<img src="assets/vibeforge-logo.png" align="right" width="220" alt="Forge mascot: a furnace working at an anvil" />

Forge is an opinionated discipline for software development with AI coding agents
(Claude Code, Codex and OpenCode), built above all for the single developer. You start
from an idea, as in vibe coding. Forge has the agent work out what the idea is for,
settle it with you, specify it, test it and review it. The aim is less slop: software
that does what you meant and that you can still understand and change next year.

A coding agent writes code fast. What gets lost on larger work is everything around the
code: what it was for, what you decided and why, whether the result is what you meant.
Forge is a set of skills, roles and workflows built around one design that carries
exactly that:

- **Craft:** the engineering practices themselves: specifications, test design,
  written orders for the coding agent, code review with verified findings, root-cause fixing,
  architecture, security, UX and documentation.
- **Workflow control:** the steering around the craft: finding the goal, sizing a change,
  asking for your decisions, delegating to a coding agent and to separate reviewers,
  evidence before "done", and continuing a change across sessions.

## What makes it Forge

Many of the single practices exist elsewhere, and [several came from there](#where-it-comes-from).
What is Forge's own is that they form one process from the idea to the checked result:
what one step settles, the next has to work from.

- **The goal drives the work.** A project states its goal in `intent.md`; tasks derive
  from it, and it changes only with your yes. Before something is built, Forge asks what
  it is really for and questions the request itself: if you name a tool or a way, it asks
  what you want to achieve with it.
  [Intent](architecture-documentation/04-core-concepts.md#intent-driven-work)
- **You decide what you would notice, Forge decides the technique.** What the result can
  do, what is left out, what it costs, what is hard to undo: these come to you one
  question at a time, each with a recommendation. New screens come as clickable drafts to
  choose from. In a large undertaking, a file lists the decisions several parts hang on,
  and a part is built once its decisions are settled.
- **Your yes is the yardstick.** The acceptance criteria you approve reach the coding
  agent word for word. The tests are planned from them before the code: one per promised
  behaviour, and each has to fail first because the behaviour is missing. A test that
  guards nothing anyone relies on is not written.
  [Test-first](architecture-documentation/04-core-concepts.md#test-first)
- **End to end.** One path leads from the idea through spec, tests, code and review to the
  result in use. A task is cut so that it delivers something a person can try out as a
  whole, not a layer that waits for others. After a deployment the agent checks what the
  user gets, not only that the service answers.
  [The path](architecture-documentation/01-overview.md#software-development-from-intent-to-verified-result)
- **Effort in proportion.** How much is specified, tested and reviewed follows what a
  mistake would cost, how easily it is undone and how sure the agent is. A typo is fixed
  on the spot. A larger change is checked by agents that did not build it, and each finding
  is verified at the place it names before anyone acts on it. Changes to authorization,
  secrets, data migrations, public contracts and live systems that a rollback cannot restore
  are excluded from the short path.
  [Proportional effort](architecture-documentation/04-core-concepts.md#proportional-effort)
- **The specs stay current.** Code you can maintain needs a text that says what it should
  do and still holds. A change to specified behaviour goes into the spec first and then
  into the code. What a fix decides that no spec said is added to it, and a build or fix
  asks before it closes whether the change left a spec behind. Each rule has one place and
  is rewritten there. Where a spec marks its rules, a check reports the ones that no task
  builds or no test names.
  [Specs](architecture-documentation/04-core-concepts.md#spec-driven-design)
- **The project remembers, not the chat.** Decisions, reasons and rejected ideas from the
  conversation go into the project's files. A new session starts from them. When work took a detour, an agent that
  was not involved looks for what let it happen, and you get at most three proposals, such
  as a check that would catch it next time.

## How it works

**Buddy** is the agent you talk to. He runs the process, writes the specs, and sends
out separate agents to plan the tests, build and check. This is the path of a feature
or a change:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/build-process-dark.svg">
  <img src="assets/build-process.svg" width="960" alt="Path of a change in eight stages, with you on the left. Understand: Buddy drills down to what the request is really for, asks back, and sizes it; small reversible changes take a short path. Decide: one question at a time until nothing is open. Agree: a summary and your yes or correction, then drafts of a new screen to choose from. Specify: the spec is written and reviewed. Prepare: test plan and brief. Build: the coding agent sees the test fail and writes code until it passes. Verify: agents that did not build it review; a finding goes back to the code, to the spec or to you. Close: you get the result with its evidence, correct it, decide on proposals and release it.">
</picture>

- **It is a conversation, not fire and forget.** Buddy first drills down: what is this really
  for, is the request the right way to it, what does it rest on? Then he asks, one question
  at a time, until nothing is open that you would notice later, and sums up what you get.
  You correct or agree, and choose a draft where there is a new screen. During the build, a
  question that only you can answer comes back to you, and what hangs on it waits. You can
  correct the result at the end. On the short path he asks only what is open, then builds.
- **Size decides the route.** Before he chooses the route, Buddy writes down three facts: which
  points are open that you would notice, what cannot be undone, and how far the change
  reaches. Stages a change does not need are skipped. On the short path Buddy fixes a typo,
  or a trivial change an existing test covers, himself. Any other change to behaviour goes
  to the coding agent, and a fresh agent checks it where doubt remains. [Routes](workflows/runbooks/build/WORKFLOW.md#path-determination)
- **A finding goes back to its cause.** A reviewer's claim is first verified at the line it
  names. If the spec was wrong, the spec changes before the code; if the goal can be read
  two ways, the question comes back to you. When the same guarantee breaks again after its
  repair, the design is reconsidered instead of patched once more.
- **The chat changes, the files stay.** After your yes, a larger build moves to a fresh chat
  where the host can open one. It has only the task, the spec and a handover note, and asks the
  first chat about whatever they leave out; the answer goes into the file. `save` writes open work, blockers and next steps into the
  handoff that the next session starts from.

Other work has its own route: **Fix** reproduces a defect and proves its cause before it
changes code, and restores the service first if something is down. **Solve** is for a
problem whose solution is still open: it compares ways, takes the one you agree to, has the
result checked and applies it or hands it on, often to Build.
**Research**, **Review** and **Docs-Rewrite** end in knowledge, a verdict or documentation
instead of code.
[All stages in detail](architecture-documentation/01-overview.md#software-development-from-intent-to-verified-result)

## What is in it

- **Workflows:** `build`, `fix`, `solve`, `review`, `research` and `docs-rewrite`, plus
  `save` and housekeeping for the project's knowledge. [Runbooks](workflows/runbooks/navigation.md)
- **Skills**, among them spec authoring, test design, review boards for specs and code (several
  reviewers, each with one focus), root-cause fixing, architecture review, API design, security hardening, UX and
  frontend engineering, migration, shipping, decision records, and writing instructions
  for agents. Many can be called on their own. [Skill map](framework/skill-map.md)
- **Roles** for the agents a workflow sends out: the coding agent, the tester, reviewers
  with one focus each (adversary, security, data, API contract, reliability and others),
  and a chief that consolidates a board's findings. [Roles](agents/README.md)
- **Reasoning methods** for decisions: **Bedrock** finds out what a matter is really about
  and why, **Frame** clarifies the problem and opens up approaches, **Council** compares
  viable choices from different perspectives. Buddy uses them where the work needs them;
  you can also call each one directly.
  [When to use which](architecture-documentation/06-usage-workflows.md#general-reasoning)
- **Your project's knowledge** as Markdown files you own, read, edit and back up yourself:
  `intent.md`, `context/` with the handoff, specs, tasks and, once terms are settled, a
  glossary.
  [Where project information lives](architecture-documentation/13-operational-handbook.md#keep-project-information-in-scope)

Forge itself is plain instruction text that the agent reads, plus helper scripts that
check specific things, such as task files, workflow state and spec rules without a task.

## Installation

Forge is a plugin for Claude Code and Codex; OpenCode is supported through a boot skill. It
also works in [T3 Code](https://github.com/pingdotgg/t3code), which runs the Claude Code and
Codex on your machine in one interface.
Let your agent install it:

```text
Install Forge from github.com/NashEQify/forge
```

It finds its instructions in [INSTALL.md](INSTALL.md). What you should know yourself:

- **Prerequisites:** Git, Bash (Linux, macOS, or WSL on Windows) and Python 3.10 or newer
  with PyYAML, installed for the plain `python3` on your path, not only in a virtual
  environment.
- **Buddy is switched on per project.** On Claude Code and Codex the plugin offers
  skills such as `council`, `testing` and `root-cause-fix` in every project. Buddy, and with
  him the whole process, starts only in projects whose `AGENTS.md` asks for him; the setup
  writes the two lines for it. Commit them, and they also hold on your other machines where
  Forge is installed.
- **It begins with `intent.md`.** In a project without one, Buddy works out its goal with
  you on the first start: why the project exists, when it is done, what it is not. Take the
  time for it. Every later decision is measured against this file, and it changes only with
  your yes.
- **It changes settings for all your projects.** In Claude Code's user settings, setup allows
  reading Forge's own files and denies reading `.env` files and SSH keys named `id_*`. On
  Linux with the temp folder in memory, it moves Claude Code's temp folder to `/var/tmp`.
  On OpenCode it writes the boot skill.
- **Open a new session afterwards.** Buddy is running when the first reply opens with
  machine, time and folder.

Your agent also updates Forge, switches Buddy off in a project and removes Forge when you ask; your project's files
stay. [Details and manual commands](architecture-documentation/05-installation.md)

## Limits

These follow from how Forge is built:

- **Instructions, not enforcement.** Forge tells a model how to work. Scripts refuse a few
  specific things, but nothing can make a model follow every rule or judge correctly, and
  reviewers can share a wrong assumption.
- **You stay in the loop.** Forge stops for your decisions and for your yes. It is not
  built to run unattended from idea to release.
- **It costs time and usage.** Buddy reads the project's goal and rules at the start of
  every session, so even a quick question takes longer than a bare prompt. Separate
  reviewers cost more. For a throwaway script it is too much.
- **Only what is written down survives.** What never reached a file is unknown to the next
  session, and the exact state of a running workflow does not travel with the handoff to
  another machine.
- **Hosts differ** in what they load and allow, for example whether Buddy can open a
  separate chat. [Host by host](architecture-documentation/07-tool-integrations.md)
- **One person, one goal at a time.** Forge coordinates agents, not a team. A session works
  toward one `intent.md`, the nearest one above its folder.

## Where it comes from

The idea, the concept and how the parts work together are Forge's own. Where another
project had already solved a practice well, Forge adopted it into this design instead of
reinventing it: adapted to Forge's rules, in places word for word, under their licenses
and with credit. If you want one of these approaches by itself, go to the source. Mainly:

- [Superpowers](https://github.com/obra/superpowers) (Jesse Vincent): subagent-driven
  development, systematic debugging, verification before completion.
- [agent-skills](https://github.com/addyosmani/agent-skills) (Addy Osmani): engineering
  skills from security to shipping.
- [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD): right-sized planning,
  approved acceptance carried verbatim, review triage.
- [spec-kit](https://github.com/github/spec-kit) (GitHub): the specification as the
  source of the code.
- [skills](https://github.com/mattpocock/skills) (Matt Pocock): small engineering
  skills for architecture, diagnosis and design interviews.

[What came from where](framework/adopted-methods.md) · [NOTICE](NOTICE)

## Read more

| You want to… | Read |
|---|---|
| See how the parts fit | [Overview](architecture-documentation/01-overview.md) |
| Understand the approaches | [Core concepts](architecture-documentation/04-core-concepts.md) |
| Build or fix software with Forge | [Software development](architecture-documentation/06-usage-workflows.md#software-development) |
| Work with Forge day to day | [Daily use](architecture-documentation/13-operational-handbook.md) |
| Check host support | [Host integrations](architecture-documentation/07-tool-integrations.md) |
| Change Forge itself | [Architecture](architecture-documentation/02-architecture.md) · [Maintainer guide](architecture-documentation/08-development-and-maintenance.md) |

All pages: the [documentation hub](architecture-documentation/README.md).
Contributions: [CONTRIBUTING.md](CONTRIBUTING.md). Security: [SECURITY.md](SECURITY.md).
[MIT license](LICENSE).
