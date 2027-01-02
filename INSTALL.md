# Installing Forge — instructions for the AI agent

You are an AI coding agent (Claude Code, Codex, OpenCode or another) and the user asked you to install Forge from
this repository. Carry it out yourself: ask only where a step or the setup skill says to, and the user never writes or edits a file. Every
file the setup touches is written by `scripts/forge_setup.py`, except a hand-written older Forge boot entry in the
project's rules files, which you edit on the user's yes (the setup skill's §3 Old boot entries); you run commands and
report.

Forge is one plugin for Claude Code and Codex. The plugin, switched on for the user or per project in the host,
decides whether Forge's skills are available; it does not start Buddy by itself. Buddy, its orchestrator, starts only
in a project whose `AGENTS.md` carries Forge's activation line (in the checkout or, on Claude Code, on another local
branch of the repository, or newly added on the fetched upstream of the current branch), which the setup writes, with a second line below it for after a compaction
([Two switches](architecture-documentation/05-installation.md#two-switches)). OpenCode has no plugin, but the same
line works there: the setup gives it a `forge:boot` skill pointing at a Forge folder, and OpenCode reads the
`AGENTS.md` lines itself.

## 1. Check the prerequisites

Run, each as its own call:

- `command -v claude`, `command -v codex` and `command -v opencode`: the hosts on this machine. Set Forge up for
  each one found; say which. None found: stop and tell the user Forge needs Claude Code, Codex or OpenCode.
- `git --version` and `python3 -c "import yaml"`: Git and Python 3.10+ with PyYAML, for the `python3` on `PATH`
  (the boot calls plain `python3`). PyYAML missing: offer `python3 -m pip install --user pyyaml` and run it on the
  user's yes.

## 2. Add the plugin

For Claude Code and Codex, each one found (these commands write the host's own configuration; where your sandbox
blocks them, ask the user to approve the command):

```bash
claude plugin marketplace add NashEQify/forge
claude plugin install forge@forge --scope user
```

```bash
codex plugin marketplace add NashEQify/forge
codex plugin add forge@forge
```

OpenCode has no plugin step.

## 3. Find the plugin's folder

`<root>` is the installed plugin's folder:

- Claude Code: `claude plugin list --json`, the entry `forge@forge`: its `readFromFolder` when present, else its
  `installPath`.
- Codex: `${CODEX_HOME:-~/.codex}/plugins/cache/forge/forge/local`.

It holds `.claude-plugin/plugin.json`. Either host's folder serves; the setup finds every host itself. OpenCode's
boot skill names the folder the setup runs from; when that is Claude Code's versioned plugin folder, it names Codex's
stable folder if Codex has the plugin, else the versioned folder, and then the setup must be run again after a plugin
update. On a machine with only OpenCode clone Forge first (`git clone https://github.com/NashEQify/forge ~/forge`) and
use `~/forge` as `<root>`.

## 4. Set Buddy up

This session started before the plugin existed, so the plugin's skills are not listed here yet. Read
`<root>/skills/setup/SKILL.md` and follow it: it writes two lines into the project's `AGENTS.md` (the activation line and, below it, a line for after a compaction), Claude Code's `Read` allow rule and the deny rules that refuse reading secrets (`.env` files, SSH keys named `id_*`), on Linux with the temp folder in memory Claude Code's temp folder on disk, and OpenCode's boot skill, and
checks that a fresh session opens with Buddy's orientation line.

## 5. Report

Tell the user what was installed on which host, which project carries the line, what the fresh-session check showed (or that they
should open a new session and look for the orientation line), and that the lines in a project's `AGENTS.md` take effect for
teammates once they are committed. In later sessions the same setup is reachable on Claude Code and Codex as the `forge:setup` skill ("switch
Buddy on in this project", "Buddy off in this project", "remove Forge"); on OpenCode the agent runs `forge_setup.py` from the Forge folder.

## Remove

Read `<root>/skills/setup/SKILL.md` and run its removal (`forge_setup.py remove`) first, while the plugin's folder
still exists, then the host commands below. On OpenCode that removal is all there is (no plugin to uninstall); a
Forge clone made only for OpenCode stays until the user deletes it. Removal is these commands only; other files stay
as they are, as the setup skill says.

```bash
claude plugin uninstall forge@forge --scope user
claude plugin marketplace remove forge
```

```bash
codex plugin remove forge@forge
codex plugin marketplace remove forge
```

Hosts keep cache copies of a removed plugin for a while.
