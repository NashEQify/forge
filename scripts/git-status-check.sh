#!/usr/bin/env bash
# git-status-check.sh — Parallel fetch + status-check for FRAMEWORK_DIR + CWD,
# and (--boot) the boot probe: every boot fact a script can gather in one call.
# A pull that changes this file is applied by the next session start.
#
# Used by the boot STATUS-CHECK step (agents/buddy/boot-status.md). Fetches
# origin (quiet) and reports repos that are behind, ahead or divergent, or
# carry uncommitted entries. Output is parsed by Buddy and surfaced in GREET if
# any repo is non-clean.
#
# Usage:
#   bash $FRAMEWORK_DIR/scripts/git-status-check.sh
#   bash <framework root>/scripts/git-status-check.sh --boot [--no-network]
#
# Output format without --boot (one line per non-clean repo; only present
# groups, in this order, separated by one space):
#   <path> [ahead N | behind M | ahead N, behind M]
#          [uncommitted: S staged, M modified, U untracked]
#   - uncommitted: porcelain entries (an untracked directory is one entry; an
#     entry can count as staged and modified); all three numbers always shown.
# Targets: the framework checkout when CWD is inside it, plus CWD's own Git
# root when that differs (e.g. a linked worktree nested in the framework).
# Or, if nothing to report:
#   (empty stdout)
# Fetch/status failures are reported on stderr, never as a clean stdout claim; empty stdout alone does
# not establish successful remote freshness. The caller owns tool approval.
# Without --boot nothing says that submodules were not looked at or that a
# repository's own origin refs did not move (see `greet:` and `remote:` below).
#
# Time limit: every git call on a target runs under `timeout`, `gtimeout` or,
# without both (stock macOS), a few lines of perl: fetch 5 s, status 10 s, each
# lookup 5 s. A Git root, branch, Git directory, config, fetch or status call
# that runs out is named on stderr with `unknown`. The comparison of the origin
# refs and the search for submodules report their notice instead. Without any of
# the three programs no git call runs and each counts as timed out.
#
# PATH entries that do not start with `/` are ignored: they can lie in the project.
#
# On a target other than the framework checkout the fetch adds objects only: it
# updates a copy of the refs, so the repository's own `origin/*` does not move
# (see untrusted_target); the behind count comes from that copy.
#
# --boot (the boot probe): the framework root is the directory above this
# script unless FRAMEWORK_DIR is set (an explicit FRAMEWORK_DIR wins). Targets:
# the framework always and CWD's Git root.
# Only the active project (CWD's Git root) gets the full status line; the
# other target (the framework from a consumer) is reported
# only as `<path> [behind N]` when it is behind: its own unpublished work
# (ahead, uncommitted) belongs to that repository's sessions.
# Prints, in this order:
#   orient: <YYYY-MM-DD HH:MM TZ> <hostname> <pwd>
#   <the status lines above for every non-clean target, reduced to behind for
#    the other targets; after a line with uncommitted entries:
#    `  entries: <path>, … (+N more)`, the first five porcelain paths as Git
#    prints them>
#   intent: <absolute path of the nearest intent.md walking up from CWD | none>
#   mode-line: <software | on-demand | none>   (only an explicit
#              `Forge workflows: …` line under the intent's `## Context`)
#   context-dir: <present | absent>             (<CWD>/context/)
#   backlog: <present | absent>                 (<CWD>/docs/backlog.md)
#   handoff: <context/session-handoff.md | context/session-handover.md | absent>
#   session-buffer: <pending N | none | absent> (<CWD>/docs/session-buffer.md;
#              N = lines starting with PENDING, `status: PENDING` lines, and
#              the list items, indented or not, under a `PENDING` heading)
#   pending-project: <present | absent>         (<CWD>/context/maintenance-pending.md)
#   plan: <present | absent>                    (<CWD>/docs/plan.yaml)
#   tasks-in-progress: <N>  (<CWD>/docs/tasks/*.yaml, archive/ excluded, whose
#              top-level status is in_progress)
#   binding: <present | absent>  (the handoff carries an opening marker of
#              the development-continuation envelope, as development_continuation.py
#              recognizes it, malformed ones included)
#   chub: <installed | the advisory line of chub-status-check.sh | not installed>
#              (not installed: the helper is not part of this installation)
# then five lines derived only from the facts above and the per-target fetch
# and status outcome (targets in target order):
#   mode: <software | on-demand | unknown | from-intent | none>
#              (the mode-line; from-intent: an intent without one; none: no intent)
#   remote: <fetched | unchecked <path>[, <path>…] | not checked (no network) | none>
#              (unchecked: a target whose fetch failed, timed out or was skipped,
#              or whose branch's upstream is not on origin, or a directory
#              whose Git root lookup timed out; none: no Git target); then, where
#              a successful fetch changed remote refs or tags in the copy only, or
#              that could not be compared, `; origin refs not updated in
#              <path>[, <path>…]: run git fetch there before comparing with
#              origin/*`
#   pull-question: <none | <path> behind N[; <path> behind M…]>
#              (behind after a successful fetch only; cached counts never)
#   read-list: <none | absolute paths joined by `, `>  (the intent; the mode's
#              boot units; the GLOSSARY.md beside the intent, without an
#              intent in <CWD>, when it exists; the handoff; the pending
#              session buffer; the backlog)
#   greet: <none | findings joined by `; `>  (remote unchecked; uncommitted
#              <own path> (N entries), or `status unknown <own path>` when its
#              status could not be determined; submodules not checked <own path>,
#              when that is not the framework and its index holds a submodule or
#              could not be read: work inside one is not looked at; pending
#              recovery: project)
# A fact that cannot be determined prints `unknown` and a stderr diagnostic.
# The facts are file facts, not content; a pull invalidates them (re-probe).
#
# --boot --no-network: no fetch and no Git metadata write.
# Each target runs lookups and `git status --porcelain`, without optional
# locks; its entries are counted into the uncommitted group as above (no ahead/behind).
# A line `freshness: not checked (no network)` follows the orient line; the
# fact lines are printed as with --boot.
#
# --boot without a temporary directory: no fetch, one stderr diagnostic, and
# only the framework's status is computed; any other target has no private Git
# directory (see target_git) and is reported as unknown.
#
# Exit codes:
#   0 — always (graceful — never blocks boot)

set -uo pipefail

# Before the first external program. An empty PATH would mean the working
# directory, so the system folders stand in when nothing is left.
path_rest="$PATH:" path_clean=""
while [ -n "$path_rest" ]; do
  case "$path_rest" in /*) path_clean="${path_clean:+$path_clean:}${path_rest%%:*}" ;; esac
  path_rest=${path_rest#*:}
done
export PATH="${path_clean:-/usr/bin:/bin}"

BOOT=0
NO_NETWORK=0
for arg in "$@"; do
  case "$arg" in
    --boot) BOOT=1 ;;
    --no-network) NO_NETWORK=1 ;;
  esac
done
if [ "$NO_NETWORK" = "1" ] && [ "$BOOT" = "0" ]; then
  echo "git-status-check: --no-network applies only with --boot; nothing checked" >&2
  exit 0
fi

# Targets: framework + active CWD (canonical-deduped via realpath).
# String-compare alone misses symlink<->target equivalence.
if [ "$BOOT" = "1" ] && [ -z "${FRAMEWORK_DIR:-}" ]; then
  # The boot probe resolves the framework root from its own location.
  FRAMEWORK_DIR_RAW="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." 2>/dev/null && pwd)"
else
  FRAMEWORK_DIR_RAW="${FRAMEWORK_DIR:-$HOME/projects/forge}"
fi
FRAMEWORK_DIR="$(realpath "$FRAMEWORK_DIR_RAW" 2>/dev/null || echo "$FRAMEWORK_DIR_RAW")"
CWD="$(realpath "$(pwd)" 2>/dev/null || pwd)"

# Scope policy:
#   - CWD INSIDE FRAMEWORK_DIR (or equal) → framework is the active repo,
#     check it. CWD is a separate target only when its Git root differs (a
#     nested linked worktree); the canonical-root dedup keeps one otherwise.
#   - CWD OUTSIDE FRAMEWORK_DIR → consumer / project session. The user
#     does not want framework status spam in unrelated sessions. Check
#     ONLY the CWD's own repo if it is one. Framework is silenced.
#   Override: explicit GIT_STATUS_CHECK_INCLUDE_FRAMEWORK=1 forces the
#   framework target back in (legacy / power-user path).
declare -a TARGETS=()
declare -a UNRESOLVED=()  # directories whose Git root lookup timed out
FETCH_LIMIT=5 STATUS_LIMIT=10 LOOKUP_LIMIT=5
TIMEOUT_BIN=$(command -v timeout || command -v gtimeout || true)
limited() {  # <seconds> <command…>
  local seconds=$1
  shift
  if [ -n "$TIMEOUT_BIN" ]; then "$TIMEOUT_BIN" -k 1 "$seconds" "$@"; return; fi
  command -v perl >/dev/null || return 124
  # As timeout -k 1: the command in its own process group, TERM, KILL after 1 s.
  perl -e '
    my $seconds = shift;
    my $pid = fork;
    exit 124 unless defined $pid;
    if (!$pid) { setpgrp(0, 0); exec { $ARGV[0] } @ARGV; exit 127 }
    setpgrp($pid, $pid);
    my $stop = sub {
      kill "TERM", -$pid;
      for (1 .. 10) { last if waitpid($pid, 1) == $pid; select(undef, undef, undef, 0.1) }
      kill "KILL", -$pid;
      exit 124;
    };
    $SIG{$_} = $stop for qw(ALRM TERM INT HUP);
    alarm $seconds;
    waitpid($pid, 0);
    exit($? & 127 ? 128 + ($? & 127) : $? >> 8);
  ' "$seconds" "$@"
}
timed_out() { [ "$1" = "124" ] || [ "$1" = "137" ]; }  # <exit code of limited>
lookup() {  # <directory> <git args…>: a read-only query of the repository there
  local dir=$1
  shift
  GIT_OPTIONAL_LOCKS=0 limited "$LOOKUP_LIMIT" git -C "$dir" "$@" 2>/dev/null
}
git_root() {  # <directory>: its Git root; fails with 124 or 137 on a timeout
  local root
  # Git resolves both .git directories and linked-worktree pointer files.
  root=$(lookup "$1" rev-parse --show-toplevel) || return
  realpath "$root" 2>/dev/null || echo "$root"
}
add_target() {  # <root, or empty> <directory> <exit code of its lookup>
  local existing
  if timed_out "$3"; then
    UNRESOLVED+=("$2")
    echo "$2: Git root lookup timed out after ${LOOKUP_LIMIT}s; repository state unknown" >&2
    return 0
  fi
  [ -n "$1" ] || return 0
  for existing in ${TARGETS[@]+"${TARGETS[@]}"}; do
    [ "$existing" = "$1" ] && return 0
  done
  TARGETS+=("$1")
}

# Each root is looked up once: a hanging lookup costs one limit.
CWD_ROOT=$(git_root "$CWD")
CWD_CODE=$?
if [ "$CWD" = "$FRAMEWORK_DIR" ]; then
  FRAMEWORK_ROOT=$CWD_ROOT FRAMEWORK_CODE=0  # a timeout is reported once, for CWD
else
  FRAMEWORK_ROOT=$(git_root "$FRAMEWORK_DIR")
  FRAMEWORK_CODE=$?
fi
# The framework is a Git target only when it is itself a checkout's root: a
# plugin's copy inside another repository (a Git-tracked HOME) is not that
# repository's framework.
[ "$FRAMEWORK_ROOT" = "$FRAMEWORK_DIR" ] || FRAMEWORK_ROOT=""

if [ "$CWD" = "$FRAMEWORK_DIR" ] || [[ "$CWD" == "$FRAMEWORK_DIR"/* ]]; then
  add_target "$FRAMEWORK_ROOT" "$FRAMEWORK_DIR" "$FRAMEWORK_CODE"
  add_target "$CWD_ROOT" "$CWD" "$CWD_CODE"
else
  add_target "$CWD_ROOT" "$CWD" "$CWD_CODE"
  # The boot probe always has the framework as a target.
  if [ "$BOOT" = "1" ] || [ "${GIT_STATUS_CHECK_INCLUDE_FRAMEWORK:-0}" = "1" ]; then
    add_target "$FRAMEWORK_ROOT" "$FRAMEWORK_DIR" "$FRAMEWORK_CODE"
  fi
fi

# Every target other than the framework checkout is untrusted: someone else may
# have written its .git/. Fetch and status run there on a private Git directory
# ($TMPDIR_BOOT/<index>.git) with a config written here from the keys listed
# below; every other setting is dropped. It links the repository's objects and
# index and holds a copy of its refs: the fetch adds objects to the repository
# and leaves its refs, `origin/*` included, where they are. A commit or branch
# switch made while the fetch runs can make that one status wrong.
# Covered by tests (tests/test_plugin_security.py), as set in the repository:
# hooks folder, core.hooksPath, core.fsmonitor, core.sshCommand,
# credential.helper, core.askPass, core.gitProxy, the git:// and ext::
# transports, remote.origin.uploadpack, clean filters,
# core.alternateRefsCommand, and a submodule's own clean filter and uploadpack;
# also GIT_ASKPASS from the environment.
# Not covered: the credential helper and ssh command of the user's own global
# config run. A `file` remote is served by git's own upload-pack from that
# folder. A symlink planted in the object store can make the fetch write
# outside it, as plain git does.
# A filter defined only in the repository is not applied.
untrusted_target() { [ "$1" != "$FRAMEWORK_ROOT" ]; }

lookup_failure() {  # <what> <exit code>
  if timed_out "$2"; then echo "$1 lookup timed out after ${LOOKUP_LIMIT}s"; else echo "$1 lookup failed (exit $2)"; fi
}
# Sets branch (its full ref; empty: detached) and upstream (its remote; empty:
# none set). An exit code above 1 is a failed lookup.
find_upstream() {  # <repo>
  upstream=""
  branch=$(lookup "$1" symbolic-ref -q HEAD) || return
  upstream=$(lookup "$1" config "branch.${branch#refs/heads/}.remote")
}
# Builds the private Git directory, after find_upstream; on failure prints the
# reason and returns 1.
private_git_dir() {  # <index> <repo> <exit code of find_upstream>
  local private="$TMPDIR_BOOT/$1.git" values="$TMPDIR_BOOT/$1.config" repo=$2
  local git_dir common_dir scope entry key value name code started=$SECONDS links=() copies=()
  [ "$3" -le 1 ] || { lookup_failure "branch" "$3"; return 1; }
  git_dir=$(lookup "$repo" rev-parse --absolute-git-dir --git-common-dir) \
    || { lookup_failure "Git directory" $?; return 1; }
  common_dir=${git_dir#*$'\n'}
  git_dir=${git_dir%%$'\n'*}
  [[ "$common_dir" == /* ]] || common_dir="$repo/$common_dir"
  # Its HEAD is not in the HEAD file.
  [ "$git_dir" != "$common_dir" ] && [ -d "$git_dir/reftable" ] && { echo "linked worktree with reftable refs"; return 1; }
  lookup "$repo" config -z --show-scope --get-regexp '^(core|index|extensions|remote|branch)\.' > "$values"
  code=$?  # 1: no such key
  [ "$code" -le 1 ] || { lookup_failure "config" "$code"; return 1; }
  # core.alternateRefsCommand: the default is a for-each-ref in the alternate
  # repository, under that repository's config.
  # The space makes git start a shell, whose `:` is a builtin: a bare `:` is
  # looked up in PATH, which can reach into the worktree.
  mkdir -p "$private/info" \
    && printf '[core]\n\tbare = false\n\talternateRefsCommand = ": #"\n' > "$private/config" \
    || { echo "cannot write to $TMPDIR_BOOT"; return 1; }
  # Only the repository's own values: Git reads the global and system ones itself.
  # An entry is `<key>\n<value>`; without the newline it is a bare true.
  while IFS= read -r -d '' scope && IFS= read -r -d '' entry; do
    [ $((SECONDS - started)) -le $((2 * LOOKUP_LIMIT)) ] || { echo "config copy took too long"; return 1; }
    case "$scope" in local|worktree) ;; *) continue ;; esac
    key=${entry%%$'\n'*}
    value=true
    [ "$key" = "$entry" ] || value=${entry#*$'\n'}
    case "$key" in
      core.repositoryformatversion|core.filemode|core.ignorecase|core.symlinks|core.precomposeunicode) ;;
      core.autocrlf|core.eol|core.excludesfile|core.checkstat|core.trustctime|core.quotepath) ;;
      core.sparsecheckout|core.sparsecheckoutcone|index.sparse|core.sharedrepository) ;;
      extensions.objectformat|extensions.refstorage|extensions.partialclone) ;;
      remote.origin.url|remote.origin.fetch|remote.origin.tagopt|remote.origin.prune) ;;
      remote.origin.promisor|remote.origin.partialclonefilter) ;;
      "branch.${branch#refs/heads/}.remote"|"branch.${branch#refs/heads/}.merge") ;;
      "remote.$upstream.url"|"remote.$upstream.fetch") ;;
      *) continue ;;
    esac
    lookup "$private" config --file "$private/config" --add "$key" "$value" \
      || { lookup_failure "config copy" $?; return 1; }
  done < "$values"
  # Loose refs before packed-refs: packing in between moves refs that way.
  for name in refs packed-refs shallow reftable; do
    [ -e "$common_dir/$name" ] && copies+=("$common_dir/$name")
  done
  limited "$LOOKUP_LIMIT" cp -RL "${copies[@]}" "$private/" || { echo "copying the refs failed"; return 1; }
  for name in "$common_dir/objects" "$git_dir/index" "$git_dir"/sharedindex.*; do
    [ -e "$name" ] && links+=("$name")
  done
  for name in "$common_dir"/info/{exclude,attributes,grafts} "$git_dir/info/sparse-checkout"; do
    [ ! -e "$name" ] || ln -s "$name" "$private/info/" || { echo "linking the data failed"; return 1; }
  done
  ln -s "${links[@]}" "$private/" 2>/dev/null || { echo "linking the data failed"; return 1; }
  if [ -n "$branch" ]; then
    printf 'ref: %s\n' "$branch" > "$private/HEAD"
  else
    cp "$git_dir/HEAD" "$private/HEAD" 2>/dev/null || { echo "HEAD not readable"; return 1; }
  fi
}

# The one owner of the git command for a target. `-C <repo>` stays first.
target_git() {  # <index> <repo> <seconds> <git args…>
  local private="$TMPDIR_BOOT/$1.git" repo=$2 seconds=$3
  shift 3
  untrusted_target "$repo" || { limited "$seconds" git -C "$repo" "$@"; return; }
  (
    unset GIT_COMMON_DIR
    # No gc or maintenance: it would not see every worktree's refs.
    limited "$seconds" git -C "$repo" --git-dir="$private" --work-tree="$repo" -c core.hooksPath=/dev/null \
      -c core.fsmonitor=false -c gc.auto=0 -c maintenance.auto=false "$@"
  )
}
target_fetch() {  # <index> <repo>
  local ssh_command scope code ssh=()
  untrusted_target "$2" || { target_git "$1" "$2" "$FETCH_LIMIT" fetch --quiet origin; return; }
  # A conditional include by folder in the user's config does not match the
  # private directory, so the user's ssh command is looked up in the repository.
  for scope in --global --system; do
    ssh_command=$(lookup "$2" config "$scope" --includes --get core.sshCommand)
    code=$?
    timed_out "$code" && return "$code"
    [ "$code" = "0" ] && break
  done
  [ -n "$ssh_command" ] && ssh=(-c "core.sshCommand=$ssh_command")
  GIT_ALLOW_PROTOCOL=https:ssh:file GIT_TERMINAL_PROMPT=0 GIT_ASKPASS=true SSH_ASKPASS=true \
    target_git "$1" "$2" "$FETCH_LIMIT" ${ssh[@]+"${ssh[@]}"} fetch --quiet --no-recurse-submodules origin
}
# Porcelain v1 with --branch gives branch + ahead/behind in one header line;
# unlike -sb, its labels are stable and untranslated in any locale. The explicit
# untracked mode keeps user config (status.showUntrackedFiles) from hiding
# entries. --boot --no-network: plain porcelain, no branch header.
target_status() {  # <index> <repo>
  local -a args=(status --porcelain=v1 --untracked-files=normal)
  [ "$NO_NETWORK" = "1" ] || args+=(--branch)
  if untrusted_target "$2"; then
    args+=(--ignore-submodules=dirty)  # no process inside a submodule
    GIT_ALLOW_PROTOCOL=none GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 target_git "$1" "$2" "$STATUS_LIMIT" "${args[@]}"
  else
    GIT_OPTIONAL_LOCKS=0 target_git "$1" "$2" "$STATUS_LIMIT" "${args[@]}"
  fi
}
private_lookup() {  # <index> <repo> <git args…>: a query in the private Git directory
  local index=$1 repo=$2
  shift 2
  GIT_ALLOW_PROTOCOL=none GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 target_git "$index" "$repo" "$LOOKUP_LIMIT" "$@" 2>/dev/null
}
origin_refs() {  # <index> <repo>
  private_lookup "$1" "$2" for-each-ref --format='%(refname) %(objectname)' refs/remotes refs/tags
}
status_failure() {  # <repo> <exit code>
  if timed_out "$2"; then
    printf '%s: status timed out after %ss; divergence and uncommitted counts unknown\n' "$1" "$STATUS_LIMIT"
  else
    printf '%s: status failed (exit %s); divergence and uncommitted counts unavailable\n' "$1" "$2"
  fi
}

# The boot probe reports a repository's own work (ahead, uncommitted, entry
# paths) only for the active project, CWD's Git root. The other target (the
# framework from a consumer) is checked only for incoming
# updates (behind), which decide whether the instructions it
# loads are stale; another repository's unpublished work is not this session's.
OWN_ROOT=$CWD_ROOT
timed_out "$CWD_CODE" && OWN_ROOT=$CWD
own_target() {
  [ "$BOOT" = "0" ] || [ "$1" = "$OWN_ROOT" ]
}

# Counts a status output into globals, without printing (called directly, not
# in $(...), where the numbers must outlive the call): PC_STAGED, PC_MODIFIED,
# PC_UNTRACKED, PC_ENTRIES (porcelain entries; an entry can count as staged
# and modified), PC_PATHS (the entry paths as Git prints them), PC_BEHIND (N of
# the branch header's behind N, else empty) and PC_DIVERGENCE (the header's
# ahead/behind group, else empty).
porcelain_counts() {  # <status output> <with branch header: 0|1>
  local status=$1 status_line="" entry
  PC_STAGED=0 PC_MODIFIED=0 PC_UNTRACKED=0 PC_ENTRIES=0 PC_BEHIND="" PC_DIVERGENCE=""
  PC_PATHS=()
  [ "$2" = "1" ] && status_line=${status%%$'\n'*}
  if [[ "$status_line" =~ \[(ahead\ [0-9]+,\ )?behind\ ([0-9]+)\] ]]; then
    PC_BEHIND=${BASH_REMATCH[2]}
  fi
  # Extract ahead/behind. Patterns:
  #   ## main...origin/main                  → clean
  #   ## main...origin/main [behind 3]       → behind
  #   ## main...origin/main [ahead 2]        → ahead
  #   ## main...origin/main [ahead 1, behind 2]
  if [[ "$status_line" =~ \[(ahead\ [0-9]+(,\ behind\ [0-9]+)?|behind\ [0-9]+)\] ]]; then
    PC_DIVERGENCE=${BASH_REMATCH[1]}
  fi
  # Entries after the header: XY <path>; X = index, Y = worktree column.
  while IFS= read -r entry; do
    case "$entry" in
      '##'*|'') continue ;;
    esac
    PC_PATHS+=("${entry:3}")
    PC_ENTRIES=$((PC_ENTRIES + 1))
    case "$entry" in
      '??'*) PC_UNTRACKED=$((PC_UNTRACKED + 1)); continue ;;
    esac
    case "${entry:0:1}" in ' '|'?'|'!') ;; *) PC_STAGED=$((PC_STAGED + 1)) ;; esac
    case "${entry:1:1}" in ' '|'?'|'!') ;; *) PC_MODIFIED=$((PC_MODIFIED + 1)) ;; esac
  done <<< "$status"
}

# Renders the groups (line 1) from porcelain_counts. In --boot mode a second
# line names the first five entry paths as Git prints them (F-6). For a target
# that is not the own project (own: 0) only a behind count is kept.
porcelain_summary() {  # <status output> <with branch header: 0|1> [own: 1|0]
  local groups="" entry shown=""
  porcelain_counts "$1" "$2"
  if [ "${3:-1}" = "0" ]; then
    if [ -n "$PC_BEHIND" ]; then
      printf '%s\n' "[behind $PC_BEHIND]"
    else
      printf '\n'
    fi
    return 0
  fi
  # Format: <repo> [<bracket>] — matches the GREET format in agents/buddy/boot-status.md
  [ -n "$PC_DIVERGENCE" ] && groups="[$PC_DIVERGENCE]"
  if [ $((PC_STAGED + PC_MODIFIED + PC_UNTRACKED)) -gt 0 ]; then
    groups="${groups:+$groups }[uncommitted: $PC_STAGED staged, $PC_MODIFIED modified, $PC_UNTRACKED untracked]"
  fi
  printf '%s\n' "$groups"
  if [ "$BOOT" = "1" ] && [ "${#PC_PATHS[@]}" -gt 0 ]; then
    for entry in "${PC_PATHS[@]:0:5}"; do
      shown="${shown:+$shown, }$entry"
    done
    [ "${#PC_PATHS[@]}" -gt 5 ] && shown="$shown (+$(( ${#PC_PATHS[@]} - 5 )) more)"
    printf '  entries: %s\n' "$shown"
  fi
}

# Boot probe fact lines (--boot). Facts are presence checks and counts; no
# content is read beyond the intent's Context lines, the buffer's headings,
# PENDING line starts, status lines and list markers, the tasks' top-level
# status lines and the handoff's envelope marker lines.
# Paths are relative to CWD (the project, as boot-routing.md routes them).
# Each printed value is also kept in FACT_<key> (dashes as underscores) for
# boot_derived.
fact() {  # <key> <value>: prints `<key>: <value>` and keeps the value
  printf -v "FACT_${1//-/_}" '%s' "$2"
  printf '%s: %s\n' "$1" "$2"
}
fact_unknown() {  # <key> <reason>
  echo "git-status-check: $1 unknown ($2)" >&2
  fact "$1" "unknown"
}
fact_file() {  # <key> <path>: present | absent | unknown
  if [ -f "$2" ]; then
    fact "$1" "present"
  elif [ -e "$2" ]; then
    fact_unknown "$1" "not a regular file: $2"
  else
    fact "$1" "absent"
  fi
}
boot_facts() {
  local dir intent="" mode handoff="" count file chub_script chub_out
  dir="$CWD"
  while :; do
    if [ -f "${dir%/}/intent.md" ]; then
      intent="${dir%/}/intent.md"
      break
    fi
    [ "$dir" = "/" ] && break
    dir=$(dirname "$dir")
  done
  fact "intent" "${intent:-none}"

  if [ -z "$intent" ]; then
    fact "mode-line" "none"
  elif [ ! -r "$intent" ]; then
    fact_unknown "mode-line" "intent.md not readable: $intent"
  else
    # Only an explicit line under `## Context`, up to the next level-1/2 heading.
    mode=$(awk '
      { sub(/\r$/, "") }
      /^##[ \t]+Context[ \t]*$/ { ctx = 1; next }
      ctx && /^##?[ \t]/ { exit }
      ctx {
        line = $0
        sub(/^[ \t]+/, "", line); sub(/[ \t]+$/, "", line)
        if (line == "Forge workflows: software") { print "software"; exit }
        if (line == "Forge workflows: on-demand") { print "on-demand"; exit }
      }' "$intent" 2>/dev/null)
    fact "mode-line" "${mode:-none}"
  fi

  if [ -d "$CWD/context" ]; then
    fact "context-dir" "present"
  elif [ -e "$CWD/context" ]; then
    fact_unknown "context-dir" "not a directory: $CWD/context"
  else
    fact "context-dir" "absent"
  fi
  fact_file "backlog" "$CWD/docs/backlog.md"

  for file in context/session-handoff.md context/session-handover.md; do
    if [ -f "$CWD/$file" ]; then
      handoff="$file"
      break
    fi
  done
  fact "handoff" "${handoff:-absent}"

  file="$CWD/docs/session-buffer.md"
  if [ ! -e "$file" ]; then
    fact "session-buffer" "absent"
  elif [ ! -f "$file" ] || [ ! -r "$file" ]; then
    fact_unknown "session-buffer" "not a readable file: $file"
  else
    # PENDING entries: lines that start with PENDING; `status: PENDING` lines
    # (the block form the save workflow marks PROCESSED); and the list items
    # (`- `, `* `, `<n>. `, indented or not) under a heading whose text is
    # PENDING, up to the next heading. Under that heading a status line inside a
    # counted item belongs to it and is not counted again.
    if count=$(awk '
      { sub(/\r$/, "") }
      /^#+[ \t]/ {
        heading = $0
        sub(/^#+[ \t]+/, "", heading); sub(/[ \t#]+$/, "", heading)
        pending = (heading == "PENDING"); in_item = 0
        next
      }
      /^PENDING/ { n++; in_item = 0; next }
      { status = ($0 ~ /^[ \t]*([-*][ \t]+)?[Ss]tatus:[ \t]*PENDING[ \t]*$/) }
      pending {
        if (status) { if (!in_item) n++; next }
        if ($0 ~ /^[ \t]*([-*]|[0-9]+\.)[ \t]/) { n++; in_item = 1; next }
        if ($0 ~ /^[^ \t]/) in_item = 0
        next
      }
      status { n++ }
      END { print n + 0 }' "$file" 2>/dev/null); then
      if [ "$count" = "0" ]; then
        fact "session-buffer" "none"
      else
        fact "session-buffer" "pending $count"
      fi
    else
      fact_unknown "session-buffer" "cannot read $file"
    fi
  fi

  fact_file "pending-project" "$CWD/context/maintenance-pending.md"

  fact_file "plan" "$CWD/docs/plan.yaml"
  count=0
  for file in "$CWD"/docs/tasks/*.yaml; do
    [ -f "$file" ] || continue
    if grep -Eq "^status:[[:space:]]*[\"']?in_progress[\"']?[[:space:]]*(#.*)?$" "$file" 2>/dev/null; then
      count=$((count + 1))
    fi
  done
  fact "tasks-in-progress" "$count"

  if [ -z "$handoff" ]; then
    fact "binding" "absent"
  elif [ ! -r "$CWD/$handoff" ]; then
    fact_unknown "binding" "handoff not readable: $CWD/$handoff"
  elif grep -Eq '^[^[:alnum:]_`~]*([0-9]{1,9}[.)])?[^[:alnum:]_`~]*(`{3,}|~{3,})[[:blank:]]*forge-development' \
      "$CWD/$handoff" 2>/dev/null; then
    # Any opening marker development_continuation.py (OPENER) treats as an
    # envelope, malformed ones included: the restore step reports those.
    fact "binding" "present"
  else
    fact "binding" "absent"
  fi

  chub_script="$FRAMEWORK_DIR/scripts/chub-status-check.sh"
  if [ ! -e "$chub_script" ]; then
    fact "chub" "not installed"  # the helper is not part of this installation
  elif chub_out=$(bash "$chub_script" 2>/dev/null); then
    chub_out=${chub_out%%$'\n'*}
    fact "chub" "${chub_out:-installed}"
  else
    fact_unknown "chub" "chub-status-check.sh failed (exit $?): $chub_script"
  fi
}

# The derived lines (--boot), after the fact lines: computed only from the
# FACT_* values, the per-target record and whether a GLOSSARY.md exists; no
# reads of their own.
boot_derived() {
  local mode remote="" pull="" reads="" greet="" index path
  local -a units=()

  if [ "$FACT_intent" = "none" ]; then
    mode="none"
  else
    case "$FACT_mode_line" in
      software|on-demand|unknown) mode=$FACT_mode_line ;;
      *) mode="from-intent" ;;
    esac
  fi
  echo "mode: $mode"

  if [ "${#REC_PATHS[@]}" -eq 0 ]; then
    remote="none"
  elif [ "$NO_NETWORK" = "1" ]; then
    remote="not checked (no network)"
  else
    for index in "${!REC_PATHS[@]}"; do
      [ "${REC_REMOTE[$index]}" = "fetched" ] && continue
      remote="${remote:+$remote, }${REC_PATHS[$index]}"
    done
    if [ -z "$remote" ]; then
      remote="fetched"
    else
      remote="unchecked $remote"
    fi
  fi
  echo "remote: $remote${STALE_REFS:+; origin refs not updated in $STALE_REFS: run git fetch there before comparing with origin/*}"

  if [ "$NO_NETWORK" = "0" ] && [ "${#REC_PATHS[@]}" -gt 0 ]; then
    for index in "${!REC_PATHS[@]}"; do
      [ "${REC_REMOTE[$index]}" = "fetched" ] || continue
      [ -n "${REC_BEHIND[$index]}" ] && [ "${REC_BEHIND[$index]}" -gt 0 ] || continue
      pull="${pull:+$pull; }${REC_PATHS[$index]} behind ${REC_BEHIND[$index]}"
    done
  fi
  echo "pull-question: ${pull:-none}"

  [ "$FACT_intent" != "none" ] && reads=$FACT_intent
  case "$mode" in
    software) units=("agents/buddy/boot-software.md" "agents/buddy/operational.md") ;;
    on-demand) units=("agents/buddy/boot-on-demand.md") ;;
  esac
  if [ "${#units[@]}" -gt 0 ]; then
    for path in "${units[@]}"; do
      reads="${reads:+$reads, }$FRAMEWORK_DIR/$path"
    done
  fi
  # Beside the intent, so a start in a subfolder finds it too.
  case "$FACT_intent" in
    /*) path="${FACT_intent%/*}/GLOSSARY.md" ;;
    *) path="$CWD/GLOSSARY.md" ;;
  esac
  [ -f "$path" ] && reads="${reads:+$reads, }$path"
  [ "$FACT_handoff" != "absent" ] && reads="${reads:+$reads, }$CWD/$FACT_handoff"
  case "$FACT_session_buffer" in
    "pending "*) reads="${reads:+$reads, }$CWD/docs/session-buffer.md" ;;
  esac
  [ "$FACT_backlog" = "present" ] && reads="${reads:+$reads, }$CWD/docs/backlog.md"
  echo "read-list: ${reads:-none}"

  case "$remote" in
    "unchecked "*|"not checked (no network)") greet="remote unchecked" ;;
  esac
  if [ -n "$OWN_ROOT" ] && [ -z "$OWN_UNCOMMITTED" ]; then
    greet="${greet:+$greet; }status unknown $OWN_ROOT"
  elif [ -n "$OWN_UNCOMMITTED" ] && [ "$OWN_UNCOMMITTED" -gt 0 ]; then
    greet="${greet:+$greet; }uncommitted $OWN_ROOT ($OWN_UNCOMMITTED)"
  fi
  [ -n "$OWN_SUBMODULES" ] && greet="${greet:+$greet; }submodules not checked $OWN_ROOT"
  [ "$FACT_pending_project" = "present" ] && greet="${greet:+$greet; }pending recovery: project"
  echo "greet: ${greet:-none}"
}

# Safety: require TMPDIR_BOOT mktemp succeeded (set -u would catch but
# explicit check is clearer for trap)
: "${TMPDIR_BOOT:=}"

# The boot probe's per-target record, in TARGETS order (index i is target i):
# REC_PATHS, REC_REMOTE (fetched | unchecked | offline; empty: no record) and
# REC_BEHIND (N after a successful fetch and status, else empty). OWN_UNCOMMITTED
# is the own target's porcelain entry count after a successful status, else
# empty. Filled from the per-index facts files, or directly by the fallback.
REC_PATHS=()
REC_REMOTE=()
REC_BEHIND=()
OWN_UNCOMMITTED=""
STALE_REFS=""  # targets whose own origin refs lack what the fetch brought, joined by `, `
OWN_SUBMODULES=""  # not empty: the own target has submodules (or may have) that were not checked

if [ "$BOOT" = "1" ]; then
  orient_host=$(hostname 2>/dev/null || uname -n 2>/dev/null || echo unknown)
  printf 'orient: %s %s %s\n' "$(date '+%Y-%m-%d %H:%M %Z')" "$orient_host" "$(pwd)"
  if [ "$NO_NETWORK" = "1" ]; then
    echo "freshness: not checked (no network)"
  fi
fi

# Fetch + status per target in parallel (background jobs)
# The boot probe writes one diagnostic of its own when mktemp fails.
if [ "$BOOT" = "1" ]; then
  TMPDIR_BOOT=$(mktemp -d -t git-status-check.XXXXXX 2>/dev/null)
else
  TMPDIR_BOOT=$(mktemp -d -t git-status-check.XXXXXX)
fi || {
  if [ "$BOOT" = "0" ]; then
    echo "git-status-check: cannot create temporary directory; freshness unknown" >&2
    exit 0
  fi
  # The boot probe: sequential status lines without temp files and no fetch
  # (its diagnostics need the files).
  TMPDIR_BOOT=""
  if [ "$NO_NETWORK" = "1" ]; then
    echo "git-status-check: cannot create temporary directory; status lines computed one by one" >&2
  else
    echo "git-status-check: cannot create temporary directory; fetch skipped, status from cached refs" >&2
  fi
  for repo in "${TARGETS[@]}"; do
    # No fetch ran: the record says unchecked (offline under --no-network).
    REC_PATHS+=("$repo")
    if [ "$NO_NETWORK" = "1" ]; then REC_REMOTE+=("offline"); else REC_REMOTE+=("unchecked"); fi
    REC_BEHIND+=("")
    if untrusted_target "$repo"; then
      echo "$repo: private Git directory not built (no temporary directory); no status; repository state unknown" >&2
    elif status=$(target_status "" "$repo" 2>/dev/null); then
      own=1
      own_target "$repo" || own=0
      if [ "$own" = "1" ]; then
        porcelain_counts "$status" "$((1 - NO_NETWORK))"
        OWN_UNCOMMITTED=$PC_ENTRIES
      fi
      summary=$(porcelain_summary "$status" "$((1 - NO_NETWORK))" "$own")
      if [ -n "${summary%%$'\n'*}" ]; then
        printf '%s %s\n' "$repo" "$summary"
      fi
    else
      status_failure "$repo" "$?" >&2
    fi
  done
  TARGETS=()  # printed above; the fact lines follow
}
trap 'rm -rf "$TMPDIR_BOOT"' EXIT

for index in "${!TARGETS[@]}"; do
  repo=${TARGETS[$index]}
  (
    error_file="$TMPDIR_BOOT/$index.err"
    facts_file="$TMPDIR_BOOT/$index.facts"  # key=value lines for boot_derived
    remote=unchecked
    find_upstream "$repo"
    upstream_code=$?
    if untrusted_target "$repo" && ! reason=$(private_git_dir "$index" "$repo" "$upstream_code" 2>/dev/null); then
      # Never a plain git command instead: it would run the repository's programs.
      printf '%s: private Git directory not built (%s); no fetch, no status; repository state unknown\n' \
        "$repo" "$reason" >> "$error_file"
      exit 0  # no facts file: the target counts as unchecked
    fi
    if untrusted_target "$repo"; then
      head=$(private_lookup "$index" "$repo" rev-parse -q --verify HEAD)
      refs=$(origin_refs "$index" "$repo") || refs=unknown
    fi
    # Fetch with strict timeout — never block boot on network
    if [ "$NO_NETWORK" = "1" ]; then
      remote=offline
    elif target_fetch "$index" "$repo" 2>"$TMPDIR_BOOT/$index.fetch"; then
      remote=fetched
      if untrusted_target "$repo"; then
        [ "$refs" = "$(origin_refs "$index" "$repo" || echo failed)" ] || echo "stale_refs=1" >> "$facts_file"
      fi
      # Only origin was fetched: an upstream on another remote (a local `.` is none)
      # was not, so its behind count is cached and the target unchecked.
      if [ "$upstream_code" -gt 1 ]; then
        remote=unchecked
        printf '%s: %s; remote freshness unknown\n' "$repo" "$(lookup_failure branch "$upstream_code")" >> "$error_file"
      elif [ -n "$upstream" ] && [ "$upstream" != "origin" ] && [ "$upstream" != "." ]; then
        remote=unchecked
      fi
    else
      fetch_exit=$?
      if timed_out "$fetch_exit"; then
        printf '%s: fetch timed out after %ss; remote freshness unknown; status uses cached refs\n' "$repo" "$FETCH_LIMIT" >> "$error_file"
      else
        printf '%s: fetch failed (exit %s); remote freshness unknown; status uses cached refs\n' "$repo" "$fetch_exit" >> "$error_file"
      fi
      cat "$TMPDIR_BOOT/$index.fetch" >> "$error_file"
    fi
    groups=""
    entries_line=""
    if untrusted_target "$repo" && [ "$head" != "$(private_lookup "$index" "$repo" rev-parse -q --verify HEAD)" ]; then
      # Only the copy moved; a status against it would show wrong entries.
      remote=unchecked
      echo "$repo: the fetch would move the checked-out branch; repository state unknown" >> "$error_file"
    elif status=$(target_status "$index" "$repo" 2>"$TMPDIR_BOOT/$index.status"); then
      own=1
      own_target "$repo" || own=0
      summary=$(porcelain_summary "$status" "$((1 - NO_NETWORK))" "$own")
      groups=${summary%%$'\n'*}
      [ "$summary" != "$groups" ] && entries_line=${summary#*$'\n'}
      if [ "$BOOT" = "1" ]; then
        porcelain_counts "$status" "$((1 - NO_NETWORK))"
        if [ "$remote" = "fetched" ] && [ -n "$PC_BEHIND" ] && [ "$upstream" != "." ]; then
          printf 'behind=%s\n' "$PC_BEHIND" >> "$facts_file"
        fi
        [ "$own" = "1" ] && printf 'uncommitted=%s\n' "$PC_ENTRIES" >> "$facts_file"
      fi
    else
      status_failure "$repo" "$?" >> "$error_file"
      cat "$TMPDIR_BOOT/$index.status" >> "$error_file"
    fi
    if [ -n "$groups" ]; then
      printf '%s %s\n' "$repo" "$groups" > "$TMPDIR_BOOT/$index.out"
      [ -n "$entries_line" ] && printf '%s\n' "$entries_line" >> "$TMPDIR_BOOT/$index.out"
    fi
    if [ "$BOOT" = "1" ]; then
      printf 'remote=%s\n' "$remote" >> "$facts_file"
      if own_target "$repo" && untrusted_target "$repo"; then
        gitlinks=$(private_lookup "$index" "$repo" ls-files -s | { grep -c '^160000 ' || true; }) && [ "$gitlinks" = "0" ] \
          || echo "submodules=unchecked" >> "$facts_file"
      fi
    fi
  ) &
done
wait

# The boot probe reads each target's record in TARGETS order (a missing facts
# file leaves its remote empty: not fetched).
if [ "$BOOT" = "1" ] && [ -n "$TMPDIR_BOOT" ]; then
  for index in "${!TARGETS[@]}"; do
    rec_remote=""
    rec_behind=""
    if [ -f "$TMPDIR_BOOT/$index.facts" ]; then
      while IFS='=' read -r key value; do
        case "$key" in
          remote) rec_remote=$value ;;
          behind) rec_behind=$value ;;
          uncommitted) OWN_UNCOMMITTED=$value ;;
          submodules) OWN_SUBMODULES=$value ;;
          stale_refs) STALE_REFS="${STALE_REFS:+$STALE_REFS, }${TARGETS[$index]}" ;;
        esac
      done < "$TMPDIR_BOOT/$index.facts"
    fi
    REC_PATHS+=("${TARGETS[$index]}")
    REC_REMOTE+=("$rec_remote")
    REC_BEHIND+=("$rec_behind")
  done
fi

for repo in ${UNRESOLVED[@]+"${UNRESOLVED[@]}"}; do
  REC_PATHS+=("$repo")
  REC_REMOTE+=("unchecked")
  REC_BEHIND+=("")
done

# Concatenate output (only non-clean repos).
# nullglob makes the *.out glob expand to nothing if no files match (all
# repos clean — the common case). Without it, the glob expands to a
# literal pattern and cat fails with exit 1, even though stderr is
# suppressed — the exit-code propagates and breaks boot-step 5.
# 421-Finding B-1.
shopt -s nullglob
out_files=()
error_files=()
if [ -n "$TMPDIR_BOOT" ]; then
  out_files=("$TMPDIR_BOOT"/*.out)
  error_files=("$TMPDIR_BOOT"/*.err)
fi
if [ ${#out_files[@]} -gt 0 ]; then
  cat "${out_files[@]}"
fi
if [ ${#error_files[@]} -gt 0 ]; then
  cat "${error_files[@]}" >&2
fi
if [ "$BOOT" = "1" ]; then
  boot_facts
  boot_derived
fi
exit 0
