#!/usr/bin/env bash
set -euo pipefail

# Run staged repository checks in a disposable Git checkout.
# Usage from a Git hook: consumer-checks.sh STAGE [COMMIT-MESSAGE-FILE]
stage="${1:-}"
case "$stage" in
  pre-commit|pre-merge-commit|commit-msg) ;;
  *) echo "Usage: consumer-checks.sh {pre-commit|pre-merge-commit|commit-msg} [message-file]" >&2; exit 2 ;;
esac

run_checks() (
  local config=.pre-commit-config.yaml
  local root tree parent_commit objects object_format snapshot message
  local -a git_env args=(run --hook-stage "$stage")

  if [ "$stage" = commit-msg ]; then
    message="$(realpath -e -- "${2:-}")" || exit 1
    args+=(--commit-msg-filename "$message")
  fi
  root="$(git --no-replace-objects rev-parse --show-toplevel)" || exit 1
  cd "$root" || exit 1
  git --no-replace-objects cat-file -e ":$config" 2>/dev/null || exit 0

  if ! command -v pre-commit >/dev/null 2>&1; then
    if [ "$stage" != commit-msg ]; then
      echo "pre-commit: CONSUMER-CHECKS WARN — install pre-commit to run $config."
    fi
    exit 0
  fi

  tree="$(git --no-replace-objects write-tree)" || exit 1
  parent_commit="$(git --no-replace-objects rev-parse --verify -q HEAD)" || parent_commit=''
  objects="$(git rev-parse --path-format=absolute --git-path objects)" || exit 1
  object_format="$(git rev-parse --show-object-format)" || exit 1
  mapfile -t git_env < <(git rev-parse --local-env-vars)
  unset "${git_env[@]}"

  snapshot="$(mktemp -d)" || exit 1
  trap 'rm -rf -- "$snapshot"' EXIT
  git init -q --template= --object-format="$object_format" "$snapshot" || exit 1
  cd "$snapshot" || exit 1
  mkdir -p .git/objects/info || exit 1
  printf '%s\n' "$objects" > .git/objects/info/alternates || exit 1
  if [ -n "$parent_commit" ]; then
    git update-ref --no-deref HEAD "$parent_commit" || exit 1
  fi
  git --no-replace-objects read-tree "$tree" || exit 1
  git --no-replace-objects checkout-index --all || exit 1
  pre-commit "${args[@]}" </dev/null
)

if ! run_checks "$@"; then
  echo "pre-commit: CONSUMER-CHECKS BLOCK — $stage checks did not pass."
  exit 1
fi
