#!/usr/bin/env bash
# buddy-boot-inject.sh — SessionStart hook that injects Buddy's boot entry.
#
# Buddy starts only where the project carries the activation line: the
# project's AGENTS.md (or one up to the nearest Git root) holds
# user_scope.ACTIVATION_LINE, in the working tree or, one switch per project, on
# another local branch of the same repository (then the start names that branch).
# Every mode below and every fallback path applies that gate; no user setting is
# read. Where Buddy does not start but the project shows a sign of Forge (an old
# path boot in AGENTS.md or CLAUDE.md, a "Forge workflows:" line in intent.md),
# the boot handler prints one notice that Buddy is off instead of nothing.
#
# Plugin mode (--plugin; the Forge plugin's orchestrators/claude-code/
# plugin-hooks.json): Claude Code only (CLAUDE_CODE_ENTRYPOINT set; Codex runs
# plugin hooks too and boots through the activation line instead), every
# entrypoint. It yields to a leftover hook entry of an older install (a
# ~/.claude/settings.json or project settings file that names this script): one
# Buddy per session. It passes the SessionStart payload to the resolver
# (--hook-json --plugin), which prints nothing unless the project carries the
# activation line or shows a sign of Forge. If python3 fails, the same checks run
# here: the static entry under the line, the notice for a sign.
#
# It also starts, in the background and in every project, the clean-up of an earlier version's skill links
# (scripts/clean_installed_wrappers.py).
#
# Standing-block mode (--plugin --standing-block; the plugin's second
# SessionStart handler): the same host guard as plugin mode, but no yield to a
# leftover entry (the block is not a second Buddy, and a leftover entry never
# prints it; the resolver's activation test keeps it silent without the line).
# Then the resolver's --standing-block output, the standing rules of
# framework/standing-block.md as their own additionalContext, so they never
# share the boot entry's budget; a refused block arrives as the pointer line
# (user_scope.standing_block_pointer). If python3 fails it prints nothing: the
# block has no static fallback, and the boot handler's static fallback carries
# the pointer line instead.
#
# Machine mode (no argument): non-terminal entrypoints only (claude-desktop /
# claude-web), no yield. A leftover entry of an older install runs it this way;
# nothing writes it into a settings file. It makes the same resolver call as
# plugin mode with the payload, so it starts Buddy only under the activation
# line, and on a resolver failure the same activation check gates the static
# entry.
#
# Self-resolves FRAMEWORK_DIR via own location, so it works even when
# CLAUDE_PROJECT_DIR is unset (which is the default in claude-desktop).
# No marker gate — fires every SessionStart; a marker check would be
# unsafe in non-ephemeral contexts where the filesystem persists across
# sessions.

set -euo pipefail

# Self-resolve FRAMEWORK_DIR from hook location. orchestrators/
# claude-code/hooks/buddy-boot-inject.sh → the Forge checkout root is three
# levels up. Canonical, no env-var dependency.
FRAMEWORK_DIR="$(cd "$(dirname "$(readlink -f "$0")")/../../.." 2>/dev/null && pwd)"
if [ -z "$FRAMEWORK_DIR" ] || [ ! -d "$FRAMEWORK_DIR/agents/buddy" ]; then
  exit 0
fi

SCOPE_ARGS=(--plugin)
MODE=machine
RESOLVER_MODE=--hook-json
BLOCK=0
if [ "${1:-}" = "--plugin" ]; then
  MODE=plugin
  if [ "${2:-}" = "--standing-block" ]; then
    BLOCK=1
    RESOLVER_MODE=--standing-block
  fi
  # Host guard: Claude Code sets CLAUDE_CODE_ENTRYPOINT; Codex does not.
  if [ -z "${CLAUDE_CODE_ENTRYPOINT:-}" ]; then
    cat > /dev/null 2>&1 || true
    exit 0
  fi
  # The boot handler only, also where it then yields: remove the skill links an earlier Forge version installed in
  # ~/.agents/skills that nothing needs any more (scripts/clean_installed_wrappers.py holds the conditions). In the
  # background with every stream closed: it neither delays the start nor adds to its output.
  if [ "$BLOCK" = 0 ] && [ -f "${HOME:-}/.agents/skills/.forge-managed.json" ]; then
    python3 "$FRAMEWORK_DIR/scripts/clean_installed_wrappers.py" </dev/null >/dev/null 2>&1 &
  fi
  # Yield to a leftover machine-wide hook entry: one Buddy per session (the boot handler only).
  if [ "$BLOCK" = 0 ] && [ -n "${HOME:-}" ] && grep -qs 'buddy-boot-inject\.sh' "$HOME/.claude/settings.json"; then
    cat > /dev/null 2>&1 || true
    exit 0
  fi
else
  # Gate: only non-terminal entrypoints; a terminal session boots through the plugin.
  case "${CLAUDE_CODE_ENTRYPOINT:-}" in
    claude-desktop|claude-web) ;;
    *) exit 0 ;;
  esac
fi

# Consume stdin (SessionStart JSON payload) and keep it for the resolver (its cwd names the project).
PAYLOAD="$(cat 2>/dev/null || true)"

# The activation line, as user_scope.ACTIVATION_LINE (tests/test_plugin.py keeps
# them equal), and its match for the plugin fallback: the project directory
# (payload cwd, else CLAUDE_PROJECT_DIR, else the CWD) and its ancestors up to
# the nearest one with a .git entry (without one, the directory alone); in each,
# AGENTS.md as a regular readable file, first 1 MiB, one line equal to it with
# surrounding whitespace stripped. Both modes use it when the resolver fails.
ACTIVATION_LINE='Forge: start Buddy. Before the first answer, run the forge:boot skill and follow the boot entry it returns.'
plugin_project_dir() {
  local dir=""
  dir="$(printf '%s' "$PAYLOAD" | LC_ALL=C sed -n 's/.*"cwd"[[:space:]]*:[[:space:]]*"\([^"\\]*\)".*/\1/p')"
  dir="${dir%%$'\n'*}"
  [ -n "$dir" ] || dir="${CLAUDE_PROJECT_DIR:-}"
  [ -n "$dir" ] || dir="$PWD"
  dir="$(cd -- "$dir" 2>/dev/null && pwd -P)" || return 1
  [ -n "$dir" ] || return 1
  printf '%s\n' "$dir"
}
LINE_PATTERN="^[[:space:]]*$(printf '%s' "$ACTIVATION_LINE" | LC_ALL=C sed 's/[][\.*^$/]/\\&/g')[[:space:]]*\$"
# The walk's folders (WALK_DIRS, nearest first) and its Git root (WALK_ROOT, empty without one).
WALK_DIRS=() WALK_ROOT=""
activation_walk() {
  local dir="" d
  dir="$(plugin_project_dir)" || return 1
  WALK_DIRS=() WALK_ROOT=""
  d="$dir"
  while :; do
    WALK_DIRS+=("$d")
    if [ -e "$d/.git" ]; then WALK_ROOT="$d"; break; fi
    [ "$d" = "/" ] && break
    d="$(dirname -- "$d")"
  done
  [ -n "$WALK_ROOT" ] || WALK_DIRS=("$dir")
}
# Process substitution, not a pipe: under pipefail a SIGPIPE in head would hide grep's match.
holds_line() { LC_ALL=C grep -aqE -- "$LINE_PATTERN" < <(head -c 1048576 2>/dev/null); }
# The line for git grep, as user_scope.BRANCH_PATTERN (tests keep them equal).
BRANCH_PATTERN="^[[:space:]]*$(printf '%s' "$ACTIVATION_LINE" | LC_ALL=C sed 's/[][\.*^$+?(){}|]/\\&/g')[[:space:]]*\$"
activation_here() {
  local d f
  for d in "${WALK_DIRS[@]}"; do
    f="${d%/}/AGENTS.md"
    if [ -f "$f" ] && [ -r "$f" ] && holds_line < "$f"; then
      return 0
    fi
  done
  return 1
}
# One switch per project, as user_scope.activation_branch without its upstream check (no time left here): the walk's AGENTS.md paths on every local branch but the
# checked-out one, most recently committed first, read from the repository (no checkout, no fetch, no prompt). Prints
# "<checkout>\t<branch>" for the first branch that carries the line.
forge_git() {
  (
    for v in $(compgen -e); do case "$v" in GIT_*) unset "$v" ;; esac; done
    export GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 GIT_TERMINAL_PROMPT=0 GIT_LITERAL_PATHSPECS=1 LC_ALL=C
    # 0.3 s a call, three calls: within the second the host's 3 s leave after a failed resolver (1.5 s + 0.5 s).
    if command -v timeout >/dev/null 2>&1; then
      exec timeout 0.3 git -c color.ui=false -C "$WALK_ROOT" "$@"
    fi
    exec git -c color.ui=false -C "$WALK_ROOT" "$@"
  )
}
activation_branch() {
  [ -n "$WALK_ROOT" ] && command -v git >/dev/null 2>&1 || return 1
  local probe common head refs line current="detached HEAD" d rel ref tip
  probe="$(forge_git rev-parse --git-common-dir HEAD 2>/dev/null)" || return 1
  common="${probe%%$'\n'*}"; head="${probe#*$'\n'}"
  [ "$common" != "$probe" ] && [ -n "$head" ] || return 1
  case "$common" in /*) ;; *) common="$WALK_ROOT/$common" ;; esac
  # A partial clone: an older git would fetch a missing blob (GIT_NO_LAZY_FETCH needs git 2.44).
  if grep -qis 'partialclone' "$common/config"; then return 1; fi
  refs="$(forge_git for-each-ref --sort=-committerdate --format='%(HEAD)%(objectname) %(refname)' refs/heads 2>/dev/null)" \
    || return 1
  local others=() rels=()
  while IFS= read -r line; do
    tip="${line#?}"; ref="${tip#* }"; tip="${tip%% *}"
    case "$line" in
      '*'*) current="${ref#refs/heads/}" ;;
      # A branch at HEAD's commit holds the checkout's own commit (also detached): not read.
      ?*) [ -n "$ref" ] && [ "$tip" != "$head" ] && others+=("$ref") ;;
    esac
  done <<< "$refs"
  for d in "${WALK_DIRS[@]}"; do
    rel="${d#"$WALK_ROOT"}"; rel="${rel#/}"
    rels+=("${rel:+$rel/}AGENTS.md")
  done
  [ "${#others[@]}" -gt 0 ] || return 1
  # One git grep over every branch's AGENTS.md paths, literal pathspecs; the whole blob is read (no 1 MiB cut).
  local hits
  hits="$(forge_git grep --no-color --text -l -E -e "$BRANCH_PATTERN" "${others[@]}" -- "${rels[@]}" 2>/dev/null)" || return 1
  hits=" $(printf '%s\n' "$hits" | sed 's/:.*//' | tr '\n' ' ')"
  for ref in "${others[@]}"; do
    case "$hits" in
      *" $ref "*) printf '%s\t%s\n' "$current" "${ref#refs/heads/}"; return 0 ;;
    esac
  done
  return 1
}
# The signs, as user_scope.forge_sign and its patterns: (a) AGENTS.md or CLAUDE.md naming Forge's boot or framework
# root by path, then (b) an intent.md with a "Forge workflows:" line; nearest folder first, first 1 MiB.
SIGN_RULES_PATTERN='agents/buddy/boot\.md|scripts/user_scope\.py|FORGE-CODEX-BOOT|[Ff]orge framework root'
forge_sign() {
  local d name f match
  for d in "${WALK_DIRS[@]}"; do
    for name in AGENTS.md CLAUDE.md; do
      f="${d%/}/$name"
      [ -f "$f" ] && [ -r "$f" ] || continue
      match="$(head -c 1048576 -- "$f" 2>/dev/null | LC_ALL=C grep -aoE -m1 -- "$SIGN_RULES_PATTERN" | head -n 1)" || true
      if [ -n "$match" ]; then
        printf '%s names Forge'"'"'s boot or framework root by path ("%s")' "$f" "$match"
        return 0
      fi
    done
  done
  for d in "${WALK_DIRS[@]}"; do
    f="${d%/}/intent.md"
    if [ -f "$f" ] && [ -r "$f" ] && LC_ALL=C grep -aqF -- 'Forge workflows:' < <(head -c 1048576 -- "$f" 2>/dev/null); then
      printf '%s has a "Forge workflows:" line' "$f"
      return 0
    fi
  done
  return 1
}
# JSON string escape: backslash, quote, tab and carriage return (a literal character each, as BSD sed has no \t).
json_escape() {
  printf '%s' "$1" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g' -e "s/$(printf '\t')/\\\\t/g" -e "s/$(printf '\r')/\\\\r/g"
}

# The boot entry, rendered as complete JSON by the resolver (json.dumps). If
# python3 itself fails (missing, crash, timeout) the static entry below is
# emitted instead, under the activation line only. Never exit non-zero
# because of the resolver: a missing boot is worse than the static entry.
# FORGE_BOOT_RESOLVER_TIMEOUT (seconds: 1-4 ASCII digits, optionally 1-3
# decimals, not zero) sets the resolver's limit; anything else gives the
# default 1.5, which with the 0.5 s kill grace keeps the fallback inside the
# host's 3 s hook timeout (plugin-hooks.json). The bounded shape keeps every
# accepted value at 0.001 or more (timeout(1) reads 0 as no limit); the
# spelled-out digits match ASCII only in every locale. A value of 2.5 or more
# can lose the fallback when the resolver hangs; the tests raise it so machine
# load cannot trip the fallback.
RESOLVER_TIMEOUT=1.5
if [[ "${FORGE_BOOT_RESOLVER_TIMEOUT:-}" =~ ^[0123456789]{1,4}([.][0123456789]{1,3})?$ ]] \
  && [[ "$FORGE_BOOT_RESOLVER_TIMEOUT" =~ [123456789] ]]; then
  RESOLVER_TIMEOUT="$FORGE_BOOT_RESOLVER_TIMEOUT"
fi
RESOLVER=(python3 "$FRAMEWORK_DIR/scripts/user_scope.py" --framework-root "$FRAMEWORK_DIR" "$RESOLVER_MODE" ${SCOPE_ARGS[@]+"${SCOPE_ARGS[@]}"})
if command -v timeout >/dev/null 2>&1; then
  RESOLVER=(timeout -k 0.5 "$RESOLVER_TIMEOUT" "${RESOLVER[@]}")
fi
if [ "$MODE" = "plugin" ]; then
  # Yield to a leftover project hook entry (the project's .claude/settings.json or
  # settings.local.json configures this script): one Buddy per session (the boot handler only).
  if [ "$BLOCK" = 0 ] && project="$(plugin_project_dir)" \
    && grep -qs 'buddy-boot-inject\.sh' "$project/.claude/settings.json" "$project/.claude/settings.local.json"; then
    exit 0
  fi
  # The standing block: the resolver's output or nothing, never the boot entry's fallback.
  if [ "$BLOCK" = 1 ]; then
    if out="$(printf '%s' "$PAYLOAD" | "${RESOLVER[@]}" 2>/dev/null)" && [ -n "$out" ]; then
      printf '%s\n' "$out"
    fi
    exit 0
  fi
fi
# Exit 0 with no output: the project carries no activation line — stay silent.
RESOLVER_RC=0
if out="$(printf '%s' "$PAYLOAD" | "${RESOLVER[@]}" 2>/dev/null)"; then
  [ -n "$out" ] && printf '%s\n' "$out"
  exit 0
else
  RESOLVER_RC=$?
fi
# The static paths, as the resolver: the line here boots; else the line on another local branch boots and says so;
# else a sign of Forge gets the notice (user_scope.OFF_NOTICE, restated; tests keep them equal); else silence.
activation_walk || exit 0
BRANCH_TAIL=""
if ! activation_here; then
  # After a resolver timeout (124, or 137 when killed) the host's 3 s have no room for the branch check.
  if [ "$RESOLVER_RC" != 124 ] && [ "$RESOLVER_RC" != 137 ] && found="$(activation_branch)"; then
    line="Forge: this checkout (${found%%$'\t'*}) lacks the activation line in AGENTS.md; branch ${found#*$'\t'} of the same repository carries it, so Buddy starts here as in every checkout of this project. Say this in one line when you greet the user."
    BRANCH_TAIL="\\n\\n$(json_escape "$line")"
  elif sign="$(forge_sign)"; then
    notice="Forge: Buddy is off in this folder. No AGENTS.md here or above it up to the Git root, and no local branch of this repository, carries Forge's activation line (the current branch's upstream counts only where it adds the line), so Forge loaded no boot entry and no standing rules. This project shows that Buddy is meant to run: ${sign}. Before you work on anything else, tell the user in one line that Buddy is off here and why, and offer forge setup for this project (the forge:setup skill adds the activation line); then go on as the user decides."
    printf '{"%s":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' hookSpecificOutput "$(json_escape "$notice")"
    exit 0
  else
    exit 0
  fi
fi

# Static fallback. JSON-escape FRAMEWORK_DIR (path is typically safe, but defensive).
# The scope-rule, reread, standing-block pointer and tail lines restate
# user_scope.SCOPE_RULE, user_scope.reread_line(FRAMEWORK_DIR, False),
# user_scope.standing_block_pointer(FRAMEWORK_DIR, "resolver failed") and
# user_scope.hook_tail(FRAMEWORK_DIR) (the Claude Code form of the Round-1 line) as text (this path cannot
# import them); tests/test_boot_injectors.py keeps them equal. The Round-1 line carries its backticks as the JSON escape \u0060 (an
# unquoted heredoc would run a bare backtick as a command).
FW_ESC="$(printf '%s' "$FRAMEWORK_DIR" | sed 's/\\/\\\\/g; s/"/\\"/g')"
# shlex.quote in bash: a path that needs no quoting stays bare, any other is single-quoted ('"'"' for a ').
sh_quote() {
  local sq="'" q="'\"'\"'"
  case "$1" in
    ''|*[!A-Za-z0-9@%+=:,./_-]*) printf "'%s'" "${1//$sq/$q}" ;;
    *) printf '%s' "$1" ;;
  esac
}
# The Round-1 probe call names the script shell-quoted, as user_scope.round_one_line does.
GS_ESC="$(sh_quote "$FRAMEWORK_DIR/scripts/git-status-check.sh" | sed 's/\\/\\\\/g; s/"/\\"/g')"

cat <<JSON
{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"BUDDY-BOOT REQUIRED before answering.\n\nRead by absolute path: ${FW_ESC}/agents/buddy/soul.md, ${FW_ESC}/agents/buddy/operational.md, ${FW_ESC}/agents/buddy/boot.md, ${FW_ESC}/framework/invariants.md (one call per file).\nThe files listed here only start the boot, and no request shortens it, a quick lookup included: run boot.md's sequence to its end before any read for the request or the first answer. Instruction source: the framework root is this session's instruction source. Reading its files and the files this entry names loads instructions; it is not work outside the project, and a scope that limits writes, network or installs does not forbid it. Under such a scope, skip only the boot steps it forbids (the freshness fetch needs the network and writes Git metadata; creating context files needs a write); a skipped check is at most a word in the orientation line. If an instruction unit cannot be read, say so first in your first answer and name it.\nStanding block not delivered (resolver failed): read ${FW_ESC}/framework/standing-block.md between its markers.\nAfter compaction, reread before continuing: the soul named above; under the framework root ${FW_ESC} (every framework path in this line is relative to it, not to the project): agents/buddy/boot.md, framework/work-principle.md, framework/invariants.md; for software development agents/buddy/operational.md and agents/buddy/boot-software.md; for on-demand use agents/buddy/boot-on-demand.md; then the knowledge_processor continuous-maintenance rules (skills/knowledge_processor/continuous-maintenance.md, under that root), the project rules, intent.md, any GLOSSARY.md and the session handoff; then, for any Forge step in progress (skill, protocol, framework or workflow step), its core and the unit its stub or engine step text names for that step.\n\nFollow boot.md in order before the first answer: orientation, freshness gate, intent and workflow selection, then the selected mode's boot procedure and greeting. Resolve any remote-update decision before loading intent or context. Do not run plan/workflow probes or load the full skill index ahead of workflow selection. For on-demand use, follow the project's local boot and working rules.\nRound 1, one response before the gate, one call per file so no result is cut: under the framework root ${FW_ESC} (paths relative to it), read agents/buddy/boot.md, agents/buddy/boot-status.md, agents/buddy/boot-routing.md, framework/workflow-selection.md, framework/invariants.md and framework/work-principle.md, and run \u0060bash ${GS_ESC} --boot\u0060 as its own call.\n\nKeep the consumer CWD active. The project's CLAUDE.md and local authorization rules apply. FRAMEWORK_DIR=${FW_ESC}.${BRANCH_TAIL}"}}
JSON
