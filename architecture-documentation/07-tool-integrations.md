# 07 — Tool Integrations

Forge supplies portable methods plus host-specific discovery and boot integration.
A host determines actual tool access, permissions, subagent behavior and instruction
loading. Shared methodology does not establish identical host behavior.

## Architecture principle

Canonical instructions live in `agents/`, `framework/`, `skills/` and `workflows/`.
Host wrappers point to those sources with the appropriate paths and metadata.
The consumer workspace remains the active CWD and retains its own rules.

| Host | Main entry mechanism | Integration boundary |
|---|---|---|
| Codex | The plugin's `forge:boot` skill, asked for by the `AGENTS.md` activation line | Boot and `save` checked from the public marketplace; fresh-session loading, discovery and effective permissions still need verification per machine |
| Claude Code | The plugin: listed skills and roles, and a SessionStart hook that boots Buddy where the activation line asks | Checked on Claude Code 2.1.302 (CLI); hooks depend on the entrypoint; host access rules still apply |
| OpenCode | The `forge:boot` skill `forge_setup.py` writes, asked for by the `AGENTS.md` activation line | One hosted model called the skill in every case, another never did; the TUI and local models are not verified |
| Cursor | Project rules referring to canonical sources | Rules-based adapter, outside the plugin and the setup |

The plugin serves Claude Code and Codex; `forge_setup.py` gives OpenCode the same activation line.
[Installation](05-installation.md) contains the commands and the activation lines. This
page explains the runtime differences.

## Claude Code

The plugin lists its skills and six roles whose tool limits the host enforces, five of them without the file-editing tools; every other role and skill is reached by path from the framework tree and runs as a general
agent reading its role file. The plugin's SessionStart hook runs on start, resume, clear
and compaction and boots Buddy only where the project's `AGENTS.md` carries the activation
line, in this checkout, on another local branch, or added on the fetched upstream of the
current branch; after a compaction it sends the list of rule files to reread and the standing
rules again, not the start entry. It yields to a leftover machine or project entry so
Buddy boots once. In every project it also clears skill links an earlier version installed
([Earlier versions](05-installation.md#earlier-versions)). It is Claude-specific, not a hook for other hosts.

File access and role discovery are separate concerns. A path being readable does not
prove that its instruction files or subagent wrappers were loaded, and a plugin user
needs a `Read` allow rule for the plugin root to avoid a prompt on every boot read.

## OpenCode

OpenCode reads the project's `AGENTS.md` itself and lists skills from its skills
folder. The setup writes the `forge:boot` skill there, which names a Forge folder and
the boot-entry command; no OpenCode JSON configuration is edited. Local project
AGENTS instructions add the consumer's rules; framework availability does not replace
them.

OpenCode has no SessionStart hook: the activation line asks the model to call the
skill. Roles run as general agents that read their file. Verify in the session that
the skill was called; do not infer host parity from shared Markdown.

## Codex

The plugin carries the skills, including `forge:boot`, and no roles; roles run as
general agents reading their role file. The activation line in the project's
`AGENTS.md` asks Codex to run the boot
skill. Setup writes a second line below it: it asks Codex to reread Forge's rules after a
compaction; nothing else brings them back there. Codex copies a local plugin into its cache, so an edit in a checkout needs a
refresh there. The primary session follows the boot entry even without an explicitly
selected Buddy role. Delegated roles follow their
own canonical role rather than repeating primary-session bookkeeping.

Codex's writable workspace can retain a read-only `.git`, including linked-worktree
Git directories. For authorized Git writes and the boot fetch helper, the caller
uses the offered `require_escalated` route directly. Auto-review may approve it
without a human prompt; no success or automatic approval is guaranteed. Read-only
queries stay sandboxed where permitted. The [Codex execution contract](../agents/buddy/codex-execution.md)
keeps tool approval distinct from commit/push authority and records denial handling.
Forge neither removes this host boundary nor installs blanket Git allow rules.

In the Forge repository itself, generated role defaults distinguish report-only reviewers
from writers; with the plugin, a role runs as a general agent and its limits are
instructions. A report
role returns its complete artifact inline; the parent persists it verbatim before
any downstream consolidation that requires it. Runtime overrides may change the
sandbox. Verify effective permissions before describing read-only enforcement.

A passing managed-file check does not establish live AGENTS loading or role discovery.
A fresh acceptance session must demonstrate those behaviors. Claude SessionStart scripts are not Codex boot hooks.

## T3 Code

[T3 Code](https://github.com/pingdotgg/t3code) is an interface that runs the coding agents
installed on your machine. Forge needs no setup of its own there: install it for Claude Code
and Codex as usual, and switch Buddy on in the project. The maintainer has tested it
this way with both. T3 Code's own instructions open a new top-level thread only when you ask for one, so
ask for it when a build should run in a chat of its own.

## Cursor

The [Cursor adapter](../orchestrators/cursor/README.md) supplies project rules for
reading Forge's canonical instructions. Its layout and setup differ from the
plugin (Codex, Claude Code) and OpenCode's boot skill.

Treat these as shipped rules, not evidence of equivalent subagent execution,
permission enforcement or setup coverage. Verify what the actual Cursor session
loads and can execute before applying a method that requires independent agents.

## Delegation vehicles

Buddy chooses inline work, an isolated agent or a persistent session
(`agents/buddy/delegation.md` §Vehicle choice). What each host
offers differs; treat unverified rows as unknown, not as parity.

| Host | Isolated agent | Persistent user-visible session | Own worktree per writer |
|---|---|---|---|
| Claude desktop app | Subagents | Yes. A session started without a worktree shares the commissioning checkout and branch (observed: `git rev-parse --show-toplevel` → the main checkout, branch `main`) | Optional at session start (own worktree and branch) |
| Claude Code CLI | Subagents | Background sessions per the host documentation; not verified here | `--worktree [name]` starts a session in a new git worktree (seen in `claude --help`); per the host documentation it lies inside the checkout at `.claude/worktrees/<name>` on branch `worktree-<name>`, location not verified by a run |
| Codex | General agents reading the role file (the plugin lists no roles; generated role copies only in the Forge repository's own `.codex/agents/`) | Not verified | Not verified |
| OpenCode | General agents reading the role file | Not verified | Not verified |
| Cursor | Not verified | Not verified | Host worktree feature; not verified here |

In software work, where §Vehicle choice gives work a session, Buddy starts it himself,
within the host limits and authorization that section names; in on-demand work only when
you or the project's rules ask for one. A chat that commissions a
session coordinates that work and is where the user reads
(`agents/buddy/coordinating-sessions.md` §Coordinator, §One reading place); a
session's model follows `framework/models.md` §A persistent session's model.
Host boundaries there: on the Claude desktop app the start call takes a model at
or below the starting chat's (per its start tool's description; not verified by
a run); it reports a session's turn end to the starting chat, quoting the start
of its last message (seen in use), but after a turn the user began in that session it holds the report back until the
user writes to the starting chat, while a message the session sends itself arrives at once (both seen in use; what a session therefore sends: `agents/buddy/coordinating-sessions.md` §Buddy-to-Buddy), reports the end of a chat's own background
agent or background command to that chat (seen in use), and per its tool
descriptions, not verified by a run, can archive a session and offers a
scheduled wake-up or a monitor in some modes. How a wait on such work ends a
turn: `agents/buddy/background-wait.md`. Two limits of the Claude desktop app were seen in
use while one chat coordinated several sessions, not tested by a run. First, a
session start is refused in a turn that the completion notice of the
coordinating chat's own background agent began: the start tool answered with a
refusal that asked for a proposal instead, so no turn of such a chain started
the next session; starts in turns begun by the user's message or by a session's
turn end succeeded (the latter not while the user works over Remote Control, the
fourth limit below). Second, every session turn end it reports begins a turn of the
coordinating chat that expects a reply, also when the session brought neither a
return nor a question. The order of calls and the one-line reply that answer
them: `agents/buddy/coordinating-sessions.md` §Coordinator, §One reading place, §Session end.
A third limit of the Claude desktop app was seen in use, not tested by a run:
after 20 messages from one session to other sessions since the user last typed
in it, the host delivers no further message from it until the user writes there
again; a message to a session that is busy or away is queued, and that session
holds it. Peers that message each other therefore cannot run for long without
the user; Forge runs parallel work under one coordinator instead. What the
coordinator does about the cap: `agents/buddy/coordinating-sessions.md` §One
reading place.
A fourth limit of the Claude desktop app was seen in use, not tested by a run:
while the user works over Remote Control, a turn begun by a session's turn end
cannot start a session (the start tool says so and asks to tell the user in one
line to start it in the desktop app); in the same use a start in a turn the user
began succeeded, and so did a further brief to an existing session. What the
coordinator does then: `agents/buddy/coordinating-sessions.md` §Coordinator.
A fifth limit of the Claude desktop app was seen in use: a session started with a freshly cut worktree as its
working folder put a question to the user whether to trust that folder, and a declined question ended the start
with nothing run (four such starts; none of 21 sessions started in the project's own folder and sent to their
worktree by the brief brought the question, and none started in a worktree the app cut itself inside a project). What the coordinator does about it:
`agents/buddy/concurrent-writers.md` §Concurrent writers.
Facts of the Claude desktop app behind a change from talk chat to building chat and the replacement of a coordinating chat
(`agents/buddy/chat-cuts.md`). Seen in use: a session started from a chat in a worktree with `use_worktree: false` works in
that worktree on its branch and finds the open workflow run there; `get_usage` reports a chat's own size in tokens. Per its
tool descriptions, not verified by a run: without that parameter such a session gets a worktree of its own; archiving a
chat also archives the finished sessions it started; `detach_session` ends that tie and the turn-end reports to the
starter, and is refused for a session that shares another session's worktree. Whether other hosts report a chat's size is
not verified here.
A host's permission prompts for a session's tool
calls appear in that session, not in the coordinating chat. Other hosts' start
models, turn-end notices and archiving are not verified here.

Fallbacks: without a persistent-session vehicle, Buddy does the work himself,
inline and with isolated agents, and finishes it (`agents/buddy/delegation.md`
§Vehicle choice); a brief the user opens in a chat of their own is an option
only when the user asks for it, or when the host refused a start and offers that
proposal instead; and where the host's start call takes no model, Buddy asks the user
to start the session on the one the brief names. Without turn-end notices, archiving or messages
between chats, the coordinator reads the return and record locations at its own
turns, names the session to close, takes a session's questions from its return
and starts a new session for a further brief
(`agents/buddy/coordinating-sessions.md` §Session end). Without per-writer
worktrees, only one writing workstream runs per checkout
(`agents/buddy/concurrent-writers.md`).

## Pictures in the chat

Where the user would have to piece an answer together from text, Buddy draws it in the chat
(`framework/standing-block.md`, "Picture"). The answer comes first as text; the picture is to follow within about three
minutes, drawn by the same chat after a short worksheet (`references/pictures.md`). In the Claude desktop app a plugin hook
puts these steps beside the app's own drawing guide, which is made for quick sketches. On request the skill
`deep-picture` makes a more thorough one in the background, in about fifteen minutes and with about a million tokens: an
agent of its own researches and draws, two readers check whether it is true and whether it is understood. Both ways were
tried in headless sessions with a stand-in for the drawing tool, not yet in the app itself. For a polished HTML version
Forge points to Diagram Design, if that separate plugin is installed; Forge neither contains nor installs it.
What a host draws in the chat:

| Host | Draws with | Evidence |
|---|---|---|
| Claude desktop app | Its drawing tool (`show_widget`) | Pictures seen in use |
| Claude Code CLI | Nothing known: table or short text | No drawing tool seen; not verified by a run |
| Codex app | Mermaid, and its bundled `visualize` plugin | The app's own instructions to the model and the plugin's text, app version 0.180.0-alpha.5.1; no picture seen |
| Codex CLI | Mermaid, as a character drawing | 0.171.0 drew a flowchart in the user's message; an answer was not seen |
| OpenCode, Cursor | Not verified: table or short text | None |

## Hooks and enforcement

Shared Git hooks run at commit time when installed in the active repository.
Their source happens to live under the Claude adapter but they are Git mechanisms.
They do not intercept each agent write.

| Check | Behavior |
|---|---|
| Plan validation | Blocks on applicable plan errors |
| Commit convention | Blocks invalid commit messages in commit-msg mode |
| Skill frontmatter | Blocks invalid applicable skill metadata |
| Secret scan | Advisory; scanner availability affects coverage |
| Source verification | Advisory evidence-pointer checks |
| Spec rule placement | Advisory; only with spec or task files staged |
| Instruction unit size | Blocks an oversized unit, in a Forge checkout only |
| Repository's own pre-commit checks | Block on failure when Forge is the direct Git hook |

Forge runs two tool-event hooks, both `PostToolUse` and on Claude Code only: one on `Bash` names the file holding a
command's output when the host moved it there, one on the desktop app's drawing guide adds Forge's steps for a
picture. They check and block nothing. There is no `PreToolUse` or
`UserPromptSubmit` hook, and Codex and OpenCode are not covered.
Write-time behavior relies on instructions, protocols and the host's real permissions.
See the [enforcement registry](../framework/enforcement-registry.md) for distinctions.

## Adding a new adapter

Keep wrappers thin, preserve consumer scope, and document actual discovery and boot
mechanisms. Exercise the selected capability closure and fresh-session behavior.
An adapter must state unsupported behavior rather than imply universal parity.

Changes to hooks, scripts, manifests or host settings take the full path of
[installation activation](../framework/installation-activation.md). Do not introduce an independent background updater or bypass
managed-file ownership checks.

Next: [Maintainer guide](08-development-and-maintenance.md) · [Agent guide](09-agent-guide.md).
