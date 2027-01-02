# 05 — Installation

## Ask your agent

```text
Install Forge from github.com/NashEQify/forge
```

Your agent follows [INSTALL.md](../INSTALL.md) in the repository: it checks the prerequisites, adds the plugin on
each host it finds (Claude Code, Codex; OpenCode needs no plugin step) and runs
`scripts/forge_setup.py`, which writes the activation line into the project's `AGENTS.md`, Claude Code's `Read`
rules and OpenCode's boot skill. Then it checks that a fresh session opens with Buddy's orientation line. Nobody
edits a file by hand; the one exception is an older Forge boot entry someone wrote by hand, which the agent edits
on your yes ([Earlier versions](#earlier-versions)). Once installed, the `forge:setup` skill switches Buddy on or off in a project or removes
Forge, and most of the plugin's other skills offer it once when they run where Buddy is off.

The rest of this page is the reference: what the agent runs, and how to do it by hand.

## The plugin

Forge reaches Claude Code and Codex as one **plugin**. The plugin carries the skills,
the boot hook and the framework tree; one line in a project's `AGENTS.md` turns Buddy
on in that project ([Two switches](#two-switches)). OpenCode has no plugin, but the
same line reaches it through a boot skill the setup writes ([OpenCode](#opencode), below).

## Prerequisites

- Claude Code, Codex or OpenCode. Host applications and model access are separate from Forge.
- Git, and Python 3.10+ with PyYAML available to the `python3` the boot hook runs. The
  hook calls plain `python3`; a virtual environment does not change what a host runs.
- Bash and the Unix command-line tools the hook uses.

Cursor has a [rules-based adapter](07-tool-integrations.md#cursor), outside the plugin.

## Add the plugin

The marketplace is the Forge repository (`.claude-plugin/marketplace.json`); the plugin
is `forge`. Claude Code:

```bash
claude plugin marketplace add <marketplace>
claude plugin install forge@forge --scope user
```

Codex:

```bash
codex plugin marketplace add <marketplace>
codex plugin add forge@forge
```

`<marketplace>` is `NashEQify/forge` for the public repository, or the path of a local
Forge checkout. A local checkout is read in place by Claude Code: an uncommitted edit
in the checkout reached the next session without an update. Claude Code fell back to
HTTPS for the GitHub shorthand where no SSH key was configured. Codex copies the plugin
into its cache, so an edit in a checkout does not reach a session until the plugin is
removed and added again (`codex plugin marketplace upgrade` answered "up to date" and
was not shown to bring a new commit). The copy includes the checkout's `.git`: about 20
MB from the public marketplace, 165 MB from a local checkout of a large working copy.
Codex's boot status line then names a few uncommitted entries of that copy beside your
own.

The plugin lists twenty-two stand-alone skills (`council`, `frame`, `bedrock-drill`,
`code-review-board`, `root-cause-fix`, `spec-board`, `testing`,
`security-and-hardening`, `instruction-authoring`, `ux-authoring`, `frontend-ui-engineering`,
`frontend-design-tty`, `caveman`, `show-open-tasks`, `shipping-and-launch`,
`api-and-interface-design`, `session-diagnosis`, `improve-codebase-architecture`,
`workflow-router`, `zoom-out`, `boot`, `setup`) and six read-only roles whose tool limits the host enforces.
Its always-on cost is about 2,300 tokens: Claude Code's own estimate of 1,800 in a clean home for sixteen skills,
and about 500, reckoned from their length, for the six added since. Estimates for the same package have differed between installs by a few hundred tokens. Every other skill and
role is reached by path from the framework tree and runs as a general agent reading its
role file.

## Two switches

Two separate switches decide what Forge does in a project:

- **The plugin** decides whether Forge's skills are available. It is installed for
  the user, and the host can switch it on or off per project: on Claude Code the
  project's plugin choice (`enabledPlugins` in `.claude/settings.json` or
  `.claude/settings.local.json`), on Codex `[plugins."forge@forge"] enabled` in a
  trusted project's `.codex/config.toml`. A project where the plugin is switched off
  lists none of Forge's skills.
- **The activation line** decides whether Buddy, Forge's orchestrator, starts. Buddy
  starts only in a project whose `AGENTS.md` carries it. On Claude Code the line on any
  local branch starts him in every checkout of that repository; on Codex and OpenCode the
  checkout's own `AGENTS.md` must carry it. Where it is missing but the project
  shows an older Forge entry, Claude Code says at session start that Buddy is off and
  offers the setup. You do not write it by hand:
  ask Buddy or the setup to switch Buddy on in the project, and `forge:setup` writes
  the line and offers to commit it, so the whole team and every machine get it. Below it
  setup writes a second line for Codex: after a compaction the agent rereads Forge's rules.
  It starts nothing by itself; running the setup again adds it to an older project.

Switching the plugin on in an app does not start Buddy by itself. To stop Buddy in a
project, take the line out: ask `forge:setup` for "Buddy off in this project".
Switching the plugin off for that project removes Forge's skills there, but it is not
the way to stop Buddy while the line stays: on Codex the line can still lead the
session to Forge's boot.

## Switch Buddy on

`python3 <plugin root>/scripts/forge_setup.py` makes each of the writes below and is what the agent runs:
`status` (what is set), `project --project DIR` (the line, Claude Code's `Read` rules and, where it
applies, its temp folder),
`project --project DIR --off`, `every-session --off` (see [Earlier versions](#earlier-versions)) and `remove`.
Each prints what it wrote; running it again changes nothing, and `--dry-run` writes nothing.

**In one project.** `project --project DIR` adds this line to the project's
`AGENTS.md`; commit it, so a teammate who clones the project gets Buddy too:

```text
Forge: start Buddy. Before the first answer, run the forge:boot skill and follow the boot entry it returns.
```

Codex reads `AGENTS.md` itself and runs the skill. Claude Code does not read
`AGENTS.md`; the plugin's boot hook looks for the same line and injects the boot. Where
the line is absent, the hook boots nothing (it only clears old skill links,
[Earlier versions](#earlier-versions)), so the plugin costs a project without it only
the skill listing. Buddy's first reply opens with a line naming the machine, the time and
the folder; if the assistant answers without it, Forge did not load.

**Reads outside the project.** A plugin user needs an allow rule so the boot's reads do
not prompt on every start: `Read(//<plugin root>/**)` for the checkout or cache that
holds the plugin; without it, the boot's reads prompt. The setup also writes two deny
rules that keep secret files (`.env`, SSH keys) unread. `additionalDirectories` is not a
substitute: it also loads that folder's `.claude/skills` and `.claude/agents`.

**Temp folder on disk.** On Linux, when the system temp folder lies in main memory (tmpfs or
ramfs), `project` sets `env.CLAUDE_CODE_TMPDIR = "/var/tmp"` in Claude Code's user settings, so
sessions keep their working files on disk, where systemd removes them by age. It does so only when
`/var/tmp` is a writable folder on disk, systemd-tmpfiles has an age for it (boot-only lines do not
count), no `x` or `X` line excludes it or Claude Code's folder in it, its clean-up timer is active,
and the variable is set neither in the settings nor in the environment. Forge sets it in one settings
file at a time: under a second `CLAUDE_CONFIG_DIR`, `project` skips it. `status` shows the result and
the reason. `remove` takes the value out of that file, run under its config folder, while it is
unchanged; `--off` keeps it.

**Known limits.** A Claude Code session in the cloud works from committed files only
and starts without the machine's plugin. If `env.FRAMEWORK_DIR` is set in
`~/.claude/settings.json`, the boot's status probe reads that checkout instead of the
plugin root; unset it. The activation line starts the boot for the session you open;
a subagent a session spawns does not need its own.

### Earlier versions

Earlier versions could start Buddy in every session. This version starts Buddy only
where the activation line is. `forge_setup.py every-session --off` removes the old
setting; the `forge:setup` skill offers it when the setting is still there.

Earlier versions also started Buddy by path: a block between Forge's markers in a
project's `AGENTS.md` or `CLAUDE.md`, or a section written by hand that names a Forge
folder. A session started that way gets none of what the plugin delivers.
`forge_setup.py status --project DIR` lists such entries (`old_boot`);
`project --project DIR` takes out a block Forge wrote and puts the activation line in
its place, and lists a hand-written entry without editing it: the agent shows it to you
and edits it on your yes.

Earlier versions also installed links to Forge's skills in `~/.agents/skills`, with a list
of them in `.forge-managed.json`. Beside the plugin, Codex shows such a skill twice. At a
Claude Code session start the plugin removes a listed link by itself when its file is
unchanged and either Codex has the Forge plugin enabled and lists that skill from it (needs
Python 3.11) or its target is gone from a Forge checkout that is still there. Links you changed or added stay, and so do links to skills the
plugin does not list. `python3 <root>/scripts/clean_installed_wrappers.py --dry-run` prints
what would go.

## CI in your repository (optional)

Forge's Git hooks run only on the machine where they are installed. To run checks on
every push regardless of the machine, call Forge's reusable GitHub Actions workflow from
a workflow file in your repository. Forge contributes two checks that fit any
repository, run over each commit of the pushed range or of a pull request (on the first
push of a repository, over its whole history):

- **Commit format:** the first line of each message reads `type(scope): description`,
  with `type` one of `feat`, `fix`, `refactor`, `review`, `save`, `docs`, `chore`,
  `solve`, `build`, `audit`, `research`, the scope optional and an optional
  ` [Task-NNN]` at the end. This is the format Forge's local hooks enforce.
- **Secret scan:** gitleaks over each commit's changes, with the gitleaks configuration
  of the range's base commit (or gitleaks' default), not the one a pushed commit brings.
  In CI a finding fails the run; the local hook only warns.

Commits that GitHub makes itself (merge, squash and revert commits made on GitHub, whose
committer is GitHub) and commits by bot accounts (author name ending in `[bot]`, such as
Dependabot) never pass through a local hook. By default the commit-message checks (the
format and, where declared, the route trailer) exempt them and
names each one in the log; the secret scan still covers them. The exemption trusts the
commit's committer and author fields, which whoever makes a commit can set, so it keeps
the format check for cooperating contributors, not against a deliberate one. Set
`host-commits-format: strict` to check every commit, for example when you squash-merge
with conforming pull-request titles; under `strict` a bot or GitHub-made commit that
touches a declared product path is refused, since it carries no route trailer.

Your own tests, builds and linters stay yours: run them as commands through the
`commands` input, or as your own or external workflows next to Forge's job in the same
file.

```yaml
# .github/workflows/ci.yml
name: ci
on: [push, pull_request]
permissions:
  contents: read
jobs:
  forge:
    uses: NashEQify/forge/.github/workflows/consumer-checks.yml@<tag-or-sha>
    with:
      forge-ref: <tag-or-sha>     # required: the same ref as in `uses:`
      commands: |                 # optional, runs in your checkout
        python3 -m pytest -q
  tests:                          # your own workflow, if you have one
    uses: ./.github/workflows/tests.yml
  lint:                           # or an external reusable workflow
    uses: some-org/shared-workflows/.github/workflows/lint.yml@v1
```

Inputs: `forge-ref` (required: the ref of the check scripts the workflow fetches; give
the ref you use in `uses:`, and the run prints the commit it fetched), `commands`
(optional shell commands run with `bash -eo pipefail` in your checkout),
`host-commits-format` (`exempt`, the default, or `strict`), `forge-repository` (default
`NashEQify/forge`) and `runs-on` (default `ubuntu-latest`; the Forge job needs a Linux
x64 runner). The workflow supports the `push` and `pull_request` events and fails on any
other. GitHub Actions cannot call a workflow whose name arrives as an input, so your
other workflows are jobs in your file, as above. A push whose base commit is no longer in
the repository (a force push) or a shallow clone fails with that reason rather than
checking fewer commits. The run reports after a push; it blocks a merge only if you make
it a required check in your repository's branch protection.

## Updating

Claude Code and Codex update the plugin through their own commands (`claude plugin
marketplace update forge` and `claude plugin update forge@forge`; on Codex `codex plugin
remove forge@forge` then `codex plugin add forge@forge`, which brought a newer commit into the cache
where `codex plugin marketplace upgrade forge` had not been shown to). Both answered "already at the latest version" when nothing
had changed; an update to a newer commit was not shown. A local marketplace on a Forge
checkout follows the checkout (`git -C ~/forge pull`) on Claude Code, and OpenCode's
boot skill reads the Forge folder it names in place. Sessions already running keep what
they loaded. Changing Forge's own sources on a machine whose sessions read them follows
[installation activation](../framework/installation-activation.md).

## Removal

```bash
claude plugin uninstall forge@forge --scope user
claude plugin marketplace remove forge
codex plugin remove forge@forge
codex plugin marketplace remove forge
```

The host keeps its cache copies of a removed plugin for a while, and the marketplace
declaration it wrote to its settings goes with `marketplace remove`. These commands leave the activation lines, which are
your files: run the setup's removal first (`forge_setup.py remove --project DIR`), as
[INSTALL.md](../INSTALL.md#remove) does. On Codex,
run `codex plugin list` with input from `/dev/null`. Codex also leaves entries in its `config.toml` (the marketplace, the plugin and
trust levels of the folders it ran in), which are the host's.

## OpenCode

OpenCode has no plugin, but it reads a project's `AGENTS.md` itself (walking up from the
folder), and it lists skills from `${XDG_CONFIG_HOME:-~/.config}/opencode/skills/`. `forge_setup.py` uses
these, so the same activation line as on Claude Code and Codex starts Buddy in a
project. With `opencode` on `PATH`, `project` writes the boot skill
`forge:boot` (`opencode/skills/forge-boot/SKILL.md`), a short file that names a Forge
folder and the boot-entry command. OpenCode is the one host where the setup writes a Forge
folder's absolute path for the boot to find Forge (the path in Claude Code's `Read` allow
rule only permits reads), because OpenCode tells a skill only the folder its `SKILL.md`
sits in, and none of the folders it searches for skills holds Forge as a Claude Code or
Codex plugin or a clone installs it. The Forge folder the skill names is the one the setup ran from; when that
is Claude Code's versioned plugin cache, it is Codex's stable plugin folder if Codex has
the plugin, else the versioned folder, and then the setup is run again after a plugin
update (`status` reports the folder chosen). `remove` takes the skill and any Forge line
in OpenCode's global `${XDG_CONFIG_HOME:-~/.config}/opencode/AGENTS.md` out. No OpenCode JSON config is edited. The skill points at a Forge folder:
one found for Claude Code or Codex serves; on a machine with only OpenCode, clone Forge
(`git clone https://github.com/NashEQify/forge ~/forge`) and run
`python3 ~/forge/scripts/forge_setup.py`. `--host opencode` limits the host files a run
writes to OpenCode's. An edited or foreign `forge-boot` skill stops the setup with its path, and `remove` keeps an
edited one and names it. The check: `opencode run "hi"` in the project folder; the reply
opens with Buddy's orientation line. `opencode debug skill` lists `forge:boot` without
starting a model.

Next: [Host integrations](07-tool-integrations.md) · [Troubleshooting](12-troubleshooting.md).
