# 12 — Troubleshooting

Start with the boundary that failed: host entry, installation, continuity or selected
development state. Preserve the current files and diagnostic output before trying
a repair. A generic reset can destroy the evidence needed to recover safely.

## Setup problems

### Missing Python dependency or host command

Use the Python environment that provides PyYAML, and verify the intended host CLI
is installed and on the host's PATH. Creating a virtual environment does not
change the environment of every desktop host. Follow [installation prerequisites](05-installation.md#prerequisites).

### The setup stops and names a file

`forge_setup.py` reads and checks every target before its first write. It stops with
exit 2 and names the file and the reason when a target is edited, foreign or unreadable
(for example an edited `forge-boot` skill, or a settings file that is not valid JSON); nothing is
written then. Preserve that file, decide whether its content is yours, and run the setup
again once it is reconciled. `status` lists what the setup finds without writing.

### The plugin did not load or Buddy did not start

Check `claude plugin list` (or `codex plugin list`, with input from `/dev/null`) for
`forge@forge`. Buddy starts only where the project's `AGENTS.md` carries the activation
line, in the checkout or, on Claude Code, on another local branch of the repository or newly added on the
fetched upstream of the current branch; without it the plugin
only lists its skills. Where the line is missing but a rules file still boots Forge by path
or `intent.md` has a `Forge workflows:` line, Claude Code says at session start that Buddy
is off and offers the setup; `forge_setup.py status --project DIR` lists the older entries in
`AGENTS.md` and `CLAUDE.md` (`old_boot`). Buddy starting in a branch whose `AGENTS.md` lacks
the line means another local branch or the fetched upstream
carries it (in a subfolder, also an `AGENTS.md` above it, up to the Git root); the start names which.
If `~/.claude/settings.json` or the project's Claude settings still name `buddy-boot-inject.sh`
from an older installation, the plugin leaves the start to that
entry, which in its old form starts Buddy only in the desktop app and on the web, not in a
terminal; remove it. A project where the plugin is switched
off lists none of the skills ([two switches](05-installation.md#two-switches)). If `env.FRAMEWORK_DIR` is set in
`~/.claude/settings.json`, the boot's status probe reads that checkout instead of the
plugin root. A prompt on every boot read means the `Read` allow rule is missing
([installation](05-installation.md#switch-buddy-on)).

### OpenCode did not start Buddy

`opencode debug skill` lists `forge:boot` without starting a model; `forge_setup.py status`
says whether the boot skill is the one a setup run would write now (`skill_present`) and which
folder that names; the folder the installed skill points at stands in the skill file itself. A skill that names a versioned Claude Code
plugin folder needs the setup run again after a plugin update
([OpenCode](05-installation.md#opencode)).

## Host entry problems

### Buddy did not load the intended instructions

Check the actual host entry: the project's activation line,
OpenCode's boot skill, or Cursor project rules. Verify the framework root and
consumer CWD in a fresh session. Access to a directory does
not prove that its instructions loaded. Buddy runs the whole start before its first
answer, also for a quick question, and its first answer opens with the orientation
line (time, host, CWD; a blocked check is one word in it, such as `remote
unchecked`). An instruction file that could not be read is named first, before that
line. An answer without the orientation line suggests the start did not run. For a session that already ran, the
[session diagnosis](../skills/session_diagnosis/SKILL.md) checks its transcript first
for whether Forge loaded, with the lines that show it.

A generated role's read-only default is not proof of effective sandbox restrictions.
Inspect runtime permissions and report any mismatch. The
[host guide](07-tool-integrations.md) separates these mechanisms.

### Git reports a read-only `.git` inside a writable workspace

`cannot open .git/FETCH_HEAD: Read-only file system` during fetch/pull or an
`index.lock` write failure can come from Codex's protected Git metadata. Normal
file mode bits and trusted-project configuration do not override that mount.
For a concrete already-authorized write, use `exec_command` with
`sandbox_permissions="require_escalated"` when the host offers it; avoid a known
failing first attempt. Auto-review can handle eligible requests without involving
the user. A denied or unavailable approval remains a concrete host limit.

Do not change sandbox settings, move `.git`, add writable roots or grant blanket
Git access as a workaround. Fetch/pull authorization does not imply publication.
See the [Codex execution contract](../agents/buddy/codex-execution.md). A failed boot
fetch is reported on stderr; cached ahead/behind values do not prove remote freshness.

Outside the Forge checkout, the status check at session start runs no program named in the
project's own Git config (hooks, filters, ssh command, credential helper) and does not move
its `origin/*`; run `git fetch` before comparing with them
([script](../scripts/git-status-check.sh)).

### A software board starts during ordinary work

Check the workspace's intent and workflow selection. The installation makes tools
available; it does not select development. On-demand work follows local rules and explicitly
requested methods, except that a consequential open decision goes through the
[Council gate](../framework/workflow-selection.md#on-demand), which can start a read-only
Council unasked. Correct the selection at its source rather than deleting useful
skills from the installation.

## Knowledge and save problems

### A fact about the person would be written into the project

Stop that write. A fact about the person is not project context, and Forge keeps
none. Where the session start supplied a personal layer that names a place for it,
it goes there; otherwise report it as unroutable and do not park it in a shared
project handoff.

### A pending continuity operation remains

Use the continuity helper's scoped recovery interface. Inspect original, proposed
and current content plus dependent routes, then reconcile against a fresh snapshot.
Do not delete the pending record because one destination already contains the text.
An interrupted write may have completed before progress was recorded.

### Conditional publication reports a stale baseline

Recapture the required same-scope files and reconcile the intended change with the
new evidence. Do not retry prepared text blindly or bypass the helper with raw
writes. External writers may require an actual exclusive maintenance window.
See [continuity](../framework/continuity.md).

### Save cannot report completion

Identify whether the blocker is common knowledge reconciliation, a separate
repository's publication policy, or selected development obligations. Report partial
persistence accurately. An unrelated development blocker need not prevent ordinary
work, but it must remain visible and must not be silently cleared.

## Development problems

### A handoff refers to missing workflow state

The handoff does not contain the complete engine state. `.workflow-state/` is local
and gitignored in Forge; pushing the handoff does not transfer it. Confirm the exact
selected run and its authoritative state location. Do not recreate progress from
prose or bind every locally discovered workflow.

### A workflow definition is incompatible

Preserve the selected state and inspect the definition fingerprint and reviewed
compatibility mapping. Names and step counts do not prove equivalent semantics.
Restore is read-only with respect to progression; an engine resume command can
change pause state. Follow [development continuation](../framework/development-continuation.md).

### A Git hook blocks a commit

Read the named check. Applicable plan errors, commit format and skill frontmatter
can block, in a Forge checkout an oversized instruction unit too, and so can your own
`.pre-commit-config.yaml` checks, which Forge's hook runs. Secret scan, source
verification and spec rule placement are advisory in a local commit.
Correct the responsible source or investigate a reproducible validator defect.
Do not remove the hook to turn a failing check into a success claim.

### Navigation or generated wrappers are stale

Edit the canonical source and run the relevant generator, then inspect its diff
and check idempotency. A change to a host integration then follows
[installation activation](../framework/installation-activation.md). See [maintenance](08-development-and-maintenance.md#generators).

## When nothing helps

Record the exact command, selected profile, host, operation or workflow identity,
observed output and preserved local changes. Remove secrets and personal content
before sharing a report. A session diagnosis report names the failed layer with the
cited lines; share its shared copy, not the transcript. Use
[CONTRIBUTING.md](../CONTRIBUTING.md) for a reproducible issue, or
[SECURITY.md](../SECURITY.md) for a security concern.

Next: [Daily operations](13-operational-handbook.md).
